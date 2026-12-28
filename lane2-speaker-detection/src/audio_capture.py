
import sounddevice as sd
import queue


class AudioCapture:
    def __init__(self, device_name="Airdopes Joy", sample_rate=16000, channels=1):
        self.device_name = device_name
        self.sample_rate = sample_rate
        self.channels = channels
        self.block_size = 480
        self.audio_queue = queue.Queue()
        self.device_id = self.find_input_device()
        self.stream = None

    def find_input_device(self):
        devices = sd.query_devices()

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

    def audio_callback(self, indata, frames, time_info, status):
        if status:
            print("Audio stream status:", status)

        self.audio_queue.put(indata.copy())

    def start_stream(self):
        self.stream = sd.InputStream(
            device=self.device_id,
            samplerate=self.sample_rate,
            channels=self.channels,
            blocksize=self.block_size,
            dtype="float32",
            callback=self.audio_callback
        )

        self.stream.start()
        print("Continuous microphone streaming started!")

    def get_audio_frame(self):
        return self.audio_queue.get()

    def stop_stream(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
            print("Microphone streaming stopped.")


if __name__ == "__main__":
    microphone = AudioCapture()

    try:
        microphone.start_stream()

        print("Speak into your microphone. Press Ctrl+C to stop.")

        while True:
            audio = microphone.get_audio_frame()
            print("Audio frame received:", len(audio), "samples")

    except KeyboardInterrupt:
        print("\nStopping microphone...")

    finally:
        microphone.stop_stream()
