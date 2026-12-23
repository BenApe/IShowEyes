import discord

from discord.ui import View, DesignerModal, TextDisplay, InputText, Button, Label
from discord.ext import bridge
from config import Config

class ConfigView(View):
    def __init__(self, config: Config, ctx: bridge.BridgeContext):
        super().__init__()
        self.config = config
        self.ctx = ctx

        self.server = config.server
        self.bot = config.bot

    async def update_embed(self, updated_config: Config = None, interaction: discord.Interaction = None):
        self.config = updated_config if updated_config != None else self.config

        self.clear_items()

        length_btn = Button(label="Set Sentence Length", style=discord.ButtonStyle.blurple)
        length_btn.callback = self.length_callback
        self.add_item(length_btn)

        variance_btn = Button(label="Set Sentence variation", style=discord.ButtonStyle.blurple)
        variance_btn.callback = self.variance_callback
        self.add_item(variance_btn)

        response_btn = Button(label="Set Response Chance", style=discord.ButtonStyle.blurple)
        response_btn.callback = self.response_callback
        self.add_item(response_btn)

        learn_btn = Button(label="Set Learn Chance", style=discord.ButtonStyle.blurple)
        learn_btn.callback = self.learn_callback
        self.add_item(learn_btn)

        embed = self.config.to_embed("Edit IShowEyes Config", f"Update IShowEyes's settings for {self.server.name}.")

        if interaction:
            await self.ctx.edit(embed=embed, view=self)

        else:
            return embed

    async def length_callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.manage_guild:
            return await interaction.response.send_message("This action requires the following permission: `manage_guild`", ephemeral=True)

        modal = ConfigModal(
            title="Edit IShowEyes's Sentence Length",
            view=self,
            config=self.config,
            name="Sentence Length",
            val_name="sentence_length",
            desc="The average maximum message length. Minimum value is 2.",
            input_type="int"
        )

        await interaction.response.send_modal(modal)

    async def variance_callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.manage_guild:
            return await interaction.response.send_message("This action requires the following permission: `manage_guild`", ephemeral=True)
        
        modal = ConfigModal(
            title="Edit IShowEyes's Sentence Length Variation",
            view=self,
            config=self.config,
            name="Sentence Variation",
            val_name="sentence_variation",
            desc="The amount of variation in the maximum length of messages sent by IShowEyes.",
            input_type="int"
        )
        
        await interaction.response.send_modal(modal)

    async def response_callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.manage_guild:
            return await interaction.response.send_message("This action requires the following permission: `manage_guild`", ephemeral=True)
        
        modal = ConfigModal(
            title="Edit IShowEyes's Response Chance",
            view=self,
            config=self.config,
            name="Response Chance",
            val_name="response_chance",
            desc="The chance that IShowEyes will respond to a message, from 0 to 1.\n1: Responds to all messages, 0: Responds to no messages.",
            input_type="float"
        )
        
        await interaction.response.send_modal(modal)
    
    async def learn_callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.manage_guild:
            return await interaction.response.send_message("This action requires the following permission: `manage_guild`", ephemeral=True)
    
        modal = ConfigModal(
            title="Edit IShowEyes's Learn Chance",
            view=self,
            config=self.config,
            name="Learn Chance",
            val_name="learn_chance",
            desc="The chance that IShowEyes will learn from a message without replying, from 0 to 1.\n1: Learns from all messages, 0: Learns from no messages.",
            input_type="float"
        )
    
        await interaction.response.send_modal(modal)

class ConfigModal(DesignerModal):
    def __init__(self, title: str, view: ConfigView, config: Config, name: str, val_name: str, desc: str, input_type: str):
        super().__init__(title=title)
        self.view = view
        self.config = config
        self.name = name
        self.val_name = val_name
        self.desc = desc
        self.input_type = input_type

        self.prev = self.config.config.get(val_name)


        self.new_val = InputText(
            value=f"{self.prev}",
            style=discord.InputTextStyle.short,
            required=True
        )

        self.new_val_label = Label(
            label=self.name,
            item=self.new_val
        )

        self.add_item(self.new_val_label)

        self.note = TextDisplay(
            self.desc
        )
        self.add_item(self.note)

    async def callback(self, interaction: discord.Interaction):
        value = None
        try:
            if self.input_type == "int":
                value = int(str(self.new_val.value))

            elif self.input_type == "float":
                value = float(str(self.new_val.value))

            else:
                return 
            
            self.config.config.update({self.val_name: value})
            self.config.from_dict()
            self.config.save_config()

            await self.view.update_embed(self.config, interaction)
            await interaction.response.send_message(f"Updated {self.name} to new value `{value}` (was `{self.prev}`).", ephemeral=True, delete_after=10)

        except Exception as e:
            return await interaction.response.send_message(f"Error saving config: {e}", ephemeral=True, delete_after=10)