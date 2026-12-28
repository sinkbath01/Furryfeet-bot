import os
import re
import discord
import aiohttp
from bs4 import BeautifulSoup
from discord.ext import commands

TOKEN = os.getenv("MTU4Njk0MjY4OTI1NTg4NzAzMA.Ggtlgi.FNcxiy-gajDSMNI8P-m6aLulHeMXLsDVVqaIy4")  # Set this on your cloud host, don't paste it here

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

IMAGE_EXT = re.compile(r"\.(png|jpe?g|gif|webp)(\?.*)?$", re.IGNORECASE)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def images(ctx, url: str, limit: int = 5):
    """Grab up to `limit` images from a web page: !images <url> [limit]"""
    limit = min(max(limit, 1), 10)
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers={"User-Agent": "Mozilla/5.0"}) as resp:
            if resp.status != 200:
                await ctx.send(f"Couldn't open that page (status {resp.status}).")
                return
            html = await resp.text()

    soup = BeautifulSoup(html, "html.parser")
    found = []
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src:
            full = requests_join(url, src)
            if IMAGE_EXT.search(full) and full not in found:
                found.append(full)
        if len(found) >= limit:
            break

    if not found:
        await ctx.send("No images found on that page.")
        return
    await ctx.send("\n".join(found))

def requests_join(base, src):
    from urllib.parse import urljoin
    return urljoin(base, src)

@bot.command()
async def roll(ctx, dice: str = "1d20"):
    """Roll dice for roleplay: !roll 2d6"""
    import random
    match = re.fullmatch(r"(\d{1,2})d(\d{1,3})", dice.lower())
    if not match:
        await ctx.send("Use the format like `1d20` or `2d6`.")
        return
    count, sides = int(match.group(1)), int(match.group(2))
    rolls = [random.randint(1, sides) for _ in range(min(count, 20))]
    await ctx.send(f"🎲 {rolls} = **{sum(rolls)}**")

@bot.command()
async def say(ctx, *, text: str):
    """Speak as your character: !say <text>"""
    await ctx.send(f"*{ctx.author.display_name}*: {text}")

bot.run(TOKEN)
