import nextcord
from nextcord import slash_command, SlashOption
from nextcord.ext import commands, tasks
from nextcord.interactions import Interaction
from colorama import Fore

## Benutzer Hinzufügen System

class AddUser(nextcord.ui.Modal):
    def __init__(self, channel):
        super().__init__(
            "Benutzer zum Ticket hinzufügen",
            timeout=300,
        )
        self.channel = channel
        self.user = nextcord.ui.TextInput(
            label="Benutzer-ID",
            min_length=2,
            max_length=30,
            required=True,
            placeholder="Benutzer Discord ID (MUSS EIN INT SEIN)"
        )
        self.add_item(self.user)

    async def callback(self, interaction: nextcord.Interaction) -> None:
        user = interaction.guild.get_member(int(self.user.value))
        if user is None:
            return await interaction.send(f"Falsche Benutzer ID, ist der Benutzer im Server?")
        overwrite = nextcord.PermissionOverwrite()
        overwrite.read_messages = True
        await self.channel.set_permissions(user, overwrite=overwrite)
        await interaction.send(f"{user.mention} wurde dem Ticket hinzugefügt!")

## Benutzer entfernen System

class RemoveUser(nextcord.ui.Modal):
    def __init__(self, channel):
        super().__init__(
            "Benutzer vom Ticket entfernen",
            timeout=300,
        )
        self.channel = channel
        self.user = nextcord.ui.TextInput(
            label="Benutzer-ID",
            min_length=2,
            max_length=30,
            required=True,
            placeholder="Benutzer Discord ID (MUSS EIN INT SEIN)"
        )
        self.add_item(self.user)

    async def callback(self, interaction: nextcord.Interaction) -> None:
        user = interaction.guild.get_member(int(self.user.value))
        if user is None:
            return await interaction.send(f"Falsche Benutzer ID, ist der Benutzer im Server?")
        overwrite = nextcord.PermissionOverwrite()
        overwrite.read_messages = False
        await self.channel.set_permissions(user, overwrite=overwrite)
        await interaction.send(f"{user.mention} wurde aus diesem Ticket entfernt!")

## Ticket System

