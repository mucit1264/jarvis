"""Example plugin: ask Jarvis for the time or date. Copy this file to add a new skill."""
from datetime import datetime
META = {"name": "time", "description": "Tells current time and date",
        "commands": ["saat kaç", "what time", "hangi gün", "what's the date", "bugün ne"]}
async def handle(text: str, ctx: dict) -> str:
    now = datetime.now()
    return f"Şu an saat {now:%H:%M}, gün {now:%d %B %Y %A}."
