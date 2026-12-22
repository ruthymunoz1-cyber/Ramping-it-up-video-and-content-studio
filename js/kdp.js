/* ============================================================
   KDP Helper — paperback cover size calculator + listing writer.
   All client-side, $0. Verify final numbers with Amazon's own
   cover calculator / previewer before you upload.
   ============================================================ */
(function () {
  const q = (s, r = document) => r.querySelector(s);
  const escH = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const PAPER = { white: ["Black ink, white paper", 0.002252], cream: ["Black ink, cream paper", 0.0025], color: ["Standard color, white paper", 0.002252], premium: ["Premium color, white paper", 0.002347] };
  const TRIMS = [[8.5, 11], [8.5, 8.5], [8, 10], [7, 10], [6, 9], [5.5, 8.5], [5, 8]];
  const f = (n) => (Math.round(n * 1000) / 1000).toFixed(3);

  Views.kdp = () => `
    <div class="page-head"><div class="page-title">📚 KDP Helper</div>
    <div class="page-desc">Two tools for publishing on Amazon KDP: a paperback cover size calculator and a listing writer (title, 7 keywords, description). Always check the numbers against Amazon's own cover calculator before uploading.</div></div>
    <div class="card"><h3>📐 Cover size calculator (paperback)</h3>
      <div class="row"><label>Trim size <select id="kd-trim">${TRIMS.map((t, i) => `<option value="${i}">${t[0]} × ${t[1]} in</option>`).join("")}</select></label>
      <label>Pages <input type="number" id="kd-pages" value="100" min="24" max="828" style="width:90px"></label>
      <label>Paper <select id="kd-paper">${Object.entries(PAPER).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join("")}</select></label></div>
      <div id="kd-cover-out" class="status show ok"></div></div>
    <div class="card"><h3>✍️ Listing writer</h3>
      <label class="f-label">Book type</label><input type="text" id="kd-type" placeholder="e.g. Large print word search, Spanish crossword puzzles, coloring book">
      <label class="f-label">Who it's for</label><input type="text" id="kd-for" placeholder="e.g. seniors, Spanish learners, adults who like brain games">
      <label class="f-label">Theme / topic (optional)</label><input type="text" id="kd-topic" placeholder="e.g. everyday Spanish words, Christmas, animals">
      <label class="f-label">What's inside (one per line, real facts only)</label>
      <textarea id="kd-feat" rows="4" placeholder="100 puzzles&#10;Large print, easy to read&#10;Answer key included"></textarea>
      <button class="btn" id="kd-go">Write my listing</button>
      <div id="kd-out"></div></div>`;

  Bind.kdp = () => {
    const calc = () => {
      const t = TRIMS[+q("#kd-trim").value], pg = Math.max(24, +q("#kd-pages").value || 24), per = PAPER[q("#kd-paper").value][1];
      const spine = pg * per, w = 2 * t[0] + spine + 0.25, h = t[1] + 0.25;
      q("#kd-cover-out").innerHTML = `<b>Full cover (with bleed):</b> ${f(w)} × ${f(h)} in &nbsp;→&nbsp; at 300 dpi: <b>${Math.round(w * 300)} × ${Math.round(h * 300)} px</b><br>
        <b>Spine:</b> ${f(spine)} in (${Math.round(spine * 300)} px) &nbsp;|&nbsp; <b>Each cover panel:</b> ${f(t[0])} × ${f(t[1])} in<br>
        <b>Layout left→right:</b> 0.125 in bleed, back cover, spine, front cover, 0.125 in bleed. Keep text 0.25 in inside the trim edges.<br>
        ${pg < 79 ? "Spine text isn't allowed under 79 pages (leave the spine blank)." : "Spine text is allowed (leave a small margin inside the spine)."}
        <br><i>Interior pages with art to the edge: ${f(t[0] + 0.125)} × ${f(t[1] + 0.25)} in.</i>`;
    };
    ["kd-trim", "kd-pages", "kd-paper"].forEach(id => q("#" + id).addEventListener("input", calc)); calc();

    q("#kd-go").onclick = () => {
      const type = q("#kd-type").value.trim(), who = q("#kd-for").value.trim(), topic = q("#kd-topic").value.trim();
      const feats = q("#kd-feat").value.split("\n").map(s => s.trim()).filter(Boolean);
      if (!type) { q("#kd-out").innerHTML = `<div class="status show err">Tell me the book type first.</div>`; return; }
      const cap = (s) => s.replace(/\b\w/g, c => c.toUpperCase());
      const title = cap(topic ? `${topic}: ${type}` : type);
      const sub = who ? `${cap(type)} for ${who}` + (feats[0] ? ` with ${feats[0].toLowerCase()}` : "") : "";
      const full = sub ? `${title}: ${sub}` : title;
      const words = [type, topic, who].filter(Boolean).join(" ").toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(w => w.length > 2);
      const kw = [...new Set([type.toLowerCase(), topic && `${topic} ${type}`.toLowerCase(), who && `${type} for ${who}`.toLowerCase(), who && `gift for ${who}`.toLowerCase(), topic && `${topic} gift`.toLowerCase(), ...feats.map(x => `${type} ${x}`.toLowerCase()), words.slice(0, 3).join(" ")].filter(Boolean))].map(s => s.slice(0, 50)).slice(0, 7);
      const desc = `<p><b>${escH(cap(type))}${who ? ` for ${escH(who)}` : ""}.</b>${topic ? ` Enjoy ${escH(topic)} in every page.` : ""}</p>${feats.length ? `<ul>${feats.map(x => `<li>${escH(x)}</li>`).join("")}</ul>` : ""}<p>A great gift${who ? ` for ${escH(who)}` : ""}. Order your copy today!</p>`;
      q("#kd-out").innerHTML = `
        <label class="f-label">Title + subtitle (${full.length}/200 characters)</label><textarea rows="2" readonly>${escH(full)}</textarea>
        <label class="f-label">7 keyword boxes (50 characters each; add more specific ones yourself)</label><textarea rows="${kw.length + 1}" readonly>${escH(kw.join("\n"))}</textarea>
        <label class="f-label">Description (paste into KDP; HTML allowed)</label><textarea rows="8" readonly>${escH(desc)}</textarea>
        <div class="status show ok">Draft only. Edit it, state only true things (no "#1 bestseller" or income claims), and disclose AI-generated pictures or text when KDP asks.</div>`;
    };
  };

  const i = NAV.findIndex(n => n[0] === "listen");
  NAV.splice(i < 0 ? NAV.length : i + 1, 0, ["kdp", "📚", "KDP Helper", null]);
})();
