import cv2
import time
from dataclasses import dataclass
from typing import Optional


@dataclass
class CameraConfig:
    camera_index: int = 0
    width: int = 1280
    height: int = 720
    target_fps: int = 30
    backend: int = cv2.CAP_DSHOW


class CameraCapture:
    def __init__(self, config: Optional[CameraConfig] = None):
        self.config = config or CameraConfig()
        self.camera = None
        self.frame_count = 0
        self.start_time = None

    def open(self) -> bool:
        self.camera = cv2.VideoCapture(
            self.config.camera_index,
            self.config.backend
        )

        if not self.camera.isOpened():
            print("ERROR: Unable to open camera.")
            self.release()
            return False

        self.camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            self.config.width
        )
        self.camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            self.config.height
        )
        self.camera.set(
            cv2.CAP_PROP_FPS,
            self.config.target_fps
        )

        actual_width = int(
            self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)
        )
        actual_height = int(
            self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        print(
            f"Camera opened: {actual_width}x{actual_height}"
        )

        self.start_time = time.perf_counter()
        return True

    def read_frame(self):
        if self.camera is None or not self.camera.isOpened():
            return False, None

        success, frame = self.camera.read()

        if success:
            self.frame_count += 1

        return success, frame

    def get_fps(self) -> float:
        if self.start_time is None:
            return 0.0

        elapsed = time.perf_counter() - self.start_time

        if elapsed <= 0:
            return 0.0

        return self.frame_count / elapsed

    def release(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        self.start_time = None

    def __enter__(self):
        if not self.open():
            raise RuntimeError("Camera could not be opened.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.release()


if __name__ == "__main__":
    config = CameraConfig(
        camera_index=0,
        width=1280,
        height=720,
        target_fps=30
    )

    try:
        with CameraCapture(config) as camera:
            print("Press Q to exit.")

            while True:
                success, frame = camera.read_frame()

                if not success:
                    print("ERROR: Frame capture failed.")
                    break

                fps = camera.get_fps()

                cv2.putText(
                    frame,
                    f"FPS: {fps:.2f}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                cv2.imshow("P2 Lane 1 - Camera Capture", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    except RuntimeError as error:
        print(error)

    finally:
        cv2.destroyAllWindows()
