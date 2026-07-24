import discord
import traceback

from utils.private_room import ensure_private_room

from view.user_select_view import GivePermissionView


async def get_perm_callback(
    interaction: discord.Interaction
):

    try:

        room = await ensure_private_room(
            interaction
        )

        if room is None:
            return


        await interaction.response.send_message(
            "Выберите пользователя, которому выдать доступ:",
            view=GivePermissionView(
                room["owner_id"]
            ),
            ephemeral=True
        )


    except Exception:
        traceback.print_exc()