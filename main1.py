import discord
import asyncio
import random
from discord import app_commands
from discord.ext import commands
from colorama import Fore, init

# ================= COLORAMA SETUP =================
init(autoreset=True)
r   = Fore.RED
g   = Fore.GREEN
ora = Fore.YELLOW
p   = Fore.MAGENTA
s   = Fore.CYAN
wh  = Fore.WHITE

# ================= INTENTS & BOT =================
intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# ================= DATA STRUCTURES =================
whitelist = set()
welcome_channels = {}
farewell_channels = {}
invite_cache = {}

# ================= HERO SYSTEM DATA =================
HERO_OWNER = "rehanbrine."
hero_entries = {}
hero_permitted = set()

def is_hero_authorized(interaction: discord.Interaction) -> bool:
    return interaction.user.name == HERO_OWNER or interaction.user.name in hero_permitted

def is_owner(interaction: discord.Interaction) -> bool:
    return interaction.user.name == HERO_OWNER

# ================= TEMPLATE SYSTEM DATA =================
saved_templates = {}

# ================= BAN WITH RETRY =================
async def ban_with_retry(guild, target, reason, tries=3):
    for attempt in range(1, tries + 1):
        try:
            await guild.ban(target, reason=reason)
            print(f"[SUCCESS] Banned {target} on attempt {attempt}")
            return
        except Exception as e:
            print(f"[FAIL] Attempt {attempt} failed for {target}: {e}")
            await asyncio.sleep(1)

# ================= COMMANDS LIST (for on_guild_join) =================
COMMANDS_INFO = """
**📋 Bot Command List**

**Whitelist**
`/whitelist` — Add a member to the whitelist
`/unwhitelist` — Remove a member from the whitelist
`/whitelistlist` — Show all whitelisted members

**Welcome / Farewell**
`/add_welcome` — Set the welcome message channel
`/add_byebye` — Set the farewell message channel

**Roles**
`/createrole` — Create a new role
`/addrole` — Assign a role to a user

**Messaging**
`/dm` — Mass DM all members or a specific role
`/number_dm` — DM a specific number of members
`/banned_dms` — Unban everyone and DM them via mutual servers

**Channels**
`/createchan` — Create text channels inside a category

**Bans**
`/unban` — Unban everyone in the server

**Templates**
`/save_template` — Save the current server's layout as a named template
`/add_template` — Apply a saved template to this server

**Hero System**
`/heroadd` — Add a hero entry (owner/permitted only)
`/heroaddperm` — Grant permission to use /heroadd
`/hero` — Look up a hero's description
"""

# ================= READY EVENT =================
@bot.event
async def on_ready():
    await bot.change_presence(status=discord.Status.online)
    await tree.sync()
    for guild in bot.guilds:
        try:
            invite_cache[guild.id] = await guild.invites()
        except Exception:
            invite_cache[guild.id] = []

    print(f"""
                                {r} █▓███   ▄▄▄      
                                {r}▓██  ██ ██▓▓████▄    
                                {r}▓██ ██▓  ██  ▀█▄  
                                {r}▒██▄█▓  ▒██▄▄▄▄██ 
                                {r}▒██   ▒  ▓█   ▓██▒
                                {r}▒▓▒   ▒  ▒▒   ▓▒█▒
                                {ora}▒▒ ▒       ▒   ▒▒ ▒
                                {ora}▒▒         ▒   ▒   
                                {ora}             ▒  ▒

{g}████████ ██   ██ ███████     ████████ ██████   ██████  ██    ██ ██████  ██      ███████ 
{g}   ██    ██   ██ ██             ██    ██   ██ ██    ██ ██    ██ ██   ██ ██      ██      
{g}   ██    ███████ █████          ██    ██████  ██    ██ ██    ██ ██████  ██      █████   
{g}   ██    ██   ██ ██             ██    ██   ██ ██    ██ ██    ██ ██   ██ ██      ██      
{g}   ██    ██   ██ ███████        ██    ██   ██  ██████   ██████  ██████  ███████ ███████ 
                                                                                        
{ora}{p} {s}- [{Fore.GREEN}+{s}] {wh}Logged in as {bot.user.name}
{ora}{p} {s}- [{Fore.GREEN}+{s}] {wh}Nuke command is {p}!getdiddyed
    """)

