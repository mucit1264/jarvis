# Mobil istemci (PWA — Android + iOS tek kod tabanı)
1. Bu klasörü Core sunucusunun `static/` dizinine kopyala veya herhangi bir https host'a (ör. Cloudflare Pages) koy.
2. Telefonda sayfayı aç -> "QR ile Eşleş" -> Core'un `/pair` endpoint'inden QR okunur, token cihaza kaydedilir.
3. "Ana ekrana ekle" (PWA install) -> tam ekran uygulama, offline kabuk, push bildirim desteği.
# Ev dışı erişim: Core makinesine Tailscale kur (tailscale up) ve SERVER'ı
# http://100.x.y.z:8765 gibi tailnet adresine ayarla — şifreli tünel, port açmaya gerek yok.
# Not: iOS Safari mikrofon erişimi için https gerekir; tailnet https veya Lets Encrypt kullan.
