// Basit PWA service worker: offline kabuk + push bildirimi
self.addEventListener("install", (e) => self.skipWaiting());
self.addEventListener("fetch", (e) => e.respondWith(fetch(e.request).catch(() => caches.match(e.request))));
self.addEventListener("push", (e) => {
  const d = e.data ? e.data.json() : {};
  self.registration.showNotification(d.title || "JARVIS", { body: d.body || "" });
});
