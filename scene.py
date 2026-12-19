from effects import make_flock, render


class Scene:
    def __init__(self):
        self.background = None
        self.deadline = None
        self.started = None
        self.hidden = False
        self.clean = False
        self.flock = []

    def key(self, key, now):
        if self.started is not None:
            return
        if key == ord("b"):
            self.__init__()
            self.deadline = now + 5
        elif self.background is not None:
            if key == ord("c"):
                self.clean = not self.clean
            elif key == ord(" "):
                self.hidden = not self.hidden
                self.started = now
                self.flock = make_flock()

    def draw(self, frame, now):
        if self.deadline is not None:
            if now < self.deadline:
                return frame.copy(), f"Keluar dari gambar: {self.deadline - now:.1f} detik"
            self.background = frame.copy()
            self.deadline = None
        if self.background is None:
            return frame.copy(), "B: ambil latar | Q: keluar"
        progress = 1.0
        if self.started is not None:
            progress = min(1, (now - self.started) / 1.9)
            if progress >= 1:
                self.started = None
        if not self.hidden:
            progress = 1 - progress
        image = render(frame, self.background, progress, self.flock)
        return image, "" if self.clean else "Spasi: efek | B: ulang | C: teks | Q: keluar"
