"""faster-whisper STT, fully local."""
class STT:
    def __init__(self, cfg):
        from faster_whisper import WhisperModel
        self.model = WhisperModel(cfg.get("stt_model", "small"),
                                   device=cfg.get("whisper_device", "cpu"), compute_type="int8")
    def transcribe(self, wav_path):
        segs, _ = self.model.transcribe(wav_path, language=None)
        return " ".join(s.text for s in segs).strip()
