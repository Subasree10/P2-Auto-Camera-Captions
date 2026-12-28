import json
from pathlib import Path


class MicrophoneSeatMapper:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = (
                Path(__file__).resolve().parent.parent
                / "configs"
                / "microphone_mapping.json"
            )

        self.config_path = Path(config_path)
        self.microphones = {}
        self.load_config()

    def load_config(self):
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Microphone configuration not found: {self.config_path}"
            )

        with self.config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if "microphones" not in config:
            raise ValueError("Configuration must contain a 'microphones' list.")

        for microphone in config["microphones"]:
            required_fields = [
                "microphone_id",
                "device_name",
                "seat_id",
                "seat_name",
                "enabled"
            ]

            for field in required_fields:
                if field not in microphone:
                    raise ValueError(
                        f"Missing '{field}' in microphone configuration."
                    )

            microphone_id = microphone["microphone_id"]

            if microphone_id in self.microphones:
                raise ValueError(
                    f"Duplicate microphone ID: {microphone_id}"
                )

            self.microphones[microphone_id] = microphone

    def get_microphone(self, microphone_id):
        microphone = self.microphones.get(microphone_id)

        if microphone is None:
            raise KeyError(
                f"Microphone ID not found: {microphone_id}"
            )

        return microphone

    def get_enabled_microphones(self):
        return [
            microphone
            for microphone in self.microphones.values()
            if microphone["enabled"]
        ]


if __name__ == "__main__":
    mapper = MicrophoneSeatMapper()

    print("Microphone-to-Seat Mapping")
    print("--------------------------")

    for microphone in mapper.get_enabled_microphones():
        print("Microphone:", microphone["microphone_id"])
        print("Device:", microphone["device_name"])
        print("Seat:", microphone["seat_id"])
        print("Speaker:", microphone["seat_name"])
        print()