import os
from typing import Optional

import nextcord
from colorama import Fore, init
from dotenv import load_dotenv
from nextcord.ext import commands

init(autoreset=True)
load_dotenv()


class Config:
    """Central configuration loaded from environment variables."""

    TOKEN: str = os.getenv("DISCORD_TOKEN", "")
    PREFIX: str = os.getenv("COMMAND_PREFIX", "!")
    GUILD_ID: Optional[int] = (
        int(os.getenv("GUILD_ID")) if os.getenv("GUILD_ID") else None
    )

    # Ticket system
    SUPPORT_ROLE_ID: int = int(os.getenv("SUPPORT_ROLE_ID", "0"))
    TICKET_CATEGORY_NAME: str = os.getenv("TICKET_CATEGORY_NAME", "Tickets")
    TICKET_BANNER_URL: str = os.getenv("TICKET_BANNER_URL", "")

    # Verification system
    VERIFIED_ROLE_ID: int = int(os.getenv("VERIFIED_ROLE_ID", "0"))
    RULES_BANNER_URL: str = os.getenv("RULES_BANNER_URL", "")

    # Channels
    SUGGESTIONS_CHANNEL_ID: int = int(os.getenv("SUGGESTIONS_CHANNEL_ID", "0"))
    WELCOME_CHANNEL_ID: int = int(os.getenv("WELCOME_CHANNEL_ID", "0"))
    JOIN_ROLE_ID: int = int(os.getenv("JOIN_ROLE_ID", "0"))
    BOOST_CHANNEL_ID: int = int(os.getenv("BOOST_CHANNEL_ID", "0"))
    MOD_LOG_CHANNEL_ID: int = int(os.getenv("MOD_LOG_CHANNEL_ID", "0"))
    TICKET_LOG_CHANNEL_ID: int = int(os.getenv("TICKET_LOG_CHANNEL_ID", "0"))

    # Branding
    SERVER_NAME: str = os.getenv("SERVER_NAME", "Community")
    ACTIVITY_NAME: str = os.getenv("ACTIVITY_NAME", "the server")
    HELP_BANNER_URL: str = os.getenv("HELP_BANNER_URL", "")
    BOOST_BANNER_URL: str = os.getenv("BOOST_BANNER_URL", "")
    WELCOME_BANNER_URL: str = os.getenv("WELCOME_BANNER_URL", "")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def log_ticket_close(
    guild: nextcord.Guild, channel_name: str, closer: nextcord.abc.User
) -> None:
    """Send a ticket closure log entry to the configured ticket log channel."""
    if not Config.TICKET_LOG_CHANNEL_ID:
        return

    log_channel = guild.get_channel(Config.TICKET_LOG_CHANNEL_ID)
    if isinstance(log_channel, nextcord.TextChannel):
        embed = nextcord.Embed(
            title="Ticket Closed",
            description=f"**#{channel_name}** was closed by {closer.mention}.",
            color=nextcord.Color.red(),
        )
        await log_channel.send(embed=embed)


def parse_member_id(raw_id: str) -> Optional[int]:
    """Safely parse a string into a Discord user ID integer."""
    try:
        user_id = int(raw_id.strip())
        return user_id if user_id > 0 else None
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Ticket Modals & Views
# ---------------------------------------------------------------------------

class AddUserModal(nextcord.ui.Modal):
    def __init__(self, channel: nextcord.TextChannel):
        super().__init__(title="Add User to Ticket", timeout=300)
        self.channel = channel
        self.user_id_input = nextcord.ui.TextInput(
            label="User ID",
            min_length=15,
            max_length=25,
            required=True,
            placeholder="Enter the Discord user ID (numbers only)",
        )
        self.add_item(self.user_id_input)

    async def callback(self, interaction: nextcord.Interaction) -> None:
        if interaction.guild is None:
            return

        user_id = parse_member_id(self.user_id_input.value)
        if user_id is None:
            await interaction.response.send_message(
                "Please enter a valid numeric Discord user ID.",
                ephemeral=True,
            )
            return

        member = interaction.guild.get_member(user_id)
        if member is None:
            await interaction.response.send_message(
                "User not found in this server. Please check the ID.",
                ephemeral=True,
            )
            return

        overwrite = self.channel.overwrites_for(member)
        overwrite.view_channel = True
        overwrite.send_messages = True
        overwrite.read_message_history = True
        await self.channel.set_permissions(member, overwrite=overwrite)

        await interaction.response.send_message(
            f"{member.mention} has been added to this ticket."
        )


