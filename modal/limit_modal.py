import discord
import traceback

from data.storage.private_room_storage import PrivateRoomStorage

from utils.private_room import ensure_private_room

MAX_VOICE_LIMIT = 99


class LimitModal(discord.ui.Modal):

    def __init__(self):
        super().__init__(
            title="Изменение лимита комнаты"
        )

        self.limit_input = discord.ui.TextInput(
            label="Количество пользователей",
            placeholder="Например: 10",
            required=True,
            max_length=2
        )

        self.add_item(
            self.limit_input
        )


    async def on_submit(
        self,
        interaction: discord.Interaction
    ):

        try:
            room = await ensure_private_room(
                interaction
            )

            if room is None:
                return
            value = self.limit_input.value.strip()

            if not value.isdigit():

                await interaction.response.send_message(
                    "Лимит должен быть числом.",
                    ephemeral=True
                )

                return


            limit = int(value)


            if limit < 1:

                await interaction.response.send_message(
                    "Минимальный лимит — 1 человек.",
                    ephemeral=True
                )

                return


            if limit > MAX_VOICE_LIMIT:

                await interaction.response.send_message(
                    f"Максимальный лимит — {MAX_VOICE_LIMIT} человек.",
                    ephemeral=True
                )

                return


            owner_id, room = PrivateRoomStorage.get_by_voice_channel(
                interaction.user.voice.channel.id
                if interaction.user.voice
                else 0
            )


            if room is None:

                await interaction.response.send_message(
                    "Приватная комната не найдена.",
                    ephemeral=True
                )

                return


            channel = interaction.guild.get_channel(
                room["voice_channel_id"]
            )


            if channel is None:

                await interaction.response.send_message(
                    "Голосовой канал не найден.",
                    ephemeral=True
                )

                return


            # СНАЧАЛА меняем Discord канал
            await channel.edit(
                user_limit=limit,
                reason="Изменение лимита приватной комнаты"
            )


            # ПОТОМ сохраняем
            PrivateRoomStorage.update(
                owner_id,
                limit=limit
            )


            await interaction.response.send_message(
                f"Лимит комнаты изменён.\n"
                f"Новое ограничение: **{limit} человек**",
                ephemeral=True
            )


        except Exception:
            traceback.print_exc()

            if not interaction.response.is_done():

                await interaction.response.send_message(
                    "Произошла ошибка.",
                    ephemeral=True
                )