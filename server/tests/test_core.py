"""Çekirdek dikiş testleri: eklenti yönlendirme + hafıza roundtrip + LLM registry."""
import os, sys, tempfile, asyncio
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from plugin_manager import PluginManager
from memory import ShortTermMemory, LongTermMemory
from llm import REGISTRY

def test_plugin_dispatch_match_and_fallthrough():
    pm = PluginManager("plugins"); pm.load_all()
    assert len(pm.plugins) >= 2
    hit = asyncio.run(pm.dispatch("saat kaç"))
    assert hit is not None and hit[1] == "time"
    assert asyncio.run(pm.dispatch("random bir cümle")) is None

def test_long_term_memory_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        ltm = LongTermMemory(d)
        ltm.remember("Kullanicinin dogum gunu 12 Mart")
        res = ltm.recall("dogum gunu ne zaman?")
        assert res and "12 Mart" in res[0][0]

def test_short_term_memory_window():
    stm = ShortTermMemory(3)
    for i in range(5): stm.add("user", str(i))
    assert len(stm.messages()) == 3

def test_llm_registry():
    for prov in ("ollama", "openai", "anthropic", "gemini", "llamacpp"):
        assert prov in REGISTRY
