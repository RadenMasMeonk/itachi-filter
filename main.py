import argparse
import time

import cv2

from camera import open_camera, read_frame
from scene import Scene
from hand_tracker import Hold, Tracker


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--no-hands", action="store_true")
    args = parser.parse_args()
    scene = Scene()
    hold = Hold()
    tracker = None
    camera = open_camera(args.camera)
    try:
        if not args.no_hands:
            try:
                tracker = Tracker()
            except (ImportError, OSError, RuntimeError, ValueError) as error:
                print(f"Deteksi tangan gagal: {error}. Gunakan Spasi.")
        while True:
            frame = read_frame(camera)
            now = time.monotonic()
            count = 0
            if tracker and scene.background is not None and scene.started is None:
                match, count = tracker.detect(frame, now)
                if hold.update(match, now):
                    scene.key(ord(" "), now)
            image, label = scene.draw(frame, now)
            if label and scene.background is not None and tracker:
                label += f" | Tangan: {count} | {hold.status}"
            if label:
                cv2.rectangle(image, (0, 0), (image.shape[1], 40), (20, 20, 24), -1)
                cv2.putText(image, label, (10, 26), cv2.FONT_HERSHEY_SIMPLEX,
                            .6, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.imshow("Karasu", image)
            key = cv2.waitKey(1) & 255
            if key in (27, ord("q")) or cv2.getWindowProperty("Karasu", cv2.WND_PROP_VISIBLE) < 1:
                break
            scene.key(key, time.monotonic())
            if key == ord("b"):
                hold = Hold()
    finally:
        camera.release()
        cv2.destroyAllWindows()
        if tracker:
            tracker.close()


if __name__ == "__main__":
    main()