class RemoveUserModal(nextcord.ui.Modal):
    def __init__(self, channel: nextcord.TextChannel):
        super().__init__(title="Remove User from Ticket", timeout=300)
        self.channel = channel
        self.user_id_input = nextcord.ui.TextInput(
            label="User ID",
            min_length=15,
            max_length=25,
            required=True,
            placeholder="Enter the Discord user ID (numbers only)",
        )
        self.add_item(self.user_id_input)

    async def callback(self, interaction: nextcord.Interaction) -> None:
        if interaction.guild is None:
            return

        user_id = parse_member_id(self.user_id_input.value)
        if user_id is None:
            await interaction.response.send_message(
                "Please enter a valid numeric Discord user ID.",
                ephemeral=True,
            )
            return

        member = interaction.guild.get_member(user_id)
        if member is None:
            await interaction.response.send_message(
                "User not found in this server. Please check the ID.",
                ephemeral=True,
            )
            return

        overwrite = self.channel.overwrites_for(member)
        overwrite.view_channel = False
        await self.channel.set_permissions(member, overwrite=overwrite)

        await interaction.response.send_message(
            f"{member.mention} has been removed from this ticket."
        )


class TicketSettingsView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Add User",
        style=nextcord.ButtonStyle.green,
        custom_id="ticket_settings:add_user",
    )
    async def add_user(
        self, button: nextcord.ui.Button, interaction: nextcord.Interaction
    ) -> None:
        if isinstance(interaction.channel, nextcord.TextChannel):
            await interaction.response.send_modal(AddUserModal(interaction.channel))

    @nextcord.ui.button(
        label="Remove User",
        style=nextcord.ButtonStyle.gray,
        custom_id="ticket_settings:remove_user",
    )
    async def remove_user(
        self, button: nextcord.ui.Button, interaction: nextcord.Interaction
    ) -> None:
        if isinstance(interaction.channel, nextcord.TextChannel):
            await interaction.response.send_modal(RemoveUserModal(interaction.channel))

    @nextcord.ui.button(
        label="Close Ticket",
        style=nextcord.ButtonStyle.red,
        custom_id="ticket_settings:close_ticket",
    )
    async def close_ticket(
        self, button: nextcord.ui.Button, interaction: nextcord.Interaction
    ) -> None:
        guild = interaction.guild
        channel = interaction.channel
        closer = interaction.user

        if guild is None or not isinstance(channel, nextcord.TextChannel):
            return

        channel_name = channel.name
        await interaction.response.send_message("Closing ticket...", ephemeral=True)
        await channel.delete(reason=f"Ticket closed by {closer}")

        try:
            await closer.send(
                f"Your **{Config.SERVER_NAME}** ticket (`#{channel_name}`) has been closed."
            )
        except nextcord.Forbidden:
            pass

        await log_ticket_close(guild, channel_name, closer)


class CreateTicketView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Create Ticket",
        style=nextcord.ButtonStyle.blurple,
        custom_id="create_ticket:open",
    )
    async def create_ticket(
        self, button: nextcord.ui.Button, interaction: nextcord.Interaction
    ) -> None:
        guild = interaction.guild
        if guild is None or not isinstance(interaction.user, nextcord.Member):
            return

        await interaction.response.send_message(
            "Creating your ticket...", ephemeral=True
        )

        overwrites: dict[nextcord.abc.Snowflake, nextcord.PermissionOverwrite] = {
            guild.default_role: nextcord.PermissionOverwrite(view_channel=False),
            interaction.user: nextcord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True,
            ),
        }

        if Config.SUPPORT_ROLE_ID:
            support_role = guild.get_role(Config.SUPPORT_ROLE_ID)
            if support_role:
                overwrites[support_role] = nextcord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                )

        category = nextcord.utils.get(
            guild.categories, name=Config.TICKET_CATEGORY_NAME
        )

        safe_username = interaction.user.name.lower().replace(" ", "-")
        channel = await guild.create_text_channel(
            name=f"ticket-{safe_username}",
            overwrites=overwrites,
            category=category,
        )

        await interaction.edit_original_message(
            content=f"Ticket created! {channel.mention}"
        )

        embed = nextcord.Embed(
            title="Ticket Opened",
            description=(
                "Please be patient and avoid pinging staff members unless necessary. "
                "Our team will assist you shortly. Use the buttons below to manage this ticket."
            ),
            color=nextcord.Color.blue(),
        )
        embed.set_author(name=f"{Config.SERVER_NAME} | Support System")
        embed.set_footer(text=f"Your {Config.SERVER_NAME} Team")

        await channel.send(embed=embed, view=TicketSettingsView())


