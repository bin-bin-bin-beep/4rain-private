import discord
import traceback

from pathlib import Path

from callback.get_perm_callback import get_perm_callback
from callback.kick_callback import kick_callback
from callback.limit_callback import limit_callback
from callback.lock_callback import lock_callback
from callback.mute_callback import mute_callback
from callback.owner_callback import owner_callback
from callback.rename_callback import rename_callback
from callback.take_perm_callback import take_perm_callback
from callback.unlock_callback import unlock_callback
from callback.unmute_callback import unmute_callback

MANAGE_TEXT_CHAT_ID = 1529514660737581107

BANNER = Path("storage/png/private_room_banner.png")


class SelectMenuView(discord.ui.LayoutView):

    def __init__(self):
        try:
            super().__init__(timeout=None)

            # =====================================================
            # Кнопки
            # =====================================================

            self.unlock_button = discord.ui.Button(
                emoji="<:unlock_room:1529513204454002899>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_unlock"
            )

            self.lock_button = discord.ui.Button(
                emoji="<:lock_room:1529513198213140533>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_lock"
            )

            self.take_perm_button = discord.ui.Button(
                emoji="<:take_perm:1529513203086659594>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_take_perm"
            )

            self.get_perm_button = discord.ui.Button(
                emoji="<:get_perm:1529513195041984642>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_get_perm"
            )

            self.unmute_button = discord.ui.Button(
                emoji="<:unmute:1529513206144307260>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_unmute"
            )

            self.mute_button = discord.ui.Button(
                emoji="<:mute:1529513199903445022>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_mute"
            )

            self.rename_button = discord.ui.Button(
                emoji="<:rename:1529513201471852614>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_rename"
            )

            self.kick_button = discord.ui.Button(
                emoji="<:kick:1529513196472504320>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_kick"
            )

            self.owner_button = discord.ui.Button(
                emoji="<:get_full_perm:1529513193372913786>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_owner"
            )

            self.limit_button = discord.ui.Button(
                emoji="<:set_limit:1529510629898063934>",
                style=discord.ButtonStyle.secondary,
                custom_id="private_limit"
            )

            self.build()

        except Exception:
            traceback.print_exc()

    # =====================================================
    # Файлы
    # =====================================================

    def get_files(self):
        return [
            discord.File(
                BANNER,
                filename="private_room_banner.png"
            )
        ]

    # =====================================================
    # Построение
    # =====================================================

    def build(self):

        try:

            self.clear_items()

            container = discord.ui.Container()

            container.add_item(
                discord.ui.TextDisplay(
                    "### Управление приватной комнатой\n"
                    "> Жми следующие кнопки, чтобы настроить свою комнату.\n\n"

                    "<:set_limit:1529510629898063934> — Установить лимит                                          "
                    "<:rename:1529513201471852614> — Сменить название\n"

                    "<:lock_room:1529513198213140533> — Закрыть комнату                                            "
                    "<:get_full_perm:1529513193372913786> — Передать владельца\n"

                    "<:unlock_room:1529513204454002899> — Открыть комнату                                            "
                    "<:kick:1529513196472504320> — Выгнать из комнаты\n"

                    "<:get_perm:1529513195041984642> — Выдать доступ                                                "
                    "<:mute:1529513199903445022> — Забрать право говорить\n"

                    "<:take_perm:1529513203086659594> — Забрать доступ                                               "
                    "<:unmute:1529513206144307260> — Вернуть право говорить"
                )
            )

            container.add_item(
                discord.ui.MediaGallery(
                    discord.MediaGalleryItem(
                        media="attachment://private_room_banner.png"
                    )
                )
            )

            container.add_item(
                discord.ui.Separator()
            )

            container.add_item(
                discord.ui.TextDisplay(
                    "Использовать их можно только когда у тебя есть приватный канал"
                )
            )

            row = discord.ui.ActionRow()

            row.add_item(self.limit_button)
            row.add_item(self.lock_button)
            row.add_item(self.unlock_button)
            row.add_item(self.get_perm_button)
            row.add_item(self.take_perm_button)

            container.add_item(row)

            row = discord.ui.ActionRow()

            row.add_item(self.rename_button)
            row.add_item(self.owner_button)
            row.add_item(self.kick_button)
            row.add_item(self.mute_button)
            row.add_item(self.unmute_button)

            container.add_item(row)

            self.add_item(container)

            ####################################################
            # CALLBACKS
            ####################################################

            self.get_perm_button.callback = get_perm_callback
            self.kick_button.callback = kick_callback
            self.limit_button.callback = limit_callback
            self.lock_button.callback = lock_callback
            self.mute_button.callback = mute_callback
            self.owner_button.callback = owner_callback
            self.rename_button.callback = rename_callback
            self.take_perm_button.callback = take_perm_callback
            self.unlock_button.callback = unlock_callback
            self.unmute_button.callback = unmute_callback
            
        except Exception:
            traceback.print_exc()
