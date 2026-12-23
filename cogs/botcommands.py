import discord

from discord.ext import bridge, commands
from markov import Markov

class BotCommands(commands.Cog):
    def __init__(self, bot: commands.Bot | bridge.Bot):
        self.bot = bot

    @bridge.bridge_command()
    async def ping(self, ctx: bridge.BridgeContext):
        latency = round(self.bot.latency * 1000)

        if ctx.is_app:
            await ctx.respond(f"Pong! `{latency}ms`")
        else:
            await ctx.respond(f"Pong! `{latency}ms`", mention_author=False)

    @bridge.bridge_command()
    async def stats(self, ctx: bridge.BridgeContext):
        markov = Markov(ctx.guild.id)

        if ctx.is_app:
            await ctx.respond(markov.get_stats())
        else:
            await ctx.respond(markov.get_stats(), mention_author=False)

def setup(bot):
    bot.add_cog(BotCommands(bot))