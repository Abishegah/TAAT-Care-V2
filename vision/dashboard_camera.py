"""Optional camera worker and stable presence state for the dashboard."""

from collections import deque
from threading import Condition
from time import monotonic

from .camera import open_camera


MAX_FRAME_GAP = 1.5
RECENT_IDENTITY_WINDOW = 4.0
CONFIRMATION_TIMEOUT = 3.0
REQUIRED_MATCHES = 3
FRAME_PAUSE = 0.2


class DashboardPresence:
    def __init__(self, trace=None):
        self.trace = trace
        self._updated = Condition()
        self._name = None
        self._last_match_at = float("-inf")
        self._last_frame_at = float("-inf")
        self._last_conflict_at = float("-inf")
        self._matching_frames = deque(maxlen=REQUIRED_MATCHES)
        self._greeted_at = {}

    def observe(self, result, *, captured_at=None):
        face_count = result["face_count"]
        single_face = face_count == 1
        name = None
        if single_face and result["recognition_status"] == "KNOWN":
            name = result["name"]
        with self._updated:
            if captured_at is None:
                captured_at = monotonic()
            camera_gap = captured_at - self._last_frame_at > MAX_FRAME_GAP
            different_match = name and self._name and name != self._name
            recent_match = captured_at - self._last_match_at <= RECENT_IDENTITY_WINDOW
            if face_count > 1 or (different_match and recent_match):
                self._last_conflict_at = captured_at
            if not single_face or camera_gap or different_match:
                self._matching_frames.clear()
            self._last_frame_at = captured_at
            if name:
                self._name = name
                self._last_match_at = captured_at
                self._matching_frames.append(captured_at)
            self._updated.notify_all()
            return bool(name) and len(self._matching_frames) == REQUIRED_MATCHES

    def greeting(self, wake_started_at):
        """Require fresh matches after wake and use a generic greeting on a handoff."""
        with self._updated:
            confirmation_started_at = monotonic()
            timeout = CONFIRMATION_TIMEOUT
            if self.trace is not None:
                self.trace.record(
                    "wake_confirmation_start", wake_started_ms=self.trace.ms(wake_started_at),
                    confirmation_started_ms=self.trace.ms(confirmation_started_at),
                )
                timeout = max(0.0, timeout - (monotonic() - confirmation_started_at))
            confirmed = self._updated.wait_for(
                lambda: self._last_conflict_at >= wake_started_at or (
                    len(self._matching_frames) == REQUIRED_MATCHES
                    and self._matching_frames[0] > confirmation_started_at
                    and self._last_match_at == self._last_frame_at
                ),
                timeout=timeout,
            )
            now = monotonic()
            name = self._name
            last_greeting = self._greeted_at.get(name)
            message = None
            if self._last_conflict_at >= wake_started_at:
                decision = "conflict"
                message = "multiple faces or a change of identity during wake."
            elif now - self._last_frame_at > MAX_FRAME_GAP:
                decision = "stale_camera"
                message = "the camera stopped sending recent frames."
            elif not confirmed or now - self._last_match_at > MAX_FRAME_GAP:
                decision = "too_few_fresh_matches"
                message = "too few fresh matching frames after wake."
            elif last_greeting is not None and now - last_greeting < 60:
                decision = "cooldown"
                message = "the personalized greeting is on cooldown."
            else:
                decision = "personalized"
            if self.trace is not None:
                self.trace.record(
                    "wake_confirmation_end", decision=decision,
                    confirmation_started_ms=self.trace.ms(confirmation_started_at),
                    elapsed_ms=round((now - confirmation_started_at) * 1000, 2),
                    last_frame_arrival_ms=self.trace.ms(self._last_frame_at),
                    last_match_arrival_ms=self.trace.ms(self._last_match_at),
                    fresh_vote_ages_ms=[
                        round((now - timestamp) * 1000, 2) for timestamp in self._matching_frames
                        if timestamp > confirmation_started_at
                    ],
                )
            if message is not None:
                print(f"Vision greeting: {message}")
                return None
            self._greeted_at[name] = now
            return f"Hello {name}! Nice to see you again."


def watch_camera(camera_index, presence, publish, stop_event, *, backend="opencv"):
    camera = None
    previous_status = None
    trace = presence.trace
    try:
        from .vision_system import VisionSystem

        vision = VisionSystem()
        if stop_event.is_set():
            return

        camera = open_camera(camera_index, backend)
        if not camera.isOpened():
            publish("Camera unavailable")
            return
        if trace is not None:
            vision.recognizer.on_scores = trace.collect_scores
            trace.start_camera(
                camera, camera_index=camera_index, backend=backend,
                labels=vision.recognizer.known_people,
                pause_after_frame_ms=FRAME_PAUSE * 1000, max_frame_gap_ms=MAX_FRAME_GAP * 1000,
                confirmation_ms=CONFIRMATION_TIMEOUT * 1000, required_matches=REQUIRED_MATCHES,
            )

        while not stop_event.is_set():
            if trace is not None:
                read_started = monotonic()
            ok, frame = camera.read()
            if not ok or frame is None:
                publish("Camera disconnected")
                return

            captured_at = monotonic()
            result = vision.process_frame(frame)
            if trace is not None:
                processed_at = monotonic()
            known = presence.observe(result, captured_at=captured_at)
            if trace is not None:
                trace.record_frame(
                    frame, result, read_started=read_started, arrived=captured_at,
                    processed=processed_at, vote_times=presence._matching_frames,
                    max_gap=MAX_FRAME_GAP, source_position_ms=trace.source_position(camera),
                )
            count = result["face_count"]
            if not vision.recognition_ready:
                status = "Camera: no enrolled profiles"
            elif count == 0:
                status = "Camera: no face"
            elif count > 1:
                status = "Camera: multiple faces"
            elif known:
                status = "Camera: recognized"
            elif result["recognition_status"] == "KNOWN":
                status = "Camera: confirming match"
            else:
                status = "Camera: face not recognized"

            if status != previous_status:
                publish(status)
                previous_status = status
            stop_event.wait(FRAME_PAUSE)
    except ImportError:
        publish("Vision unavailable: check dependencies")
    except Exception:
        publish("Vision unavailable: check camera or profiles")
    finally:
        presence.observe({"face_count": 0, "recognition_status": "NO_FACE"})
        if camera is not None:
            camera.release()
        if trace is not None:
            trace.record("camera_closed", last_status=previous_status)
