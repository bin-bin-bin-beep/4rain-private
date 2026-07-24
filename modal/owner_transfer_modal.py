import discord
import traceback

from view.owner_confirm_view import OwnerConfirmView

class OwnerTransferModal(discord.ui.Modal):

    def __init__(
        self,
        owner_id: int
    ):

        super().__init__(
            title="Передача владельца"
        )

        self.owner_id = owner_id


        self.user_id = discord.ui.TextInput(
            label="ID нового владельца",
            placeholder="Введите Discord ID",
            required=True,
            min_length=17,
            max_length=20
        )

        self.add_item(
            self.user_id
        )


    async def on_submit(
        self,
        interaction: discord.Interaction
    ):

        try:

            user_id = int(
                self.user_id.value
            )


            member = interaction.guild.get_member(
                user_id
            )


            if member is None:

                await interaction.response.send_message(
                    "Пользователь не найден на сервере.",
                    ephemeral=True
                )

                return


            from data.storage.private_room_storage import PrivateRoomStorage


            # Проверяем нет ли комнаты
            if PrivateRoomStorage.exists(
                user_id
            ):

                await interaction.response.send_message(
                    "У этого пользователя уже есть приватная комната.",
                    ephemeral=True
                )

                return



            await interaction.response.send_message(
                view=OwnerConfirmView(
                    old_owner_id=self.owner_id,
                    new_owner_id=user_id
                ),
                content=(
                    "### Передача владельца\n\n"
                    f"Пользователь: {member.mention}\n"
                    f"ID: `{member.id}`\n\n"
                    "Подтвердите передачу."
                ),
                ephemeral=True
            )


        except ValueError:

            await interaction.response.send_message(
                "ID должен быть числом.",
                ephemeral=True
            )


        except Exception:
            traceback.print_exc()