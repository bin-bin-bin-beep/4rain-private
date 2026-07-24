import discord

from data.storage.private_room_storage import PrivateRoomStorage


class RemovePermissionView(discord.ui.View):

    def __init__(self, owner_id: int):

        super().__init__(
            timeout=60
        )

        self.owner_id = owner_id


    @discord.ui.select(
        cls=discord.ui.UserSelect,
        placeholder="Выберите пользователя",
        min_values=1,
        max_values=1
    )
    async def select(
        self,
        interaction: discord.Interaction,
        select: discord.ui.UserSelect
    ):

        user = select.values[0]


        room = PrivateRoomStorage.get(
            self.owner_id
        )


        if room is None:

            await interaction.response.send_message(
                "Комната не найдена.",
                ephemeral=True
            )

            return


        if user.id not in room["allowed_users"]:

            await interaction.response.send_message(
                "У пользователя нет доступа.",
                ephemeral=True
            )

            return


        room["allowed_users"].remove(
            user.id
        )


        PrivateRoomStorage.update(
            self.owner_id,
            allowed_users=room["allowed_users"]
        )


        channel = interaction.guild.get_channel(
            room["voice_channel_id"]
        )


        if channel:

            await channel.set_permissions(
                user,
                overwrite=None
            )


        await interaction.response.send_message(
            f"У пользователя {user.mention} забран доступ.",
            ephemeral=True
        )