# ================= BOT JOIN EVENT =================
@bot.event
async def on_guild_join(guild: discord.Guild):
    target_channels = []

    if guild.system_channel:
        target_channels.append(guild.system_channel)
    if guild.public_updates_channel and guild.public_updates_channel not in target_channels:
        target_channels.append(guild.public_updates_channel)

    if not target_channels:
        for channel in guild.text_channels:
            if channel.permissions_for(guild.me).send_messages:
                target_channels.append(channel)
                break

    for channel in target_channels:
        try:
            await channel.send(COMMANDS_INFO)
        except Exception as e:
            print(f"[JOIN] Failed to send command list to #{channel.name}: {e}")

# ================= WHITELIST COMMANDS =================
@tree.command(name="whitelist", description="Add user to whitelist")
@app_commands.checks.has_permissions(administrator=True)
async def whitelist_cmd(interaction: discord.Interaction, member: discord.Member):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    whitelist.add(member.id)
    await interaction.response.send_message(f"✅ {member.mention} added to whitelist.", ephemeral=True)

@tree.command(name="unwhitelist", description="Remove user from whitelist")
@app_commands.checks.has_permissions(administrator=True)
async def unwhitelist_cmd(interaction: discord.Interaction, member: discord.Member):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    whitelist.discard(member.id)
    await interaction.response.send_message(f"❌ {member.mention} removed from whitelist.", ephemeral=True)

@tree.command(name="whitelistlist", description="Show whitelist")
@app_commands.checks.has_permissions(administrator=True)
async def whitelistlist_cmd(interaction: discord.Interaction):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    if not whitelist:
        await interaction.response.send_message("Whitelist is empty.", ephemeral=True)
        return
    names = []
    for uid in whitelist:
        user = interaction.guild.get_member(uid)
        if user:
            names.append(user.mention)
    await interaction.response.send_message("\n".join(names) if names else "No members found.", ephemeral=True)

# ================= WELCOME / FAREWELL CHANNELS =================
@tree.command(name="add_welcome", description="Set welcome channel")
@app_commands.checks.has_permissions(administrator=True)
async def add_welcome(interaction: discord.Interaction, channel: discord.TextChannel):
    welcome_channels[interaction.guild.id] = channel.id
    await interaction.response.send_message(f"Welcome messages set to {channel.mention}", ephemeral=True)

@tree.command(name="add_byebye", description="Set farewell channel")
@app_commands.checks.has_permissions(administrator=True)
async def add_byebye(interaction: discord.Interaction, channel: discord.TextChannel):
    farewell_channels[interaction.guild.id] = channel.id
    await interaction.response.send_message(f"Farewell messages set to {channel.mention}", ephemeral=True)

# ================= MASS DM =================
@tree.command(name="dm", description="Mass DM everyone or a specific role")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(message="Message to send", role="Optional: only DM members with this role")
async def mass_dm(interaction: discord.Interaction, message: str, role: discord.Role = None):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    guild = interaction.guild
    members = role.members if role else [m for m in guild.members if not m.bot]

    await interaction.response.send_message(
        f"📨 Starting mass DM to **{len(members)}** members. This may take a while...",
        ephemeral=True
    )

    success = 0
    failed = 0

    for member in members:
        try:
            await member.send(message)
            success += 1
            print(f"[DM] Sent to {member} ({success}/{len(members)})")
        except Exception as e:
            failed += 1
            print(f"[DM] Failed for {member}: {e}")
        await asyncio.sleep(random.randint(30, 60))

    try:
        await interaction.followup.send(
            f"✅ Done! Sent: **{success}** | Failed: **{failed}**",
            ephemeral=True
        )
    except Exception:
        pass