class CreateTicket(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Ticket erstellen", style=nextcord.ButtonStyle.blurple, custom_id="create_ticket:blurple", emoji=None, row=None
    )
    async def create_ticket(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        msg = await interaction.response.send_message("Ihr Ticket wird erstellt", ephemeral=True)
        
        overwrites = {
            interaction.guild.default_role: nextcord.PermissionOverwrite(view_channel=False),
            interaction.user: nextcord.PermissionOverwrite(view_channel=True),
            interaction.guild.get_role(1190302560251289601): nextcord.PermissionOverwrite(view_channel=True)
        }
        channel = await interaction.guild.create_text_channel(f"🎫・ticket-{interaction.user.name}",
        overwrites=overwrites)
        category_name = "💳 ≫ Tickets"
        category = nextcord.utils.get(interaction.guild.categories, name=category_name)
        if category:
            await channel.edit(category=category)
        await msg.edit(content=f"Ticket erfolgreich geöffnet! {channel.mention}")
        embed = nextcord.Embed(
            title="Ticket erstellt",
            description="Bitte haben Sie Geduld und pingen Sie keine Teammitglieder an, die Teammitglieder werden sich sofort um Sie kümmern. Verwenden Sie die untenstehenden Schaltflächen, um das Ticket zu bedienen.",
            colour=nextcord.Colour.blue()
        )
        embed.set_author(name=f" Xeon Crimelife | System")
        embed.set_footer(text=f"Ihr Xeon Crimelife Team")
        await channel.send(embed=embed, view=TicketSettings())
        await channel.send("@everyone", delete_after=1)

## Ticket Buttons

class TicketSettings(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Benutzer hinzufügen", style=nextcord.ButtonStyle.green, custom_id="ticket_settings:green"
    )
    async def add_user(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        await interaction.response.send_modal(AddUser(interaction.channel))

    @nextcord.ui.button(
        label="Benutzer entfernen", style=nextcord.ButtonStyle.gray, custom_id="ticket_settings:gray"
    )
    async def remove_user(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        await interaction.response.send_modal(RemoveUser(interaction.channel))

    @nextcord.ui.button(
        label="Ticket schließen", style=nextcord.ButtonStyle.blurple, custom_id="ticket_settings:red"
    )
    async def close_ticket(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        closer = interaction.user  # Der Benutzer, der das Ticket schließt
        await interaction.response.send_message("Ticket wird geschlossen.", ephemeral=True)
        await interaction.channel.delete()
        await interaction.user.send(f"Ihr **Xeon Crimelife** Ticket wurde **erfolgreich** geschlossen!")
        
        # Ticket geschlossen, rufen Sie das on_ticket_close-Event auf und übergeben Sie den closer
        await on_ticket_close(interaction.channel, closer)

class Bot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.persistent_views_added = False

    async def on_ready(self):
        if not self.persistent_views_added:
            self.add_view(CreateTicket())
            self.persistent_views_added = True
            print("Persistent views hinzugefügt")
        
        print(f"Bot ist nun online | Eingeloggt als {self.user}")

bot = Bot(command_prefix='mrp.', intents=nextcord.Intents.all())

##Ticket-Befehl

@bot.command()
@commands.has_permissions(manage_guild=True)
async def setup_tickets(ctx):
    embed = nextcord.Embed(
            title="Hallo",
            description="Hier können Sie ein Ticket erstellen, um Produkte zu kaufen, Unterstützung für allgemeine Fragen zu erhalten oder sich für das Team zu bewerben",
            colour=nextcord.Colour.blue()
        )
    embed.set_author(name=f" {ctx.guild.name} | System")
    embed.set_footer(text=f"Ihr {ctx.guild.name} Team")
    embed.set_image(url="https://cdn.discordapp.com/attachments/1147250490543968286/1147477388012290058/xeoncl_tickets_embedbanner.png")
    await ctx.send(embed=embed, view=CreateTicket())

## Verify-Knopf / System
class Verify(nextcord.ui.View):
    def __init__(self, user_has_role=False):
        super().__init__(timeout=None)
        self.user_has_role = user_has_role  # Überprüfen, ob der Benutzer bereits die Rolle hat

    @nextcord.ui.button(label="Bestätigen", style=nextcord.ButtonStyle.green, custom_id="verify:green")
    async def verify(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        role = nextcord.utils.get(interaction.guild.roles, id=1147243826994479164)
        if role:
            if self.user_has_role:
                await interaction.user.remove_roles(role)  # Rolle entfernen
                embed = nextcord.Embed(
                    description=f"Sie haben die Rolle {role.name} entfernt.",
                    colour=nextcord.Colour.red()  # Optional: Rote Farbe für das Entfernen der Rolle
                )
            else:
                await interaction.user.add_roles(role)  # Rolle hinzufügen
                embed = nextcord.Embed(
                    description=f"Sie haben jetzt die Rolle {role.name} erhalten.",
                    colour=nextcord.Colour.green()
                )
            self.user_has_role = not self.user_has_role  # Status umkehren
        else:
            embed = nextcord.Embed(
                description="Die Rolle wurde nicht gefunden",
                colour=nextcord.Colour.blue()
            )

        await interaction.response.send_message(embed=embed, ephemeral=True)


## Verify-Befehl
@bot.command()
@commands.has_permissions(manage_guild=True)
async def verify_setup(ctx):
    view = Verify()
    
    # Die Regeln als Text
    rules_text = """
   1. Ein freundlicher & respektvoller Umgang ist für jeden Voraussetzung.
    
2. Eigen- und Fremdwerbung bzw. Werbung auf unserem Discord ist verboten und wird mit einem Ban bestraft.
    
3. Das Pingen der Projektleitung ist verboten.
    
4. Das Verbreiten von NSFW-Content ist verboten.
    
5. Den Anweisungen von Teammitgliedern ist Folge zu leisten.
    
6. Versendet nur Nachrichten in Kanälen, welche dafür vorgesehen sind.
    
7. Beleidigung, Rassismus, Drohung, sexuelle Belästigung oder sonstiges Fehlverhalten ist verboten und wird empfindlich bestraft.
    
8. Nicknamen/Avatare dürfen keinen der oben genannten Regeln verstoßen.
    
9. Das Anschreiben von Mitgliedern anderer Fraktionen und das Provozieren auf Discord ist strengstens verboten. Außerdem ist das Posten von Bildern nach einer Schießerei, die die Gegenpartei provozieren könnten, ebenfalls strengstens verboten. Bei Fällen im größeren Ausmaß wird mit einer Fraktionsverwarnung bestraft.
    
10. Mit Beitritt auf den Xeon Crimelife Discord, akzeptiert ihr automatisch das Discord Regelwerk.
    
11. Der Vorschläge Channel dient nicht dazu, seine persönliche Agenda auf Xeon Crimelife voran zu bringen, sondern sollten Vorschläge beinhalten, die der Allgemeinheit dienen. Das Missbrauchen oder Zweckentfremden des Vorschläge Channels führt zu einem Timeout oder Ban.
    
12. Gambo-Videos sind strengstens verboten und werden mit einem Discord Ban geahndet.
    
13. Sollte man vom Discord gebannt oder getimeoutet werden, hat man das Recht auf Support verspielt. Wird man zu dem auch noch im Spiel gebannt, hat man keine Möglichkeit sich entbannen zu lassen. Kommt man mit einem 2. Acc auf den Discord Server, gilt dies als Ban-Umgehung und wird ebenfalls mit einem permanenten Ban bestraft.
    
Außerdem hat man in der Zeit, in der man im Timeout ist, kein Recht auf Support.
    """
    
    embed = nextcord.Embed(
        title="Regelbestätigung",
        description=rules_text,
        colour=nextcord.Colour.blue()
    )
    embed.set_author(name=f" {ctx.guild.name} | System")
    embed.set_footer(text=f"Ihr {ctx.guild.name} Team")
    embed.set_image(url="https://cdn.discordapp.com/attachments/1147250490543968286/1147477387546722424/xeoncl_rw_embedbanner.png")
    await ctx.send(embed=embed, view=view)


## Hilfe-Befehl
@bot.slash_command(
    name="help",
    description="Mit diesem Befehl öffnen Sie die Hilfe"
)
@commands.has_permissions(manage_messages=True)
async def help(ctx):
    embed = nextcord.Embed(
        title="Befehlsliste",
        description="Willkommen in der Hilfe / Befehlsliste"
    )
    embed.set_author(name=f"{ctx.guild.name} | System")
    embed.set_footer(text=f"Ihr {ctx.guild.name} Team")
    embed.set_image(url="https://media.discordapp.net/attachments/986573594429624361/1082722956406423672/pfps-dka5Gh.gif")
    embed.add_field(name="Clear", value="Mit diesem Befehl können Sie den Chat löschen", inline=False)
    embed.add_field(name="mrp.setup_tickets", value="Mit diesem Befehl können Sie den Ort für das Einrichten des Tickets festlegen", inline=False)
    embed.add_field(name="mrp.verify_setup", value="Mit diesem Befehl können Sie den Ort für das Einrichten der Verifizierung festlegen", inline=False)
    await ctx.send(embed=embed, ephemeral=True)

## Clear-Befehl

@bot.slash_command(guild_ids=[1190285687925252186])
@commands.has_permissions(manage_messages=True)
async def clear(interaction: nextcord.Interaction, amount: int):
    await interaction.channel.purge(limit=amount + 1)
    embed = nextcord.Embed(
        description=(f"Alle {amount} Nachrichten wurden gelöscht!"),
        color=nextcord.Color.green()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)

## Vorschlagsystem

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.content.startswith(".") or message.content.startswith("-"):
        return
    if message.channel.id == 1146395409195999342:
        await message.delete()
        embed = nextcord.Embed(title="Vorschlag", description=message.content, color=nextcord.Color.blue())
        embed.set_author(name=message.author.name, icon_url=message.author.avatar.url)
        embed.set_footer(text=f"In {message.guild.name} | #{message.channel.name}")
        msg = await message.channel.send(embed=embed)
        await msg.add_reaction("👍")
        await msg.add_reaction("👎")
    await bot.process_commands(message)

## Willkommenssystem und Beitrittsrolle
@bot.event
async def on_member_join(member):
    channel = bot.get_channel(1147244059459600505)
    role = nextcord.utils.get(member.guild.roles, id=1147243816684892252)
    if role:
        await member.add_roles(role)

    embed = nextcord.Embed(
        colour=nextcord.Colour.blue(),
        description=f"Hello {member.mention}, welcome to Xeon Crimelife "
                    f"You are the {len(member.guild.members)} User on our Server!"
    )
    embed.set_author(name=member.name, icon_url=member.avatar.url)
    embed.set_thumbnail(url=member.avatar.url)
    embed.set_image(url="https://cdn.discordapp.com/attachments/1147250490543968286/1147477388473679922/xeoncl_welcome-embedbanner.png")
    embed.set_footer(text=f"Your {member.guild.name} Team")
    
    await channel.send(embed=embed)


## Boost-Embed
@bot.event
async def on_boost(boosted_member, member):
    channel_id = 1147244127398928506  # Hier die ID des Kanals angeben, in den das Embed geschickt werden soll
    channel = bot.get_channel(channel_id)
    
    if channel:
        embed = nextcord.Embed(
            title="Neuer Server-Boost!",
            description=f"{boosted_member.mention} hat den Server geboostet! Vielen Dank für deine Unterstützung!",
            color=nextcord.Color.gold()
        )
        embed.set_author(name=member.name, icon_url=member.avatar.url)
        embed.set_thumbnail(url=member.avatar.url)
        embed.set_image(url="https://media.discordapp.net/attachments/986573594429624361/1082722956406423672/pfps-dka5Gh.gif")
        embed.set_footer(text=f"Dein {member.guild.name} Team")
        await channel.send(embed=embed)

## Server-Logs
@bot.event
async def on_member_update(before, after):
    log_channel = bot.get_channel(1147244490730524733)
    
    added_roles = [role for role in after.roles if role not in before.roles]
    removed_roles = [role for role in before.roles if role not in after.roles]
    
    for role in added_roles:
        async for entry in after.guild.audit_logs(action=nextcord.AuditLogAction.member_role_update, limit=5):
            if entry.target == after and role not in entry.before.roles and role in entry.after.roles:
                embed = nextcord.Embed(
                    title="Rolle hinzugefügt",
                    description=f"{role.mention} wurde von {entry.user.mention} zu {after.mention} hinzugefügt",
                    color=nextcord.Color.green()
                )
                await log_channel.send(embed=embed)
                break
    
    for role in removed_roles:
        async for entry in after.guild.audit_logs(action=nextcord.AuditLogAction.member_role_update, limit=5):
            if entry.target == after and role in entry.before.roles and role not in entry.after.roles:
                embed = nextcord.Embed(
                    title="Rolle entfernt",
                    description=f"{role.mention} wurde von {entry.user.mention} von {after.mention} entfernt",
                    color=nextcord.Color.red()
                )
                await log_channel.send(embed=embed)
                break

## Ban und Kick
@bot.event
async def on_member_remove(member):
    log_channel = bot.get_channel(1147244490730524733)  # Hier die ID deines Log-Kanals eintragen
    
    async for entry in member.guild.audit_logs(action=nextcord.AuditLogAction.kick, limit=5):
        if entry.target == member and entry.created_at > member.joined_at:
            embed = nextcord.Embed(
                title="Mitglied gekickt",
                description=f"{member.mention} wurde von {entry.user.mention} gekickt.",
                color=nextcord.Color.orange()
            )
            await log_channel.send(embed=embed)
            break

@bot.event
async def on_member_ban(guild, user):
    log_channel = bot.get_channel(1147244490730524733)  # Hier die ID deines Log-Kanals eintragen
    
    async for entry in guild.audit_logs(action=nextcord.AuditLogAction.ban, limit=5):
        if entry.target == user:
            embed = nextcord.Embed(
                title="Mitglied gebannt",
                description=f"{user.mention} wurde von {entry.user.mention} gebannt.",
                color=nextcord.Color.red()
            )
            await log_channel.send(embed=embed)
            break

## Ticket-Logs
@bot.event
async def on_ticket_close(channel, closer):
    log_channel = bot.get_channel(1147244493796540468)  # Hier die ID deines Log-Kanals eintragen
    
    embed = nextcord.Embed(
        title="Ticket geschlossen",
        description=f"Das Ticket {channel.name} wurde von {closer.mention} geschlossen.",
        color=nextcord.Color.red()
    )
    await log_channel.send(embed=embed)

@bot.event
async def on_ready():
    await bot.change_presence(activity=nextcord.Activity(type=nextcord.ActivityType.watching, name="Xeon Crimelife"), status=nextcord.Status.online)
    print(Fore.LIGHTGREEN_EX + f"✅ㅤ| {bot.user.display_name} wurde erfolgreich geladen")

bot.run("")