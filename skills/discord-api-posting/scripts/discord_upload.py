#!/usr/bin/env python3
"""Upload files to a Discord channel via discord.py (the reliable route).

Uses the Hermes gateway's own venv, which has discord.py installed. Sends all
paths in one message and prints the resulting attachment list.

Usage:
    <gateway-venv>/bin/python discord_upload.py <channel_id> <file> [file ...]

Optional env:
    DISCORD_BOT_TOKEN  (else read from ~/.hermes/.env)

Set DISCORD_UPLOAD_CONTENT to override the message body.
"""
from __future__ import annotations

import os
import sys


def load_token() -> str:
    env = os.environ.get("DISCORD_BOT_TOKEN")
    if env:
        return env.strip()
    path = os.path.expanduser("~/.hermes/.env")
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("DISCORD_BOT_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("no DISCORD_BOT_TOKEN found")


async def main(channel_id: str, paths: list[str]) -> None:
    import discord

    content = os.environ.get(
        "DISCORD_UPLOAD_CONTENT", "**Files attached.**"
    )
    client = discord.Client(intents=discord.Intents.default())
    # login() initialises the HTTP layer; start() and `async with` do not.
    await client.login(load_token())
    try:
        # fetch_channel, not get_channel: threads are often not cached.
        channel = await client.fetch_channel(int(channel_id))
        files = [
            discord.File(p, filename=os.path.basename(p))
            for p in paths
            if os.path.isfile(p)
        ]
        if not files:
            raise SystemExit("no readable files among: " + ", ".join(paths))
        msg = await channel.send(content=content, files=files)
        print("SENT message_id:", msg.id)
        for a in msg.attachments:
            print(f"   {a.filename}  {a.size} bytes")
        if len(msg.attachments) != len(files):
            raise SystemExit(
                f"WARNING: sent {len(files)} but Discord stored {len(msg.attachments)}"
            )
    finally:
        await client.close()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    import asyncio

    asyncio.run(main(sys.argv[1], sys.argv[2:]))
