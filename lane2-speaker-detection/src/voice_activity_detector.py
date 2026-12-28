
import webrtcvad
import numpy as np


class VoiceActivityDetector:
    def __init__(self, sample_rate=16000, frame_duration=30, aggressiveness=2):
        self.sample_rate = sample_rate
        self.frame_duration = frame_duration

        # Aggressiveness ranges from 0 to 3
        self.vad = webrtcvad.Vad(aggressiveness)

    def detect_speech(self, audio):
        """
        Detect whether the given audio contains speech.

        Returns:
            True  - Speech detected
            False - No speech detected
        """

        if audio is None or len(audio) == 0:
            return False

        # Convert float audio to 16-bit PCM
        audio = np.squeeze(audio)

        audio = np.clip(audio, -1.0, 1.0)
        audio_pcm = (audio * 32767).astype(np.int16)

        # WebRTC VAD requires 10, 20, or 30 ms frames
        frame_size = int(self.sample_rate * self.frame_duration / 1000)

        if len(audio_pcm) < frame_size:
            return False

        speech_frames = 0
        total_frames = 0

        for start in range(0, len(audio_pcm) - frame_size + 1, frame_size):
            frame = audio_pcm[start:start + frame_size]

            try:
                is_speech = self.vad.is_speech(
                    frame.tobytes(),
                    self.sample_rate
                )

                if is_speech:
                    speech_frames += 1

                total_frames += 1

            except Exception as error:
                print("VAD error:", error)
                return False

        # Speech if at least 30% of frames contain speech
        speech_ratio = speech_frames / total_frames

        return speech_ratio >= 0.3


if __name__ == "__main__":
    from audio_capture import AudioCapture

    microphone = AudioCapture()
    detector = VoiceActivityDetector()

    print("\nSpeak for 5 seconds...")
    recorded_audio = microphone.record_audio(duration=5)

    result = detector.detect_speech(recorded_audio)

    if result:
        print("Speech detected!")
    else:
        print("No speech detected.")
