import json, os, secrets
CONFIG_PATH = os.environ.get("JARVIS_CONFIG", os.path.expanduser("~/.jarvis/config.json"))
DEFAULTS = {
    "host": "0.0.0.0", "port": 8765,
    "llm": {"provider": "ollama", "model": "llama3.1:8b", "base_url": "http://localhost:11434/v1"},
    "memory": {"short_term_turns": 20, "db_path": "~/.jarvis/memory"},
    "voice": {"wake_word": "jarvis", "stt_model": "small", "tts": "piper",
              "whisper_device": "cpu", "sample_rate": 16000},
    "pairing_token": None,  # ilk açılışta otomatik üretilir
    "plugins_dir": "plugins"
}
def load():
    cfg = dict(DEFAULTS)
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f: cfg.update(json.load(f))
    else:
        # İlk açılış: güvenli master token otomatik üretilir (her zaman token zorunlu)
        cfg["pairing_token"] = secrets.token_urlsafe(24)
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        with open(CONFIG_PATH, "w") as f: json.dump(cfg, f, indent=2)
        print(f"[jarvis] Master token üretildi ve {CONFIG_PATH} içine yazildi:")
        print(f"[jarvis]   {cfg['pairing_token']}")
        print("[jarvis] Tüm istemciler bu token ile baglanir; ya da sunucuda")
        print("[jarvis] GET /pair ile cihaz-basina tek kullanımlık QR token uretin.")
    if not cfg.get("pairing_token"):  # eski CHANGE_ME satırı varsa güvenli tokena yükselt
        cfg["pairing_token"] = secrets.token_urlsafe(24)
        with open(CONFIG_PATH, "w") as f: json.dump(cfg, f, indent=2)
        print(f"[jarvis] Eski/acik token güvenli token ile degistirildi: {cfg['pairing_token']}")
    return cfg
