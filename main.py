import argparse
import time

import cv2

from camera import open_camera, read_frame
from scene import Scene
from hand_tracker import Hold, Tracker


def handle_sign(scene, hold, tracker, frame, now):
    # Watch for release during the animation on raw webcam frames.
    if scene.started is not None and not hold.locked:
        return 0
    match, count = tracker.detect(frame, now)
    if hold.update(match, now):
        scene.key(ord(" "), now)
    return count


def check_models():
    import numpy as np
    from ghost import Ghost

    frame = np.zeros((360, 640, 3), dtype=np.uint8)
    tracker = Tracker()
    try:
        tracker.detect(frame, 0)
    finally:
        tracker.close()
    ghost = Ghost()
    try:
        ghost.render(frame)
    finally:
        ghost.close()
    print("OK - hand tracking and segmentation")


def main(ghost_default=False):
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-models", action="store_true", help="Test models without opening the webcam")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--no-hands", action="store_true")
    parser.add_argument("--ghost", default=ghost_default, action="store_true", help="Siluet samar tanpa foto latar")
    parser.add_argument("--clean", action="store_true", help="Sembunyikan teks untuk OBS")
    args = parser.parse_args()
    if args.check_models:
        return check_models()
    scene = Scene()
    scene.clean = args.clean
    ghost = None
    hold = Hold()
    tracker = None
    camera = open_camera(args.camera)
    try:
        if args.ghost:
            from ghost import Ghost
            ghost = Ghost()
        if not args.no_hands:
            try:
                tracker = Tracker()
            except (ImportError, OSError, RuntimeError, ValueError) as error:
                print(f"Deteksi tangan gagal: {error}. Gunakan Spasi.")
        while True:
            frame = read_frame(camera)
            if ghost and (scene.started is None or scene.effect is None):
                scene.background = ghost.render(frame)
            now = time.monotonic()
            count = 0
            if tracker and scene.background is not None:
                count = handle_sign(scene, hold, tracker, frame, now)
            image, label = scene.draw(frame, now)
            if ghost:
                if scene.background is None:
                    label = "" if scene.clean else "Posisikan kepala dan bahu di tengah kamera"
                else:
                    label = label.replace(" | B: ulang", " | Ghost")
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
            if ghost and key == ord("b"):
                ghost.close()
                ghost = None
            scene.key(key, time.monotonic())
            if key == ord("b"):
                hold = Hold()
    finally:
        camera.release()
        if ghost:
            ghost.close()
        cv2.destroyAllWindows()
        if tracker:
            tracker.close()


if __name__ == "__main__":
    main()
