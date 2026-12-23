import discord

from discord import RadioGroupOption
from discord.ui import View, DesignerModal, TextDisplay, InputText, Button, Label, RadioGroup
from discord.ext import bridge
from config import Config

class MentionView(View):
    def __init__(self, config: Config, ctx: bridge.BridgeContext):
        super().__init__()
        self.config = config
        self.ctx = ctx

        self.server = config.server
        self.bot = config.bot

    async def update_embed(self, updated_config: Config = None, interaction: discord.Interaction = None):
        self.config = updated_config if updated_config != None else self.config

        self.clear_items()

        edit_btn = Button(label="Edit Mentions", style=discord.ButtonStyle.green)
        edit_btn.callback = self.edit_callback
        self.add_item(edit_btn)

        mentions = self.config.pings
        desc = "\n".join(mentions)

        embed = discord.Embed(
            description=desc,
            color=0x1C95C2
        )

        embed.set_author(
            name="Edit Mentions",
            icon_url=self.bot.user.avatar.url
        )

        embed.set_footer(
            text="IShowEyes will respond to messages that contain these mentions."
        )

        if interaction:
            await self.ctx.edit(embed=embed, view=self)

        else:
            return embed

    async def edit_mention(self, id: int, add: bool, interaction: discord.Interaction):
        member = self.server.get_member(id)
        role = self.server.get_role(id)
        mention = None

        if member != None:
            mention = member.mention

        elif role != None:
            mention = role.mention

        else:
            return await interaction.response.send_message(f"Error: Unknown member or role ID: `{id}`.", ephemeral=True, delete_after=10)

        if add:
            self.config.add_ping(mention)
            await interaction.response.send_message(f"Added {mention} to mentions.", ephemeral=True, delete_after=10)

        else:
            self.config.rem_ping(mention)
            await interaction.response.send_message(f"Removed {mention} from mentions.", ephemeral=True, delete_after=10)

        await self.update_embed(self.config, interaction)

    async def edit_callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.manage_roles:
            return await interaction.response.send_message("This action requires the following permission: `manage_roles`", ephemeral=True)

        modal = MentionModal(self)
        await interaction.response.send_modal(modal)

class MentionModal(DesignerModal):
    def __init__(self, view: MentionView):
        super().__init__(title="Edit Mentions")
        self.view = view

        self.new_val = InputText(
            placeholder="Enter a role or user ID...",
            style=discord.InputTextStyle.short,
            required=True
        )

        self.new_val_label = Label(
            label="Role/User ID:",
            item=self.new_val
        )

        self.add_item(self.new_val_label)

        self.radio_group = RadioGroup(
            options=[
                RadioGroupOption(label="Add"),
                RadioGroupOption(label="Remove")
            ],
            required=True
        )

        self.radio_group_label = Label(
            label="Add or Remove Mention?",
            item=self.radio_group
        )

        self.add_item(self.radio_group_label)

    async def callback(self, interaction: discord.Interaction):
        try:
            val = int(str(self.new_val.value))
            add = self.radio_group.value == "Add"
            await self.view.edit_mention(val, add, interaction)

        except Exception as e:
            return await interaction.response.send_message(f"Error adding mentionable id: {e}", ephemeral=True, delete_after=10)