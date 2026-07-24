import discord
import traceback

from utils.private_room import ensure_private_room

from view.mute_view import MuteView


async def mute_callback(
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
                "Комната не найдена.",
                ephemeral=True
            )

            return


        await interaction.response.send_message(
            view=MuteView(
                room,
                channel
            ),
            ephemeral=True
        )


    except Exception:
        traceback.print_exc()