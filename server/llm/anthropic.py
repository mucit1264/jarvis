import httpx
from .base import LLMProvider
class AnthropicProvider(LLMProvider):
    name = "anthropic"
    def __init__(self, cfg):
        self.api_key = cfg["api_key"]; self.model = cfg.get("model", "claude-sonnet-4-5")
    async def chat(self, messages, system=None, **kw):
        async with httpx.AsyncClient(timeout=120) as c:
            r = await c.post("https://api.anthropic.com/v1/messages",
                headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"},
                json={"model": self.model, "max_tokens": 1024, "system": system or "You are Jarvis.",
                      "messages": messages})
            r.raise_for_status(); return r.json()["content"][0]["text"]
