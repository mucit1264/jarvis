# Kurulum (Tauri, ~10 MB native binary)
# Gereksinim: Rust + Tauri CLI:  cargo install tauri-cli --version "^2"
cd clients/desktop-tauri
npm create tauri-app@latest . -- --template vanilla   # ilk iskelet için (mevcut dosyalarla birleşir)
cargo tauri build            # Windows: .msi/.exe | macOS: .dmg | Linux: .AppImage/.deb
# Global kısayol Alt+Space ile açılır, tepsi ikonundan çıkılır.
