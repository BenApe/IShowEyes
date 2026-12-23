import discord
import os

from discord.ext import commands, bridge
from discord import Embed
from utils import loadjson, savejson

DEFAULT_CONFIG = {
    "talk_chnls": [],
    "ping_chnls": [],
    "read_chnls": [],
    "pings": [],
    "sentence_length": 16,
    "sentence_variation": 5,
    "response_chance": 0.33,
    "learn_chance": 0.25
}

def verify_config(config: dict):
    for item in DEFAULT_CONFIG:
        if item not in config:
            config.update({item: DEFAULT_CONFIG.get(item)})

    return config

class Config():
    def __init__(self, bot: commands.Bot | bridge.Bot, server: discord.Guild):
        self.bot = bot
        self.server = server

        self.bot_member = self.server.get_member(self.bot.user.id)

        self.config = self.load_config()
        self.talk_chnls: list[int] = self.config["talk_chnls"]
        self.ping_chnls: list[int] = self.config["ping_chnls"]
        self.read_chnls: list[int] = self.config["read_chnls"]
        self.pings: list[str] = self.config["pings"]
        self.sentence_length: int = self.config["sentence_length"]
        self.sentence_variation: int = self.config["sentence_variation"]
        self.response_chance: int = self.config["response_chance"]
        self.learn_chance: int = self.config["learn_chance"]

    def update_config(self):
        self.config = {
            "talk_chnls": self.talk_chnls,
            "ping_chnls": self.ping_chnls,
            "read_chnls": self.read_chnls,
            "pings": self.pings,
            "sentence_length": self.sentence_length,
            "sentence_variation": self.sentence_variation,
            "response_chance": self.response_chance,
            "learn_chance": self.learn_chance
        }

        return self.config

    def load_config(self):
        files = list(map(lambda x: x[:-5], os.listdir("server_config")))
        config = DEFAULT_CONFIG

        if f"{self.server.id}" in files:
            config = loadjson(f"server_config/{self.server.id}")

        else:
            config = self.from_default()

        return verify_config(config)

    def save_config(self):
        self.update_config()
        savejson(f"server_config/{self.server.id}", self.config)

    def check_chnl_permissions(self, chnl: discord.TextChannel | discord.Thread, chnl_type: str):
        """
        ***chnl_type:*** The channel type ('read', 'ping', 'talk')
        """
        permissions = chnl.permissions_for(self.bot_member)

        if chnl_type in ["ping", "talk"]:
            return permissions.send_messages and permissions.read_message_history and permissions.read_messages

        return permissions.read_messages and permissions.read_message_history

    def from_default(self):
        channels = self.server.text_channels
        self.ping_chnls = DEFAULT_CONFIG["ping_chnls"]
        self.read_chnls = DEFAULT_CONFIG["read_chnls"]
        self.talk_chnls = DEFAULT_CONFIG["talk_chnls"]
        self.pings = DEFAULT_CONFIG["pings"]
        self.sentence_length = DEFAULT_CONFIG["sentence_length"]
        self.sentence_variation = DEFAULT_CONFIG["sentence_variation"]
        self.response_chance = DEFAULT_CONFIG["response_chance"]
        self.learn_chance = DEFAULT_CONFIG["learn_chance"]

        for chnl in channels:
            if self.check_chnl_permissions(chnl, "ping"):
                self.ping_chnls.append(chnl.id)

        self.pings.append(self.bot.user.mention)

        self.save_config()
        return self.config

    def from_dict(self):
        self.talk_chnls: list[int] = self.config["talk_chnls"]
        self.ping_chnls: list[int] = self.config["ping_chnls"]
        self.read_chnls: list[int] = self.config["read_chnls"]
        self.pings: list[str] = self.config["pings"]
        self.sentence_length: int = self.config["sentence_length"]
        self.sentence_variation: int = self.config["sentence_variation"]
        self.response_chance: int = self.config["response_chance"]
        self.learn_chance: int = self.config["learn_chance"]

    def update_read_chnls(self):
        default = [chnl.id for chnl in self.server.text_channels if self.check_chnl_permissions(chnl, "read")]

        if len(self.read_chnls) != 0:
            self.read_chnls = [chnl for chnl in self.read_chnls if chnl in default]

        self.update_config()

        return self.read_chnls

    def update_talk_chnls(self):
        default = [chnl.id for chnl in self.server.text_channels if self.check_chnl_permissions(chnl, "talk")]

        if len(self.talk_chnls) != 0:
            self.talk_chnls = [chnl for chnl in self.talk_chnls if chnl in default]

        self.update_config()

        return self.talk_chnls

    def update_ping_chnls(self):
        default = [chnl.id for chnl in self.server.text_channels if self.check_chnl_permissions(chnl, "ping")]

        if len(self.ping_chnls) == 0:
            self.ping_chnls = default

        else:
            self.ping_chnls = [chnl for chnl in self.ping_chnls if chnl in default]

        self.update_config()

        return self.ping_chnls

    def update_chnls(self):
        self.from_dict()
        self.update_ping_chnls()
        self.update_read_chnls()
        self.update_talk_chnls()
        self.save_config()

        return self.config

    def get_chnl_list(self, chnl_type: str):
        """
        ***chnl_type:*** The channel type ('read', 'ping', 'talk')
        """
        self.update_chnls()
        self.update_config()
        return self.config[chnl_type]

    def set_chnl_list(self, chnl_type: str, chnl_list: list):
        """
        ***chnl_type:*** The channel type ('read', 'ping', 'talk')
        """
        self.config[chnl_type] = chnl_list
        self.update_chnls()
        self.save_config()

    def add_chnl(self, chnl_type: str, chnl_id: int):
        """
        ***chnl_type:*** The channel type ('read', 'ping', 'talk')
        """
        chnl_list: list[int] = self.config[chnl_type]
        if chnl_id in chnl_list:
            return chnl_list

        chnl_list.append(chnl_id)
        self.set_chnl_list(chnl_type, chnl_list)
        return chnl_list

    def rem_chnl(self, chnl_type: str, chnl_id: int):
        """
        ***chnl_type:*** The channel type ('read', 'ping', 'talk')
        """
        chnl_list: list[int] = self.config[chnl_type]
        if chnl_id not in chnl_list:
            return chnl_list

        chnl_list.remove(chnl_id)
        self.set_chnl_list(chnl_type, chnl_list)
        return chnl_list

    def set_ping_list(self, ping_list: list[str]):
        self.pings = ping_list
        self.save_config()

    def add_ping(self, mention: str):
        if mention in self.pings:
            return self.pings

        self.pings.append(mention)
        self.save_config()
        return self.pings

    def rem_ping(self, mention: str):
        if mention not in self.pings:
            return self.pings

        self.pings.remove(mention)
        self.save_config()
        return self.pings

    def set_sentence_length(self, length: int):
        """
        Minimum length is 2.
        """
        self.sentence_length = max(2, length)
        self.save_config()

    def set_sentence_variation(self, variation: int):
        self.sentence_variation = max(-variation, variation)
        self.save_config()

    def set_response_chance(self, amount: float):
        amount = min(max(amount, 0.0), 1.0)
        self.response_chance = amount
        self.save_config()

    def set_learn_chance(self, amount: float):
        amount = min(max(amount, 0.0), 1.0)
        self.learn_chance = amount
        self.save_config()

    def to_embed(self, title: str, desc: str):
        length_list = [
            "The average maximum message length.",
            "Minimum of 2.",
            f"`{self.sentence_length}`"
        ]

        variation_list = [
            "The amount of variation in the maximum sentence length.",
            "Is always a positive number.",
            f"`{self.sentence_variation}`"
        ]

        response_list = [
            "The chance that IShowEyes will respond to a message, from 0 to 1.",
            "1: Responds to all messages, 0: Responds to no messages",
            f"`{self.response_chance}`"
        ]

        learn_list = [
            "The chance that IShowEyes will learn from a message, from 0 to 1.",
            "1: Learns from all messages, 0: Learns from no messages",
            f"`{self.learn_chance}`"
        ]

        embed = Embed(
            title=title,
            description=desc,
            color=0x1C95C2
        )

        embed.set_author(
            name="IShowEyes",
            icon_url=self.bot.user.avatar.url
        )

        embed.add_field(
            name="Sentence Length",
            value="\n".join(length_list),
            inline=True
        )

        embed.add_field(
            name="Sentence Variation",
            value="\n".join(variation_list),
            inline=True
        )

        embed.add_field(
            name="Response Chance",
            value="\n".join(response_list),
            inline=True
        )

        embed.add_field(
            name="Learn Chance",
            value="\n".join(learn_list),
            inline=True
        )

        return embed