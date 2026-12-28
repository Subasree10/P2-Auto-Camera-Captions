
from audio_capture import AudioCapture
from voice_activity_detector import VoiceActivityDetector
from speech_state_tracker import SpeechStateTracker


def main():
    microphone_id = "MIC_01"

    microphone = AudioCapture()
    detector = VoiceActivityDetector()
    tracker = SpeechStateTracker()

    print("\nLane 2 Real-Time Speaker Detection Started!")
    print("Microphone:", microphone_id)
    print("Speak into your Airdopes Joy.")
    print("Press Ctrl+C to stop.\n")

    try:
        microphone.start_stream()

        while True:
            # Get the next 30 ms audio frame
            audio = microphone.get_audio_frame()

            # Detect speech in this frame
            speech_detected = detector.detect_speech(audio)

            # Track speech state changes
            event = tracker.update(
                speech_detected,
                microphone_id
            )

            if speech_detected:
                print("SPEAKING...")

    except KeyboardInterrupt:
        print("\nStopping Lane 2...")

    finally:
        microphone.stop_stream()
        print("Lane 2 stopped successfully.")


if __name__ == "__main__":
    main()
