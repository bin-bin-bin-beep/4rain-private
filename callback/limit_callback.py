import discord
import traceback

from modal.limit_modal import LimitModal


async def limit_callback(
    interaction: discord.Interaction
):

    try:

        await interaction.response.send_modal(
            LimitModal()
        )


    except Exception:
        traceback.print_exc()