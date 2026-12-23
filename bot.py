import discord
import dotenv
import os

from discord.ext import commands, bridge

dotenv.load_dotenv()
token = str(os.getenv("TOKEN"))

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = bridge.Bot(command_prefix="=", intents=intents)

cogs = [
    "cogs.botcommands",
    "cogs.speak",
    "cogs.settings"
]

for cog in cogs:
    bot.load_extension(cog)

@bot.event
async def on_ready():
    print("Bot ready")

bot.run(token)