from effects import Dissolve, Formation


class Scene:
    def __init__(self):
        self.background = self.preview = self.deadline = None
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
            self.preview = frame.copy()
            self.deadline = None
        if self.preview is not None:
            return self.preview.copy(), "Latar kosong? Enter: pakai | B: ulang"
        if self.background is None:
            return frame.copy(), "B: ambil latar kosong | Q: keluar"
        label = "Spasi: kembali" if self.hidden else "Spasi: hilang"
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
