import math
import random

import cv2
import numpy as np

CROW_COUNT = 48


def foreground(frame, background):
    diff = cv2.absdiff(cv2.blur(frame, (7, 7)), cv2.blur(background, (7, 7)))
    return cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY) > 28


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
        mask = foreground(frame, background)
        ys, xs = np.nonzero(mask[::5, ::5])
        self.particles = []
        for _ in range(CROW_COUNT + 162):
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
            if i < CROW_COUNT:
                flight = t / .78
                if flight >= 1:
                    continue
                depth = 1 if i % 3 == 0 else .56
                span = w * (.12 + 8 * size) * depth * min(1, flight * 6, (1 - flight) * 4)
                center = (center[0], int(center[1] - h * .55 * flight))
                draw_crow(layer, center, span, 23 * t + phase, vx * .95)
            else:
                axes = (int(radius), int(radius * (.08 + .14 * abs(math.sin(angle)))))
                cv2.ellipse(layer, center, axes, math.degrees(angle), 0, 360, (18, 12, 15), -1, cv2.LINE_AA)
        return cv2.addWeighted(layer, .96, image, .04, 0)


class Formation:
    """Each landing reveals a patch of the captured silhouette."""

    def __init__(self, frame, background):
        self.frame = frame.copy()
        h, w = frame.shape[:2]
        mask = foreground(frame, background)
        ys, xs = np.nonzero(mask[::4, ::4])
        self.birds = []
        # Compute expanding arrival fronts at quarter resolution.
        gy, gx = np.mgrid[:(h+3)//4, :(w+3)//4].astype(np.float32) * 4
        arrival = np.full_like(gx, .80)
        for i in range(CROW_COUNT):
            if len(xs):
                # Sample successive horizontal bands to cover the whole body.
                j = int((i + random.random()) * len(xs) / CROW_COUNT)
                x, y = int(xs[j])*4, int(ys[j])*4
            else:
                x, y = w * random.uniform(.3, .7), h * random.random()
            land = .33 + .34 * (1 - y/h) + random.uniform(0, .12)
            start = max(0, land - random.uniform(.32, .48))
            side = -1 if i % 2 else 1
            sx, sy = (.5 + .7 * side) * w, random.uniform(-.2, 1.1) * h
            if i % 5 == 0:
                sx, sy = random.random() * w, -.3 * h
            bend = random.uniform(-.38, .38) * h
            span = w * random.uniform(.1, .31)
            self.birds.append((start, land, sx, sy, x, y, bend, span, random.random()*math.tau))
            distance = np.hypot(gx - x, gy - y)
            np.minimum(arrival, land + distance / (1.45 * w), out=arrival)
        self.arrival = cv2.resize(arrival, (w, h))
        self.arrival[~mask] = 2

    def render(self, background, p, live):
        age = p - self.arrival
        # The silhouette fills with ink first, then resolves to camera colors.
        alpha = np.clip(age / .035, 0, 1)
        color = np.clip((age - .035) / .075, 0, 1)
        image = (background * (1 - alpha[..., None]) +
                 self.frame * color[..., None]).astype(np.uint8)
        for start, land, sx, sy, x, y, bend, span, phase in self.birds:
            t = (p - start) / (land - start)
            if not 0 < t < 1:
                continue
            arc = 4 * t * (1 - t)
            center = (sx + (x - sx)*t, sy + (y - sy)*t + arc*bend)
            heading = math.atan2(x - sx, sy - y - 4*bend*(1 - 2*t))
            width = span * (.62 + .38*arc) * min(1, (1-t)*5)
            draw_crow(image, center, width, phase + 48*p, heading)
        blend = min(1, max(0, (p - .88) / .12))
        return cv2.addWeighted(image, 1-blend, live, blend, 0)


