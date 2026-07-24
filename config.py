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


guild_id = 1073404318880911380 #4rain

category_id = 1529514547235524608 #Private room

MANAGE_TEXT_CHAT_ID = 1529514660737581107 #чат управления

PRIVATE_CATEGORY_ID = 1529514547235524608 # Категория 

UNVERIFY_ROLE_ID = 1508139539410063370

CREATE_PRIVATE_ROOM_ID_CHANNEL = 1529952973579620382 #Создать