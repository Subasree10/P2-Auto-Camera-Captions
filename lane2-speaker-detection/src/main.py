
import time

from audio_capture import AudioCapture
from voice_activity_detector import VoiceActivityDetector
from speech_state_tracker import SpeechStateTracker


def main():
    microphone_id = "MIC_01"

    # Initialize all three modules
    microphone = AudioCapture()
    detector = VoiceActivityDetector()
    tracker = SpeechStateTracker()

    print("\nLane 2 Speaker Detection Started!")
    print("Microphone:", microphone_id)
    print("Speak into your microphone. Press Ctrl+C to stop.\n")

    try:
        while True:
            # Capture audio for 0.5 seconds
            audio = microphone.record_audio(duration=0.5)

            # Detect speech
            speech_detected = detector.detect_speech(audio)

            # Track speech state
            event = tracker.update(
                speech_detected,
                microphone_id
            )

            if speech_detected:
                print("SPEAKING...")

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nLane 2 Speaker Detection Stopped.")


if __name__ == "__main__":
    main()
