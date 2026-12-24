# JARVIS Kurulum Rehberi (Bilgisayar + Telefon)

> Her şeyin kaynağı: https://github.com/mucit1264/jarvis
> Beyin ("Core") bir bilgisayarda çalışır; telefon ve diğer cihazlar ona bağlanır.

## 1. BİLGİSAYARA CORE KURULUMU

### Linux (Ubuntu/Debian/Mint) — tek satır
````bash
curl -sSL https://raw.githubusercontent.com/mucit1264/jarvis/main/deploy/install.sh | bash
````
Kurulum biterken systemd servisi otomatik başlar. Kontrol:
````bash
curl http://localhost:8765/health
````

### macOS — tek satır
````bash
curl -sSL https://raw.githubusercontent.com/mucit1264/jarvis/main/deploy/install.sh | bash
# servisi elle başlat:
cd ~/jarvis/server && source .venv/bin/activate && python main.py
````

### Windows 10/11 — tek satır (YÖNETİCİ PowerShell)
````powershell
irm https://raw.githubusercontent.com/mucit1264/jarvis/main/deploy/install.ps1 | iex
````
Oturum açtığında Core otomatik başlar (Görev Zamanlayıcı "JARVIS" görevi).

### Docker ile (tüm platformlar)
````bash
git clone https://github.com/mucit1264/jarvis
cd jarvis/deploy
docker compose up -d                       # sadece Core
docker compose --profile local-llm up -d   # Core + yerel Ollama (llama3.1:8b ~5GB)
docker exec -it $(docker ps -qf name=ollama) ollama pull llama3.1:8b
````

### İlk açılışta MASTER TOKEN
Core ilk kez başladığında rastgele bir token üretir ve konsola basar:
````
[jarvis] Master token üretildi ve ~/.jarvis/config.json içine yazildi:
[jarvis]   AbCdEf...   <- BUNU KOPYALA
````
Windows'ta: `%USERPROFILE%\.jarvis\config.json` içindeki `pairing_token` değeri.
Bunu not et — telefon/bilgisayar istemcilerinde kullanacaksın. (Telefon için buna ihtiyacın yok:
"QR ile Eşleş" düğmesi kendisi token alır.)

## 2. TELEFONA KURULUM (Android + iOS, ~2 dakika)

1. Bilgisayarın yerel IP adresini bul:
   - Linux/macOS: `ip a | grep "inet "` → örn. `192.168.1.10`
   - Windows: `ipconfig` → "IPv4 Address"
2. Telefonda **aynı Wi-Fi'a bağlıyken** tarayıcıda şunu aç:
   ````
   http://192.168.1.10:8765
   ````
   (JARVIS ekranı otomatik açılır — Core, PWA'yı kendisi servis eder.)
3. **"QR ile Eşleş"** düğmesine bas → "Eslesti!" yazacak, bağlantı hazır.
4. Tarayıcı menüsü → **"Ana ekrana ekle" / "Add to Home Screen"** → ikonlu uygulama olur.
   - Android: Chrome menü ⟶ Ana ekrana ekle
   - iOS: Safari paylaş ⟶ Ana Ekrana Ekle

Artık telefonundan yazılı komut gönderebilir, 🎙️ düğmesiyle sesli komut verebilirsin
(STT bilgisayarda faster-whisper ile yerel çalışır).

## 3. MASAÜSTÜ İSTEMCİSİ (Windows/macOS/Linux tepsi uygulaması)

````bash
# Rust kurulu olmalı: https://rustup.rs
cd jarvis/clients/desktop-tauri
npm install
npm run tauri build
````
Çıkan dosyalar: Windows `.msi`, macOS `.dmg`, Linux `.AppImage`.
Kurulumdan sonra token'ı `localStorage` yerine kalıcı yapmak için `ui/app.js` içindeki
`TOKEN` sabitini master token ile değiştir. Alt+Space ile açılır, tepside çalışır.

## 4. EV DIŞINDAN (iş, tatil, mobil veri)

Bilgisayara Tailscale kur (ücretsiz):
````bash
curl -fsSL https://tailscale.com/install.sh | sh && sudo tailscale up
````
Telefona Tailscale uygulamasını kur, aynı hesapla gir. Telefonda JARVIS'i
`http://100.x.y.z:8765` (bilgisayarın tailnet IP'si, `tailscale ip` ile öğrenilir)
adresiyle kullan — şifreli tünel, modemde port açmak gerekmez.

## 5. YENİ ÖZELLİK EKLEMEK (örnek)

`server/plugins/` klasörüne tek dosya at:
```python
# server/plugins/hava.py
META = {"name": "hava", "commands": ["hava durumu", "weather"]}
async def handle(text: str, ctx: dict) -> str:
    return "Bugün 22 derece ve güneşli."  # buraya gerçek API çağrısı yaz
````
Sonra: `curl -X POST http://localhost:8765/admin/plugins/reload` — sunucuyu
yeniden başlatmaya gerek yok.

## 6. LLM DEĞİŞTİRMEK

`~/.jarvis/config.json` (Windows: `%USERPROFILE%\.jarvis\config.json`):
```json
"llm": {
  "provider": "ollama",                    // veya openai | anthropic | gemini
  "model": "llama3.1:8b",
  "base_url": "http://localhost:11434/v1", // Ollama adresi
  "api_key": "sk-..."                      // bulut sağlayıcı için
}
````
Sonra servisi yeniden başlat. Tamamen yerel/ücretsiz: Ollama'yı bırak, hiçbir
anahtar girmen gerekmez.

## SORUN GIDERME

| Belirti | Çözüm |
|---|---|
| `curl localhost:8765/health` yanıt vermiyor | `systemctl --user status jarvis` (Linux) / Görev Zamanlayıcı'da "JARVIS" (Windows) |
| Telefon sayfayı açmıyor | Bilgisayar güvenlik duvarında 8765 portuna izin ver; IP'yi yeniden kontrol et |
| "Eslesti!" ama yanıt gelmiyor | LLM ayarlarını kontrol et (5. bölüm); `journalctl --user -u jarvis` ile log |
| Mikrofon çalışmıyor (iOS Safari) | iOS https gerektirir — Tailscale'in `tailscale cert`'ı ile veya yerel ağda Chrome kullan |
