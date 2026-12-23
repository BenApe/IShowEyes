import discord

from discord.ext import commands, bridge
from discord import application_command
from config import Config
from configview import ConfigView
from chnlview import ChannelSelectView
from mentionview import MentionView

class Settings(commands.Cog):
    def __init__(self, bot: commands.Bot | bridge.Bot):
        self.bot = bot

    @bridge.bridge_group(invoke_without_command=True)
    async def settings(self, ctx):
        await ctx.respond("Subcommand not found.")

    @settings.command(name="view_config", description="View this server's config")
    @commands.has_permissions(manage_channels=True)
    async def view_config(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        embed = config.to_embed("View IShowEyes's Config", desc="Look")

        if ctx.is_app:
            await ctx.respond(embed=embed)
        
        else:
            await ctx.respond(embed=embed,mention_author=False)

    @settings.command(name="edit_config", description="Edit this server's config")
    @commands.has_permissions(manage_channels=True)
    async def edit_config(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        view = ConfigView(config, ctx)
        embed = await view.update_embed()

        if ctx.is_app:
            await ctx.respond(embed=embed, view=view)

        else:
            await ctx.respond(embed=embed, view=view, mention_author=False)

    @settings.command(name="read_channels", description="Edit readable channels")
    @commands.has_permissions(manage_channels=True)
    async def read_channels(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        view = ChannelSelectView(
            config=config,
            val_name="read_chnls",
            title="readable channels",
            desc="IShowEyes will learn from messages sent in these channels.",
            user=ctx.user
        )
        await ctx.respond(view=view)

    @settings.command(name="talk_channels", description="Edit talkable channels")
    @commands.has_permissions(manage_channels=True)
    async def talk_channels(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        view = ChannelSelectView(
            config=config,
            val_name="talk_chnls",
            title="talkable channels",
            desc="IShowEyes will respond to messages in these channels without needing to be pinged.",
            user=ctx.user
        )
        await ctx.respond(view=view)
    
    @settings.command(name="ping_channels", description="Edit pingable channels")
    @commands.has_permissions(manage_channels=True)
    async def ping_channels(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        view = ChannelSelectView(
            config=config,
            val_name="ping_chnls",
            title="readable channels",
            desc="IShowEyes will respond to messages in these channels if he is pinged.",
            user=ctx.user
        )
        await ctx.respond(view=view)

    @settings.command(name="mentions", description="Edit mentions")
    @commands.has_permissions(manage_roles=True)
    async def mentions(self, ctx: bridge.BridgeContext):
        config = Config(self.bot, ctx.guild)
        view = MentionView(config, ctx)
        embed = await view.update_embed()
        await ctx.respond(embed=embed, view=view)

def setup(bot):
    bot.add_cog(Settings(bot))