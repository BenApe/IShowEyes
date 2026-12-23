import discord
import random
import asyncio

from discord.ext import commands, bridge
from discord import application_command
from markov import Markov
from markov2 import Markov2
from config import Config

class Speak(commands.Cog):
    def __init__(self, bot: commands.Bot | bridge.Bot):
        self.bot = bot

    async def send_reply(self, markov: Markov | Markov2, message: discord.Message):
        msg_content = message.clean_content
        reply = markov.generate_message(msg_content)
        await message.reply(reply, mention_author=False)

    async def ping(self, markov: Markov | Markov2, message: discord.Message, pings: list[str]):
        mentions = [m.mention for m in message.mentions]
        mentions.extend([r.mention for r in message.role_mentions])
        if any(a in mentions for a in pings):
            msg_content = message.clean_content

            async with message.channel.typing():
                markov.learn_message(msg_content)
                await asyncio.sleep(0.5)

            await self.send_reply(markov, message)

            return True

        return False

    async def talk(self, markov: Markov | Markov2, message: discord.Message, response_chance: float):
        if random.random() < response_chance:
            msg_content = message.clean_content

            async with message.channel.typing():
                markov.learn_message(msg_content)
                await asyncio.sleep(0.5)

            await self.send_reply(markov, message)

            return True
        
        return False

    async def read(self, markov: Markov | Markov2, message: discord.Message, learn_chance: float):
        if random.random() < learn_chance:
            msg_content = message.clean_content
            markov.learn_message(msg_content)

            return True

        return False

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author == self.bot.user:
            return

        #markov = Markov(message.guild.id)
        markov = Markov2(message.guild.id)
        config = Config(self.bot, message.guild)
        chnl_id = message.channel.id
        ping = False
        talk = False

        if chnl_id in config.ping_chnls:
            ping = await self.ping(markov, message, config.pings)

        if chnl_id in config.talk_chnls and not ping:
            talk = await self.talk(markov, message, config.response_chance)

        if chnl_id in config.read_chnls and not talk and not ping:
            read = await self.read(markov, message, config.learn_chance)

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