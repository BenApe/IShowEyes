import discord

from discord.ext import commands, bridge
from discord import application_command
from markov import Markov

class Speak(commands.Cog):
    def __init__(self, bot: commands.Bot | bridge.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author == self.bot.user:
            return

        if self.bot.user not in message.mentions:
            return

        msg_content = message.clean_content
        markov = Markov(message.guild.id)

        markov.learn_message(msg_content)

        reply = markov.generate_message(msg_content)

        await message.reply(reply, mention_author=False)

    @commands.message_command(name="Reply")
    async def reply_msg(self, ctx, message: discord.Message):
        msg_content = message.clean_content
        markov = Markov(message.guild.id)

        markov.learn_message(msg_content)

        reply = markov.generate_message(msg_content)

        await message.reply(reply, mention_author=False)
        await ctx.respond("Sent!", ephemeral=True)

def setup(bot):
    bot.add_cog(Speak(bot))