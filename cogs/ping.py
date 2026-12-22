import discord

from discord.ext import bridge, commands

class Ping(commands.Cog):
    def __init__(self, bot: commands.Bot | bridge.Bot):
        self.bot = bot

    @bridge.bridge_command()
    async def ping(self, ctx: bridge.BridgeContext):
        latency = round(self.bot.latency * 1000)

        await ctx.respond(f"Pong! `{latency}`")

def setup(bot):
    bot.add_cog(Ping(bot))