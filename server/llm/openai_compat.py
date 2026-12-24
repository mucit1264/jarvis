"""OpenAI-compatible client: works with OpenAI, Ollama (/v1), llama.cpp server, LM Studio, vLLM."""
import httpx
from .base import LLMProvider
class OpenAICompatProvider(LLMProvider):
    def __init__(self, cfg):
        self.base_url = cfg.get("base_url", "https://api.openai.com/v1").rstrip("/")
        self.api_key = cfg.get("api_key", "ollama")
        self.model = cfg.get("model", "llama3.1:8b")
    async def chat(self, messages, temperature=0.7, **kw):
        async with httpx.AsyncClient(timeout=120) as c:
            r = await c.post(f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": self.model, "messages": messages, "temperature": temperature, **kw})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
