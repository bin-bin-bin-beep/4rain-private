import json
from pathlib import Path

FILE = Path("data/storage/private_room_message.json")


class PrivateRoomMessageStorage:

    @staticmethod
    def load():
        if not FILE.exists():
            return None

        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data.get("message_id")

    @staticmethod
    def save(message_id: int):
        FILE.parent.mkdir(parents=True, exist_ok=True)

        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "message_id": message_id
                },
                f,
                indent=4
            )