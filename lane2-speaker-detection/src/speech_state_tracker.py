
class SpeechStateTracker:
    def __init__(self, start_threshold=3, stop_threshold=10):
        self.is_speaking = False

        # Number of consecutive speech/silence frames required
        self.start_threshold = start_threshold
        self.stop_threshold = stop_threshold

        self.speech_count = 0
        self.silence_count = 0

    def update(self, speech_detected, microphone_id="MIC_01"):

        if speech_detected:
            self.speech_count += 1
            self.silence_count = 0

        else:
            self.silence_count += 1
            self.speech_count = 0

        # Confirm speech only after consecutive speech frames
        if not self.is_speaking:
            if self.speech_count >= self.start_threshold:
                self.is_speaking = True
                self.speech_count = 0

                print(f"SPEECH STARTED - {microphone_id}")
                return "SPEECH_STARTED"

        # Confirm silence only after consecutive silent frames
        else:
            if self.silence_count >= self.stop_threshold:
                self.is_speaking = False
                self.silence_count = 0

                print(f"SPEECH STOPPED - {microphone_id}")
                return "SPEECH_STOPPED"

        return None


if __name__ == "__main__":

    tracker = SpeechStateTracker()

    test_sequence = [
        False, False,
        True, True, True,
        True, True,
        False, False, False,
        True, True, True,
        False, False, False, False, False,
        False, False, False, False, False
    ]

    for speech_detected in test_sequence:
        event = tracker.update(speech_detected)

        if event:
            print("Event:", event)
