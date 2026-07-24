import discord
import traceback

from utils.private_room import ensure_private_room

from view.remove_permission_view import RemovePermissionView


async def take_perm_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        await interaction.response.send_message(
            "Выберите пользователя, у которого забрать доступ:",
            view=RemovePermissionView(
                room["owner_id"]
            ),
            ephemeral=True
        )


    except Exception:
        traceback.print_exc()