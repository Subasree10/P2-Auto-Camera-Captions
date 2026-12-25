import math
from typing import List, Optional, Tuple

import cv2
import numpy as np
import onnxruntime as ort


class YOLOXPersonDetector:
    INPUT_SIZE = 416
    EXPECTED_OUTPUT_SHAPE = (1, 3549, 85)
    PERSON_CLASS_ID = 0
    STRIDES = (8, 16, 32)

    def __init__(
        self,
        model_path: str,
        conf_thresh: float = 0.3,
        iou_thresh: float = 0.45,
    ):
        if not math.isfinite(conf_thresh) or not 0 <= conf_thresh <= 1:
            raise ValueError("conf_thresh must be between 0 and 1.")

        if not math.isfinite(iou_thresh) or not 0 <= iou_thresh <= 1:
            raise ValueError("iou_thresh must be between 0 and 1.")

        self.conf_thresh = conf_thresh
        self.iou_thresh = iou_thresh

        self.session = ort.InferenceSession(
            model_path,
            providers=["CPUExecutionProvider"],
        )

        inputs = self.session.get_inputs()
        outputs = self.session.get_outputs()

        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError("Expected exactly one model input and output.")

        self.input_name = inputs[0].name
        self.output_name = outputs[0].name

        if inputs[0].shape != [1, 3, 416, 416]:
            raise ValueError(
                f"Unexpected model input shape: {inputs[0].shape}"
            )

        if outputs[0].shape != list(self.EXPECTED_OUTPUT_SHAPE):
            raise ValueError(
                f"Unexpected model output shape: {outputs[0].shape}"
            )

    def _preprocess(self, img_bgr: np.ndarray):
        if not isinstance(img_bgr, np.ndarray):
            raise TypeError("Input image must be a NumPy array.")

        if img_bgr.ndim != 3 or img_bgr.shape[2] != 3:
            raise ValueError("Input image must have three BGR channels.")

        if img_bgr.dtype != np.uint8:
            raise ValueError("Input image must have uint8 dtype.")

        original_h, original_w = img_bgr.shape[:2]

        if original_h <= 0 or original_w <= 0:
            return None, 0.0

        ratio = min(
            self.INPUT_SIZE / original_h,
            self.INPUT_SIZE / original_w,
        )

        new_w = int(original_w * ratio)
        new_h = int(original_h * ratio)

        if new_w <= 0 or new_h <= 0:
            return None, 0.0

        resized = cv2.resize(img_bgr, (new_w, new_h))

        canvas = np.full(
            (self.INPUT_SIZE, self.INPUT_SIZE, 3),
            114,
            dtype=np.uint8,
        )

        canvas[:new_h, :new_w] = resized

        tensor = canvas.astype(np.float32)
        tensor = tensor.transpose(2, 0, 1)
        tensor = np.expand_dims(tensor, axis=0)
        tensor = np.ascontiguousarray(tensor)

        return tensor, ratio

    def _infer(self, tensor: np.ndarray) -> np.ndarray:
        tensor = np.ascontiguousarray(tensor, dtype=np.float32)

        outputs = self.session.run(
            [self.output_name],
            {self.input_name: tensor},
        )

        return np.ascontiguousarray(outputs[0], dtype=np.float32)

    @staticmethod
    def _iou(box, boxes):
        x1 = np.maximum(box[0], boxes[:, 0])
        y1 = np.maximum(box[1], boxes[:, 1])
        x2 = np.minimum(box[2], boxes[:, 2])
        y2 = np.minimum(box[3], boxes[:, 3])

        intersection = (
            np.maximum(0, x2 - x1)
            * np.maximum(0, y2 - y1)
        )

        area_box = (
            (box[2] - box[0]) * (box[3] - box[1])
        )

        area_boxes = (
            (boxes[:, 2] - boxes[:, 0])
            * (boxes[:, 3] - boxes[:, 1])
        )

        union = area_box + area_boxes - intersection

        return np.divide(
            intersection,
            union,
            out=np.zeros_like(intersection, dtype=np.float32),
            where=union > 0,
        )

    def _nms(self, detections):
        valid = []

        for detection in detections:
            if len(detection) != 5:
                continue

            x1, y1, x2, y2, confidence = detection

            values = (x1, y1, x2, y2, confidence)

            if not all(math.isfinite(float(v)) for v in values):
                continue

            if x2 <= x1 or y2 <= y1:
                continue

            valid.append(tuple(float(v) for v in values))

        if not valid:
            return []

        boxes = np.asarray(valid, dtype=np.float32)
        order = np.argsort(-boxes[:, 4])
        kept = []

        while len(order) > 0:
            current = order[0]
            kept.append(tuple(boxes[current].tolist()))

            if len(order) == 1:
                break

            remaining = order[1:]
            overlaps = self._iou(boxes[current], boxes[remaining])

            order = remaining[overlaps <= self.iou_thresh]

        return kept

    def _decode_boxes(
        self,
        raw_output: np.ndarray,
        ratio: float,
        original_h: int,
        original_w: int,
    ) -> List[Tuple[float, float, float, float, float]]:

        if not math.isfinite(ratio) or ratio <= 0:
            return []

        if original_h <= 0 or original_w <= 0:
            return []

        raw_output = np.asarray(raw_output)

        if raw_output.shape != self.EXPECTED_OUTPUT_SHAPE:
            raise ValueError(
                f"Unexpected output shape: {raw_output.shape}"
            )

        if not np.issubdtype(raw_output.dtype, np.number):
            raise ValueError("Model output must be numeric.")

        predictions = raw_output[0]
        detections = []
        start = 0

        for stride in self.STRIDES:
            grid_size = self.INPUT_SIZE // stride
            count = grid_size * grid_size

            for index in range(count):
                prediction = predictions[start + index]

                tx, ty, tw, th = prediction[:4]
                objectness = prediction[4]
                person_score = prediction[5 + self.PERSON_CLASS_ID]

                confidence = float(objectness) * float(person_score)

                if not math.isfinite(confidence):
                    continue

                if confidence < self.conf_thresh:
                    continue

                if not all(
                    math.isfinite(float(v))
                    for v in (tx, ty, tw, th)
                ):
                    continue

                row = index // grid_size
                col = index % grid_size

                try:
                    center_x = (float(tx) + col) * stride
                    center_y = (float(ty) + row) * stride
                    width = math.exp(float(tw)) * stride
                    height = math.exp(float(th)) * stride
                except OverflowError:
                    continue

                x1 = (center_x - width / 2) / ratio
                y1 = (center_y - height / 2) / ratio
                x2 = (center_x + width / 2) / ratio
                y2 = (center_y + height / 2) / ratio

                x1 = max(0.0, min(float(original_w), x1))
                y1 = max(0.0, min(float(original_h), y1))
                x2 = max(0.0, min(float(original_w), x2))
                y2 = max(0.0, min(float(original_h), y2))

                if not all(
                    math.isfinite(v)
                    for v in (x1, y1, x2, y2)
                ):
                    continue

                if x2 <= x1 or y2 <= y1:
                    continue

                detections.append(
                    (x1, y1, x2, y2, confidence)
                )

            start += count

        return self._nms(detections)

    def detect(
        self,
        img_bgr: Optional[np.ndarray],
    ) -> List[Tuple[float, float, float, float, float]]:

        if img_bgr is None:
            return []

        if not isinstance(img_bgr, np.ndarray):
            raise TypeError("Input image must be a NumPy array.")

        if img_bgr.size == 0:
            return []

        tensor, ratio = self._preprocess(img_bgr)

        if tensor is None:
            return []

        raw_output = self._infer(tensor)

        return self._decode_boxes(
            raw_output,
            ratio,
            img_bgr.shape[0],
            img_bgr.shape[1],
        )
