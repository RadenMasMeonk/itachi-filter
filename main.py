import argparse
import time

import cv2

from camera import open_camera, read_frame
from scene import Scene


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args()
    scene = Scene()
    camera = open_camera(args.camera)
    try:
        while True:
            frame = read_frame(camera)
            image, label = scene.draw(frame, time.monotonic())
            if label:
                cv2.rectangle(image, (0, 0), (image.shape[1], 40), (20, 20, 24), -1)
                cv2.putText(image, label, (10, 26), cv2.FONT_HERSHEY_SIMPLEX,
                            .6, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.imshow("Karasu", image)
            key = cv2.waitKey(1) & 255
            if key in (27, ord("q")) or cv2.getWindowProperty("Karasu", cv2.WND_PROP_VISIBLE) < 1:
                break
            scene.key(key, time.monotonic())
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
