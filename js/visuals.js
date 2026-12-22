/* Visual Lesson Studio — picture-and-word teaching pages.
 * The AI only draws the PICTURES. Every word (Spanish, English, accents) is
 * typed onto the page by code, so spelling and accents are always exactly what
 * you entered — AI image models misspell text, so we never let them write it.
 * Works for any language the browser can display (Spanish, French, Arabic,
 * Chinese, ...) because the text is drawn with the system font.
 *
 * Layout 1 (this file): Vocabulary Card Grid. Next: Opposites page, Lesson page. */
(function () {
  const q = (s, r = document) => r.querySelector(s);
  const qa = (s, r = document) => Array.from(r.querySelectorAll(s));
  const escH = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const say = (id, kind, msg) => { const el = q("#" + id); if (el) { el.className = `status show ${kind}`; el.textContent = msg; } };

  const PALETTES = [["#dbeafe", "#bfdbfe"], ["#dcfce7", "#bbf7d0"], ["#fef9c3", "#fde68a"], ["#ffedd5", "#fed7aa"], ["#ede9fe", "#ddd6fe"], ["#ccfbf1", "#99f6e4"], ["#fee2e2", "#fecaca"], ["#fce7f3", "#fbcfe8"], ["#e0f2fe", "#bae6fd"]];
  const LAYOUTS = { "2x3": [2, 3], "3x3": [3, 3], "3x4": [3, 4] };
  const PEOPLE = [
    ["", "No people — objects, animals, scenes"],
    ["a Black woman with deep brown skin", "Black / melanin-rich woman"],
    ["a Black man with deep brown skin", "Black / melanin-rich man"],
    ["a Black child with deep brown skin", "Black / melanin-rich child"],
    ["a Latina woman with warm tan skin", "Latina woman"],
    ["a Latino man with warm tan skin", "Latino man"],
    ["a white woman with fair skin", "Caucasian woman"],
    ["a white man with fair skin", "Caucasian man"],
    ["an Asian woman", "Asian woman"],
    ["a mix of diverse people of different ages and skin tones", "Diverse mix of people"],
    ["a friendly senior adult", "Senior adult"],
    ["a cheerful child", "Child (kids' materials)"],
  ];

  /* Memory-building modes: [show word, show English/L1, show picture] */
  const MODES = {
    "wpe": ["Word + picture + English (learn it)", [1, 1, 1]],
    "wp": ["Word + picture, no English (no translating)", [1, 0, 1]],
    "ep": ["English + picture (say it in the new language)", [0, 1, 1]],
    "p": ["Picture only (recall the word)", [0, 0, 1]],
    "w": ["Word only (recall the meaning)", [1, 0, 0]],
    "e": ["English only (recall the new word)", [0, 1, 0]],
    "we": ["Word + English, no picture (check yourself)", [1, 1, 0]],
  };
  /* Ladder: easiest → hardest. Quiz steps get an answer page after them. */
  const LADDER = ["wpe", "wp", "ep", "p", "w", "e"];
  const parseLines = (t) => t.split("\n").map(l => l.trim()).filter(Boolean).map(l => {
    const [w, e, p, sn, se] = l.split("|").map(s => (s || "").trim()); return { word: w, en: e || "", idea: p || "", sent: sn || "", sentEn: se || "" };
  }).filter(c => c.word);

  function fitText(x, text, maxW, size, weight, family) {
    let s = size; do { x.font = `${weight} ${s}px ${family}`; s -= 2; } while (x.measureText(text).width > maxW && s > 14); return s;
  }
  function rr(x, px, py, w, h, r) { x.beginPath(); x.moveTo(px + r, py); x.arcTo(px + w, py, px + w, py + h, r); x.arcTo(px + w, py + h, px, py + h, r); x.arcTo(px, py + h, px, py, r); x.arcTo(px, py, px + w, py, r); x.closePath(); }

  /* Draw one page of cards onto a new canvas */
  function drawPage(cards, imgs, startIdx, opts) {
    const [cols, rows] = LAYOUTS[opts.layout], W = 1200, pad = 40, head = opts.title ? 130 : 40, foot = opts.footer ? 60 : 30;
    const [mW, mE, mP] = opts.m || [1, 1, 1];
    const cw = (W - pad * (cols + 1)) / cols, ch = cw * (mP ? (mE && mW ? 1.18 : 1.1) : 0.62), H = head + rows * (ch + pad) + foot;
    const cv = document.createElement("canvas"); cv.width = W; cv.height = Math.round(H); const x = cv.getContext("2d");
    x.fillStyle = "#fff"; x.fillRect(0, 0, W, H); x.textAlign = "center"; x.textBaseline = "middle";
    if (opts.title) { x.fillStyle = "#1f2a44"; x.font = "700 46px Georgia,serif"; x.fillText(opts.title, W / 2, 58); if (opts.sub) { x.fillStyle = "#6b7280"; x.font = "400 26px Arial"; x.fillText(opts.sub, W / 2, 98); } }
    const F = 'Arial,"Helvetica Neue","Noto Sans",sans-serif';
    for (let i = 0; i < cols * rows; i++) {
      const c = cards[startIdx + i]; if (!c) break;
      const col = i % cols, row = Math.floor(i / cols), px = pad + col * (cw + pad), py = head + row * (ch + pad);
      const pal = PALETTES[(startIdx + i) % PALETTES.length], g = x.createLinearGradient(px, py, px, py + ch);
      g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]); x.fillStyle = g; rr(x, px, py, cw, ch, 22); x.fill();
      let top = py + 16;
      if (mW) { x.fillStyle = "#1f2a44"; const big = mP ? 52 : 72; const s1 = fitText(x, c.word, cw - 30, big, 700, F); const wy = mP ? py + 40 : py + ch / 2 - (mE ? 30 : 0); x.fillText(c.word, px + cw / 2, wy); top = py + 40 + s1 * 0.75 + 8; if (mE && c.en) { x.fillStyle = "#3b4663"; fitText(x, c.en, cw - 30, mP ? 34 : 44, 400, F); x.fillText(c.en, px + cw / 2, mP ? top + 4 : wy + 64); top += 30; } }
      else if (mE && c.en) { x.fillStyle = "#1f2a44"; const big = mP ? 46 : 64; fitText(x, c.en, cw - 30, big, 700, F); x.fillText(c.en, px + cw / 2, mP ? py + 40 : py + ch / 2); top = py + 76; }
      if (mP) {
        const im = imgs[startIdx + i], ah = py + ch - top - 16, aw = cw - 32;
        if (im) { const sc = Math.min(aw / im.width, ah / im.height); const dw = im.width * sc, dh = im.height * sc; x.save(); rr(x, px + (cw - dw) / 2, top + (ah - dh) / 2, dw, dh, 14); x.clip(); x.drawImage(im, px + (cw - dw) / 2, top + (ah - dh) / 2, dw, dh); x.restore(); }
        else { x.fillStyle = "rgba(0,0,0,.25)"; x.font = `400 26px ${F}`; x.fillText("(picture)", px + cw / 2, top + ah / 2); }
      }
    }
    if (opts.footer) { x.fillStyle = "#6b7280"; x.font = "400 22px Arial"; x.fillText(opts.footer, W / 2, H - 28); }
    return cv;
  }
  window.RIU_drawCardPage = drawPage; // exposed for later layouts / tests

  Views.visuals = () => `
    <div class="page-head"><div class="page-title">🖼️ Visual Lesson Studio</div>
    <div class="page-desc">Picture-and-word teaching pages for any language. The AI draws the <b>pictures only</b>; every word and accent is typed onto the page by the studio, so it's always spelled exactly as you wrote it. Step 1: Vocabulary Card Grid. (Opposites and Lesson pages are next.)</div></div>
    <div class="card"><h3>🔤 Vocabulary Card Grid</h3>
      <label class="f-label">Page title (optional)</label><input type="text" id="vc-title" placeholder="e.g. Emociones — Emotions">
      <label class="f-label">One card per line: <code class="k">word | English | picture idea (optional)</code></label>
      <textarea id="vc-words" style="min-height:170px" placeholder="confundido | confused | a man scratching his head surrounded by papers&#10;alegre | cheerful | a woman smiling with arms open&#10;molesto | upset | a woman with crossed arms and a frown"></textarea>
      <div class="hint">Optional columns 4 and 5 give a sentence and its translation, e.g. <code class="k">yo | I | a woman pointing at herself | Yo corro. | I run.</code> — the sentence steps show the picture with the sentence, then the sentence with the word blanked out.</div>
      <div class="hint">Memory ladder: the same pictures are reused for every step — (1) word + picture + English, (2) word + picture, (3) English + picture, (4) picture only, (5) word only, (6) English only — so learners move from seeing it to recalling it. Quiz steps (4–6) get an answer page. Leave the picture idea blank and the English word becomes the picture prompt. Use any language in the first two columns.</div>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Layout <select id="vc-layout"><option value="2x3">2 × 3 (large print)</option><option value="3x3" selected>3 × 3</option><option value="3x4">3 × 4</option></select></label>
        <label>Who is in the pictures <select id="vc-people">${PEOPLE.map((p, i) => `<option value="${i}">${p[1]}</option>`).join("")}</select></label>
        <label>Style <select id="vc-style"><option value="warm friendly illustration, soft colors, clean shapes">Friendly illustration</option><option value="flat vector cartoon, bold simple shapes, bright colors">Flat cartoon (kids)</option><option value="realistic clean photo-style, natural light">Realistic</option></select></label>
      </div>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Picture model <select id="vc-model"><option value="pollinations:flux">FREE — Pollinations Flux</option><option value="fal-ai/flux/schnell">FLUX Schnell (~$0.003, fal key)</option></select></label>
        <label>Card type <select id="vc-mode">${Object.entries(MODES).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join("")}</select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="vc-ladder" style="width:auto"> Build the whole memory ladder (all 6 steps)</label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="vc-ans" style="width:auto" checked> Answer page after quiz pages</label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="vc-l2" style="width:auto"> Target language ONLY (no English anywhere)</label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="vc-match" style="width:auto"> Add cut-out matching game (pictures + shuffled words)</label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="vc-sent" style="width:auto"> Add sentence steps (needs columns 4–5)</label>
        <label>Footer <input type="text" id="vc-footer" style="width:220px" placeholder="e.g. RAMP Linguistic Society"></label>
        <button class="btn primary fixed" id="vc-go">🖼️ Make cards</button>
      </div>
      <div class="status" id="vc-status"></div>
      <div id="vc-cards" class="mt"></div>
      <div id="vc-out" class="mt"></div>
      <div class="mt row" id="vc-act" style="display:none"><button class="btn sm fixed" id="vc-dl">⬇ Download all pages (PNG)</button><button class="btn sm fixed" id="vc-print">🖨 Print / save as PDF</button></div>
    </div>`;

  Bind.visuals = () => {
    let cards = [], imgs = [], pages = [];
    const opts = () => ({ layout: q("#vc-layout").value, title: q("#vc-title").value.trim(), footer: q("#vc-footer").value.trim() });
    const per = () => LAYOUTS[q("#vc-layout").value][0] * LAYOUTS[q("#vc-layout").value][1];

    const renderPages = () => {
      pages = []; const n = per(), base = opts(), l2 = q("#vc-l2").checked, cs = l2 ? cards.map(c => ({ ...c, en: "", sentEn: "" })) : cards;
      const steps = q("#vc-ladder").checked ? (l2 ? ["wp", "p", "w"] : LADDER) : [l2 && ["wpe","ep","e","we"].includes(q("#vc-mode").value) ? "wp" : q("#vc-mode").value];
      steps.forEach((id, si) => {
        const [label, m] = MODES[id], quiz = !m[2] || !(m[0] && m[1]) && !(m[0] && m[2]) && !(m[1] && m[2]) || id === "p" || id === "w" || id === "e";
        const sub = (q("#vc-ladder").checked ? `Step ${si + 1} of ${steps.length}: ` : "") + label.split(" (")[0];
        for (let s0 = 0; s0 < cards.length; s0 += n) pages.push(drawPage(cs, imgs, s0, { ...base, m, sub }));
        if (q("#vc-ans").checked && ["p", "w", "e"].includes(id)) for (let s0 = 0; s0 < cards.length; s0 += n) pages.push(drawPage(cs, imgs, s0, { ...base, m: l2 ? [1, 0, 1] : [1, 1, 1], sub: `Answers — ${label.split(" (")[0]}` }));
      });
      if (q("#vc-match").checked) {
        const order = cs.map((_, i) => i), sh = order.slice(); for (let i = sh.length - 1; i > 0; i--) { const j = (i * 7 + 3) % (i + 1); [sh[i], sh[j]] = [sh[j], sh[i]]; }
        const sc = sh.map(i => cs[i]), si2 = sh.map(i => imgs[i]);
        for (let s0 = 0; s0 < cards.length; s0 += n) pages.push(drawPage(cs, imgs, s0, { ...base, m: [0, 0, 1], sub: "Matching game: cut out the PICTURE cards" }));
        for (let s0 = 0; s0 < cards.length; s0 += n) pages.push(drawPage(sc, si2, s0, { ...base, m: [1, 0, 0], sub: "Matching game: cut out the WORD cards (shuffled), then match" }));
        for (let s0 = 0; s0 < cards.length; s0 += n) pages.push(drawPage(cs, imgs, s0, { ...base, m: [1, 0, 1], sub: "Matching game: answers" }));
      }
      if (q("#vc-sent").checked) {
        const wi = cs.map((c, i) => i).filter(i => cs[i].sent);
        const sc = wi.map(i => ({ word: cards[i].sent, en: cs[i].sentEn })), si3 = wi.map(i => imgs[i]);
        const bl = wi.map(i => { const c = cs[i], re = new RegExp(c.word.split("/")[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"); return { word: re.test(c.sent) ? c.sent.replace(re, "_____") : c.sent, en: cs[i].sentEn }; });
        for (let s0 = 0; s0 < sc.length; s0 += n) pages.push(drawPage(sc, si3, s0, { ...base, m: l2 ? [1, 0, 1] : [1, 1, 1], sub: "Sentences: read it and say it aloud" }));
        for (let s0 = 0; s0 < bl.length; s0 += n) pages.push(drawPage(bl, si3, s0, { ...base, m: l2 ? [1, 0, 1] : [1, 1, 1], sub: "Sentences: fill in the missing word" }));
      }
      const out = q("#vc-out"); out.innerHTML = "";
      pages.forEach(p => { p.style.cssText = "max-width:100%;height:auto;border:1px solid #444;border-radius:6px;margin-bottom:12px;display:block"; out.appendChild(p); });
      q("#vc-act").style.display = pages.length ? "" : "none";
      // per-card controls
      q("#vc-cards").innerHTML = `<table class="plain">${cards.map((c, i) => `<tr><td><b>${i + 1}.</b> ${escH(c.word)}</td><td class="muted">${escH(c.en)}</td><td class="right"><button class="btn sm" data-vc-re="${i}">🔁 New picture</button> <label class="btn sm">📁 My picture<input type="file" accept="image/*" data-vc-up="${i}" style="display:none"></label></td></tr>`).join("")}</table>`;
      qa("[data-vc-re]").forEach(b => b.onclick = async () => { await genOne(+b.dataset.vcRe); renderPages(); });
      qa("[data-vc-up]").forEach(f => f.onchange = () => { const file = f.files[0]; if (!file) return; const im = new Image(); im.onload = () => { imgs[+f.dataset.vcUp] = im; renderPages(); }; im.src = URL.createObjectURL(file); });
    };

    const genOne = async (i) => {
      const c = cards[i], pe = PEOPLE[+q("#vc-people").value][0], style = q("#vc-style").value, model = q("#vc-model").value;
      const subject = c.idea || c.en || c.word;
      const prompt = `${pe ? pe + ", " : ""}${subject}. ${style}. Single clear subject centered, plain soft background, full subject in frame, correct anatomy, no text, no letters, no words, no watermark.`;
      say("vc-status", "info", `Drawing picture ${i + 1} of ${cards.length}…`);
      let blob;
      if (model.startsWith("pollinations:")) blob = (await Providers.freeImage(prompt, { width: 768, height: 768, model: model.split(":")[1] })).blob;
      else { const res = await Providers.falRun(model, { prompt, aspect_ratio: "1:1" }, s => say("vc-status", "info", s)); blob = await (await fetch(Providers.extractMedia(res))).blob(); }
      imgs[i] = await new Promise((ok, bad) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => bad(new Error("Couldn't read picture " + (i + 1))); im.src = URL.createObjectURL(blob); });
    };

    q("#vc-go").onclick = async () => {
      cards = parseLines(q("#vc-words").value); imgs = [];
      if (!cards.length) return say("vc-status", "err", "Add at least one card line.");
      renderPages(); const btn = q("#vc-go"); btn.disabled = true; let fails = 0;
      for (let i = 0; i < cards.length; i++) { try { await genOne(i); renderPages(); } catch (e) { fails++; say("vc-status", "err", `Picture ${i + 1}: ${e.message}`); } }
      btn.disabled = false;
      say("vc-status", fails ? "err" : "ok", fails ? `${fails} picture(s) failed — use “New picture” or “My picture” on those cards.` : `Done — ${cards.length} card(s), ${pages.length} page(s).`);
    };
    ["vc-layout", "vc-title", "vc-footer", "vc-mode", "vc-ladder", "vc-ans", "vc-match", "vc-sent", "vc-l2"].forEach(id => q("#" + id).addEventListener("change", () => cards.length && renderPages()));
    q("#vc-dl").onclick = () => pages.forEach((p, i) => { const a = document.createElement("a"); a.href = p.toDataURL("image/png"); a.download = `cards-page-${i + 1}.png`; a.click(); });
    q("#vc-print").onclick = () => { const w = window.open("", "_blank"); w.document.write(`<!DOCTYPE html><html><head><title>${escH(opts().title || "Vocabulary cards")}</title><style>@page{margin:.3in}body{margin:0}img{width:100%;display:block;page-break-after:always}</style></head><body>${pages.map(p => `<img src="${p.toDataURL("image/png")}">`).join("")}<script>window.onload=()=>setTimeout(()=>window.print(),600)<\/script></body></html>`); w.document.close(); };
  };

  const i = NAV.findIndex(n => n[0] === "puzzles");
  NAV.splice(i < 0 ? NAV.length : i, 0, ["visuals", "🖼️", "Visual Lesson Studio", null]);
})();
