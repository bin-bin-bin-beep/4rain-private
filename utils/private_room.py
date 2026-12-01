import discord
import traceback

from data.storage.private_room_storage import PrivateRoomStorage

from config import PRIVATE_CATEGORY_ID, UNVERIFY_ROLE_ID, PRIVATE_ROOM_VIEW_ONLY_ROLE_ID

from utils.time_format import format_activity

async def ensure_private_room(
    interaction: discord.Interaction | None = None,
    *,
    guild: discord.Guild | None = None,
    member: discord.Member | None = None,
    client: discord.Client | None = None,
):
    try:
        if interaction:
            guild = interaction.guild
            member = interaction.user
            client = interaction.client
        if guild is None or member is None or client is None:
            raise ValueError("Не переданы guild/member/client.")
        room = PrivateRoomStorage.create(member.id)

        # Комната уже существует
        if room["created"]:
            return room

        category = guild.get_channel(PRIVATE_CATEGORY_ID)

        if category is None:
            if interaction:
                await interaction.response.send_message(
                    "Категория приватных комнат не найдена.",
                    ephemeral=True
                )

            return None

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                connect=True,
                view_channel=True
            ),

            member: discord.PermissionOverwrite(
                connect=True,
                speak=True,
                view_channel=True
            )
        }

        for role_id in (UNVERIFY_ROLE_ID, PRIVATE_ROOM_VIEW_ONLY_ROLE_ID):
            role = guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    connect=False
                )

        channel = await guild.create_voice_channel(
            name=room["name"] if room.get("name") else f"🔒・Комната {member.display_name}",
            category=category,
            user_limit=10,
            overwrites=overwrites
        )

        PrivateRoomStorage.update(
            member.id,
            voice_channel_id=channel.id,
            created=True,
            created_at=int(channel.created_at.timestamp()),
            name=room["name"] if room.get("name") else f"🔒・Комната {member.display_name}",
            limit=10,
            locked=False
        )

        private_room_cog = client.get_cog("PrivateRoom")

        if private_room_cog:
            await private_room_cog.start_delete_timer(member.id)

        room = PrivateRoomStorage.get(member.id)

        from datetime import datetime

        allowed_users = room["allowed_users"]

        allowed_text = (
            "\n".join(f"- <@{user_id}>" for user_id in allowed_users)
            if allowed_users
            else "> Нет пользователей."
        )

        container = discord.ui.Container()

        container.add_item(
            discord.ui.TextDisplay(
                "# Приватная комната\n"
                "### Информация"
            )
        )

        container.add_item(
            discord.ui.Separator()
        )

        container.add_item(
            discord.ui.TextDisplay(
                f"**Владелец**\n"
                f"> {member.mention}\n\n"
                f"**Время создания комнаты**\n"
                f"> <t:{room['created_at']}:F>\n\n"
                f"**Название комнаты**\n"
                f"> {room['name']}\n\n"
                f"**Лимит пользователей**\n"
                f"> {room['limit']}\n\n"
                f"**Состояние комнаты**\n"
                f"> {'Закрыта' if room['locked'] else 'Открыта'}\n\n"
                f"**Пользователи, которым разрешён вход**\n"
                f"{allowed_text}\n\n"
                f"**Активность комнаты**\n"
                f"> {format_activity(room['activity'])}"
            )
        )

        container.add_item(
            discord.ui.Separator()
        )

        container.add_item(
            discord.ui.TextDisplay(
                f"> Вся информация актуальна на момент "
                f"<t:{int(datetime.now().timestamp())}:F>"
            )
        )

        view = discord.ui.LayoutView(timeout=None)
        view.add_item(container)

        await channel.send(
            view=view
        )

        return PrivateRoomStorage.get(member.id)

    except Exception:
        traceback.print_exc()
        return None
