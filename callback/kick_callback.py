import discord
import traceback

from utils.private_room import ensure_private_room

from view.kick_view import KickUserView


async def kick_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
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


        users = [
            member
            for member in channel.members
            if member.id != room["owner_id"]
        ]


        if not users:

            await interaction.response.send_message(
                "В комнате нет пользователей для удаления.",
                ephemeral=True
            )

            return

        view = KickUserView(
            channel,
            room["owner_id"]
        )

        await interaction.response.send_message(
            view=view,
            ephemeral=True
        )
    except Exception:
        traceback.print_exc()