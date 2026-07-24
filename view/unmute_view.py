import discord
import traceback
import asyncio

from data.storage.private_room_storage import PrivateRoomStorage

from data.storage.private_room_mute_storage import PrivateRoomMuteStorage

class UnmuteView(discord.ui.LayoutView):

    def __init__(
        self,
        interaction: discord.Interaction
    ):

        super().__init__(
            timeout=60
        )


        self.interaction_owner = interaction


        room = PrivateRoomStorage.get(
            interaction.user.id
        )


        if room is None:
            return


        channel = interaction.guild.get_channel(
            room["voice_channel_id"]
        )


        if channel is None:
            return



        container = discord.ui.Container()


        container.add_item(
            discord.ui.TextDisplay(
                "# Возврат права говорить\n"
                "Выберите пользователя."
            )
        )


        container.add_item(
            discord.ui.Separator()
        )



        ################################################
        # Сейчас в войсе
        ################################################

        current_users = [
            member
            for member in channel.members
            if member.id != room["owner_id"]
        ]

        current_options = [
            discord.SelectOption(
                label=member.display_name[:100],
                value=str(member.id)
            )
            for member in current_users
        ]



        ################################################
        # Recent users
        ################################################

        recent_users = []


        for user_id, joined_at in room["recent_users"].items():

            member = interaction.guild.get_member(
                int(user_id)
            )


            if member is None:
                continue


            # владелец исключён
            if member.id == room["owner_id"]:
                continue


            # если уже в войсе
            # он есть в первом списке
            if member in current_users:
                continue


            recent_users.append(member)



        recent_options = [
            discord.SelectOption(
                label=member.display_name[:100],
                value=str(member.id)
            )
            for member in recent_users
        ]



        ################################################
        # SELECT 1
        ################################################

        self.current_select = discord.ui.Select(
            placeholder="Сейчас находятся в войсе",
            options=current_options
            if current_options
            else [
                discord.SelectOption(
                    label="Нет пользователей",
                    value="none"
                )
            ],
            min_values=1,
            max_values=1
        )


        self.current_select.callback = (
            self.unmute_callback
        )



        ################################################
        # SELECT 2
        ################################################

        self.recent_select = discord.ui.Select(
            placeholder="Были в комнате последние 5 минут",
            options=recent_options
            if recent_options
            else [
                discord.SelectOption(
                    label="Нет пользователей",
                    value="none"
                )
            ],
            min_values=1,
            max_values=1
        )


        self.recent_select.callback = (
            self.unmute_callback
        )



        row1 = discord.ui.ActionRow()

        row1.add_item(
            self.current_select
        )


        row2 = discord.ui.ActionRow()

        row2.add_item(
            self.recent_select
        )



        container.add_item(row1)

        container.add_item(row2)



        self.add_item(
            container
        )



    async def unmute_callback(
        self,
        interaction: discord.Interaction
    ):

        try:

            selected = (
                self.current_select.values
                if self.current_select.values
                else self.recent_select.values
            )

            if not selected:

                await interaction.response.send_message(
                    "Пользователь не выбран.",
                    ephemeral=True
                )

                return

            user_id = selected[0]

            if user_id == "none":

                await interaction.response.send_message(
                    "Нет доступных пользователей.",
                    ephemeral=True
                )

                return

            member = interaction.guild.get_member(
                int(user_id)
            )

            if member is None:

                await interaction.response.send_message(
                    "Пользователь не найден.",
                    ephemeral=True
                )

                return

            room = PrivateRoomStorage.get(
                interaction.user.id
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
                    "Канал не найден.",
                    ephemeral=True
                )

                return

            ################################################
            # Проверяем наличие мута
            ################################################

            if not PrivateRoomMuteStorage.exists(
                user_id=member.id,
                voice_channel_id=channel.id
            ):

                await interaction.response.send_message(
                    f"{member.mention} не имеет мута в этой комнате.",
                    ephemeral=True
                )

                return

            ################################################
            # Снимаем server mute
            ################################################

            await member.edit(
                mute=False,
                reason=f"Снят мут в приватной комнате {channel.name}"
            )

            ################################################
            # Удаляем запись
            ################################################

            PrivateRoomMuteStorage.remove(
                user_id=member.id,
                voice_channel_id=channel.id
            )

            await interaction.response.send_message(
                f"{member.mention} снова может говорить.",
                ephemeral=True
            )

        except Exception:

            traceback.print_exc()