"""Temporary, opt-in timing and anonymous scores for integrated camera trials."""

from hashlib import blake2s
import json
from threading import Lock
from time import monotonic

import cv2

from .face_recognition import MATCH_THRESHOLD, MIN_IDENTITY_MARGIN


CANDIDATE_MARGIN = 12.0


class VisionTrace:
    def __init__(self, stream):
        self._stream = stream
        self._lock = Lock()
        self._started_at = monotonic()
        self._last_arrival = None
        self._last_digest = None
        self._scores = {}
        self._labels = ()
        self._previous_labels = (None, None)
        self._streaks = (0, 0)
        self.record(
            "session", distance_ceiling=MATCH_THRESHOLD,
            current_margin=MIN_IDENTITY_MARGIN, shadow_margin=CANDIDATE_MARGIN,
            frame_clock="monotonic from session start; arrival is the return from camera.read",
        )

    def ms(self, timestamp):
        if timestamp == float("-inf"):
            return None
        return round((timestamp - self._started_at) * 1000, 2)

    def record(self, event, **fields):
        with self._lock:
            if self._stream is not None:
                try:
                    line = json.dumps({"event": event, "at_ms": self.ms(monotonic()), **fields})
                    self._stream.write(line + "\n")
                    self._stream.flush()
                except OSError:
                    self._stream = None
                    print("Vision diagnostics: trace write failed. Diagnostics disabled for this run.")

    def start_camera(self, camera, *, camera_index, backend, labels, **policy):
        self._labels = tuple(sorted(labels))
        self.record(
            "camera_open", index=camera_index, backend=backend,
            profile_count=len(self._labels), advertised_fps=camera_property(camera, cv2.CAP_PROP_FPS),
            reported_buffer_size=camera_property(camera, cv2.CAP_PROP_BUFFERSIZE),
            **policy,
        )

    def source_position(self, camera):
        return camera_property(camera, cv2.CAP_PROP_POS_MSEC)

    def collect_scores(self, results):
        for label, distance in results:
            self._scores.setdefault(label, distance)

    def record_frame(self, frame, result, *, read_started, arrived, processed, vote_times,
                     max_gap, source_position_ms):
        scores = self._scores
        self._scores = {}
        ranked = list(scores)
        candidate = ranked[0] if ranked else None
        margin = scores[ranked[1]] - scores[candidate] if len(ranked) > 1 else None
        single_face = result["face_count"] == 1
        accepted = candidate if single_face and result["recognition_status"] == "KNOWN" else None
        shadow = accepted if accepted is not None and (margin is None or margin >= CANDIDATE_MARGIN) else None
        gap = None if self._last_arrival is None else arrived - self._last_arrival
        labels = (accepted, shadow)
        self._streaks = tuple(
            (count + 1 if label == previous and gap is not None and gap <= max_gap else 1)
            if label is not None else 0
            for label, previous, count in zip(labels, self._previous_labels, self._streaks)
        )
        self._previous_labels = labels
        self._last_arrival = arrived
        digest = blake2s(frame.tobytes()).digest()
        repeated = digest == self._last_digest
        self._last_digest = digest

        if not single_face:
            reason = "no_face" if result["face_count"] == 0 else "multiple_faces"
        elif accepted is not None:
            reason = "accepted"
        elif candidate is None:
            reason = "no_scores"
        elif scores[candidate] > MATCH_THRESHOLD:
            reason = "distance"
        elif margin is not None and margin < MIN_IDENTITY_MARGIN:
            reason = "margin"
        else:
            reason = "classifier_rejected"

        self.record(
            "frame", arrival_ms=self.ms(arrived), read_ms=round((arrived - read_started) * 1000, 2),
            processing_ms=round((processed - arrived) * 1000, 2),
            age_at_logging_ms=round((monotonic() - arrived) * 1000, 2),
            interval_ms=None if gap is None else round(gap * 1000, 2),
            source_position_ms=source_position_ms, identical_to_previous=repeated,
            faces=result["face_count"], reason=reason,
            distances={profile_tag(label): scores.get(label) for label in self._labels},
            candidate=profile_tag(candidate), margin=margin,
            accepted_margin_8=profile_tag(accepted), accepted_margin_12=profile_tag(shadow),
            consecutive_margin_8=self._streaks[0], consecutive_margin_12=self._streaks[1],
            vote_arrivals_ms=[self.ms(timestamp) for timestamp in vote_times],
        )


def profile_tag(label):
    return f"P{label + 1}" if label is not None else None


def camera_property(camera, property_id):
    if hasattr(camera, "get"):
        try:
            value = camera.get(property_id)
        except cv2.error:
            return None
        if 0 < value < float("inf"):
            return value
    return None
