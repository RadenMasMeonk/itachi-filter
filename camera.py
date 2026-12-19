import cv2


def open_camera(index):
    camera = cv2.VideoCapture(index)
    if not camera.isOpened():
        camera.release()
        raise SystemExit("Kamera tidak tersedia. Tutup aplikasi kamera lain atau coba --camera 1.")
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
    return camera


def read_frame(camera):
    ok, frame = camera.read()
    if not ok:
        raise SystemExit("Gagal membaca gambar dari kamera.")
    return cv2.flip(frame, 1)
