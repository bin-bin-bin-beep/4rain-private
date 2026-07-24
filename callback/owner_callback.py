import discord
import traceback

from utils.private_room import ensure_private_room

from modal.owner_transfer_modal import OwnerTransferModal


async def owner_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        await interaction.response.send_modal(
            OwnerTransferModal(
                room["owner_id"]
            )
        )


    except Exception:
        traceback.print_exc()