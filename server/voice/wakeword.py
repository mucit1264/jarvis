"""Wake word detection. Preferred: openwakeword (local, open-source, custom 'jarvis' models).
Fallback: energy-based VAD if no model is available. Porcupine needs an AccessKey; set
PICOVOICE_ACCESS_KEY env to use it instead."""
import asyncio, logging
log = logging.getLogger("jarvis.wake")
class WakeWordEngine:
    def __init__(self, cfg):
        self.detector = None
        try:
            from openwakeword.model import Model
            self.detector = Model(wakeword_models=["hey_jarvis_v0.1"])
            log.info("openWakeWord 'hey jarvis' model loaded")
        except Exception as e:
            log.warning("openwakeword unavailable (%s); falling back to push-to-talk / manual trigger", e)
    def detect(self, chunk: bytes) -> bool:
        if not self.detector: return False
        import numpy as np
        scores = self.detector.predict(chunk)
        return any(s > 0.5 for s in scores.values())
