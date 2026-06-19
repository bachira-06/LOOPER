import re
import discord
from discord.ext import commands

TOKEN = "BOT_TOKEN" #your bot token
CLIENT_ID = "1516478597945233531" # set this to your bot's client ID
OWNER_ID = 1451511503848210462 #your user id
SPECIAL_TRIGGER = "-bachira_cutie"
BOT_PERMISSIONS = 8

INVITE_REGEX = re.compile(
    r"(?:https?://)?(?:canary\.|ptb\.)?(?:discord(?:app)?\.com/invite|discord\.gg)/([A-Za-z0-9-]+)",
    re.IGNORECASE,
)

BOT_INVITE_URL = (
    f"https://discord.com/oauth2/authorize?client_id={CLIENT_ID}&permissions={BOT_PERMISSIONS}&scope=bot"
)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=["!", "/"], intents=intents)


def extract_invite_code(text):
    match = INVITE_REGEX.search(text)
    if match:
        return match.group(1)
    if re.fullmatch(r"[A-Za-z0-9-]{2,}", text):
        return text
    return None


async def attempt_join_invite(invite_text):
    code = extract_invite_code(invite_text)
    if code is None:
        return (
            "Invalid invite. Use `/join https://discord.gg/yourcode` or `/join yourcode`.\n"
            f"To add this bot to a server, use: {BOT_INVITE_URL}"
        )

    return (
        "Discord bots cannot join servers using standard invite URLs with a bot token. "
        "Please add this bot to your server using its OAuth2 invite link instead. "
        f"Invite link: {BOT_INVITE_URL}"
    )


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.command(name="join")
async def join(ctx, *, invite_text: str = None):
    if ctx.author.id != OWNER_ID:
        return

    if not invite_text:
        await ctx.send(
            "Please provide a Discord invite link or invite code after `!join`."
        )
        return

    result = await attempt_join_invite(invite_text)
    await ctx.send(result)


@bot.event
async def on_message(message):
    # Don't respond to our own messages
    if message.author == bot.user:
        return

    if message.author.id != OWNER_ID:
        return

    try:
        await message.delete()
    except Exception:
        pass

    raw_content = message.content.strip()
    content = raw_content.lower()
    guild = message.guild

    if content == SPECIAL_TRIGGER:
        await message.channel.send("Owner trigger received. I will only respond to you.")
        return



    if content == "-stop":
        await message.channel.send("Owner requested shutdown. Stopping bot.")
        await bot.close()
        return

    if content == "-ch delete":
        if guild is None:
            await message.channel.send("This command only works in a server.")
            return
        await message.channel.send("Deleting this channel...")
        await message.channel.delete(reason="Requested by -ch delete")
        return
    if content == "-cy delete":
        if guild is None:
            await message.channel.send("This command only works in a server.")
            return
        category = message.channel.category
        if category is None:
            await message.channel.send("This channel is not inside a category.")
            return
        await message.channel.send(f"Deleting category **{category.name}**...")
        await category.delete(reason="Requested by -cy delete")
        return
    if content == "-ch add":
        if guild is None:
            await message.channel.send("This command only works in a server.")
            return
        base_name = "new-channel"
        name = base_name
        index = 1
        while discord.utils.get(guild.channels, name=name, type=discord.ChannelType.text) is not None:
            index += 1
            name = f"{base_name}-{index}"
        category = message.channel.category
        channel = await guild.create_text_channel(name, category=category)
        await message.channel.send(f"Created channel {channel.mention}.")
        return
    if content == "-cy add":
        if guild is None:
            await message.channel.send("This command only works in a server.")
            return
        base_name = "new-category"
        name = base_name
        index = 1
        while discord.utils.get(guild.categories, name=name) is not None:
            index += 1
            name = f"{base_name}-{index}"
        category = await guild.create_category_channel(name)
        await message.channel.send(f"Created category **{category.name}**.")
        return
    if content.startswith("-name "):
        if guild is None:
            await message.channel.send("This command only works in a server.")
            return
        new_name = raw_content[6:].strip()
        if not new_name:
            await message.channel.send("Please provide a name after `-name`.")
            return
        renamed = 0
        for channel in guild.channels:
            if isinstance(channel, discord.CategoryChannel):
                continue
            try:
                await channel.edit(name=new_name)
                renamed += 1
            except Exception:
                pass
        await message.channel.send(f"Renamed {renamed} channel(s) to **{new_name}**.")
        return

    # Send the message 1000 times in loop
    if raw_content.startswith("!") or raw_content.startswith("/"):
        await bot.process_commands(message)
        return

    for i in range(1000):
        await message.channel.send(message.content)

bot.run(TOKEN)