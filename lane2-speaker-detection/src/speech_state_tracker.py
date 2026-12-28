
class SpeechStateTracker:
    def __init__(self):
        self.is_speaking = False

    def update(self, speech_detected, microphone_id="MIC_01"):
        """
        Track speech state changes.

        Returns:
            SPEECH_STARTED
            SPEECH_STOPPED
            None (no change)
        """

        if speech_detected and not self.is_speaking:
            self.is_speaking = True

            print(f"SPEECH STARTED - {microphone_id}")
            return "SPEECH_STARTED"

        elif not speech_detected and self.is_speaking:
            self.is_speaking = False

            print(f"SPEECH STOPPED - {microphone_id}")
            return "SPEECH_STOPPED"

        return None


if __name__ == "__main__":
    tracker = SpeechStateTracker()

    # Simulated speech activity
    test_sequence = [
        False,
        True,
        True,
        True,
        False,
        False,
        True,
        False
    ]

    for speech_detected in test_sequence:
        event = tracker.update(speech_detected)

        if event:
            print("Event:", event)
