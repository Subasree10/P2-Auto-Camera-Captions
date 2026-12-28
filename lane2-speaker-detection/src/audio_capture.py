
import sounddevice as sd
import numpy as np


class AudioCapture:
    def __init__(self, device_name="Airdopes Joy", sample_rate=16000, channels=1):
        self.device_name = device_name
        self.sample_rate = sample_rate
        self.channels = channels
        self.device_id = self.find_input_device()

    def find_input_device(self):
        devices = sd.query_devices()

        # Find the Airdopes Joy microphone
        for index, device in enumerate(devices):
            name = device["name"]

            if (
                self.device_name.lower() in name.lower()
                and device["max_input_channels"] > 0
                and "Hands-Free" in name
            ):
                print("Microphone found:", name)
                print("Device index:", index)
                return index

        raise RuntimeError(
            f"{self.device_name} microphone not found. "
            "Please connect your Airdopes Joy."
        )

    def record_audio(self, duration=5):
        print("Recording started. Speak now...")

        try:
            audio = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
                device=self.device_id
            )

            sd.wait()

            print("Recording completed!")
            return audio

        except Exception as error:
            print("Audio recording failed:", error)
            return None


if __name__ == "__main__":
    microphone = AudioCapture()

    recorded_audio = microphone.record_audio(duration=5)

    if recorded_audio is not None:
        peak_volume = np.max(np.abs(recorded_audio))
        rms_volume = np.sqrt(np.mean(recorded_audio ** 2))

        print("Peak volume:", float(peak_volume))
        print("RMS volume:", float(rms_volume))
