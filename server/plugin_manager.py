"""Auto-discovering plugin loader. Drop a .py file in plugins/ - it becomes a skill.
A plugin must define: META = {"name": str, "description": str, "commands": [str]}
and async def handle(text: str, ctx: dict) -> str (return the reply)."""
import importlib.util, inspect, os, sys, logging
log = logging.getLogger("jarvis.plugins")
class Plugin:
    def __init__(self, meta, fn): self.meta, self.fn = meta, fn
    def matches(self, text):
        return any(c.lower() in text.lower() for c in self.meta.get("commands", []))
class PluginManager:
    def __init__(self, plugins_dir="plugins"):
        self.plugins_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), plugins_dir)
        self.plugins = []
    def load_all(self):
        self.plugins.clear()
        sys.path.insert(0, os.path.dirname(self.plugins_dir))
        for fname in sorted(os.listdir(self.plugins_dir)):
            if not fname.endswith(".py") or fname.startswith("_"): continue
            name = fname[:-3]
            try:
                spec = importlib.util.spec_from_file_location(f"jarvis_plugin_{name}",
                    os.path.join(self.plugins_dir, fname))
                mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
                meta = getattr(mod, "META", None)
                fn = getattr(mod, "handle", None)
                if not (meta and fn): log.warning("%s: META/handle missing, skipped", fname); continue
                if not inspect.iscoroutinefunction(fn):
                    log.warning("%s: handle must be async, skipped", fname); continue
                self.plugins.append(Plugin(meta, fn))
                log.info("loaded plugin: %s (%s)", meta.get("name"), fname)
            except Exception as e:
                log.error("plugin %s failed: %s", fname, e)
        return [p.meta for p in self.plugins]
    async def dispatch(self, text, ctx=None):
        """Route text to first matching plugin; return (reply, plugin_name) or None."""
        for p in self.plugins:
            if p.matches(text):
                return (await p.fn(text, ctx or {}), p.meta["name"])
        return None
    def hot_reload(self):
        return self.load_all()
