from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np


class Ghost:
    def __init__(self):
        vision = mp.tasks.vision
        model = Path(__file__).with_name("selfie.tflite")
        options = vision.ImageSegmenterOptions(
            base_options=mp.tasks.BaseOptions(model_asset_buffer=model.read_bytes()),
            output_confidence_masks=True)
        self.model = vision.ImageSegmenter.create_from_options(options)
        self.previous = None

    def render(self, frame):
        small = cv2.resize(frame, (256, 144), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        result = self.model.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
        mask = result.confidence_masks[0].numpy_view()
        area = cv2.dilate((mask > .35).astype(np.uint8), np.ones((9, 9), np.uint8))
        if not area.any() or area.mean() > .95:
            return self.previous
        # Estimate occluded colors at low resolution and soften the outline.
        fill = cv2.inpaint(small, area, 3, cv2.INPAINT_NS)
        fill = cv2.GaussianBlur(fill, (15, 15), 0)
        shadow = cv2.GaussianBlur(small, (25, 25), 0)
        fill = cv2.addWeighted(fill, .89, shadow, .11, 0)
        size = (frame.shape[1], frame.shape[0])
        alpha = cv2.GaussianBlur(area.astype(np.float32), (11, 11), 0)
        alpha = cv2.resize(alpha, size)[:, :, None]
        output = (frame * (1 - alpha) + cv2.resize(fill, size) * alpha).astype(np.uint8)
        self.previous = output
        return output

    def close(self):
        self.model.close()