# ================= NUMBER DM =================
@tree.command(name="number_dm", description="DM a specific number of members in the server")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(
    message="Message to send",
    total_amount="How many members to DM"
)
async def number_dm(interaction: discord.Interaction, message: str, total_amount: int):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return

    guild = interaction.guild
    all_members = [m for m in guild.members if not m.bot]

    if total_amount <= 0:
        await interaction.response.send_message("❌ Amount must be greater than 0.", ephemeral=True)
        return

    targets = all_members[:total_amount]

    await interaction.response.send_message(
        f"📨 Starting DM to **{len(targets)}** members...",
        ephemeral=True
    )

    success = 0
    failed = 0

    for member in targets:
        try:
            await member.send(message)
            success += 1
            print(f"[NUMBER_DM] Sent to {member} ({success}/{len(targets)})")
        except Exception as e:
            failed += 1
            print(f"[NUMBER_DM] Failed for {member}: {e}")
        await asyncio.sleep(random.randint(30, 60))

    try:
        await interaction.followup.send(
            f"✅ Done! Sent: **{success}** | Failed: **{failed}**",
            ephemeral=True
        )
    except Exception:
        pass

# ================= CREATE ROLE =================
@tree.command(name="createrole", description="Create a new role in the server")
@app_commands.checks.has_permissions(manage_roles=True)
@app_commands.describe(name="Name of the role to create")
async def create_role(interaction: discord.Interaction, name: str):
    if not is_owner(interaction) and not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    try:
        role = await interaction.guild.create_role(name=name)
        await interaction.response.send_message(
            f"✅ Role {role.mention} created successfully!", ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to create role: {e}", ephemeral=True)

# ================= ADD ROLE =================
@tree.command(name="addrole", description="Add a role to a user")
@app_commands.checks.has_permissions(manage_roles=True)
@app_commands.describe(role="Role to assign", user="User to give the role to")
async def add_role(interaction: discord.Interaction, role: discord.Role, user: discord.Member):
    if not is_owner(interaction) and not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    try:
        await user.add_roles(role)
        await interaction.response.send_message(
            f"✅ Added {role.mention} to {user.mention}!", ephemeral=True
        )
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to add role: {e}", ephemeral=True)

# ================= HERO SYSTEM =================
@tree.command(name="heroaddperm", description="Grant a user permission to use /heroadd and /heroaddperm")
@app_commands.describe(member="User to grant permission to")
async def heroaddperm(interaction: discord.Interaction, member: discord.Member):
    if not is_hero_authorized(interaction):
        await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
        return
    hero_permitted.add(member.name)
    await interaction.response.send_message(
        f"✅ **{member.name}** can now use /heroadd and /heroaddperm.", ephemeral=True
    )

@tree.command(name="heroadd", description="Add a hero entry with a name and description")
@app_commands.describe(name="The hero name", description="The hero description")
async def heroadd(interaction: discord.Interaction, name: str, description: str):
    if not is_hero_authorized(interaction):
        await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
        return
    hero_entries[name.lower()] = description
    await interaction.response.send_message(
        f"✅ Hero **{name}** added successfully!", ephemeral=True
    )

async def hero_name_autocomplete(interaction: discord.Interaction, current: str):
    return [
        app_commands.Choice(name=name.title(), value=name)
        for name in hero_entries
        if current.lower() in name.lower()
    ][:25]

@tree.command(name="hero", description="Look up a hero's description")
@app_commands.describe(name="The hero name to look up")
@app_commands.autocomplete(name=hero_name_autocomplete)
async def hero(interaction: discord.Interaction, name: str):
    entry = hero_entries.get(name.lower())
    if not entry:
        await interaction.response.send_message(
            f"❌ No hero found with the name **{name}**.", ephemeral=True
        )
        return
    await interaction.response.send_message(
        f"📖 **{name.title()}**\n{entry}", ephemeral=True
    )

# ================= UNBAN ALL =================
@tree.command(name="unban", description="Unban everyone in the server")
@app_commands.checks.has_permissions(ban_members=True)
async def unban_all(interaction: discord.Interaction):
    if not is_owner(interaction) and not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    await interaction.followup.send("🔓 Unbanning everyone, please wait...", ephemeral=True)

    success = 0
    failed = 0

    async for ban_entry in interaction.guild.bans():
        try:
            await interaction.guild.unban(ban_entry.user)
            success += 1
        except Exception as e:
            failed += 1
            print(f"[UNBAN] Failed for {ban_entry.user}: {e}")

    await interaction.followup.send(
        f"✅ Done! Unbanned: **{success}** | Failed: **{failed}**", ephemeral=True
    )

# ================= CREATE CHANNEL(S) IN CATEGORY =================
@tree.command(name="createchan", description="Create channels inside a category (creates category if it doesn't exist)")
@app_commands.checks.has_permissions(manage_channels=True)
@app_commands.describe(
    category="Name of the category to put channels in",
    channels="Comma-separated list of channel names e.g. announcements, rules, tos"
)
async def createchan(interaction: discord.Interaction, category: str, channels: str):
    if not is_owner(interaction) and not interaction.user.guild_permissions.manage_channels:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    guild = interaction.guild

    existing_category = discord.utils.find(
        lambda c: c.name.lower() == category.lower(),
        guild.categories
    )

    if existing_category:
        target_category = existing_category
    else:
        try:
            target_category = await guild.create_category(category)
        except Exception as e:
            await interaction.response.send_message(f"❌ Failed to create category: {e}", ephemeral=True)
            return

    channel_names = [c.strip() for c in channels.split(",") if c.strip()]

    if not channel_names:
        await interaction.response.send_message("❌ No valid channel names provided.", ephemeral=True)
        return

    created = []
    failed = []

    for name in channel_names:
        try:
            await guild.create_text_channel(name, category=target_category)
            created.append(name)
        except Exception as e:
            failed.append(name)
            print(f"[CREATECHAN] Failed to create #{name}: {e}")

    msg = f"✅ Created **{len(created)}** channel(s) in **{target_category.name}**"
    if created:
        msg += f"\n✔ {', '.join(f'#{n}' for n in created)}"
    if failed:
        msg += f"\n❌ Failed: {', '.join(failed)}"

    await interaction.response.send_message(msg, ephemeral=True)

# ================= UNBAN & DM =================
@tree.command(name="banned_dms", description="Unban everyone and attempt to DM them via mutual servers")
@app_commands.checks.has_permissions(ban_members=True)
@app_commands.describe(message="The message (e.g. invite link) to send to unbanned users")
async def banned_dms(interaction: discord.Interaction, message: str):
    if not is_owner(interaction) and not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return
    guild = interaction.guild

    await interaction.response.defer(ephemeral=True)
    await interaction.followup.send("🔓 Scanning banned members and attempting to unban + DM them...", ephemeral=True)

    banned_users = []
    async for ban_entry in guild.bans():
        banned_users.append(ban_entry.user)

    if not banned_users:
        await interaction.followup.send("No banned members found.", ephemeral=True)
        return

    unbanned = 0
    dm_success = 0
    dm_failed = 0

    for user in banned_users:
        try:
            await guild.unban(user)
            unbanned += 1
        except Exception as e:
            print(f"[BANNED_DMS] Failed to unban {user}: {e}")
            continue

        dm_sent = False
        for mutual_guild in bot.guilds:
            if mutual_guild.id == guild.id:
                continue
            mutual_member = mutual_guild.get_member(user.id)
            if mutual_member:
                try:
                    await mutual_member.send(message)
                    dm_sent = True
                    print(f"[BANNED_DMS] DMed {user} via {mutual_guild.name}")
                    break
                except Exception as e:
                    print(f"[BANNED_DMS] DM failed for {user} via {mutual_guild.name}: {e}")

        if dm_sent:
            dm_success += 1
        else:
            dm_failed += 1

        await asyncio.sleep(random.randint(2, 5))

    await interaction.followup.send(
        f"✅ Done!\n🔓 Unbanned: **{unbanned}**\n📨 DMed: **{dm_success}** | Unreachable: **{dm_failed}**",
        ephemeral=True
    )

# ================= TEMPLATE SYSTEM =================
@tree.command(name="save_template", description="Save this server's layout as a named template")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(template_name="The name to save this template as")
async def save_template(interaction: discord.Interaction, template_name: str):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return

    guild = interaction.guild
    await interaction.response.defer(ephemeral=True)

    roles = []
    for role in guild.roles:
        if role.name == "@everyone":
            continue
        roles.append({
            "name": role.name,
            "color": role.color.value,
            "hoist": role.hoist,
            "mentionable": role.mentionable,
            "permissions": role.permissions.value
        })

    categories = []
    for category in guild.categories:
        channels_data = []
        for channel in category.text_channels:
            channels_data.append({
                "name": channel.name,
                "topic": channel.topic or "",
                "slowmode_delay": channel.slowmode_delay,
                "nsfw": channel.nsfw
            })
        categories.append({
            "name": category.name,
            "channels": channels_data
        })

    uncategorized = []
    for channel in guild.text_channels:
        if channel.category is None:
            uncategorized.append({
                "name": channel.name,
                "topic": channel.topic or "",
                "slowmode_delay": channel.slowmode_delay,
                "nsfw": channel.nsfw
            })

    saved_templates[template_name] = {
        "guild_id": guild.id,
        "guild_name": guild.name,
        "roles": roles,
        "categories": categories,
        "uncategorized_channels": uncategorized
    }

    await interaction.followup.send(
        f"✅ Template **{template_name}** saved successfully!\n📊 Saved {len(roles)} roles, {len(categories)} categories, {len(uncategorized)} uncategorized channels.",
        ephemeral=True
    )

async def template_name_autocomplete(interaction: discord.Interaction, current: str):
    return [
        app_commands.Choice(name=name, value=name)
        for name in saved_templates
        if current.lower() in name.lower()
    ][:25]

@tree.command(name="add_template", description="Apply a saved template to this server")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(template_name="The name of the template to apply")
@app_commands.autocomplete(template_name=template_name_autocomplete)
async def add_template(interaction: discord.Interaction, template_name: str):
    if not is_owner(interaction) and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ No permission.", ephemeral=True)
        return

    if template_name not in saved_templates:
        await interaction.response.send_message(f"❌ Template **{template_name}** not found.", ephemeral=True)
        return

    guild = interaction.guild
    template = saved_templates[template_name]

    await interaction.response.defer(ephemeral=True)
    await interaction.followup.send(f"📋 Applying template **{template_name}**... This may take a moment.", ephemeral=True)

    for role_data in template["roles"]:
        try:
            existing = discord.utils.get(guild.roles, name=role_data["name"])
            if not existing:
                await guild.create_role(
                    name=role_data["name"],
                    color=discord.Color(role_data["color"]) if role_data["color"] else discord.Color.default(),
                    hoist=role_data["hoist"],
                    mentionable=role_data["mentionable"]
                )
        except Exception as e:
            print(f"[TEMPLATE] Failed to create role {role_data['name']}: {e}")

    for category_data in template["categories"]:
        try:
            existing_category = discord.utils.get(guild.categories, name=category_data["name"])
            target_category = existing_category or await guild.create_category(category_data["name"])

            for channel_data in category_data["channels"]:
                try:
                    existing_channel = discord.utils.get(target_category.text_channels, name=channel_data["name"])
                    if not existing_channel:
                        await guild.create_text_channel(
                            channel_data["name"],
                            category=target_category,
                            topic=channel_data["topic"],
                            slowmode_delay=channel_data["slowmode_delay"],
                            nsfw=channel_data["nsfw"]
                        )
                except Exception as e:
                    print(f"[TEMPLATE] Failed to create channel {channel_data['name']}: {e}")
        except Exception as e:
            print(f"[TEMPLATE] Failed to process category {category_data['name']}: {e}")

    for channel_data in template.get("uncategorized_channels", []):
        try:
            existing_channel = discord.utils.get(guild.text_channels, name=channel_data["name"])
            if not existing_channel:
                await guild.create_text_channel(
                    channel_data["name"],
                    topic=channel_data["topic"],
                    slowmode_delay=channel_data["slowmode_delay"],
                    nsfw=channel_data["nsfw"]
                )
        except Exception as e:
            print(f"[TEMPLATE] Failed to create uncategorized channel {channel_data['name']}: {e}")

    await interaction.followup.send(f"✅ Template **{template_name}** applied successfully!", ephemeral=True)

# ================= RUN BOT =================
bot.run("MTQ3MjU5MTk0Mjg4NTA1MjQ3OQ.GaqMeA.ilIKLAHGLY0toWsxzlQW3Gc4REC6rOkqxJZi6Q")  # <-- PUT YOUR BOT TOKEN HERE
