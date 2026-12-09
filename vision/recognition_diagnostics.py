"""Opt-in, read-only camera probe for auditing the existing LBPH decisions."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
from getpass import getpass
import os
from time import monotonic, sleep

import cv2

from .camera import open_camera
from .face_recognition import FACE_SIZE, MATCH_THRESHOLD, MIN_IDENTITY_MARGIN, FaceRecognizer
from .face_tracking import FaceTracker
from .secure_storage import PROFILE_DIR


def describe_match(recognizer, face):
    collector = cv2.face.StandardCollector_create()
    recognizer.recognizer.predict_collect(cv2.resize(face, FACE_SIZE), collector)
    best_by_label = {}
    for label, distance in collector.getResults(True):
        best_by_label.setdefault(label, distance)

    ranking = list(best_by_label.items())
    if not ranking:
        return best_by_label, None, None, None, "no distances returned"

    candidate, best_distance = ranking[0]
    margin = ranking[1][1] - best_distance if len(ranking) > 1 else float("inf")
    selected_name, _ = recognizer.recognize(face)
    if candidate not in recognizer.known_people:
        reason = "candidate label is unmapped"
    elif best_distance > MATCH_THRESHOLD:
        reason = "best distance exceeds threshold"
    elif margin < MIN_IDENTITY_MARGIN:
        reason = "runner-up margin is too small"
    elif selected_name == recognizer.known_people[candidate] and selected_name != "Unknown":
        return best_by_label, candidate, candidate, margin, "distance and margin passed"
    else:
        reason = "recognizer rejected the candidate"
    return best_by_label, candidate, None, margin, reason


def profile_label(label):
    return f"P{label + 1}" if label is not None else "Unknown"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", choices=("enrolled", "unknown"), required=True)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--seconds", type=int, default=8)
    args = parser.parse_args()
    if args.camera < 0 or args.seconds <= 0:
        parser.error("camera must be nonnegative and seconds must be positive")
    if not any(PROFILE_DIR.glob("*.enc")):
        parser.exit(1, "No existing encrypted profiles found.\n")

    recognizer = FaceRecognizer()
    # Training normally prints profile names. Keep them out of diagnostic output.
    with open(os.devnull, "w", encoding="utf-8") as sink, redirect_stdout(sink):
        trained = recognizer.train()
    if not trained:
        parser.exit(1, "No usable face samples found.\n")

    expected = None
    if args.expected == "enrolled":
        name = getpass("Enter the participant's enrolled name (hidden): ").strip().casefold()
        labels = [label for label, value in recognizer.known_people.items() if value.casefold() == name]
        if len(labels) != 1:
            parser.exit(1, "The entered name does not identify exactly one enrolled profile.\n")
        expected = labels[0]

    labels = sorted(recognizer.known_people)
    print(f"Expected {profile_label(expected)} | max distance {MATCH_THRESHOLD:g} | min margin {MIN_IDENTITY_MARGIN:g}")
    input("With the consenting participant in view, press Enter to start. No images are saved. ")
    tracker = FaceTracker()
    camera = open_camera(args.camera)
    outcomes = Counter()
    longest_correct_streak = 0
    correct_streak = 0
    try:
        if not camera.isOpened():
            parser.exit(1, "Camera unavailable. Close any other camera preview and retry.\n")
        started = monotonic()
        while monotonic() - started < args.seconds:
            ok, image = camera.read()
            if not ok or image is None:
                parser.exit(1, "Camera stopped returning frames.\n")
            track = tracker.track(image)
            count = track["face_count"]
            if count == 1:
                x, y, width, height = track["bounding_box"]
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                scores, candidate, selected, margin, reason = describe_match(
                    recognizer, gray[y:y + height, x:x + width]
                )
                if selected is None:
                    outcome = "rejected" if expected is not None else "correct rejection"
                else:
                    outcome = "correct identity" if selected == expected else "false identification"
            else:
                scores, candidate, selected, margin = {}, None, None, None
                reason = outcome = "no face" if count == 0 else "multiple faces"

            outcomes[outcome] += 1
            if outcome == "correct identity":
                correct_streak += 1
                longest_correct_streak = max(longest_correct_streak, correct_streak)
            else:
                correct_streak = 0
            distances = " | ".join(
                f"{profile_label(label)}={scores[label]:.2f}" if label in scores else f"{profile_label(label)}=--"
                for label in labels
            )
            gap = "--" if margin is None else f"{margin:.2f}"
            print(
                f"{monotonic() - started:5.2f}s | faces={count} | {distances} | "
                f"candidate={profile_label(candidate)} | selected={profile_label(selected)} | "
                f"margin={gap} | {reason} | {outcome}",
                flush=True,
            )
            sleep(0.2)
    finally:
        camera.release()

    print("Summary", dict(outcomes), "| longest correct identity streak", longest_correct_streak)


if __name__ == "__main__":
    main()
