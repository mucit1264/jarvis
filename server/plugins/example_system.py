"""Example plugin: local system stats via the ctx dict."""
import shutil, os
META = {"name": "system", "description": "System health of the machine running the core",
        "commands": ["sistem durumu", "system status", "disk dolu mu", "disk usage"]}
async def handle(text: str, ctx: dict) -> str:
    u = shutil.disk_usage(os.path.expanduser("~"))
    return (f"Disk: {u.used//2**30} GB / {u.total//2**30} GB used "
            f"({100*u.used/u.total:.0f}%). CPU/RAM via psutil if installed.")
