import math
import random

import cv2
import numpy as np


def draw_crow(layer, center, span, phase, tilt):
    # Local coordinates, with separate wing tips and a fanned tail.
    flap = math.sin(phase)
    wing = np.array([[0, -.05], [.44, -.22 - .24*flap],
                     [1, -.22 - .65*flap], [.81, -.09 - .56*flap],
                     [.98, -.10 - .56*flap], [.71, .02 - .48*flap],
                     [.88, .01 - .47*flap], [.55, .11 - .35*flap],
                     [.19, .14 - .1*flap], [0, .13]])
    body = np.array([[0, -.34], [.09, -.2], [.12, .08], [.06, .23],
                     [.18, .45], [0, .5], [-.18, .45], [-.06, .23],
                     [-.12, .08], [-.09, -.2]])
    c, s = math.cos(tilt), math.sin(tilt)
    rotation = np.array([[c, s], [-s, c]]) * (span / 2)
    for part in (wing, wing * [-1, 1], body):
        points = (center + part @ rotation).astype(np.int32)
        cv2.fillPoly(layer, [points], (13, 11, 12), cv2.LINE_AA)


class Dissolve:
    """Build the particle origins and breakup map once per transition."""

    def __init__(self, frame, background):
        self.frame = frame.copy()
        h, w = frame.shape[:2]
        diff = cv2.absdiff(cv2.blur(frame, (7, 7)), cv2.blur(background, (7, 7)))
        mask = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY) > 28
        ys, xs = np.nonzero(mask[::5, ::5])
        self.particles = []
        for _ in range(180):
            if len(xs):
                i = random.randrange(len(xs))
                x, y = xs[i] * 5, ys[i] * 5
            else:
                x, y = int(w * random.uniform(.32, .68)), int(h * random.random())
            direction = 1 if x > w / 2 else -1
            self.particles.append((x, y, direction * random.uniform(.08, .65),
                                   random.uniform(-1, .32), random.uniform(.006, .026),
                                   random.random() * math.tau))
        rng = np.random.default_rng()
        noise = sum(cv2.resize(rng.random((n, n * 2), dtype=np.float32),
                               (w, h), interpolation=cv2.INTER_CUBIC)
                    for n in (8, 24, 64)) / 3
        height = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        self.release = np.clip(.04 + .35 * noise + .19 * height, .08, .6)
        self.mask = mask.astype(np.float32)

    def render(self, background, p):
        h, w = background.shape[:2]
        remaining = np.clip((self.release - p) * 24 + 1, 0, 1)
        # One short pulse on the subject, independent of particle lifetime.
        pulse = max(0, 1 - abs(p - .08) / .065)
        subject = self.frame * (1 - .92 * pulse * self.mask[:, :, None])
        opacity = remaining[:, :, None]
        image = (subject * opacity + background * (1 - opacity)).astype(np.uint8)
        layer = image.copy()
        for i, (x, y, vx, vy, size, phase) in enumerate(self.particles):
            t = (p - self.release[y, x] + .09) / (.99 - self.release[y, x])
            if not 0 < t < 1:
                continue
            radius = w * size * min(1, t * 8, (1 - t) * 4)
            angle = phase + 8 * t
            center = (int(x + w * vx * t + 36 * t * math.sin(angle)),
                      int(y + h * (vy * t + .24 * t * t)))
            if i % 10 == 0:
                flight = t / .78
                if flight >= 1:
                    continue
                span = w * (.12 + 8 * size) * min(1, flight * 6, (1 - flight) * 4)
                center = (center[0], int(center[1] - h * .55 * flight))
                draw_crow(layer, center, span, 23 * t + phase, vx * .95)
            else:
                axes = (int(radius), int(radius * (.08 + .14 * abs(math.sin(angle)))))
                cv2.ellipse(layer, center, axes, math.degrees(angle), 0, 360, (18, 12, 15), -1, cv2.LINE_AA)
        return cv2.addWeighted(layer, .96, image, .04, 0)


