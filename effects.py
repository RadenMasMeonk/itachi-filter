import math
import random

import cv2
import numpy as np


def make_flock():
    return [(random.uniform(.31, .69), random.uniform(.18, 1),
             random.uniform(-.55, .55), random.uniform(-1, -.15),
             random.uniform(.005, .027), random.uniform(0, math.tau))
            for _ in range(165)]


def render(frame, background, progress, flock):
    if progress <= 0:
        return frame.copy()
    if progress >= 1:
        return background.copy()

    p = progress
    mix = min(1, max(0, (p - .12) * 3))
    result = cv2.addWeighted(frame, 1 - mix, background, mix, 0)
    flash = .45 * math.sin(math.pi * p) ** 6
    red = np.full_like(result, (22, 0, 148))
    result = cv2.addWeighted(result, 1 - flash, red, flash, 0)

    h, w = frame.shape[:2]
    overlay = result.copy()
    shape = np.array([[-1, 0], [-.25, -.24], [.4, -.2], [1, .1],
                      [.25, .07], [.55, .21], [-.35, .19]])
    for x, y, dx, dy, size, phase in flock:
        angle = phase + 9 * p
        c, s = math.cos(angle), math.sin(angle)
        center = (w * (x + dx * p + .04 * s), h * (y + dy * p + .04 * c))
        points = shape * [1, .35 + .65 * abs(c)]
        points = points @ np.array([[c, s], [-s, c]]) * size * w + center
        cv2.fillPoly(overlay, [points.astype(np.int32)], (17, 9, 12), cv2.LINE_AA)
    alpha = min(1, p * 9, (1 - p) * 3)
    return cv2.addWeighted(overlay, alpha, result, 1 - alpha, 0)
