#!/usr/bin/env bash
# JARVIS kurulumu:  curl -sSL <repo>/install.sh | bash
set -euo pipefail
JARVIS_DIR="${JARVIS_DIR:-$HOME/jarvis}"
echo "==> JARVIS Core kuruluyor: $JARVIS_DIR"
# 1) Bağımlılıklar (Python 3.11+ gerekli)
if command -v apt-get >/dev/null; then sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv ffmpeg git
elif command -v brew >/dev/null; then brew install python ffmpeg git
else echo "Python 3.11+, ffmpeg ve git'i elle kurun."; fi
# 2) Proje (zip'ten de çalışır: bu dosyalar zaten mevcut klasördeyse atla)
if [ ! -d "$JARVIS_DIR/server" ]; then
  REPO_URL="${JARVIS_REPO:-https://github.com/SENIN_HESAP/jarvis.git}"
  git clone "$REPO_URL" "$JARVIS_DIR" || { echo "Repo bulunamadı; zip'i $JARVIS_DIR içine açın ve tekrar çalıştırın."; exit 1; }
fi
cd "$JARVIS_DIR/server"
# 3) venv + bağımlılıklar
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# 4) Sistem servisi (Linux: systemd, macOS: launchd)
if command -v systemctl >/dev/null; then
  mkdir -p ~/.config/systemd/user
  cat > ~/.config/systemd/user/jarvis.service <<EOF
[Unit]
Description=JARVIS Core
[Service]
WorkingDirectory=$JARVIS_DIR/server
ExecStart=$JARVIS_DIR/server/.venv/bin/python main.py
Restart=always
[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload && systemctl --user enable --now jarvis
  echo "==> systemd servisi başlatıldı"
else
  echo "==> Başlatmak için: cd $JARVIS_DIR/server && source .venv/bin/activate && python main.py"
fi
echo "==> Bitti. Health check: curl http://localhost:8765/health"
