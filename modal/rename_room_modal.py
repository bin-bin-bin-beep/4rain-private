import discord
import traceback

from data.storage.private_room_storage import PrivateRoomStorage


class RenameRoomModal(discord.ui.Modal):

    def __init__(
        self,
        owner_id: int
    ):

        super().__init__(
            title="Изменить название комнаты"
        )

        self.owner_id = owner_id


        self.name_input = discord.ui.TextInput(
            label="Новое название",
            placeholder="Введите название комнаты",
            min_length=1,
            max_length=100,
            required=True
        )

        self.add_item(
            self.name_input
        )

    async def on_submit(
        self,
        interaction: discord.Interaction
    ):

        try:

            name = self.name_input.value.strip()


            if not name:

                await interaction.response.send_message(
                    "Название не может быть пустым.",
                    ephemeral=True
                )

                return


            room = PrivateRoomStorage.get(
                self.owner_id
            )


            if room is None:

                await interaction.response.send_message(
                    "Комната не найдена.",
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


            # меняем название в Discord
            await channel.edit(
                name=f"🔒・Комната {name}",
                reason="Изменение названия приватной комнаты"
            )


            # сохраняем в JSON
            PrivateRoomStorage.update(
                self.owner_id,
                name=f"🔒・Комната {name}"
            )


            await interaction.response.send_message(
                f"Название комнаты изменено на:\n"
                f"**{name}**",
                ephemeral=True
            )


        except Exception:
            traceback.print_exc()