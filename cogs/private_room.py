import asyncio
import time
import traceback

import discord

from discord.ext import commands, tasks

from data.storage.private_room_storage import PrivateRoomStorage

from data.storage.private_room_mute_storage import PrivateRoomMuteStorage

from config import CREATE_PRIVATE_ROOM_ID_CHANNEL, PRIVATE_ROOM_VIEW_ONLY_ROLE_ID

from utils.private_room import ensure_private_room

class PrivateRoom(commands.Cog):

    def __init__(
        self,
        bot: commands.Bot
    ):
        self.bot = bot

        # owner_id -> asyncio.Task
        self.delete_tasks: dict[int, asyncio.Task] = {}

        self.activity_loop.start()

    @commands.Cog.listener()
    async def on_ready(self):
        # Update existing rooms as well as rooms created after this change.
        for room in PrivateRoomStorage.all().values():
            if not room.get("created") or not room.get("voice_channel_id"):
                continue

            channel = self.bot.get_channel(room["voice_channel_id"])
            if not isinstance(channel, discord.VoiceChannel):
                continue

            role = channel.guild.get_role(PRIVATE_ROOM_VIEW_ONLY_ROLE_ID)
            if role is None:
                continue

            overwrite = channel.overwrites_for(role)
            if overwrite.view_channel is True and overwrite.connect is False:
                continue

            overwrite.view_channel = True
            overwrite.connect = False
            try:
                await channel.set_permissions(
                    role,
                    overwrite=overwrite,
                    reason="Обновление прав просмотра приватной комнаты"
                )
            except discord.HTTPException:
                traceback.print_exc()

    def cog_unload(self):

        self.activity_loop.cancel()

        for task in self.delete_tasks.values():
            task.cancel()

    ####################################################
    # ACTIVITY
    ####################################################

    @tasks.loop(seconds=5)
    async def activity_loop(self):

        try:

            data = PrivateRoomStorage.all()

            changed = False

            now = int(time.time())

            for owner_id, room in data.items():

                if not room["created"]:
                    continue

                channel = self.bot.get_channel(
                    room["voice_channel_id"]
                )

                if channel is None:
                    continue

                # Активность комнаты
                if len(channel.members) > 0:

                    room["activity"] += 5

                    changed = True

                    # Очистка recent_users
                    old_recent = room["recent_users"]

                    room["recent_users"] = {
                        user_id: joined_at
                        for user_id, joined_at in old_recent.items()
                        if now - joined_at <= 300
                    }

                    if room["recent_users"] != old_recent:
                        changed = True

            if changed:
                PrivateRoomStorage.save(data)

        except Exception:
            traceback.print_exc()

    @activity_loop.before_loop
    async def before_activity_loop(self):

        await self.bot.wait_until_ready()

    ####################################################
    # VOICE UPDATE
    ####################################################

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState
    ):

        try:
            ################################################
            # Пользователь вошёл в канал создания комнаты
            ################################################

            if (
                after.channel is not None
                and after.channel.id == CREATE_PRIVATE_ROOM_ID_CHANNEL
            ):
                room = await ensure_private_room(
                    guild=member.guild,
                    member=member,
                    client=self.bot
                )

                if room:
                    channel = self.bot.get_channel(room["voice_channel_id"])

                    if channel:
                        await member.move_to(channel)

                return
            ################################################
            # Пользователь зашел в приватную комнату
            ################################################

            if after.channel is not None:

                owner_id, room = PrivateRoomStorage.get_by_voice_channel(
                    after.channel.id
                )

                if room:

                    room["recent_users"][str(member.id)] = int(time.time())

                    PrivateRoomStorage.update(
                        owner_id,
                        recent_users=room["recent_users"]
                    )

                    self.cancel_delete_timer(owner_id)

            ################################################
            # Пользователь вышел из приватной комнаты
            ################################################

            if before.channel is not None:

                owner_id, room = PrivateRoomStorage.get_by_voice_channel(
                    before.channel.id
                )

                if room:

                    # members уже обновлён после события
                    if len(before.channel.members) == 0:

                        await self.start_delete_timer(owner_id)

            ################################################
            # Синхронизация server mute
            ################################################

            if before.channel != after.channel:
                await self.sync_private_room_mute(member)

        except Exception:
            traceback.print_exc()

    ####################################################
    # DELETE ROOM
    ####################################################

    async def delete_room_after_delay(
        self,
        owner_id: int
    ):

        try:

            await asyncio.sleep(10)

            room = PrivateRoomStorage.get(owner_id)

            if room is None:
                return

            if not room["created"]:
                return

            channel = self.bot.get_channel(
                room["voice_channel_id"]
            )

            if channel is None:

                PrivateRoomStorage.update(
                    owner_id,
                    created=False,
                    voice_channel_id=None,
                    recent_users={}
                )

                self.delete_tasks.pop(owner_id, None)

                return


            ################################################
            # Если за это время кто-то зашел обратно
            ################################################

            if len(channel.members) > 0:

                self.delete_tasks.pop(owner_id, None)

                return


            ################################################
            # Получаем муты комнаты
            ################################################

            room_mutes = PrivateRoomMuteStorage.get_room_mutes(
                channel.id
            )

            ################################################
            # Снимаем server mute
            ################################################

            # Снимаем server mute

            for mute in room_mutes:

                try:

                    member = channel.guild.get_member(
                        mute["user_id"]
                    )


                    if member is None:

                        try:

                            member = await channel.guild.fetch_member(
                                mute["user_id"]
                            )

                        except discord.NotFound:

                            continue


                    # Discord позволяет снять mute только
                    # если пользователь сейчас в голосовом
                    if member.voice:

                        await member.edit(
                            mute=False,
                            reason="Удаление приватной комнаты."
                        )


                except discord.HTTPException:

                    pass
            ################################################
            # Сначала удаляем записи о мутах
            # чтобы sync_private_room_mute()
            # не вернул мут обратно
            ################################################

            PrivateRoomMuteStorage.remove_room(
                channel.id
            )


            ################################################
            # Удаляем комнату
            ################################################

            await channel.delete(
                reason="Приватная комната пуста более 10 секунд."
            )


            ################################################
            # Обновляем хранилище комнаты
            ################################################

            PrivateRoomStorage.update(
                owner_id,
                created=False,
                voice_channel_id=None,
                recent_users={}
            )


            self.delete_tasks.pop(
                owner_id,
                None
            )


        except asyncio.CancelledError:

            pass


        except Exception:

            traceback.print_exc()

            self.delete_tasks.pop(
                owner_id,
                None
            )

    ####################################################
    # HELPERS
    ####################################################

    @staticmethod
    def is_private_room(
        room: dict,
        channel: discord.VoiceChannel | None
    ) -> bool:

        if channel is None:
            return False

        return (
            room["created"]
            and room["voice_channel_id"] == channel.id
        )

    ####################################################
    # DELETE TIMER
    ####################################################

    async def start_delete_timer(
        self,
        owner_id: int
    ):

        task = self.delete_tasks.get(owner_id)

        if task and not task.done():
            task.cancel()

        self.delete_tasks[owner_id] = asyncio.create_task(
            self.delete_room_after_delay(owner_id)
        )


    def cancel_delete_timer(
        self,
        owner_id: int
    ):

        task = self.delete_tasks.pop(owner_id, None)

        if task and not task.done():
            task.cancel()

    async def sync_private_room_mute(
        self,
        member: discord.Member
    ):

        try:

            ################################################
            # Пользователь не в голосовом канале
            # Discord не даст менять mute
            ################################################

            if member.voice is None or member.voice.channel is None:
                return


            ################################################
            # Получаем муты пользователя
            ################################################

            user_mutes = PrivateRoomMuteStorage.get_user_mutes(
                member.id
            )


            ################################################
            # Если записей нет, но Discord mute остался
            # снимаем старый мут
            ################################################

            if not user_mutes:

                if member.voice.mute:

                    try:

                        await member.edit(
                            mute=False,
                            reason="Очистка старого мута приватной комнаты."
                        )

                    except discord.HTTPException:

                        pass

                return


            ################################################
            # Проверяем текущий канал
            ################################################

            should_be_muted = PrivateRoomMuteStorage.is_muted_in_room(
                user_id=member.id,
                voice_channel_id=member.voice.channel.id
            )


            ################################################
            # Пользователь находится в комнате,
            # где есть мут
            ################################################

            if should_be_muted:

                if not member.voice.mute:

                    try:

                        await member.edit(
                            mute=True,
                            reason="Мут приватной комнаты."
                        )

                    except discord.HTTPException:

                        pass


            ################################################
            # Пользователь в другом войсе
            ################################################

            else:

                if member.voice.mute:

                    try:

                        await member.edit(
                            mute=False,
                            reason="Пользователь покинул комнату с мутом."
                        )

                    except discord.HTTPException:

                        pass


        except Exception:

            traceback.print_exc()

async def setup(bot: commands.Bot):

    await bot.add_cog(
        PrivateRoom(bot)
    )

