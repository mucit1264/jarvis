# JARVIS Core API / WebSocket Dokümantasyonu
## REST
| Metod | Yol | Açıklama |
|---|---|---|
| GET  | `/health` | Durum + yüklü eklentiler (auth gerekmez) |
| GET  | `/pair?ws_url=http://IP:8765` | Cihaz eşleştirme: döner `{token, link, qr_base64}`. QR'ı telefondan okut → token cihaza kaydedilir |
| POST | `/ask` | Basit REST: gövde `{"text": "..."}` → `{"reply", "via"}` (via: eklenti adı / `llm` / `error`). LLM erişilemezse bağlantı çökmez, `error` yanıtı döner |
| POST | `/admin/plugins/reload` | `plugins/` klasörüne atılan yeni .py'yi canlı yükler |
## WebSocket `/ws?token=<pairing_token>`
İstemciden sunucuya:
```json
{"text": "saat kaç"}
{"type": "audio", "data": "<base64 WAV>"}   // sunucuda faster-whisper ile STT yapılır
```
Sunucudan istemciye:
```json
{"type": "transcript", "text": "saat kaç"}
{"type": "reply", "text": "Şu an saat 14:32...", "via": "time"}   // via: eklenti adı veya "llm"
```
## İşleyiş
1. Mesaj önce eklentilere gider (`META.commands` içindeki anahtar kelime eşleşirse).
2. Eşleşme yoksa: kısa süreli hafıza + ChromaDB'den anımsatmalar eklenip LLM'e gönderilir.
3. "hatırla/remember" içeren cümleler uzun süreli vektör hafızaya yazılır.
## Bağlantı örnekleri
- **Masaüstü (Tauri)**: `app.js` içindeki `server = ws://localhost:8765/ws`, token `~/.jarvis/client.json`.
- **Mobil (PWA)**: `pair()` çağrısı `/pair`'dan token alır, localStorage'a yazar, WS'ye bağlanır.
- **Ev dışı**: Core makinesinde `tailscale up` → telefonda `SERVER = http://100.x.y.z:8765`. Port açma yok, WireGuard şifreli.
