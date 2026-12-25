import os
import sys
import unittest
from unittest.mock import patch

import cv2
import numpy as np

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..")
)

sys.path.insert(
    0,
    os.path.join(PROJECT_ROOT, "lane1-person-follow", "src", "detection"),
)

from person_detector import YOLOXPersonDetector


MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "yolox_nano.onnx")


class TestYOLOXPersonDetector(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.detector = YOLOXPersonDetector(MODEL_PATH)

    def test_preprocessing_shape_and_padding(self):
        image = np.zeros((480, 640, 3), dtype=np.uint8)

        tensor, ratio = self.detector._preprocess(image)

        self.assertEqual(tensor.shape, (1, 3, 416, 416))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertTrue(np.isfinite(ratio))

        canvas = tensor[0].transpose(1, 2, 0)

        new_h = int(480 * ratio)

        padding_mask = np.all(canvas == 114, axis=2)

        self.assertTrue(np.all(padding_mask[new_h:, :]))
        self.assertFalse(padding_mask[0, 0])

    def test_actual_model_inference_output_shape(self):
        tensor = np.zeros((1, 3, 416, 416), dtype=np.float32)

        output = self.detector._infer(tensor)

        self.assertEqual(output.shape, (1, 3549, 85))
        self.assertEqual(output.dtype, np.float32)

    def test_zero_predictions_return_no_detections(self):
        raw_output = np.zeros((1, 3549, 85), dtype=np.float32)

        detections = self.detector._decode_boxes(
            raw_output,
            ratio=1.0,
            original_h=416,
            original_w=416,
        )

        self.assertEqual(detections, [])

    def test_synthetic_person_detections(self):
        raw_output = np.zeros((1, 3549, 85), dtype=np.float32)

        start = 0

        for stride in (8, 16, 32):
            raw_output[0, start, 4] = 0.9
            raw_output[0, start, 5] = 0.9
            start += (416 // stride) ** 2

        detections = self.detector._decode_boxes(
            raw_output,
            ratio=1.0,
            original_h=416,
            original_w=416,
        )

        self.assertEqual(len(detections), 3)

        for detection in detections:
            self.assertAlmostEqual(detection[4], 0.81, places=5)

    def test_nms_suppresses_overlapping_boxes(self):
        boxes = [
            (10, 10, 30, 30, 0.9),
            (12, 12, 32, 32, 0.7),
        ]

        result = self.detector._nms(boxes)

        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0][4], 0.9)

    def test_nms_keeps_non_overlapping_boxes(self):
        boxes = [
            (10, 10, 30, 30, 0.9),
            (50, 50, 70, 70, 0.7),
        ]

        result = self.detector._nms(boxes)

        self.assertEqual(len(result), 2)

    def test_detect_returns_empty_for_mocked_empty_inference(self):
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        empty_output = np.zeros((1, 3549, 85), dtype=np.float32)

        with patch.object(
            self.detector,
            "_infer",
            return_value=empty_output,
        ):
            detections = self.detector.detect(image)

        self.assertEqual(detections, [])

    def test_detect_returns_empty_for_none_image(self):
        self.assertEqual(self.detector.detect(None), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
