"""TTS: Piper (local, low latency) or edge-tts (cloud, very natural)."""
import asyncio, os, tempfile
class TTS:
    def __init__(self, cfg):
        self.engine = cfg.get("tts", "piper"); self.voice = cfg.get("tts_voice", "en_US-lessac-medium")
        self._piper = None
    def _get_piper(self):
        if not self._piper:
            from piper import PiperVoice
            self._piper = PiperVoice.load(self.voice + ".onnx")
        return self._piper
    async def speak(self, text) -> str:
        """Returns path to a wav file to stream to the client."""
        if self.engine == "edge":
            import edge_tts
            path = tempfile.mktemp(suffix=".mp3")
            await edge_tts.Communicate(text, self.voice.replace("piper-", "")).save(path)
            return path
        piper = await asyncio.to_thread(self._get_piper)
        path = tempfile.mktemp(suffix=".wav")
        with open(path, "wb") as f:
            await asyncio.to_thread(piper.synthesize, text, f)
        return path
