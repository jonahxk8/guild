import discord
from discord.ext import commands, tasks
import random
import asyncio
import os

# Load environment variables
TOKEN = os.environ['TOKEN']
OWNER_ID = int(os.environ['OWNER_ID'])

# Initialize bot with your command prefix
intents = discord.Intents.default()
intents.typing = False
intents.presences = False

bot = commands.Bot(command_prefix='!', intents=intents)

# List of possible guild tags
tags = ["Tag1", "Tag2", "Tag3", "Tag4"]  # Default list

# Current tag index
tag_index = 0

# Dictionary to store guild-specific tag lists (in case of multi-server deployment)
guild_tags = {}

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    await change_tag.start()

@tasks.loop(hours=1)
async def change_tag():
    global tag_index
    await bot.wait_until_ready()
    for guild in bot.guilds:
        if guild.id not in guild_tags:
            guild_tags[guild.id] = tags[:]  # Copy the default list
        
        current_tag = guild_tags[guild.id][tag_index]
        await guild.edit(nick=f"{current_tag}")
        tag_index = (tag_index + 1) % len(guild_tags[guild.id])

@bot.command(name="giveaway")
async def giveaway(ctx, time: str, *, prize: str):
    """Start a giveaway. Example: !giveaway 1m Awesome Prize"""
    time_conversion = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    time_int = int(time[:-1]) * time_conversion[time[-1]]
    
    embed = discord.Embed(title="Giveaway!", description=f"{prize}", color=0x00ff00)
    embed.add_field(name="Hosted by:", value=ctx.author.mention, inline=False)
    embed.add_field(name="Duration:", value=time, inline=False)
    
    giveaway_message = await ctx.send(embed=embed)
    await giveaway_message.add_reaction("🎉")
    
    await asyncio.sleep(time_int)
    
    message = await ctx.fetch_message(giveaway_message.id)
    users = [u for u in await message.reactions[0].users().flatten() if u != bot.user]
    
    if users:
        winner = random.choice(users)
        await ctx.send(f"Congratulations {winner.mention}! You won {prize}!")
    else:
        await ctx.send("No participants.")

@bot.command(name="add_tag")
async def add_tag(ctx, *, new_tag: str):
    """Add a new server tag (owner only). Example: !add_tag New Tag Here"""
    if ctx.author.id == OWNER_ID:
        global tags
        tags.append(new_tag)
        for guild_id in guild_tags:
            guild_tags[guild_id].append(new_tag)  # Update all guilds' lists
        await ctx.send(f"Added '{new_tag}' to the rotation.")
    else:
        await ctx.send("Only the server owner can change tags.")

@bot.command(name="remove_tag")
async def remove_tag(ctx, *, target_tag: str):
    """Remove a server tag (owner only). Example: !remove_tag Old Tag"""
    if ctx.author.id == OWNER_ID:
        global tags
        if target_tag in tags:
            tags.remove(target_tag)
            for guild_id in guild_tags:
                if target_tag in guild_tags[guild_id]:
                    guild_tags[guild_id].remove(target_tag)
            await ctx.send(f"Removed '{target_tag}' from the rotation.")
        else:
            await ctx.send("Tag not found.")
    else:
        await ctx.send("Only the server owner can change tags.")

@bot.command(name="list_tags")
async def list_tags(ctx):
    """List current server tags."""
    global tags
    embed = discord.Embed(title="Current Tags", description="\n".join(tags), color=0x00ff00)
    await ctx.send(embed=embed)

if __name__ == "__main__":
    bot.run(TOKEN)
