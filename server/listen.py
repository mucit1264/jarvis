"""Yerel ses dinleme döngüsü (opsiyonel daemon): mikrofon -> openWakeWord('hey jarvis')
-> faster-whisper STT -> Core'a HTTP ile gönder -> TTS ile sesli yanıt.
Çalıştır: python listen.py   (Core sunucusu ayrıca açık olmalı)"""
import asyncio, json, os, sys, urllib.request, wave
import numpy as np
from config import load
cfg = load()
SR = cfg["voice"]["sample_rate"]
async def main():
    import sounddevice as sd
    from voice.wakeword import WakeWordEngine
    from voice.stt import STT
    from voice.tts import TTS
    wake, stt, tts = WakeWordEngine(cfg["voice"]), STT(cfg["voice"]), TTS(cfg["voice"])
    print(f"JARVIS dinliyor (wake word: {cfg['voice']['wake_word']})...")
    def cb(indata, frames, t, status):
        if status: print(status)
        if wake.detector is not None:
            scores = wake.detector.predict(np.int16(indata[:, 0]).tobytes())
            if any(s > 0.5 for s in scores.values()):
                print("WAKE WORD! (dinlemeye geçiliyor)")
                asyncio.get_event_loop().call_soon_threadsafe(queue.put_nowait, True)
    queue: asyncio.Queue = asyncio.Queue()
    with sd.RawInputStream(samplerate=SR, blocksize=1280, dtype="int16",
                           channels=1, callback=cb):
        while True:
            await queue.get()   # wake word tetiklenene kadar bekle
            # 4 sn kayıt
            import tempfile
            path = tempfile.mktemp(suffix=".wav")
            data = sd.rec(int(SR * 4), samplerate=SR, channels=1, dtype="int16")
            sd.wait()
            with wave.open(path, "wb") as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
                f.writeframes(data.tobytes())
            text = stt.transcribe(path)
            print("SEN:", text)
            if not text: continue
            # Core'a gönder
            req = urllib.request.Request(f"http://localhost:{cfg['port']}/ask",
                data=json.dumps({"text": text}).encode(),
                headers={"Content-Type": "application/json"})
            reply = json.loads(urllib.request.urlopen(req, timeout=60).read())["reply"]
            print("JARVIS:", reply)
            audio = await tts.speak(reply)
            os.system(f'aplay "{audio}"' if sys.platform == "linux" else f'afplay "{audio}"')
if __name__ == "__main__":
    asyncio.run(main())
