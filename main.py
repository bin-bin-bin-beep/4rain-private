import asyncio

import discord

from discord.ext import commands

from config import (
    TOKEN,
    intents,
    MANAGE_TEXT_CHAT_ID
)

from view.select_menu_view import SelectMenuView

from service.message_storage import PrivateRoomMessageStorage

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
)

@bot.event
async def on_ready():

    print(f"Logged in as {bot.user}")

    # Persistent View
    bot.add_view(SelectMenuView())

    channel = bot.get_channel(
        MANAGE_TEXT_CHAT_ID
    )

    if channel is None:
        return

    message_id = PrivateRoomMessageStorage.load()

    if message_id:

        try:

            await channel.fetch_message(message_id)

            print("Панель управления уже существует.")

            return

        except discord.NotFound:

            print("Панель удалена. Создаю новую.")

        except discord.HTTPException:

            print("Не удалось получить панель. Создаю новую.")

    view = SelectMenuView()

    message = await channel.send(
        view=view,
        files=view.get_files()
    )

    PrivateRoomMessageStorage.save(
        message.id
    )


async def main():

    async with bot:

        await bot.load_extension(
            "cogs.private_room"
        )

        await bot.start(
            TOKEN
        )

if __name__ == "__main__":
    asyncio.run(main())