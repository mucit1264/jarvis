let ws, SERVER = localStorage.server || location.origin, token = localStorage.token || "";
function connect() {
  ws = new WebSocket(`${SERVER.replace("http","ws")}/ws?token=${token}`);
  ws.onmessage = (e) => { const m = JSON.parse(e.data);
    if (m.type === "reply") { add("jarvis", m.text); talk(m.text); } };
  ws.onclose = () => setTimeout(connect, 2000);
}
function add(who, t) { const d = document.createElement("div");
  d.className = "msg " + (who === "me" ? "me" : ""); d.textContent = t;
  document.getElementById("chat").append(d); }
function uiSend() { const t = document.getElementById("txt").value;
  add("me", t); ws.send(JSON.stringify({ text: t })); document.getElementById("txt").value = ""; }
async function speak() {
  const rec = new MediaRecorder(await navigator.mediaDevices.getUserMedia({ audio: true }));
  const ch = []; rec.ondataavailable = (e) => ch.push(e.data);
  rec.start(); await new Promise(r => setTimeout(r, 4000)); rec.stop();
  await new Promise(r => rec.onstop = r);
  const b = new Uint8Array(await new Blob(ch).arrayBuffer());
  let s = ""; for (let i = 0; i < b.length; i += 8192)
    s += String.fromCharCode(...b.subarray(i, i + 8192));
  ws.send(JSON.stringify({ type: "audio", data: btoa(s) }));
}
function talk(text) { const u = new SpeechSynthesisUtterance(text); speechSynthesis.speak(u); }
// QR ile eşleşme: sunucudan token al, QR'ı göster
async function pair() {
  const r = await fetch(`${SERVER}/pair?ws_url=${encodeURIComponent(SERVER)}`).then(r => r.json());
  token = r.token; localStorage.token = token;
  add("jarvis", "Eslesti! Artik komut yazabilir veya mikrofona basabilirsin.");
  connect();   // token alindi, hemen baglan
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
if (token) connect();
