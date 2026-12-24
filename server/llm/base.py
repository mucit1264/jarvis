class LLMProvider:
    name = "base"
    async def chat(self, messages: list, **kw) -> str:
        raise NotImplementedError
