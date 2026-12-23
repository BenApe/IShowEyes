import discord

from discord import SelectOption
from discord.ui import(
    TextDisplay,
    Button,
    Container,
    Separator,
    ActionRow,
    Select
)
from config import Config
from baselayoutview import BaseLayoutView

class PingSelectView(BaseLayoutView):
    def __init__(self, config: Config, user: discord.User | discord.Member, timeout: float = 500):
        super().__init__(user, timeout)
        self.config = config

        self.bot = config.bot
        self.server = config.server
        self.mentionables = self.server.roles
        self.mentionables.append(self.bot.user)

        self.ping_action_row = MentionRow()
        #self.ping_action_row.options = [SelectOption(label=mention) for mention in self.mentions]

        container = Container(
            TextDisplay(
                f"## Edit selected mentions\nIShowEyes will respond to messages that contain these mentions."
            ),
            Separator(),
            TextDisplay(
                f"**Selected Mentions:**\n{"\n".join(self.config.pings)}"
            ),
            self.ping_action_row,
            AddRemRow(),
            TextDisplay(
                "-# ⓘ Removing all mentions will prevent IShowEyes from responding to messages when pinged."
            ),
            color=discord.Color.blue()
        )
        self.add_item(container)
        self.get_item(1).options = [SelectOption(label=m.name, value=m.mention) for m in self.mentionables]

    async def update_container(self):
        self.clear_items()
        container = Container(
            TextDisplay(
                f"## Edit selected mentions\nIShowEyes will respond to messages that contain these mentions."
            ),
            Separator(),
            TextDisplay(
                f"**Selected Mentions:**\n{"\n".join(self.config.pings)}"
            ),
            self.ping_action_row,
            AddRemRow(),
            TextDisplay(
                "-# ⓘ Removing all mentions will prevent IShowEyes from responding to messages when pinged."
            ),
            color=discord.Color.blue()
        )
        self.add_item(container)

        await self._edit(view=self)

    async def toggle(self, interaction: discord.Interaction):
        await interaction.response.defer()

        if not interaction.user.guild_permissions.manage_roles:
            return await interaction.response.send_message("This action requires the following permissions: `manage_roles`", ephemeral=True)

        mention = self.ping_action_row.selected_mention
        if mention in self.config.pings:    # Remove
            self.config.rem_ping(mention)

        elif mention not in self.config.pings:  # Add
            self.config.add_ping(mention)

        await self.update_container()

'''class MentionDropdown(Select["BaseLayoutView"]):
    def __init__(self, options: list[SelectOption]):
        super().__init__(
            placeholder="Choose a mention...",
            min_values=1,
            max_values=1,
            select_type=discord.ComponentType.string_select,
            options=options
        )

    def callback(self, interaction: discord.Interaction):'''
        

class MentionRow(ActionRow["BaseLayoutView"]):
    view: "PingSelectView"
    selected_mention: str | None = None
    options: list

    @discord.ui.select(
        select_type=discord.ComponentType.mentionable_select,
        placeholder="Choose a mention...",
        min_values=1,
        max_values=1,
        id=1
    )
    async def mention_select(self, select, interaction: discord.Interaction):
        await interaction.response.defer()
        self.selected_mention = select.values[0]

class AddRemRow(ActionRow["BaseLayoutView"]):
    view: "PingSelectView"

    @discord.ui.button(label="Toggle Mention", style=discord.ButtonStyle.blurple)
    async def toggle(self, button: Button["BaseLayoutView"], interaction: discord.Interaction):
        await self.view.toggle(interaction)