# ---------------------------------------------------------------------------
# Verification View
# ---------------------------------------------------------------------------

class VerifyView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Verify / Toggle Role",
        style=nextcord.ButtonStyle.green,
        custom_id="verify:toggle_role",
    )
    async def verify(
        self, button: nextcord.ui.Button, interaction: nextcord.Interaction
    ) -> None:
        guild = interaction.guild
        member = interaction.user

        if guild is None or not isinstance(member, nextcord.Member):
            return

        role = guild.get_role(Config.VERIFIED_ROLE_ID)
        if role is None:
            embed = nextcord.Embed(
                description="Verification role is not configured or could not be found.",
                color=nextcord.Color.yellow(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        if role in member.roles:
            await member.remove_roles(role, reason="User toggled verification role")
            embed = nextcord.Embed(
                description=f"Removed the **{role.name}** role.",
                color=nextcord.Color.red(),
            )
        else:
            await member.add_roles(role, reason="User verified")
            embed = nextcord.Embed(
                description=f"You have been granted the **{role.name}** role.",
                color=nextcord.Color.green(),
            )

        await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------------------------------------------------------------------------
# Bot Setup & Commands
# ---------------------------------------------------------------------------

class DiscordBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.persistent_views_registered = False

    async def on_ready(self) -> None:
        if not self.persistent_views_registered:
            self.add_view(CreateTicketView())
            self.add_view(TicketSettingsView())
            self.add_view(VerifyView())
            self.persistent_views_registered = True
            print(Fore.CYAN + "Registered persistent views.")

        await self.change_presence(
            activity=nextcord.Activity(
                type=nextcord.ActivityType.watching,
                name=Config.ACTIVITY_NAME,
            ),
            status=nextcord.Status.online,
        )
        print(
            Fore.LIGHTGREEN_EX
            + f"Bot is online | Logged in as {self.user} (ID: {self.user.id})"
        )


intents = nextcord.Intents.all()
bot = DiscordBot(command_prefix=Config.PREFIX, intents=intents)


@bot.command(name="setup_tickets")
@commands.has_permissions(manage_guild=True)
async def setup_tickets(ctx: commands.Context) -> None:
    """Post the ticket creation panel."""
    guild_name = ctx.guild.name if ctx.guild else Config.SERVER_NAME
    embed = nextcord.Embed(
        title="Support & Tickets",
        description=(
            "Open a ticket below to purchase products, ask general questions, "
            "or apply for the staff team."
        ),
        color=nextcord.Color.blue(),
    )
    embed.set_author(name=f"{guild_name} | System")
    embed.set_footer(text=f"Your {guild_name} Team")
    if Config.TICKET_BANNER_URL:
        embed.set_image(url=Config.TICKET_BANNER_URL)

    await ctx.send(embed=embed, view=CreateTicketView())


@bot.command(name="verify_setup")
@commands.has_permissions(manage_guild=True)
async def verify_setup(ctx: commands.Context) -> None:
    """Post the server rules and verification panel."""
    guild_name = ctx.guild.name if ctx.guild else Config.SERVER_NAME
    rules_text = (
        "1. Treat everyone with kindness and respect.\n"
        "2. Self-promotion or advertising external servers/services is prohibited.\n"
        "3. Do not ping server leadership unnecessarily.\n"
        "4. NSFW content is strictly prohibited.\n"
        "5. Follow instructions given by staff members.\n"
        "6. Post messages only in their designated channels.\n"
        "7. Harassment, hate speech, threats, or abusive behavior will result in punishment.\n"
        "8. Usernames and avatars must comply with all server rules.\n"
        "9. Provoking other groups/factions or posting provocative media is not allowed.\n"
        "10. By joining this server, you agree to abide by the server rules.\n"
        "11. Use the suggestions channel constructively for community improvements.\n"
        "12. Ban evasion via alternate accounts will result in a permanent ban.\n"
        "13. Users who are muted/timed out or banned forfeit support privileges.\n"
    )

    embed = nextcord.Embed(
        title="Server Rules & Verification",
        description=rules_text,
        color=nextcord.Color.blue(),
    )
    embed.set_author(name=f"{guild_name} | System")
    embed.set_footer(text=f"Your {guild_name} Team")
    if Config.RULES_BANNER_URL:
        embed.set_image(url=Config.RULES_BANNER_URL)

    await ctx.send(embed=embed, view=VerifyView())


@bot.slash_command(
    name="help",
    description="Display available staff and setup commands",
)
@commands.has_permissions(manage_messages=True)
async def help_command(interaction: nextcord.Interaction) -> None:
    guild_name = interaction.guild.name if interaction.guild else Config.SERVER_NAME
    embed = nextcord.Embed(
        title="Command List",
        description="Available administration and setup commands:",
        color=nextcord.Color.blurple(),
    )
    embed.set_author(name=f"{guild_name} | System")
    embed.set_footer(text=f"Your {guild_name} Team")
    if Config.HELP_BANNER_URL:
        embed.set_image(url=Config.HELP_BANNER_URL)

    embed.add_field(
        name="/clear <amount>",
        value="Delete a specified number of messages in the current channel.",
        inline=False,
    )
    embed.add_field(
        name=f"{Config.PREFIX}setup_tickets",
        value="Send the ticket panel in the current channel.",
        inline=False,
    )
    embed.add_field(
        name=f"{Config.PREFIX}verify_setup",
        value="Send the rules and verification panel in the current channel.",
        inline=False,
    )

    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.slash_command(
    name="clear",
    description="Delete a number of messages from the current channel",
    guild_ids=[Config.GUILD_ID] if Config.GUILD_ID else None,
)
@commands.has_permissions(manage_messages=True)
async def clear(interaction: nextcord.Interaction, amount: int) -> None:
    if amount < 1 or amount > 100:
        await interaction.response.send_message(
            "Please provide a number between 1 and 100.", ephemeral=True
        )
        return

    if not isinstance(interaction.channel, nextcord.TextChannel):
        await interaction.response.send_message(
            "This command can only be used in a text channel.", ephemeral=True
        )
        return

    deleted = await interaction.channel.purge(limit=amount)
    embed = nextcord.Embed(
        description=f"Deleted **{len(deleted)}** message(s).",
        color=nextcord.Color.green(),
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

@bot.event
async def on_message(message: nextcord.Message) -> None:
    if message.author.bot or message.guild is None:
        return

    if (
        Config.SUGGESTIONS_CHANNEL_ID
        and message.channel.id == Config.SUGGESTIONS_CHANNEL_ID
        and not message.content.startswith((Config.PREFIX, ".", "-"))
    ):
        content = message.content
        await message.delete()

        embed = nextcord.Embed(
            title="New Suggestion",
            description=content,
            color=nextcord.Color.blue(),
        )
        avatar_url = message.author.avatar.url if message.author.avatar else None
        embed.set_author(name=message.author.display_name, icon_url=avatar_url)
        embed.set_footer(text=f"Server: {message.guild.name} | #{message.channel.name}")

        suggestion_msg = await message.channel.send(embed=embed)
        await suggestion_msg.add_reaction("👍")
        await suggestion_msg.add_reaction("👎")

    await bot.process_commands(message)


@bot.event
async def on_member_join(member: nextcord.Member) -> None:
    if Config.JOIN_ROLE_ID:
        role = member.guild.get_role(Config.JOIN_ROLE_ID)
        if role:
            await member.add_roles(role, reason="Automatic join role")

    if not Config.WELCOME_CHANNEL_ID:
        return

    channel = member.guild.get_channel(Config.WELCOME_CHANNEL_ID)
    if isinstance(channel, nextcord.TextChannel):
        avatar_url = member.avatar.url if member.avatar else None
        embed = nextcord.Embed(
            color=nextcord.Color.blue(),
            description=(
                f"Welcome {member.mention} to **{Config.SERVER_NAME}**! "
                f"You are member **#{len(member.guild.members)}**."
            ),
        )
        embed.set_author(name=member.display_name, icon_url=avatar_url)
        if avatar_url:
            embed.set_thumbnail(url=avatar_url)
        if Config.WELCOME_BANNER_URL:
            embed.set_image(url=Config.WELCOME_BANNER_URL)
        embed.set_footer(text=f"Your {member.guild.name} Team")

        await channel.send(embed=embed)


@bot.event
async def on_member_update(before: nextcord.Member, after: nextcord.Member) -> None:
    # Detect new server boost
    if (
        before.premium_since is None
        and after.premium_since is not None
        and Config.BOOST_CHANNEL_ID
    ):
        boost_channel = after.guild.get_channel(Config.BOOST_CHANNEL_ID)
        if isinstance(boost_channel, nextcord.TextChannel):
            avatar_url = after.avatar.url if after.avatar else None
            embed = nextcord.Embed(
                title="New Server Boost!",
                description=(
                    f"{after.mention} just boosted **{after.guild.name}**! "
                    "Thank you for supporting the community."
                ),
                color=nextcord.Color.gold(),
            )
            embed.set_author(name=after.display_name, icon_url=avatar_url)
            if avatar_url:
                embed.set_thumbnail(url=avatar_url)
            if Config.BOOST_BANNER_URL:
                embed.set_image(url=Config.BOOST_BANNER_URL)
            embed.set_footer(text=f"Your {after.guild.name} Team")
            await boost_channel.send(embed=embed)

    # Log role changes
    if not Config.MOD_LOG_CHANNEL_ID:
        return

    log_channel = after.guild.get_channel(Config.MOD_LOG_CHANNEL_ID)
    if not isinstance(log_channel, nextcord.TextChannel):
        return

    added_roles = [role for role in after.roles if role not in before.roles]
    removed_roles = [role for role in before.roles if role not in after.roles]

    for role in added_roles:
        moderator = None
        async for entry in after.guild.audit_logs(
            action=nextcord.AuditLogAction.member_role_update, limit=5
        ):
            if entry.target == after and role in getattr(entry.after, "roles", []):
                moderator = entry.user
                break

        actor_text = moderator.mention if moderator else "a moderator"
        embed = nextcord.Embed(
            title="Role Added",
            description=f"{role.mention} was added to {after.mention} by {actor_text}.",
            color=nextcord.Color.green(),
        )
        await log_channel.send(embed=embed)

    for role in removed_roles:
        moderator = None
        async for entry in after.guild.audit_logs(
            action=nextcord.AuditLogAction.member_role_update, limit=5
        ):
            if entry.target == after and role in getattr(entry.before, "roles", []):
                moderator = entry.user
                break

        actor_text = moderator.mention if moderator else "a moderator"
        embed = nextcord.Embed(
            title="Role Removed",
            description=f"{role.mention} was removed from {after.mention} by {actor_text}.",
            color=nextcord.Color.red(),
        )
        await log_channel.send(embed=embed)


@bot.event
async def on_member_remove(member: nextcord.Member) -> None:
    if not Config.MOD_LOG_CHANNEL_ID:
        return

    log_channel = member.guild.get_channel(Config.MOD_LOG_CHANNEL_ID)
    if not isinstance(log_channel, nextcord.TextChannel):
        return

    async for entry in member.guild.audit_logs(
        action=nextcord.AuditLogAction.kick, limit=5
    ):
        if entry.target == member and (
            member.joined_at is None or entry.created_at >= member.joined_at
        ):
            moderator = entry.user.mention if entry.user else "a moderator"
            embed = nextcord.Embed(
                title="Member Kicked",
                description=f"{member.mention} (`{member}`) was kicked by {moderator}.",
                color=nextcord.Color.orange(),
            )
            await log_channel.send(embed=embed)
            break


@bot.event
async def on_member_ban(guild: nextcord.Guild, user: nextcord.abc.User) -> None:
    if not Config.MOD_LOG_CHANNEL_ID:
        return

    log_channel = guild.get_channel(Config.MOD_LOG_CHANNEL_ID)
    if not isinstance(log_channel, nextcord.TextChannel):
        return

    moderator_text = "a moderator"
    async for entry in guild.audit_logs(
        action=nextcord.AuditLogAction.ban, limit=5
    ):
        if entry.target == user and entry.user:
            moderator_text = entry.user.mention
            break

    embed = nextcord.Embed(
        title="Member Banned",
        description=f"{user.mention} (`{user}`) was banned by {moderator_text}.",
        color=nextcord.Color.red(),
    )
    await log_channel.send(embed=embed)


if __name__ == "__main__":
    if not Config.TOKEN:
        raise RuntimeError(
            "DISCORD_TOKEN is not set. Add it to your .env file before starting the bot."
        )
    bot.run(Config.TOKEN)
