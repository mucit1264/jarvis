from .base import LLMProvider
from .openai_compat import OpenAICompatProvider
from .anthropic import AnthropicProvider
from .gemini import GeminiProvider
REGISTRY = {"openai": OpenAICompatProvider, "ollama": OpenAICompatProvider,
            "llamacpp": OpenAICompatProvider, "anthropic": AnthropicProvider, "gemini": GeminiProvider}
def build(cfg):
    prov = cfg.get("provider", "ollama").lower()
    cls = REGISTRY.get(prov)
    if not cls: raise ValueError(f"unknown provider {prov}")
    return cls(cfg)
