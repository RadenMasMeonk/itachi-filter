"""Gesture recognition on raw webcam frames, before any visual effects."""
from math import dist
from pathlib import Path

import cv2


def is_seal(hands):
    """Accept adjacent upright index + middle fingers or two close index tips."""
    tips = []
    for points in hands:
        palm = dist(points[0], points[9])
        if palm < 1:
            continue

        def upright(tip):
            return (points[tip-2][1] - points[tip][1] > .27 * palm
                    and points[tip-3][1] - points[tip][1] > .55 * palm)

        if not upright(8):
            continue
        if (upright(12) and dist(points[8], points[12]) < .58 * palm
                and not upright(16) and not upright(20)):
            return True
        tips.append((points[8], palm))
    return (len(tips) == 2 and
            dist(tips[0][0], tips[1][0]) < .78 * min(tips[0][1], tips[1][1]))


class Hold:
    TRIGGER = .80

    def __init__(self):
        self.start = self.released = None
        self.locked = False
        self.status = "Segel: siap"

    def update(self, match, now):
        if self.locked:
            if match:
                self.released = None
            elif self.released is None:
                self.released = now
            elif now - self.released >= .25:
                self.__init__()
            return False
        if not match:
            if self.start is not None and now - self.last_match < .12:
                return False
            self.start = None
            self.status = "Segel: siap"
            return False
        self.last_match = now
        if self.start is None:
            self.start = now
        progress = (now - self.start) / .6
        if progress < self.TRIGGER:
            self.status = f"Tahan: {int(progress * 100)}/80%"
            return False
        self.locked = True
        self.status = "Lepas segel"
        return True


class Tracker:
    def __init__(self):
        import mediapipe as mp
        self.mp = mp
        vision = mp.tasks.vision
        model = Path(__file__).with_name("hand_landmarker.task")
        options = vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_buffer=model.read_bytes()),
            running_mode=vision.RunningMode.VIDEO, num_hands=2)
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.timestamp = -1

    def detect(self, frame, now):
        h, w = frame.shape[:2]
        if w > 640:
            frame = cv2.resize(frame, (640, round(h * 640 / w)))
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        self.timestamp = max(self.timestamp + 1, int(now * 1000))
        result = self.detector.detect_for_video(image, self.timestamp)
        hands = [[(p.x * w, p.y * h) for p in hand] for hand in result.hand_landmarks]
        return is_seal(hands), len(hands)

    def close(self):
        self.detector.close()
