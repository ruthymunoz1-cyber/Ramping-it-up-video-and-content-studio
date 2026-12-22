/* ============================================================
   Listen & Repeat — speaking practice with natural (not robotic) voices.
   Type lines in the target language, make each one at normal AND slow speed
   with an ElevenLabs voice, then practise: listen → repeat → compare.
   Per-learner cost is $0 once the audio is made (it's just files).
   ============================================================ */
(function () {
  const q = (s, r = document) => r.querySelector(s);
  const qa = (s, r = document) => Array.from(r.querySelectorAll(s));
  const escH = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const say = (id, kind, msg) => { const el = q("#" + id); if (el) { el.className = `status show ${kind}`; el.textContent = msg; } };
  const LANGS = [["es-MX", "Spanish (Latin America)"], ["es-ES", "Spanish (Spain)"], ["en-US", "English"], ["fr-FR", "French"], ["pt-BR", "Portuguese"], ["it-IT", "Italian"], ["de-DE", "German"], ["zh-CN", "Chinese (Mandarin)"], ["ja-JP", "Japanese"], ["ko-KR", "Korean"]];
  const norm = (t) => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^\p{L}\p{N}\s]/gu, " ").split(/\s+/).filter(Boolean);
  const overlap = (said, target) => { const a = norm(said), b = norm(target); if (!b.length) return 0; const bag = a.slice(); let hit = 0; b.forEach(w => { const i = bag.indexOf(w); if (i > -1) { hit++; bag.splice(i, 1); } }); return Math.round(100 * hit / b.length); };
  const wait = (ms) => new Promise(r => setTimeout(r, ms));

  function wavFrom(buffers, sr) { // Float32 mono arrays → WAV blob
    const n = buffers.reduce((s, b) => s + b.length, 0), v = new DataView(new ArrayBuffer(44 + n * 2)); let o = 0;
    const str = (s) => { for (const c of s) v.setUint8(o++, c.charCodeAt(0)); };
    str("RIFF"); v.setUint32(o, 36 + n * 2, true); o += 4; str("WAVEfmt "); v.setUint32(o, 16, true); o += 4; v.setUint16(o, 1, true); o += 2; v.setUint16(o, 1, true); o += 2;
    v.setUint32(o, sr, true); o += 4; v.setUint32(o, sr * 2, true); o += 4; v.setUint16(o, 2, true); o += 2; v.setUint16(o, 16, true); o += 2; str("data"); v.setUint32(o, n * 2, true); o += 4;
    buffers.forEach(b => { for (let i = 0; i < b.length; i++) { const s = Math.max(-1, Math.min(1, b[i])); v.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); o += 2; } });
    return new Blob([v], { type: "audio/wav" });
  }

  Views.listen = () => `
    <div class="page-head"><div class="page-title">🎧 Listen & Repeat</div>
    <div class="page-desc">Speaking practice that costs nothing per learner. Make natural-sounding audio once (normal + slow), then learners listen, repeat in the pause, record themselves and check what they said. Also exports one practice track (MP3/WAV-style file) with built-in repeat pauses for podcasts, cars and walks.</div></div>
    <div class="card"><h3>🎙️ Lines to practise</h3>
      <label class="f-label">Page title (optional)</label><input type="text" id="lr-title" placeholder="e.g. Los pronombres en oraciones">
      <label class="f-label">One line each: <code class="k">target language | English (optional)</code></label>
      <textarea id="lr-lines" style="min-height:150px" placeholder="Yo corro. | I run.&#10;Tú cantas. | You sing.&#10;Ella lee. | She reads."></textarea>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Language (for checking what you say) <select id="lr-lang">${LANGS.map(l => `<option value="${l[0]}">${l[1]}</option>`).join("")}</select></label>
        <label>Voice <select id="lr-voice"><option value="">(click “Load my voices”)</option></select></label>
        <button class="btn sm fixed" id="lr-voices">🔊 Load my voices</button>
        <label>Or voice ID <input type="text" id="lr-vid" style="width:200px" placeholder="paste a voice id"></label>
      </div>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Normal speed <input type="number" id="lr-sp1" value="0.95" min="0.7" max="1.2" step="0.05" style="width:80px"></label>
        <label>Slow speed <input type="number" id="lr-sp2" value="0.78" min="0.7" max="1.2" step="0.05" style="width:80px"></label>
        <label>Natural feel (stability) <input type="number" id="lr-stab" value="0.55" min="0.2" max="1" step="0.05" style="width:80px"></label>
        <label>Pause for repeating (× clip length) <input type="number" id="lr-gap" value="1.6" min="1" max="4" step="0.1" style="width:80px"></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="lr-en" style="width:auto" checked> Show English</label>
      </div>
      <div class="hint">Voice tips: pick a voice made for teaching/education in the exact accent you teach (Latin American vs Spain), keep stability around 0.5–0.65 for a natural, not robotic, sound, and use the “Check pronunciation” step: it transcribes each clip and flags any line the voice didn't say as written. Use correct accents in your text (¿ ¡ á é ñ) and punctuation — the voice reads them.</div>
      <div class="row mt"><button class="btn primary fixed" id="lr-go">🎧 Make the audio</button>
        <button class="btn sm fixed" id="lr-check" disabled>✅ Check pronunciation</button>
        <button class="btn sm fixed" id="lr-session" disabled>▶ Practice session (auto)</button>
        <button class="btn sm fixed" id="lr-track" disabled>⬇ Practice track (WAV)</button></div>
      <div class="status" id="lr-status"></div>
      <div id="lr-list" class="mt"></div>
    </div>`;

  Bind.listen = () => {
    let items = [], stop = false, curAudio = null;
    const lang = () => q("#lr-lang").value;
    const voiceId = () => q("#lr-vid").value.trim() || q("#lr-voice").value;
    const parse = () => q("#lr-lines").value.split("\n").map(l => l.trim()).filter(Boolean).map(l => { const [t, e] = l.split("|").map(s => (s || "").trim()); return { text: t, en: e || "" }; }).filter(i => i.text);

    q("#lr-voices").onclick = async () => {
      try {
        say("lr-status", "info", "Loading your ElevenLabs voices…"); const vs = await Providers.elVoices(); const want = lang().slice(0, 2);
        const fit = vs.filter(v => (v.labels?.language || "").startsWith(want) || (v.verified_languages || []).some(x => x.language === want)); const list = fit.length ? fit : vs;
        q("#lr-voice").innerHTML = list.map(v => `<option value="${v.voice_id}">${escH(v.name)}${v.labels?.accent ? " — " + escH(v.labels.accent) : ""}</option>`).join("");
        say("lr-status", "ok", `${list.length} voice(s)${fit.length ? " for this language" : " (none matched the language, showing all)"}.`);
      } catch (e) { say("lr-status", "err", e.message); }
    };

    const dur = (blob) => new Promise(r => { const a = new Audio(URL.createObjectURL(blob)); a.onloadedmetadata = () => r(a.duration || 2); a.onerror = () => r(2); });
    const make = async (text, speed) => (await Providers.elSpeak(voiceId(), text, "eleven_multilingual_v2", { stability: +q("#lr-stab").value, style: 0.05, speed })).blob;

    q("#lr-go").onclick = async () => {
      const lines = parse(); if (!lines.length) return say("lr-status", "err", "Add at least one line.");
      if (!voiceId()) return say("lr-status", "err", "Choose a voice (Load my voices) or paste a voice ID.");
      items = []; const btn = q("#lr-go"); btn.disabled = true;
      try {
        for (let i = 0; i < lines.length; i++) {
          say("lr-status", "info", `Making audio ${i + 1} of ${lines.length} (normal + slow)…`);
          const n = await make(lines[i].text, +q("#lr-sp1").value), s = await make(lines[i].text, +q("#lr-sp2").value);
          items.push({ ...lines[i], n, s, dn: await dur(n), ds: await dur(s), url: URL.createObjectURL(n), surl: URL.createObjectURL(s) }); render();
        }
        say("lr-status", "ok", `Done — ${items.length} line(s). Press “Check pronunciation” to verify every clip.`);
        ["lr-check", "lr-session", "lr-track"].forEach(id => q("#" + id).disabled = false);
      } catch (e) { say("lr-status", "err", e.message); }
      btn.disabled = false;
    };

    function render() {
      q("#lr-list").innerHTML = (q("#lr-title").value.trim() ? `<h3>${escH(q("#lr-title").value.trim())}</h3>` : "") + items.map((it, i) => `
        <div class="card" style="margin-bottom:8px;padding:12px" id="lr-row-${i}">
          <div style="font-size:1.4em;font-weight:700">${escH(it.text)}</div>
          ${q("#lr-en").checked && it.en ? `<div class="muted">${escH(it.en)}</div>` : ""}
          <div class="row mt" style="gap:8px;flex-wrap:wrap">
            <button class="btn sm" data-lr-play="${i}">▶ Listen</button><button class="btn sm" data-lr-slow="${i}">🐢 Slow</button>
            <button class="btn sm" data-lr-rec="${i}">🎤 Record me</button><button class="btn sm" data-lr-say="${i}">🗣 Check what I said</button>
            <a class="btn sm" href="${it.url}" download="line-${i + 1}.mp3">⬇ MP3</a>
          </div>
          <div class="muted" id="lr-note-${i}">${it.qa || ""}</div><div id="lr-mine-${i}"></div>
        </div>`).join("");
      qa("[data-lr-play]").forEach(b => b.onclick = () => play(items[+b.dataset.lrPlay].url));
      qa("[data-lr-slow]").forEach(b => b.onclick = () => play(items[+b.dataset.lrSlow].surl));
      qa("[data-lr-rec]").forEach(b => b.onclick = () => record(+b.dataset.lrRec, b));
      qa("[data-lr-say]").forEach(b => b.onclick = () => sayCheck(+b.dataset.lrSay, b));
    }
    q("#lr-en").addEventListener("change", () => items.length && render());
    const play = (url) => new Promise(r => { if (curAudio) curAudio.pause(); curAudio = new Audio(url); curAudio.onended = r; curAudio.onerror = r; curAudio.play().catch(r); });

    async function record(i, btn) {
      if (btn.dataset.on) { btn._rec.stop(); return; }
      try {
        const st = await navigator.mediaDevices.getUserMedia({ audio: true }), rec = new MediaRecorder(st), ch = [];
        rec.ondataavailable = e => ch.push(e.data);
        rec.onstop = () => { st.getTracks().forEach(t => t.stop()); btn.textContent = "🎤 Record me"; delete btn.dataset.on; const u = URL.createObjectURL(new Blob(ch, { type: rec.mimeType })); q("#lr-mine-" + i).innerHTML = `<div class="mt muted">You: <audio controls src="${u}"></audio> &nbsp; Model: <audio controls src="${items[i].url}"></audio></div>`; };
        btn._rec = rec; btn.dataset.on = 1; btn.textContent = "⏹ Stop"; rec.start();
      } catch (e) { q("#lr-note-" + i).textContent = "Microphone not available: " + e.message; }
    }
    function sayCheck(i, btn) {
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition, note = q("#lr-note-" + i);
      if (!SR) return note.textContent = "This browser can't check speech. Use Chrome or Safari, or compare with “Record me”.";
      const r = new SR(); r.lang = lang(); r.interimResults = false; r.maxAlternatives = 1; btn.textContent = "🎙 Listening…";
      r.onresult = e => { const heard = e.results[0][0].transcript, p = overlap(heard, items[i].text); note.innerHTML = `Heard: “${escH(heard)}” — ${p}% of the words match ${p >= 80 ? "👏" : p >= 50 ? "👍 try once more" : "🔁 listen again"}`; };
      r.onerror = e => note.textContent = "Couldn't hear you (" + e.error + ")."; r.onend = () => btn.textContent = "🗣 Check what I said"; r.start();
    }

    q("#lr-check").onclick = async () => {
      const btn = q("#lr-check"); btn.disabled = true; let bad = 0;
      try {
        for (let i = 0; i < items.length; i++) {
          say("lr-status", "info", `Checking clip ${i + 1} of ${items.length}…`);
          const fd = new FormData(); fd.append("file", items[i].n, "clip.mp3"); fd.append("model_id", "scribe_v1"); fd.append("language_code", lang().slice(0, 2));
          const res = await fetch("https://api.elevenlabs.io/v1/speech-to-text", { method: "POST", headers: Providers.elHeaders(), body: fd });
          if (!res.ok) throw new Error(`Check failed (${res.status}): ${await res.text()}`);
          const heard = (await res.json()).text || "", p = overlap(heard, items[i].text);
          items[i].qa = p >= 90 ? `✅ Voice said it as written (${p}%)` : `⚠️ Voice may have misread this (heard “${escH(heard)}”, ${p}%). Re-make this line, or respell it.`; if (p < 90) bad++;
        }
        render(); say("lr-status", bad ? "err" : "ok", bad ? `${bad} line(s) flagged — listen to them before using.` : "All clips were transcribed back exactly as written.");
      } catch (e) { say("lr-status", "err", e.message); }
      btn.disabled = false;
    };

    q("#lr-session").onclick = async () => {
      const btn = q("#lr-session"); if (btn.dataset.on) { stop = true; return; }
      stop = false; btn.dataset.on = 1; btn.textContent = "⏹ Stop session"; const g = +q("#lr-gap").value;
      for (let i = 0; i < items.length && !stop; i++) {
        const row = q("#lr-row-" + i); row.style.outline = "3px solid #00C4C4";
        for (const [u, d] of [[items[i].url, items[i].dn], [items[i].surl, items[i].ds], [items[i].url, items[i].dn]]) { if (stop) break; await play(u); await wait(d * g * 1000 + 800); }
        row.style.outline = "";
      }
      delete btn.dataset.on; btn.textContent = "▶ Practice session (auto)";
    };

    q("#lr-track").onclick = async () => {
      const btn = q("#lr-track"); btn.disabled = true; say("lr-status", "info", "Building the practice track…");
      try {
        const sr = 22050, ctx = new (window.AudioContext || window.webkitAudioContext)(), g = +q("#lr-gap").value, parts = [];
        const sil = (s) => new Float32Array(Math.round(s * sr));
        const mono = async (blob) => { const ab = await ctx.decodeAudioData(await blob.arrayBuffer()), oc = new OfflineAudioContext(1, Math.ceil(ab.duration * sr), sr), src = oc.createBufferSource(); src.buffer = ab; src.connect(oc.destination); src.start(); return (await oc.startRendering()).getChannelData(0).slice(); };
        for (const it of items) { const nb = await mono(it.n), sb = await mono(it.s); parts.push(nb, sil(nb.length / sr * g + 0.8), sb, sil(sb.length / sr * g + 0.8), nb, sil(nb.length / sr * g + 1.2)); }
        const a = document.createElement("a"); a.href = URL.createObjectURL(wavFrom(parts, sr)); a.download = "practice-track.wav"; a.click(); say("lr-status", "ok", "Practice track downloaded (each line: normal, pause, slow, pause, normal, pause).");
      } catch (e) { say("lr-status", "err", e.message); }
      btn.disabled = false;
    };
  };

  const i = NAV.findIndex(n => n[0] === "visuals");
  NAV.splice(i < 0 ? NAV.length : i + 1, 0, ["listen", "🎧", "Listen & Repeat", null]);
})();
