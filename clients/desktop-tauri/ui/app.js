    // Tauri istemci mantığı: WS bağlantısı + metin + base64 ses akışı
    let ws;
    const SERVER = localStorage.server || "ws://localhost:8765/ws";
    const TOKEN = localStorage.token || "CHANGE_ME";
    function connect() {
      ws = new WebSocket(`${SERVER}?token=${TOKEN}`);
      ws.onmessage = (e) => { const m = JSON.parse(e.data);
        if (m.type === "reply") add("jarvis", m.text);
        if (m.type === "transcript") add("me", m.text); };
      ws.onclose = () => setTimeout(connect, 2000);
    }
    function add(who, t) { const d = document.createElement("div");
      d.className = "msg " + (who === "me" ? "me" : ""); d.textContent = t;
      document.getElementById("chat").append(d);
      d.scrollIntoView(); }
    function uiSend() { const i = document.getElementById("txt");
      if (!i.value) return; add("me", i.value);
      ws.send(JSON.stringify({ text: i.value })); i.value = ""; }
    async function recordAndSend() {
      const rec = new MediaRecorder(await navigator.mediaDevices.getUserMedia({ audio: true }));
      const ch = []; rec.ondataavailable = (e) => ch.push(e.data);
      rec.start(); await new Promise(r => setTimeout(r, 4000)); rec.stop();
      await new Promise(r => rec.onstop = r);
      const b = new Uint8Array(await new Blob(ch).arrayBuffer());
      let s = ""; for (let i = 0; i < b.length; i += 8192)
        s += String.fromCharCode(...b.subarray(i, i + 8192));
      ws.send(JSON.stringify({ type: "audio", data: btoa(s) }));
    }
    connect();
