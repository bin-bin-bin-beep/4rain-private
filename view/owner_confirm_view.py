import discord
import traceback

from data.storage.private_room_storage import PrivateRoomStorage


class OwnerConfirmView(discord.ui.View):

    def __init__(
        self,
        old_owner_id: int,
        new_owner_id: int
    ):

        super().__init__(
            timeout=60
        )

        self.old_owner_id = old_owner_id
        self.new_owner_id = new_owner_id


    @discord.ui.button(
        label="Подтвердить",
        style=discord.ButtonStyle.green
    )
    async def confirm(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        try:

            data = PrivateRoomStorage.all()


            old_key = str(
                self.old_owner_id
            )

            new_key = str(
                self.new_owner_id
            )


            if new_key in data:

                await interaction.response.send_message(
                    "У пользователя уже есть запись.",
                    ephemeral=True
                )

                return


            room = data.get(
                old_key
            )


            if room is None:

                await interaction.response.send_message(
                    "Комната не найдена.",
                    ephemeral=True
                )

                return



            # меняем владельца
            room["owner_id"] = self.new_owner_id


            # переносим объект на новый ключ
            data[new_key] = room


            del data[old_key]


            PrivateRoomStorage.save(
                data
            )


            channel = interaction.guild.get_channel(
                room["voice_channel_id"]
            )


            if channel:

                old_owner = interaction.guild.get_member(
                    self.old_owner_id
                )

                new_owner = interaction.guild.get_member(
                    self.new_owner_id
                )


                if old_owner:

                    await channel.set_permissions(
                        old_owner,
                        overwrite=None
                    )


                if new_owner:

                    await channel.set_permissions(
                        new_owner,
                        connect=True,
                        view_channel=True,
                        speak=True
                    )



            await interaction.response.send_message(
                "Владелец комнаты успешно изменён.",
                ephemeral=True
            )


        except Exception:
            traceback.print_exc()



    @discord.ui.button(
        label="Отмена",
        style=discord.ButtonStyle.red
    )
    async def cancel(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        await interaction.response.send_message(
            "Передача отменена.",
            ephemeral=True
        )