import json

from pathlib import Path

FILE = Path("data/storage/private_rooms.json")

class PrivateRoomStorage:

    @staticmethod
    def load():
        """
        Загружает все данные.
        """

        if not FILE.exists():
            return {}

        try:
            with open(FILE, "r", encoding="utf-8") as f:
                return json.load(f)

        except (json.JSONDecodeError, OSError):
            return {}

    @staticmethod
    def save(data: dict):
        """
        Сохраняет все данные.
        """

        FILE.parent.mkdir(parents=True, exist_ok=True)

        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(
                data,
                f,
                indent=4,
                ensure_ascii=False
            )

    @classmethod
    def all(cls):
        """
        Получить все комнаты.
        """

        return cls.load()

    @classmethod
    def exists(cls, owner_id: int):
        """
        Проверить наличие записи.
        """

        return str(owner_id) in cls.load()

    @classmethod
    def create(cls, owner_id: int):
        """
        Создать запись пользователя, если её нет.
        """

        data = cls.load()

        key = str(owner_id)

        if key in data:
            return data[key]

        room = {

            # Владелец комнаты
            "owner_id": owner_id,

            # ID голосового канала
            "voice_channel_id": None,

            # Создана ли сейчас комната
            "created": False,

            # Время создания комнаты
            "created_at": None,

            # Название комнаты
            "name": "",

            # Лимит пользователей
            "limit": 0,

            # Закрыта ли комната
            "locked": False,

            # Пользователи с доступом
            "allowed_users": [],

            # Пользователи,
            # находившиеся в комнате за последние 5 минут
            # user_id -> unix time
            "recent_users": {},

            # Общая активность комнаты
            "activity": 0
        }

        data[key] = room

        cls.save(data)

        return room

    @classmethod
    def get(cls, owner_id: int):
        """
        Получить комнату.
        """

        return cls.load().get(str(owner_id))

    @classmethod
    def update(cls, owner_id: int, **kwargs):
        """
        Обновить поля комнаты.
        """

        data = cls.load()

        key = str(owner_id)

        if key not in data:
            cls.create(owner_id)
            data = cls.load()

        data[key].update(kwargs)

        cls.save(data)

        return data[key]

    @classmethod
    def get_by_voice_channel(cls, channel_id: int):
        """
        Найти комнату по ID голосового канала.
        """

        for owner_id, room in cls.load().items():

            if room["voice_channel_id"] == channel_id:
                return int(owner_id), room

        return None, None

    @classmethod
    def set_created(
        cls,
        owner_id: int,
        created: bool,
        voice_channel_id=None
    ):
        """
        Изменить состояние комнаты.
        """

        cls.update(
            owner_id,
            created=created,
            voice_channel_id=voice_channel_id
        )

    @classmethod
    def delete(cls, owner_id: int):
        """
        Удалить запись пользователя.
        """

        data = cls.load()

        key = str(owner_id)

        if key in data:

            del data[key]

            cls.save(data)