import httpx
from .base import LLMProvider
class GeminiProvider(LLMProvider):
    name = "gemini"
    def __init__(self, cfg):
        self.api_key = cfg["api_key"]; self.model = cfg.get("model", "gemini-2.0-flash")
    async def chat(self, messages, **kw):
        m = [{"role": "model" if x["role"] == "assistant" else "user", "parts": [{"text": x["content"]}]}
             for x in messages]
        async with httpx.AsyncClient(timeout=120) as c:
            r = await c.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}",
                json={"contents": m})
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
