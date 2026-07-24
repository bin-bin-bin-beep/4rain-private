import discord
import traceback

from utils.private_room import ensure_private_room
from view.unmute_view import UnmuteView


async def unmute_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        view = UnmuteView(
            interaction
        )


        await interaction.response.send_message(
            view=view,
            ephemeral=True
        )


    except Exception:
        traceback.print_exc()