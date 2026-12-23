import discord

from discord.ui import(
    TextDisplay,
    Button,
    Container,
    Separator,
    ActionRow
)
from config import Config
from baselayoutview import BaseLayoutView

class ChannelSelectView(BaseLayoutView):
    def __init__(self, config: Config, val_name: str, title: str, desc: str, user: discord.User | discord.Member, timeout: float = 500):
        super().__init__(user, timeout)
        self.config = config
        self.val_name = val_name
        self.title = title
        self.desc = desc

        self.bot = self.config.bot
        self.server = self.config.server
        self.chnls = self.server.text_channels
        self.chnls.extend(self.server.threads)
        self.all_chnls = list(filter(self.valid_channel, self.chnls))
        self.selected = list(map(lambda x: self.server.get_channel_or_thread(x).mention, self.config.get_chnl_list(self.val_name)))

        self.chnl_action_row = ChannelDropdown()

        container = Container(
            TextDisplay(
                f"## Edit selected {self.title}\n{self.desc}"
            ),
            Separator(),
            TextDisplay(
                f"**Selected Channels:**\n{"\n".join(self.selected)}"
            ),
            self.chnl_action_row,
            AddRemRow(),
            TextDisplay(
                "-# ⓘ IShowEyes won't add channels if he doesn't have the correct permissions in them."
            ),
            color=discord.Color.brand_red()
        )
        self.add_item(container)

    async def update_container(self):
        self.clear_items()
        container = Container(
            TextDisplay(
                f"## Edit selected {self.title}\n{self.desc}"
            ),
            Separator(),
            TextDisplay(
                f"**Selected Channels:**\n{"\n".join(self.selected)}"
            ),
            self.chnl_action_row,
            AddRemRow(),
            TextDisplay(
                "-# ⓘ IShowEyes won't add channels if he doesn't have the correct permissions in them."
            ),
            color=discord.Color.brand_red()
        )
        self.add_item(container)

        await self._edit(view=self)

    def valid_channel(self, channel: discord.TextChannel | discord.Thread):
        if self.config.check_chnl_permissions(channel, self.val_name):
            return channel

    async def toggle(self, interaction: discord.Interaction):
        await interaction.response.defer()

        if not interaction.user.guild_permissions.manage_channels:
            return await interaction.response.send_message("This action requires the following permissions: `manage_channels`", ephemeral=True)

        channel = self.chnl_action_row.selected_channel
        
        vals: list = self.config.get_chnl_list(self.val_name)
        if channel.id in vals:
            await self.remove(channel, vals)

        elif channel.id in list(map(lambda x: x.id, self.all_chnls)):
            await self.add(channel, vals)

    async def add(self, channel: discord.TextChannel | discord.Thread, vals: list):
        if channel.id not in vals:
            self.config.add_chnl(self.val_name, channel.id)
            self.config.from_dict()
            self.config.save_config()
            self.selected = list(map(lambda x: self.server.get_channel_or_thread(x).mention, self.config.get_chnl_list(self.val_name)))
        
        await self.update_container()

    async def remove(self, channel: discord.TextChannel | discord.Thread, vals: list):
        if channel.id in vals:
            self.config.rem_chnl(self.val_name, channel.id)
            self.config.from_dict()
            self.config.save_config()
            self.selected = list(map(lambda x: self.server.get_channel_or_thread(x).mention, self.config.get_chnl_list(self.val_name)))
        
        await self.update_container()

class ChannelDropdown(ActionRow["BaseLayoutView"]):
    view: "ChannelSelectView"
    selected_channel: discord.TextChannel | discord.Thread | None = None

    @discord.ui.select(
        select_type=discord.ComponentType.channel_select,
        channel_types=[discord.ChannelType.text, discord.ChannelType.public_thread, discord.ChannelType.private_thread],
        placeholder="Choose a channel...",
        min_values=1,
        max_values=1
    )
    async def chnl_select(self, select, interaction: discord.Interaction):  #: ChannelSelect["BaseLayoutView"]
        await interaction.response.defer()
        self.selected_channel = select.values[0]

class AddRemRow(ActionRow["BaseLayoutView"]):
    view: "ChannelSelectView"

    @discord.ui.button(label="Toggle Channel", style=discord.ButtonStyle.blurple)
    async def toggle(self, button: Button["BaseLayoutView"], interaction: discord.Interaction):
        await self.view.toggle(interaction)