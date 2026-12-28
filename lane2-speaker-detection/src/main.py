from audio_capture import AudioCapture
from voice_activity_detector import VoiceActivityDetector
from speech_state_tracker import SpeechStateTracker
from microphone_seat_mapper import MicrophoneSeatMapper


def main():
    # Load producer microphone-to-seat configuration
    mapper = MicrophoneSeatMapper()
    microphones = mapper.get_enabled_microphones()

    if not microphones:
        print("No enabled microphones found in configuration.")
        return

    print("\nLane 2 Real-Time Speaker Detection Started!")

    for mic_config in microphones:
        microphone_id = mic_config["microphone_id"]
        seat_id = mic_config["seat_id"]
        seat_name = mic_config["seat_name"]

        print("\nMicrophone:", microphone_id)
        print("Seat:", seat_id)
        print("Speaker:", seat_name)

        # Initialize microphone and detection modules
        microphone = AudioCapture(
            device_name=mic_config["device_name"]
        )
        detector = VoiceActivityDetector()
        tracker = SpeechStateTracker()

        print("Speak into your microphone.")
        print("Press Ctrl+C to stop.\n")

        try:
            microphone.start_stream()

            while True:
                audio = microphone.get_audio_frame()

                speech_detected = detector.detect_speech(audio)

                event = tracker.update(
                    speech_detected,
                    microphone_id
                )

                if event == "SPEECH_STARTED":
                    print(f"{seat_name} started speaking.")

                elif event == "SPEECH_STOPPED":
                    print(f"{seat_name} stopped speaking.")

        except KeyboardInterrupt:
            print("\nStopping Lane 2...")

        finally:
            microphone.stop_stream()

    print("Lane 2 stopped successfully.")


if __name__ == "__main__":
    main()