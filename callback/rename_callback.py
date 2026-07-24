import discord
import traceback

from utils.private_room import ensure_private_room

from modal.rename_room_modal import RenameRoomModal


async def rename_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        await interaction.response.send_modal(
            RenameRoomModal(
                room["owner_id"]
            )
        )


    except Exception:
        traceback.print_exc()