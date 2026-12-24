"""JARVIS Core Server: FastAPI + WebSocket brain. Clients (desktop tray app, mobile PWA)
connect over WS; plugins handle commands, LLM handles everything else."""
import asyncio, base64, json, logging, os, secrets, sys, urllib.parse
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Query
from fastapi.responses import HTMLResponse
import qrcode, io
from config import load
from plugin_manager import PluginManager
from llm import build as build_llm
from memory import ShortTermMemory, LongTermMemory
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
log = logging.getLogger("jarvis")
cfg = load()
app = FastAPI(title="JARVIS Core")
plugins = PluginManager(cfg["plugins_dir"]); plugins.load_all()
llm = build_llm(cfg["llm"])
stm = ShortTermMemory(cfg["memory"]["short_term_turns"])
ltm = LongTermMemory(os.path.expanduser(cfg["memory"]["db_path"]))
PAIRED = set()          # tokens of paired devices

# --- Mobil PWA istemcisi sunucudan servis edilir: http://<pc-ip>:8765/app ---
_PWA_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "..", "clients", "mobile-pwa"))
if os.path.isdir(_PWA_DIR):
    from fastapi.staticfiles import StaticFiles
    app.mount("/app", StaticFiles(directory=_PWA_DIR, html=True), name="pwa")
    @app.get("/")
    async def root():
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/app")
    log.info("mobil PWA istemcisi /app altinda servis ediliyor")

@app.get("/health")
async def health(): return {"status": "ok", "plugins": [p.meta for p in plugins.plugins]}
@app.post("/ask")
async def ask(payload: dict):   # REST: {"text": "..."} -> {"reply": "...", "via": "..."}
    try:
        reply, via = await process(payload.get("text", ""), stm)
    except Exception as e:
        log.error("process hatasi: %s", e)
        reply, via = ("LLM saglayicisina su an erisilemiyor.", "error")
    return {"reply": reply, "via": via}

@app.post("/admin/plugins/reload")
async def reload_plugins(): return plugins.hot_reload()
@app.get("/pair")
async def pair(ws_url: str):   # clients call: /pair?ws_url=http://192.168.1.10:8765
    token = secrets.token_urlsafe(16); PAIRED.add(token)
    link = f"jarvis://pair?server={urllib.parse.quote(ws_url)}&token={token}"
    img = qrcode.QRCode(); img.add_data(link); img.make()
    buf = io.BytesIO(); img.make_image().save(buf, format="PNG")
    return {"token": token, "link": link,
            "qr_base64": base64.b64encode(buf.getvalue()).decode()}
@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    token = ws.query_params.get("token", "")
    if token not in PAIRED and token != cfg["pairing_token"]:
        await ws.close(code=4401)   # el sıkışma sırasında reddet (token her zaman zorunlu)
        return
    await ws.accept()
    stm_session = ShortTermMemory(cfg["memory"]["short_term_turns"])
    try:
        while True:
            msg = json.loads(await ws.receive_text())
            if msg.get("type") == "audio":
                # client streams base64 wav -> STT -> process as text
                path = "/tmp/jarvis_in.wav"
                with open(path, "wb") as f: f.write(base64.b64decode(msg["data"]))
                from voice.stt import STT
                stt = _get_stt()
                text = await asyncio.to_thread(stt.transcribe, path)
                await ws.send_text(json.dumps({"type": "transcript", "text": text}))
            else:
                text = msg.get("text", "")
            try:
                reply, via = await process(text, stm_session)
            except Exception as e:
                log.error("process hatasi: %s", e)
                reply, via = ("LLM saglayicisina su an erisilemiyor. "
                              "~/.jarvis/config.json icindeki llm ayarlarini kontrol edin.", "error")
            await ws.send_text(json.dumps({"type": "reply", "text": reply, "via": via}))
    except WebSocketDisconnect:
        log.info("client disconnected")
_stt = None
def _get_stt():
    global _stt
    if not _stt:
        from voice.stt import STT; _stt = STT(cfg["voice"])
    return _stt
async def process(text, session):
    if not text: return "Sizi duyamadım.", "core"
    hit = await plugins.dispatch(text, {"cfg": cfg})
    if hit: return hit
    facts = ltm.recall(text)
    context = "\n".join(f"hatırlanan: {t}" for t, d in facts if d < 0.6)
    session.add("user", text)
    msgs = session.messages()
    if context:
        msgs = [{"role": "system", "content": "Bunları hatırla:\n" + context}] + msgs
    reply = await llm.chat(msgs)
    session.add("assistant", reply)
    if any(w in text.lower() for w in ("hatırla", "remember", "not et")):
        ltm.remember(text)
    return reply, "llm"
if __name__ == "__main__":
    log.info("JARVIS core starting: %s plugins", len(plugins.plugins))
    uvicorn.run(app, host=cfg["host"], port=cfg["port"])
