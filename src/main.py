import os
import json
import time
import requests
import asyncio
from datetime import datetime, timezone

import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID")
GUILD_ID = os.getenv("DISCORD_GUILD_ID")
LINDY_WEBHOOK_URL = os.getenv("LINDY_WEBHOOK_URL")

if not DISCORD_BOT_TOKEN:
    raise RuntimeError("Missing DISCORD_BOT_TOKEN in environment (.env).")
if not LINDY_WEBHOOK_URL:
    raise RuntimeError("Missing LINDY_WEBHOOK_URL in environment (.env).")

# Intents: for slash commands only, Guilds is enough
intents = discord.Intents.none()
intents.guilds = True

class HeiHeiBot(discord.Client):
    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # If a guild is specified, register commands to that guild for instant availability
        if GUILD_ID:
            try:
                guild_obj = discord.Object(id=int(GUILD_ID))
                # Copy any global commands to the guild (not strictly needed here)
                # await self.tree.copy_global_to(guild=guild_obj)
                await self.tree.sync(guild=guild_obj)
                print(f"🔁 Synced commands to guild {GUILD_ID}")
            except Exception as e:
                print(f"⚠️ Failed to sync commands to guild {GUILD_ID}: {e}")
        else:
            # Fall back to global sync (takes up to an hour to propagate)
            try:
                await self.tree.sync()
                print("🔁 Synced global commands")
            except Exception as e:
                print(f"⚠️ Failed to sync global commands: {e}")

client = HeiHeiBot(intents=intents)

@client.event
async def on_ready():
    print(f"🤖 Logged in as {client.user} (ID: {client.user.id})")
    if GUILD_ID:
        print(f"📣 Guild-scoped commands active for {GUILD_ID}")
    else:
        print("🌐 Using global commands (may take time to appear).")

# Define the /sprint command
@app_commands.command(name="sprint", description="Send a project name to Lindy to start/update a sprint")
@app_commands.describe(project="Project name, e.g., 'Website Revamp'")
async def sprint(interaction: discord.Interaction, project: str):
    # Immediate ack to avoid 3s timeout
    await interaction.response.defer(thinking=True, ephemeral=False)

    payload = {
        "command": "sprint",
        "project": project,
        "user": {
            "id": str(interaction.user.id),
            "username": f"{interaction.user.name}#{interaction.user.discriminator}"
        },
        "channel_id": str(interaction.channel_id),
        "guild_id": str(interaction.guild_id),
        "guild_name": interaction.guild.name if interaction.guild else None,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    try:
        resp = requests.post(LINDY_WEBHOOK_URL, json=payload, timeout=15)
        text = None
        try:
            data = resp.json()
            text = data.get("message")
        except Exception:
            pass

        if resp.ok:
            await interaction.followup.send(text or f"Sprint request for **{project}** sent to Lindy.")
        else:
            await interaction.followup.send(f"⚠️ Lindy webhook returned {resp.status_code}. Sent project: **{project}**")
    except Exception as e:
        await interaction.followup.send(f"⚠️ Could not reach Lindy. Error: `{e}`")

# Add the command to either a specific guild tree or global
if GUILD_ID:
    client.tree.add_command(sprint, guild=discord.Object(id=int(GUILD_ID)))
else:
    client.tree.add_command(sprint)

if __name__ == "__main__":
    client.run(DISCORD_BOT_TOKEN)
