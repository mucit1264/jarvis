# JARVIS — Kişisel, Açık Kaynak, Çapraz Platform Yapay Zeka Asistanı
Tek merkez (ev sunucun/PC'n) konuşur; masaüstü ve mobil istemciler bağlanır.
## Hızlı başlangıç
- **Linux/macOS**: `curl -sSL <repo>/install.sh | bash`
- **Windows (yönetici PowerShell)**: `irm <repo>/install.ps1 | iex`
- **Docker**: `cd deploy && docker compose up -d` (yerel LLM: `--profile local-llm`)
## Mimari
- `server/` — FastAPI Core: plugin_manager (otomatik eklenti keşfi), provider-agnostic LLM
  (Ollama/llama.cpp/OpenAI/Gemini/Anthropic), kısa+uzun süreli hafıza, ses katmanı
  (openWakeWord / faster-whisper / Piper-EdgeTTS).
- `clients/desktop-tauri/` — Tauri tepsi istemcisi (Win/macOS/Linux native binary, Alt+Space).
- `clients/mobile-pwa/` — Android+iOS PWA istemcisi (QR eşleşme, sesli komut).
- `deploy/` — install.sh / install.ps1 / Dockerfile / docker-compose.yml.
## Yeni özellik eklemek
`server/plugins/` altına tek bir .py bırak:
```python
META = {"name": "hava", "commands": ["hava durumu", "weather"]}
async def handle(text, ctx): return "Bugün güneşli."
```
Sonra `curl -X POST localhost:8765/admin/plugins/reload` — bitti.
## LLM değiştirmek
`~/.jarvis/config.json` → `llm.provider`: "ollama" (varsayılan, tamamen yerel) | "openai" | "anthropic" | "gemini".
Yerel: `ollama pull llama3.1:8b` + `docker compose --profile local-llm up -d`.

    ## Sesli asistan döngüsü (wake word)
    Core + dinleme daemon'ı birlikte çalışır:
    ```bash
    cd server && source .venv/bin/activate
    python main.py &      # çekirdek
    python listen.py      # "hey jarvis" dinler, STT -> Core -> TTS yanıtlar
    ```
    ## Test
    ```bash
    cd server && python -m pytest tests/ -v   # 4 test: eklenti yönlendirme, hafıza, LLM registry
    ```
    ## Güvenlik
    - Token **her zaman zorunludur** (varsayılan açık mod kaldırıldı). İlk açılışta sunucu rastgele bir
      master token üretir, konsola basar ve `~/.jarvis/config.json`'a yazar.
    - Tüm cihazlar master token ile ya da `GET /pair` ile üretilen cihaz-başına QR token ile bağlanır.
    - Sahte/eksik token WS el sıkışmasında reddedilir (otomatik testle doğrulandı).
    - `POST /ask` REST ucu: `{"text": "saat kaç"}` → `{"reply": "...", "via": "time|llm|error"}`.

    ## Telefona kurulum (Android/iOS, 2 dakika)
    1. Core'u bir bilgisayarda kur ve çalıştır (yukarıdaki tek satır).
    2. Bilgisayarın yerel IP'sini bul (`ip a` / `ipconfig`) — ör. `192.168.1.10`.
    3. Telefonda aynı Wi-Fi'da `http://192.168.1.10:8765` adresini aç → PWA otomatik açılır,
       "QR ile Eşleş" düğmesine bas → token kaydedilir, bağlantı kurulur.
    4. Tarayıcı menüsünden "Ana ekrana ekle" → tam ekran uygulama olur (ikonu ile birlikte).
    Ev dışından bağlanmak için bilgisayara Tailscale kur; telefonda aynı adrese
    `http://100.x.y.z:8765` (tailnet IP) yaz.
