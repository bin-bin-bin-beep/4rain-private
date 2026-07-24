import json

from pathlib import Path
from datetime import datetime


FILE = Path(
    "data/storage/private_room_mutes.json"
)


class PrivateRoomMuteStorage:


    @staticmethod
    def load():

        if not FILE.exists():
            return {}

        try:

            with open(
                FILE,
                "r",
                encoding="utf-8"
            ) as f:

                return json.load(f)

        except:

            return {}



    @staticmethod
    def save(data):

        FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                data,
                f,
                indent=4,
                ensure_ascii=False
            )



    @classmethod
    def add(
        cls,
        user_id: int,
        voice_channel_id: int,
        owner_id: int
    ):

        data = cls.load()

        key = str(user_id)


        if key not in data:
            data[key] = []


        data[key].append(
            {
                "voice_channel_id": voice_channel_id,
                "owner_id": owner_id,
                "created_at": int(
                    datetime.now().timestamp()
                )
            }
        )


        cls.save(data)



    @classmethod
    def remove(
        cls,
        user_id: int,
        voice_channel_id: int
    ):

        data = cls.load()

        key = str(user_id)


        if key not in data:
            return


        data[key] = [
            mute
            for mute in data[key]
            if mute["voice_channel_id"] != voice_channel_id
        ]


        if not data[key]:
            del data[key]


        cls.save(data)



    @classmethod
    def get_room_mutes(
        cls,
        voice_channel_id: int
    ):

        data = cls.load()

        result = []


        for user_id, mutes in data.items():

            for mute in mutes:

                if mute["voice_channel_id"] == voice_channel_id:

                    result.append(
                        {
                            "user_id": int(user_id),
                            **mute
                        }
                    )


        return result


    @classmethod
    def exists(
        cls,
        user_id: int,
        voice_channel_id: int
    ):

        data = cls.load()

        user_mutes = data.get(
            str(user_id),
            []
        )


        return any(
            mute["voice_channel_id"] == voice_channel_id
            for mute in user_mutes
        )

    @classmethod
    def get_user_mutes(
        cls,
        user_id: int
    ):

        data = cls.load()

        return data.get(
            str(user_id),
            []
        )

    @classmethod
    def remove_room(
        cls,
        voice_channel_id: int
    ):

        data = cls.load()

        changed = False

        for user_id in list(data.keys()):

            original = len(data[user_id])

            data[user_id] = [
                mute
                for mute in data[user_id]
                if mute["voice_channel_id"] != voice_channel_id
            ]

            if len(data[user_id]) != original:
                changed = True

            if not data[user_id]:
                del data[user_id]

        if changed:
            cls.save(data)

    @classmethod
    def is_muted_in_room(
        cls,
        user_id: int,
        voice_channel_id: int
    ):

        return any(
            mute["voice_channel_id"] == voice_channel_id
            for mute in cls.get_user_mutes(user_id)
        )

    @classmethod
    def get_room_ids(
        cls,
        user_id: int
    ):

        return [
            mute["voice_channel_id"]
            for mute in cls.get_user_mutes(user_id)
        ]