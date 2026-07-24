import discord
import traceback


class KickUserView(discord.ui.LayoutView):

    def __init__(
        self,
        channel: discord.VoiceChannel,
        owner_id: int
    ):

        super().__init__(
            timeout=60
        )


        self.channel = channel
        self.owner_id = owner_id


        container = discord.ui.Container()


        container.add_item(
            discord.ui.TextDisplay(
                "# Удаление пользователей\n"
                "Выберите пользователей, которых нужно отключить от войса."
            )
        )


        container.add_item(
            discord.ui.Separator()
        )


        users = [
            member
            for member in channel.members
            if member.id != owner_id
        ]



        options = [
            discord.SelectOption(
                label=member.display_name[:100],
                value=str(member.id)
            )
            for member in users
        ]



        if not options:

            options = [
                discord.SelectOption(
                    label="Нет пользователей",
                    value="none"
                )
            ]



        self.select = discord.ui.Select(
            placeholder="Выберите пользователей",
            options=options,
            min_values=1,
            max_values=min(
                len(options),
                25
            )
        )


        self.select.callback = (
            self.select_callback
        )


        row = discord.ui.ActionRow()

        row.add_item(
            self.select
        )


        container.add_item(row)


        self.add_item(
            container
        )



    async def select_callback(
        self,
        interaction: discord.Interaction
    ):

        try:

            selected = self.select.values


            if not selected:

                await interaction.response.send_message(
                    "Пользователи не выбраны.",
                    ephemeral=True
                )

                return



            if "none" in selected:

                await interaction.response.send_message(
                    "В комнате нет пользователей.",
                    ephemeral=True
                )

                return



            kicked = []



            for user_id in selected:


                member = interaction.guild.get_member(
                    int(user_id)
                )


                if member is None:
                    continue



                # нельзя кикнуть владельца

                if member.id == self.owner_id:
                    continue



                # проверяем что он ещё в этом войсе

                if (
                    member.voice is None
                    or member.voice.channel is None
                    or member.voice.channel.id != self.channel.id
                ):
                    continue



                await member.move_to(
                    None,
                    reason="Удаление из приватной комнаты"
                )


                kicked.append(
                    member.mention
                )



            if kicked:

                text = (
                    "Пользователи отключены:\n"
                    +
                    "\n".join(
                        f"> {user}"
                        for user in kicked
                    )
                )

            else:

                text = (
                    "Не удалось отключить пользователей.\n"
                    "Возможно, они уже вышли."
                )



            await interaction.response.send_message(
                text,
                ephemeral=True
            )


        except Exception:

            traceback.print_exc()