import discord

import os

from dotenv import load_dotenv


load_dotenv()

# =====================================================
# TOKEN
# =====================================================

TOKEN = os.getenv("TOKEN")


# =====================================================
# INTENTS
# =====================================================

intents = discord.Intents.default()

intents.guilds = True
intents.members = True

# =====================================================
# CHANNEL
# =====================================================


guild_id = 1061733038389743637 #4rain

category_id = 1562497671741317232 #Private room

MANAGE_TEXT_CHAT_ID = 1562508110684225678 #чат управления

PRIVATE_CATEGORY_ID = 1562497671741317232 # Категория 

UNVERIFY_ROLE_ID = 1562509099692728331

PRIVATE_ROOM_VIEW_ONLY_ROLE_ID = 1562509109767700672

CREATE_PRIVATE_ROOM_ID_CHANNEL = 1562508470345928747 #Создать
