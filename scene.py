from bisect import bisect_right

import cv2

from effects import Dissolve, Formation


class BackgroundLoop:
    """Keep compressed frames in memory and play them at capture speed."""
    duration = 5.0

    def __init__(self, now):
        self.start = now
        self.times = []
        self.frames = []

    def record(self, frame, now):
        elapsed = now - self.start
        if elapsed >= self.duration:
            return False
        if not self.times or int(elapsed * 30) > int(self.times[-1] * 30):
            ok, data = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
            if not ok:
                raise RuntimeError("Gagal menyimpan frame latar")
            self.times.append(elapsed)
            self.frames.append(data)
        return True

    def at(self, now):
        position = (now - self.start) % self.duration
        index = bisect_right(self.times, position) - 1
        return cv2.imdecode(self.frames[index], cv2.IMREAD_COLOR)


class Scene:
    def __init__(self):
        self.background = self.preview = self.deadline = None
        self.loop = None
        self.started = self.effect = None
        self.hidden = self.clean = False
        self.last_space = float("-inf")

    def key(self, key, now):
        if key == ord(" "):
            gap = now - self.last_space
            self.last_space = now
            if gap < .65:
                return
        if self.started is not None:
            return
        if key == ord("b"):
            self.loop = None
            self.preview = self.background = None
            self.hidden = self.clean = False
            self.deadline = now + 5
        elif key in (10, 13) and self.preview is not None:
            self.background = self.preview
            self.preview = None
        elif self.background is not None:
            if key == ord("c"):
                self.clean = not self.clean
            elif key == ord(" "):
                self.hidden = not self.hidden
                self.started = now

    def draw(self, frame, now):
        if self.deadline is not None:
            if now < self.deadline:
                return frame.copy(), f"Keluar dari gambar: {self.deadline - now:.1f} detik"
            self.loop = BackgroundLoop(now)
            self.deadline = None
        if self.loop is not None and self.background is None:
            if self.loop.record(frame, now):
                left = self.loop.duration - (now - self.loop.start)
                return frame.copy(), f"Merekam latar: {left:.1f} detik | Tetap di luar kamera"
            self.preview = self.loop.at(now)
        if self.preview is not None:
            return self.preview.copy(), "Pratinjau video 5 detik | Enter: pakai | B: ulang"
        if self.background is None:
            return frame.copy(), "B: ambil latar kosong | Q: keluar"
        label = "Spasi: kembali" if self.hidden else "Spasi: hilang"
        if self.loop is not None and (self.hidden or self.started is not None):
            self.background = self.loop.at(now)
        if self.started is not None:
            t = (now - self.started) / 1.9
            if t < 1:
                if self.effect is None:
                    animation = Dissolve if self.hidden else Formation
                    self.effect = animation(frame, self.background)
                if self.hidden:
                    image = self.effect.render(self.background, t)
                else:
                    image = self.effect.render(self.background, t, frame)
                return image, ""
            self.started = self.effect = None
        image = self.background if self.hidden else frame
        return image.copy(), "" if self.clean else label + " | B: ulang | C: teks | Q: keluar"
