# Hei Hei Bot (Python) — `/sprint` → Lindy

This is a minimal **Discord slash-command bot** written in Python (`discord.py` 2.x).
It registers a `/sprint` command that forwards the project name to your **Lindy workflow/webhook** and replies in-channel.

---

## 1) Requirements
- Python 3.10+
- A Discord Application with a **Bot** created (Developer Portal)
- Your bot must be invited to your server with scopes: `bot applications.commands`
- Permissions needed in the target channel: **Send Messages**, **Use Application Commands**

## 2) Setup
```bash
# From this folder:
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and fill in your values
```

### .env values
- `DISCORD_BOT_TOKEN` — from Developer Portal → Bot → Reset/Copy Token
- `DISCORD_CLIENT_ID` — Application ID (used only for reference here)
- `DISCORD_GUILD_ID` — **Server (Guild) ID** for fast per-guild command sync
- `LINDY_WEBHOOK_URL` — your Lindy incoming endpoint to receive the payload

## 3) Run the bot
```bash
python src/main.py
```
On first run the bot will **sync** the `/sprint` command to your guild in a few seconds.
In Discord, type:
```
/sprint project: Website Revamp Q4
```

## 4) What it sends to Lindy
Payload example:
```json
{
  "command": "sprint",
  "project": "Website Revamp Q4",
  "user": {"id": "123", "username": "Tas#0001"},
  "channel_id": "456",
  "guild_id": "1181726710840954920",
  "guild_name": "Hello World AI Community",
  "timestamp": "2025-09-18T00:00:00.000Z"
}
```

## 5) Notes
- Slash commands do **not** require the Message Content Intent.
- If you later add message listeners, enable Privileged Gateway Intents in the Developer Portal.
- If commands don’t appear: ensure the bot is in your server and that `DISCORD_GUILD_ID` is correct, then restart the bot.
