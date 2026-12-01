import discord
import traceback

from utils.private_room import ensure_private_room

from data.storage.private_room_storage import PrivateRoomStorage

from config import UNVERIFY_ROLE_ID, PRIVATE_ROOM_VIEW_ONLY_ROLE_ID

async def lock_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        owner_id = room["owner_id"]

        channel = interaction.guild.get_channel(
            room["voice_channel_id"]
        )


        if channel is None:

            await interaction.response.send_message(
                "Голосовой канал не найден.",
                ephemeral=True
            )

            return


        overwrites = {}


        # Закрываем всем
        overwrites[
            interaction.guild.default_role
        ] = discord.PermissionOverwrite(
            connect=False
        )


        # Разрешаем владельцу
        owner = interaction.guild.get_member(
            owner_id
        )

        if owner:

            overwrites[owner] = discord.PermissionOverwrite(
                connect=True,
                view_channel=True,
                speak=True
            )

        for role_id in (UNVERIFY_ROLE_ID, PRIVATE_ROOM_VIEW_ONLY_ROLE_ID):
            role = interaction.guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    connect=False
                )

        # Разрешаем пользователям из allowed_users
        for user_id in room["allowed_users"]:

            member = interaction.guild.get_member(
                user_id
            )

            if member:

                overwrites[member] = discord.PermissionOverwrite(
                    connect=True,
                    view_channel=True,
                    speak=True
                )


        # Сначала меняем Discord
        await channel.edit(
            overwrites=overwrites,
            reason="Закрытие приватной комнаты"
        )


        # Потом сохраняем
        PrivateRoomStorage.update(
            owner_id,
            locked=True
        )


        await interaction.response.send_message(
            "Приватная комната закрыта.\n"
            "Подключиться смогут только владелец и пользователи с доступом.",
            ephemeral=True
        )


    except Exception:
        traceback.print_exc()