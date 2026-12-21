/* Puzzle & Coloring Pack — everything here is generated in the browser by plain
 * algorithms: no AI service, no API key, no cost, and it works offline. That is
 * the point: AI line-art can fail or come back colored; these always produce a
 * clean, printable, black-and-white page.
 *
 * Tools: Word Search, Sudoku, Maze, Mandala coloring pages, Photo → coloring page,
 * and a "Print as book" compiler that gathers any pages made here. */
(function () {
  const q = (s, r = document) => r.querySelector(s);
  const qa = (s, r = document) => Array.from(r.querySelectorAll(s));
  const escH = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const say = (id, kind, msg) => { const el = q("#" + id); if (el) { el.className = `status show ${kind}`; el.textContent = msg; } };
  const rnd = (n) => Math.floor(Math.random() * n);
  const norm = (w) => String(w).toUpperCase().replace(/Ñ/g, "\u0001").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\u0001/g, "Ñ").replace(/[^A-ZÑ]/g, "");
  const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  /* ---- shared book: every page made in this studio can be added, then printed as one book ---- */
  const book = []; // {kind, title, img (puzzle page PNG), key (answer PNG or null)}
  const SIZE = 1000; // canvas px for a square-ish page; scaled by CSS when printed

  function newCanvas(w = SIZE, h = SIZE) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, w, h);
    return [c, x];
  }

  function showPreview(id, canvas) {
    const box = q("#" + id); box.innerHTML = "";
    canvas.style.cssText = "max-width:100%;height:auto;border:1px solid #444;border-radius:6px;background:#fff";
    box.appendChild(canvas);
  }
  function downloadCanvas(canvas, name) {
    const a = document.createElement("a"); a.href = canvas.toDataURL("image/png");
    a.download = name.replace(/\W+/g, "-") + ".png"; a.click();
  }

  /* ================= WORD SEARCH ================= */
  const DIRS_EASY = [[0, 1], [1, 0]];
  const DIRS_MED = [[0, 1], [1, 0], [1, 1]];
  const DIRS_HARD = [[0, 1], [1, 0], [1, 1], [-1, 1], [0, -1], [-1, 0], [-1, -1], [1, -1]];

  function makeWordSearch(words, size, level) {
    const dirs = level === "easy" ? DIRS_EASY : level === "hard" ? DIRS_HARD : DIRS_MED;
    const clean = [...new Set(words.map(w => norm(w)).filter(w => w.length >= 2 && w.length <= size))]
      .sort((a, b) => b.length - a.length);
    const g = Array.from({ length: size }, () => Array(size).fill(""));
    const placed = [], skipped = [];
    for (const w of clean) {
      let ok = false;
      for (let t = 0; t < 400 && !ok; t++) {
        const [dr, dc] = dirs[rnd(dirs.length)];
        const r = rnd(size), c = rnd(size);
        const er = r + dr * (w.length - 1), ec = c + dc * (w.length - 1);
        if (er < 0 || ec < 0 || er >= size || ec >= size) continue;
        let fits = true;
        for (let i = 0; i < w.length; i++) { const ch = g[r + dr * i][c + dc * i]; if (ch && ch !== w[i]) { fits = false; break; } }
        if (!fits) continue;
        for (let i = 0; i < w.length; i++) g[r + dr * i][c + dc * i] = w[i];
        placed.push({ word: w, r, c, dr, dc }); ok = true;
      }
      if (!ok) skipped.push(w);
    }
    // filler letters drawn from the words themselves so the grid looks natural in any language
    const pool = (clean.join("") || "ABCDEFGHIJKLMNOPQRSTUVWXYZ").split("");
    for (let r = 0; r < size; r++) for (let c = 0; c < size; c++) if (!g[r][c]) g[r][c] = pool[rnd(pool.length)];
    return { g, size, placed, skipped };
  }

  function drawWordSearch(ws, showKey, title, largePrint) {
    const [cv, x] = newCanvas(SIZE, SIZE + 260);
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle";
    x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    const cell = Math.floor((SIZE - 100) / ws.size), ox = (SIZE - cell * ws.size) / 2, oy = 100;
    if (showKey) {
      x.strokeStyle = "rgba(0,0,0,.55)"; x.lineWidth = cell * 0.7; x.lineCap = "round";
      for (const p of ws.placed) {
        x.beginPath();
        x.moveTo(ox + (p.c + .5) * cell, oy + (p.r + .5) * cell);
        x.lineTo(ox + (p.c + p.dc * (p.word.length - 1) + .5) * cell, oy + (p.r + p.dr * (p.word.length - 1) + .5) * cell);
        x.stroke();
      }
    }
    x.fillStyle = "#000"; x.font = `${largePrint ? 700 : 600} ${Math.floor(cell * 0.62)}px Arial`;
    for (let r = 0; r < ws.size; r++) for (let c = 0; c < ws.size; c++) x.fillText(ws.g[r][c], ox + (c + .5) * cell, oy + (r + .5) * cell + 2);
    // word list
    x.textAlign = "left"; x.font = `${largePrint ? 700 : 500} ${largePrint ? 30 : 24}px Arial`;
    const list = ws.placed.map(p => p.word).sort(); const cols = 4, colW = (SIZE - 100) / cols, ly = oy + cell * ws.size + 40;
    list.forEach((w, i) => x.fillText(w, 50 + (i % cols) * colW, ly + Math.floor(i / cols) * (largePrint ? 40 : 32)));
    return cv;
  }

  /* ================= SUDOKU ================= */
  function sudokuSolve(grid, countOnly) { // backtracking; returns number of solutions up to 2
    let n = 0;
    const rec = () => {
      let br = -1, bc = -1, bo = null;
      for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) if (!grid[r][c]) {
        const o = opts(grid, r, c); if (!bo || o.length < bo.length) { br = r; bc = c; bo = o; if (!o.length) return; }
      }
      if (br < 0) { n++; return; }
      for (const v of bo) { grid[br][bc] = v; rec(); if (n > 1) { grid[br][bc] = 0; return; } grid[br][bc] = 0; }
    };
    rec(); return n;
  }
  function opts(g, r, c) {
    const used = new Set();
    for (let i = 0; i < 9; i++) { used.add(g[r][i]); used.add(g[i][c]); }
    const br = r - r % 3, bc = c - c % 3;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) used.add(g[br + i][bc + j]);
    return [1, 2, 3, 4, 5, 6, 7, 8, 9].filter(v => !used.has(v));
  }
  function makeSudoku(clues) {
    const full = Array.from({ length: 9 }, () => Array(9).fill(0));
    const fill = () => {
      for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) if (!full[r][c]) {
        for (const v of shuffle(opts(full, r, c))) { full[r][c] = v; if (fill()) return true; full[r][c] = 0; }
        return false;
      }
      return true;
    };
    fill();
    const puzzle = full.map(r => r.slice());
    const cells = shuffle([...Array(81).keys()]);
    let filled = 81;
    for (const k of cells) {
      if (filled <= clues) break;
      const r = Math.floor(k / 9), c = k % 9, keep = puzzle[r][c];
      puzzle[r][c] = 0;
      if (sudokuSolve(puzzle.map(row => row.slice())) !== 1) puzzle[r][c] = keep; else filled--;
    }
    return { puzzle, solution: full, clues: filled };
  }
  function drawSudoku(grid, title, large) {
    const [cv, x] = newCanvas(SIZE, SIZE);
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    const cell = 100, ox = (SIZE - 9 * cell) / 2, oy = 90;
    x.font = `${large ? 700 : 600} ${large ? 64 : 52}px Arial`;
    for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) if (grid[r][c]) x.fillText(grid[r][c], ox + (c + .5) * cell, oy + (r + .5) * cell + 3);
    for (let i = 0; i <= 9; i++) {
      x.lineWidth = i % 3 === 0 ? 5 : 1.5; x.strokeStyle = "#000";
      x.beginPath(); x.moveTo(ox + i * cell, oy); x.lineTo(ox + i * cell, oy + 9 * cell); x.stroke();
      x.beginPath(); x.moveTo(ox, oy + i * cell); x.lineTo(ox + 9 * cell, oy + i * cell); x.stroke();
    }
    return cv;
  }

  /* ================= MAZE ================= */
  function makeMaze(n) { // recursive-backtracker; walls[r][c] = {t,r,b,l}
    const walls = Array.from({ length: n }, () => Array.from({ length: n }, () => ({ t: 1, r: 1, b: 1, l: 1 })));
    const seen = Array.from({ length: n }, () => Array(n).fill(false));
    const stack = [[0, 0]]; seen[0][0] = true;
    while (stack.length) {
      const [r, c] = stack[stack.length - 1];
      const nb = shuffle([[-1, 0, "t", "b"], [0, 1, "r", "l"], [1, 0, "b", "t"], [0, -1, "l", "r"]])
        .filter(([dr, dc]) => r + dr >= 0 && c + dc >= 0 && r + dr < n && c + dc < n && !seen[r + dr][c + dc]);
      if (!nb.length) { stack.pop(); continue; }
      const [dr, dc, a, b] = nb[0]; walls[r][c][a] = 0; walls[r + dr][c + dc][b] = 0; seen[r + dr][c + dc] = true; stack.push([r + dr, c + dc]);
    }
    // solution by BFS from (0,0) to (n-1,n-1)
    const prev = new Map([["0,0", null]]), queue = [[0, 0]];
    while (queue.length) {
      const [r, c] = queue.shift(); if (r === n - 1 && c === n - 1) break;
      for (const [dr, dc, w] of [[-1, 0, "t"], [0, 1, "r"], [1, 0, "b"], [0, -1, "l"]]) {
        const nr = r + dr, nc = c + dc;
        if (walls[r][c][w] || nr < 0 || nc < 0 || nr >= n || nc >= n || prev.has(`${nr},${nc}`)) continue;
        prev.set(`${nr},${nc}`, [r, c]); queue.push([nr, nc]);
      }
    }
    const path = []; for (let k = `${n - 1},${n - 1}`; k; ) { const [r, c] = k.split(",").map(Number); path.push([r, c]); const p = prev.get(k); k = p ? `${p[0]},${p[1]}` : null; }
    return { walls, n, path: path.reverse() };
  }
  function drawMaze(m, showPath, title, thick) {
    const [cv, x] = newCanvas(SIZE, SIZE);
    x.fillStyle = "#000"; x.textAlign = "center"; x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    const cell = Math.floor((SIZE - 140) / m.n), ox = (SIZE - cell * m.n) / 2, oy = 90;
    x.strokeStyle = "#000"; x.lineWidth = thick ? 7 : 4; x.lineCap = "square";
    const seg = (a, b, c2, d) => { x.beginPath(); x.moveTo(a, b); x.lineTo(c2, d); x.stroke(); };
    for (let r = 0; r < m.n; r++) for (let c = 0; c < m.n; c++) {
      const w = m.walls[r][c], px = ox + c * cell, py = oy + r * cell;
      if (w.t && !(r === 0 && c === 0)) seg(px, py, px + cell, py);
      if (w.l) seg(px, py, px, py + cell);
      if (r === m.n - 1 && w.b && !(c === m.n - 1)) seg(px, py + cell, px + cell, py + cell);
      if (c === m.n - 1 && w.r && !(r === m.n - 1)) seg(px + cell, py, px + cell, py + cell);
    }
    x.font = "700 26px Arial"; x.textBaseline = "middle"; x.fillText("START", ox + cell / 2, oy - 18); x.fillText("FINISH", ox + (m.n - .5) * cell, oy + m.n * cell + 24);
    if (showPath) {
      x.strokeStyle = "rgba(0,0,0,.6)"; x.lineWidth = 6; x.beginPath();
      m.path.forEach(([r, c], i) => { const px = ox + (c + .5) * cell, py = oy + (r + .5) * cell; i ? x.lineTo(px, py) : x.moveTo(px, py); });
      x.stroke();
    }
    return cv;
  }

  /* ================= MANDALA COLORING PAGE ================= */
  function drawMandala(opts) {
    const { petals, rings, complexity, thick, title } = opts;
    const [cv, x] = newCanvas(SIZE, SIZE);
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle";
    if (title) { x.font = "700 34px Georgia"; x.fillText(title, SIZE / 2, 40); }
    x.translate(SIZE / 2, SIZE / 2 + 20); x.strokeStyle = "#000"; x.lineJoin = "round"; x.lineCap = "round";
    x.lineWidth = thick ? 6 : complexity === "fine" ? 2 : 3.5;
    const R = SIZE * 0.45, step = (Math.PI * 2) / petals;
    const types = shuffle(["petal", "loop", "scallop", "diamond", "circle", "teardrop"]);
    for (let ring = 0; ring < rings; ring++) {
      const r0 = (R * ring) / rings * 0.92 + R * 0.06, r1 = (R * (ring + 1)) / rings * 0.96;
      const t = types[ring % types.length], mid = (r0 + r1) / 2, h = (r1 - r0);
      const reps = ring % 2 ? petals * 2 : petals, st = (Math.PI * 2) / reps;
      for (let i = 0; i < reps; i++) {
        x.save(); x.rotate(i * st + (ring % 2 ? st / 2 : 0)); x.beginPath();
        const w = Math.min(h * 0.55, (mid * st) * 0.42);
        if (t === "petal") { x.moveTo(0, -r0); x.quadraticCurveTo(w * 1.3, -mid, 0, -r1); x.quadraticCurveTo(-w * 1.3, -mid, 0, -r0); }
        else if (t === "loop") { x.moveTo(0, -r0); x.bezierCurveTo(w * 1.6, -r0 - h * .3, w * 1.2, -r1, 0, -r1); x.bezierCurveTo(-w * 1.2, -r1, -w * 1.6, -r0 - h * .3, 0, -r0); }
        else if (t === "scallop") { x.arc(0, -mid, Math.min(w, h * .45), 0, Math.PI * 2); }
        else if (t === "diamond") { x.moveTo(0, -r0); x.lineTo(w, -mid); x.lineTo(0, -r1); x.lineTo(-w, -mid); x.closePath(); }
        else if (t === "circle") { x.arc(0, -mid, Math.min(w, h * .4), 0, Math.PI * 2); }
        else { x.moveTo(0, -r1); x.bezierCurveTo(w * 1.5, -mid, w * .9, -r0, 0, -r0); x.bezierCurveTo(-w * .9, -r0, -w * 1.5, -mid, 0, -r1); }
        x.stroke();
        if (complexity !== "bold" && (t === "petal" || t === "teardrop" || t === "loop")) { x.beginPath(); x.moveTo(0, -r0 - h * .15); x.lineTo(0, -r1 + h * .2); x.stroke(); }
        if (complexity === "fine") { x.beginPath(); x.arc(0, -mid, Math.max(3, h * .08), 0, Math.PI * 2); x.stroke(); }
        x.restore();
      }
      x.beginPath(); x.arc(0, 0, r1 + 1, 0, Math.PI * 2); x.stroke(); // ring boundary keeps every area enclosed and colorable
    }
    x.beginPath(); x.arc(0, 0, R * 0.06, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.arc(0, 0, R * 1.02, 0, Math.PI * 2); x.stroke();
    return cv;
  }

  /* ================= PHOTO → COLORING PAGE ================= */
  function photoToLineArt(img, detail, thick, maxW = 1000) {
    const sc = Math.min(1, maxW / img.width), w = Math.round(img.width * sc), h = Math.round(img.height * sc);
    const [cv, x] = newCanvas(w, h); x.drawImage(img, 0, 0, w, h);
    const d = x.getImageData(0, 0, w, h).data, gray = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) gray[i] = d[i * 4] * .299 + d[i * 4 + 1] * .587 + d[i * 4 + 2] * .114;
    // soften (3x3 box, twice) to ignore photo grain, then Sobel edge strength
    const blur = (src) => { const o = new Float32Array(w * h); for (let y = 1; y < h - 1; y++) for (let xx = 1; xx < w - 1; xx++) { let s = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) s += src[(y + j) * w + xx + i]; o[y * w + xx] = s / 9; } return o; };
    const g = blur(blur(gray)), mag = new Float32Array(w * h);
    for (let y = 1; y < h - 1; y++) for (let xx = 1; xx < w - 1; xx++) {
      const p = (j, i) => g[(y + j) * w + xx + i];
      const gx = -p(-1, -1) - 2 * p(0, -1) - p(1, -1) + p(-1, 1) + 2 * p(0, 1) + p(1, 1);
      const gy = -p(-1, -1) - 2 * p(-1, 0) - p(-1, 1) + p(1, -1) + 2 * p(1, 0) + p(1, 1);
      mag[y * w + xx] = Math.hypot(gx, gy);
    }
    const thr = 255 - detail; // detail 20–200: higher keeps more fine lines
    let edge = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) edge[i] = mag[i] > thr * .6 ? 1 : 0;
    for (let n = 0; n < thick; n++) { const nx = edge.slice(); for (let y = 1; y < h - 1; y++) for (let xx = 1; xx < w - 1; xx++) if (!edge[y * w + xx] && (edge[y * w + xx - 1] || edge[y * w + xx + 1] || edge[(y - 1) * w + xx] || edge[(y + 1) * w + xx])) nx[y * w + xx] = 1; edge = nx; }
    const out = x.createImageData(w, h);
    for (let i = 0; i < w * h; i++) { const v = edge[i] ? 0 : 255; out.data[i * 4] = out.data[i * 4 + 1] = out.data[i * 4 + 2] = v; out.data[i * 4 + 3] = 255; }
    x.putImageData(out, 0, 0); return cv;
  }


  /* ================= WORD SCRAMBLE / MISSING LETTERS ================= */
  function parseWC(text) { // "WORD | clue" per line
    return text.split("\n").map(l => l.trim()).filter(Boolean).map(l => { const [w, ...c] = l.split("|"); return { word: norm(w), clue: c.join("|").trim() }; }).filter(e => e.word.length >= 2);
  }
  function scrambleOf(w) { let t, n = 0; do { t = shuffle(w.split("")).join(""); n++; } while (t === w && n < 20 && new Set(w).size > 1); return t; }
  function drawWordList(items, title, large, mode, showKey) { // mode: scramble | missing
    const rowH = large ? 84 : 64, perPage = Math.floor((1250 - 140) / rowH);
    const [cv, x] = newCanvas(SIZE, Math.max(500, 140 + Math.min(items.length, perPage) * rowH + 40));
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    items.slice(0, perPage).forEach((it, i) => {
      const y = 120 + i * rowH; x.textAlign = "left";
      x.font = `700 ${large ? 40 : 32}px Arial`; x.fillText(`${i + 1}.`, 40, y);
      const shown = showKey ? it.word : (mode === "scramble" ? it.scr : it.blank);
      x.font = `700 ${large ? 46 : 36}px "Courier New",monospace`; x.fillText(shown.split("").join(" "), 120, y);
      if (!showKey && mode === "scramble") { x.lineWidth = 2; x.beginPath(); x.moveTo(560, y + 20); x.lineTo(960, y + 20); x.stroke(); }
      if (it.clue) { x.font = `${large ? 24 : 20}px Arial`; x.fillStyle = "#333"; x.fillText(it.clue, 120, y + (large ? 34 : 28)); x.fillStyle = "#000"; }
    });
    return cv;
  }
  function blanked(w, ratio) { const idx = shuffle([...Array(w.length).keys()]).slice(0, Math.max(1, Math.round(w.length * ratio))); return w.split("").map((c, i) => idx.includes(i) ? "_" : c).join(""); }

  /* ================= CRYPTOGRAM ================= */
  function makeCrypto(text, hints) {
    const t = String(text).toUpperCase().replace(/Ñ/g, "\u0001").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\u0001/g, "Ñ");
    const letters = [...new Set(t.replace(/[^A-ZÑ]/g, ""))], alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
    let map; do { const sh = shuffle(alpha.slice()); map = {}; alpha.forEach((a, i) => map[a] = sh[i]); } while (alpha.some(a => map[a] === a));
    map["Ñ"] = "Ñ";
    const given = new Set(shuffle(letters.slice()).slice(0, hints));
    return { t, map, given };
  }
  function drawCrypto(cr, title, large, showKey) {
    const cw = large ? 58 : 46, per = Math.floor((SIZE - 80) / cw), lines = [];
    let line = [];
    const words = cr.t.split(/\s+/);
    for (const w of words) { if (line.reduce((n, ww) => n + ww.length + 1, 0) + w.length > per && line.length) { lines.push(line); line = []; } line.push(w); }
    if (line.length) lines.push(line);
    const lh = large ? 110 : 90, [cv, x] = newCanvas(SIZE, 140 + lines.length * lh + 40);
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    lines.forEach((ln, r) => { let cx0 = 40; const y = 130 + r * lh;
      for (const w of ln) { for (const ch of w) {
        if (/[A-ZÑ]/.test(ch)) { x.font = `700 ${large ? 38 : 30}px Arial`; x.fillText(cr.map[ch], cx0 + cw / 2, y); x.lineWidth = 2; x.beginPath(); x.moveTo(cx0 + 4, y + 36); x.lineTo(cx0 + cw - 4, y + 36); x.stroke();
          if (showKey || cr.given.has(ch)) { x.font = `700 ${large ? 34 : 28}px Arial`; x.fillStyle = showKey ? "#000" : "#555"; x.fillText(ch, cx0 + cw / 2, y + 66); x.fillStyle = "#000"; } }
        else { x.font = `700 ${large ? 38 : 30}px Arial`; x.fillText(ch, cx0 + cw / 2, y + 30); }
        cx0 += cw; } cx0 += cw * 0.6; } });
    return cv;
  }

  /* ================= MEMORY MATCH CARDS ================= */
  const EMOJI = { animals: "🐶🐱🐰🦊🐻🐼🐸🐵🦁🐯🐮🐷🐔🐢🐙🦋".split(/(?:)/u), fruit: "🍎🍌🍇🍓🍊🍉🍒🍍🥝🍋🥕🌽🍅🥑🍞🧀".split(/(?:)/u), vehicles: "🚗🚌🚑🚒🚜🚲✈️🚂⛵🚁🚀🛵🚕🚓🏍️🛶".split(/(?:)/u), nature: "🌸🌻🌳🍄🌈⭐🌙☀️🍀🌵🌷🍁⛄🌊🔥🌺".split(/(?:)/u) };
  function drawMemory(pairs, theme, title, large) {
    const pool = (EMOJI[theme] || EMOJI.animals).filter(e => e.trim() && e.codePointAt(0) > 255).slice(0, 16);
    const pick = shuffle(pool.slice()).slice(0, pairs), cols = pairs <= 6 ? 3 : 4, rows = Math.ceil(pairs / cols);
    const cw = Math.floor((SIZE - 100) / cols), ch = cw, [cv, x] = newCanvas(SIZE, 150 + rows * ch + 70);
    x.fillStyle = "#000"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "700 40px Georgia"; x.fillText(title, SIZE / 2, 50);
    x.font = "22px Arial"; x.fillText("Print this page twice (or copy it), cut out the cards, turn them face-down and find the pairs.", SIZE / 2, 95);
    pick.forEach((em, i) => { const c = i % cols, r = Math.floor(i / cols), px = 50 + c * cw, py = 130 + r * ch;
      x.setLineDash([10, 8]); x.lineWidth = 3; x.strokeRect(px + 8, py + 8, cw - 16, ch - 16); x.setLineDash([]);
      x.font = `${Math.floor(cw * (large ? .6 : .5))}px "Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji",sans-serif`; x.fillText(em, px + cw / 2, py + ch / 2 + 6); });
    return cv;
  }

  /* ================= SPOT THE DIFFERENCE (shapes) ================= */
  function drawShape(x, t, cx, cy, r) {
    x.beginPath();
    if (t === 0) x.arc(cx, cy, r, 0, Math.PI * 2);
    else if (t === 1) x.rect(cx - r, cy - r, r * 2, r * 2);
    else if (t === 2) { x.moveTo(cx, cy - r); x.lineTo(cx + r, cy + r); x.lineTo(cx - r, cy + r); x.closePath(); }
    else if (t === 3) { for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .45 : r; x[i ? "lineTo" : "moveTo"](cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } x.closePath(); }
    else { x.moveTo(cx, cy - r); x.lineTo(cx + r, cy); x.lineTo(cx, cy + r); x.lineTo(cx - r, cy); x.closePath(); }
    x.stroke();
  }
  function makeSpot(n, diffs) {
    const items = []; let guard = 0;
    while (items.length < n && guard++ < 2000) { const r = 34 + rnd(22), px = 60 + rnd(SIZE - 120), py = 60 + rnd(380); if (items.every(o => Math.hypot(o.x - px, o.y - py) > o.r + r + 14)) items.push({ x: px, y: py, r, t: rnd(5) }); }
    const b = items.map(o => ({ ...o })), idx = shuffle([...Array(items.length).keys()]).slice(0, diffs), marks = [];
    idx.forEach((i, k) => { const o = b[i]; marks.push({ x: o.x, y: o.y, r: o.r });
      if (k % 3 === 0) o.gone = true; else if (k % 3 === 1) o.t = (o.t + 1 + rnd(4)) % 5; else o.r = Math.max(20, o.r * .55); });
    return { a: items, b, marks };
  }
  function drawSpot(sp, title, showKey) {
    const [cv, x] = newCanvas(SIZE, 1080); x.fillStyle = "#000"; x.textAlign = "center"; x.font = "700 36px Georgia"; x.fillText(title, SIZE / 2, 42);
    x.font = "22px Arial"; x.fillText(`Find ${sp.marks.length} differences in the bottom picture.`, SIZE / 2, 74);
    x.lineWidth = 5; x.strokeStyle = "#000";
    const panel = (items, oy) => { x.strokeRect(20, oy - 20, SIZE - 40, 470); items.forEach(o => !o.gone && drawShape(x, o.t, o.x, oy + o.y, o.r)); };
    panel(sp.a, 120); panel(sp.b, 600);
    if (showKey) { x.strokeStyle = "#000"; x.lineWidth = 3; x.setLineDash([8, 6]); sp.marks.forEach(m => { x.beginPath(); x.arc(m.x, 600 + m.y, m.r + 14, 0, Math.PI * 2); x.stroke(); }); x.setLineDash([]); }
    return cv;
  }

  /* ================= VIEW ================= */
  Views.puzzles = () => `
    <div class="page-head"><div class="page-title">🧠 Puzzle &amp; Coloring Pack</div>
    <div class="page-desc">Word searches, sudoku, mazes and mandala coloring pages — made right in your browser. <b>No AI, no key, $0, works offline</b>, and every page comes out clean black-and-white and print-ready. Big-print options for brain-health and 65+ audiences. Add pages to the book at the bottom, then print or save as PDF.</div></div>

    <div class="card"><h3>🔎 Word Search</h3>
      <label class="f-label">Title</label><input type="text" id="ws-title" placeholder="e.g. Family Words — Spanish">
      <label class="f-label">Words (one per line, or separated by commas)</label>
      <textarea id="ws-words" style="min-height:140px" placeholder="AMIGO&#10;FAMILIA&#10;HERMANO&#10;ABUELA&#10;CASA"></textarea>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Grid size <select id="ws-size"><option value="10">10×10</option><option value="12" selected>12×12</option><option value="15">15×15</option><option value="18">18×18</option></select></label>
        <label>Level <select id="ws-level"><option value="easy">Easy (across &amp; down)</option><option value="med" selected>Medium (+ diagonal)</option><option value="hard">Hard (all 8 directions)</option></select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="ws-large" style="width:auto"> Large print</label>
        <button class="btn primary fixed" id="ws-go">🔎 Make word search</button>
      </div>
      <div class="status" id="ws-status"></div><div id="ws-out" class="mt"></div>
      <div class="mt row" id="ws-act" style="display:none"><button class="btn sm fixed" id="ws-dl">⬇ PNG</button><button class="btn sm fixed" id="ws-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🔢 Sudoku</h3>
      <div class="row" style="gap:14px;flex-wrap:wrap">
        <label>Title <input type="text" id="su-title" placeholder="Sudoku" style="width:160px"></label>
        <label>Difficulty <select id="su-level"><option value="46">Easy</option><option value="38" selected>Medium</option><option value="30">Hard</option></select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="su-large" style="width:auto" checked> Large print</label>
        <button class="btn primary fixed" id="su-go">🔢 Make sudoku</button>
      </div>
      <div class="hint">Every puzzle is checked to have exactly one solution.</div>
      <div class="status" id="su-status"></div><div id="su-out" class="mt"></div>
      <div class="mt row" id="su-act" style="display:none"><button class="btn sm fixed" id="su-dl">⬇ PNG</button><button class="btn sm fixed" id="su-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🌀 Maze</h3>
      <div class="row" style="gap:14px;flex-wrap:wrap">
        <label>Title <input type="text" id="mz-title" placeholder="Find the way out" style="width:200px"></label>
        <label>Size <select id="mz-size"><option value="8">Small (easy)</option><option value="14" selected>Medium</option><option value="22">Large</option></select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="mz-thick" style="width:auto" checked> Thick lines</label>
        <button class="btn primary fixed" id="mz-go">🌀 Make maze</button>
      </div>
      <div class="status" id="mz-status"></div><div id="mz-out" class="mt"></div>
      <div class="mt row" id="mz-act" style="display:none"><button class="btn sm fixed" id="mz-dl">⬇ PNG</button><button class="btn sm fixed" id="mz-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🔀 Word Scramble &amp; ✏️ Missing Letters</h3>
      <label class="f-label">Words — one per line, optional clue: <code class="k">AMIGO | a person you like</code></label>
      <textarea id="sc-words" style="min-height:110px" placeholder="AMIGO | a person you like&#10;FAMILIA&#10;CASA | where you live"></textarea>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Title <input type="text" id="sc-title" style="width:180px" placeholder="Word Scramble"></label>
        <label>Type <select id="sc-mode"><option value="scramble">Unscramble the letters</option><option value="missing">Fill in the missing letters</option></select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="sc-large" style="width:auto" checked> Large print</label>
        <button class="btn primary fixed" id="sc-go">Make it</button>
      </div>
      <div class="status" id="sc-status"></div><div id="sc-out" class="mt"></div>
      <div class="mt row" id="sc-act" style="display:none"><button class="btn sm fixed" id="sc-dl">⬇ PNG</button><button class="btn sm fixed" id="sc-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🔐 Cryptogram (secret message)</h3>
      <label class="f-label">Message, proverb or quote (letters are swapped for other letters; the solver cracks it)</label>
      <textarea id="cr-text" style="min-height:70px" placeholder="Más vale tarde que nunca."></textarea>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Title <input type="text" id="cr-title" style="width:180px" placeholder="Secret Message"></label>
        <label>Starting hints <select id="cr-hints"><option>0</option><option selected>3</option><option>5</option></select></label>
        <label class="row" style="gap:6px;align-items:center"><input type="checkbox" id="cr-large" style="width:auto" checked> Large print</label>
        <button class="btn primary fixed" id="cr-go">🔐 Make cryptogram</button>
      </div>
      <div class="status" id="cr-status"></div><div id="cr-out" class="mt"></div>
      <div class="mt row" id="cr-act" style="display:none"><button class="btn sm fixed" id="cr-dl">⬇ PNG</button><button class="btn sm fixed" id="cr-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🃏 Memory Match Cards &amp; 👀 Spot the Difference <span class="tag gold">great for kids &amp; seniors</span></h3>
      <div class="row" style="gap:14px;flex-wrap:wrap">
        <label>Cards theme <select id="mm-theme"><option value="animals">Animals</option><option value="fruit">Food</option><option value="vehicles">Vehicles</option><option value="nature">Nature</option></select></label>
        <label>Pairs <select id="mm-pairs"><option>6</option><option selected>8</option><option>12</option></select></label>
        <button class="btn primary fixed" id="mm-go">🃏 Make cards</button>
      </div>
      <div class="status" id="mm-status"></div><div id="mm-out" class="mt"></div>
      <div class="mt row" id="mm-act" style="display:none"><button class="btn sm fixed" id="mm-dl">⬇ PNG</button><button class="btn sm fixed" id="mm-add">➕ Add to book</button></div>
      <hr style="margin:18px 0;border:0;border-top:1px solid #444">
      <div class="row" style="gap:14px;flex-wrap:wrap">
        <label>Shapes <select id="sd-n"><option value="10">Easy (10)</option><option value="16" selected>Medium (16)</option><option value="24">Hard (24)</option></select></label>
        <label>Differences <select id="sd-d"><option>4</option><option selected>5</option><option>7</option></select></label>
        <button class="btn primary fixed" id="sd-go">👀 Make spot-the-difference</button>
      </div>
      <div class="status" id="sd-status"></div><div id="sd-out" class="mt"></div>
      <div class="mt row" id="sd-act" style="display:none"><button class="btn sm fixed" id="sd-dl">⬇ PNG</button><button class="btn sm fixed" id="sd-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🌸 Mandala Coloring Pages</h3>
      <div class="hint">Every shape is a closed outline, so nothing leaks when someone colors it. A new random design each click.</div>
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Title (optional) <input type="text" id="md-title" style="width:200px"></label>
        <label>Style <select id="md-style"><option value="bold">Bold &amp; easy (large print)</option><option value="mid" selected>Medium</option><option value="fine">Fine &amp; intricate</option></select></label>
        <label>Petals <select id="md-petals"><option>6</option><option selected>8</option><option>10</option><option>12</option><option>16</option></select></label>
        <label>Rings <select id="md-rings"><option>3</option><option selected>4</option><option>5</option><option>6</option></select></label>
        <button class="btn primary fixed" id="md-go">🌸 Make mandala</button>
      </div>
      <div class="status" id="md-status"></div><div id="md-out" class="mt"></div>
      <div class="mt row" id="md-act" style="display:none"><button class="btn sm fixed" id="md-dl">⬇ PNG</button><button class="btn sm fixed" id="md-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>📷 Photo → Coloring Page</h3>
      <p class="muted">Pick any picture — a photo, a Character Lab image, anything you generated or downloaded — and it becomes black-outline line art. Done on your computer: the picture is never uploaded. Reliable when AI line-art isn't.</p>
      <input type="file" id="ph-file" accept="image/*">
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Detail <input type="range" id="ph-detail" min="40" max="200" value="110"></label>
        <label>Line thickness <input type="range" id="ph-thick" min="0" max="3" value="1"></label>
        <label>Title (optional) <input type="text" id="ph-title" style="width:180px"></label>
      </div>
      <div class="status" id="ph-status"></div><div id="ph-out" class="mt"></div>
      <div class="mt row" id="ph-act" style="display:none"><button class="btn sm fixed" id="ph-dl">⬇ PNG</button><button class="btn sm fixed" id="ph-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>🎨 Any Subject → Coloring Page (people, objects, places, landscapes)</h3>
      <p class="muted">Two steps so the page is always clean line art: an image model draws a simple picture, then our own converter turns it into black outlines (the AI is never trusted to do the outlines itself — that was the old failure). Free model = $0; FLUX Schnell ≈ $0.003/page.</p>
      <label class="f-label">Subject type</label>
      <select id="ai-kind">
        <option value="a Black woman with deep brown skin and natural coily hair">Person — Black / melanin-rich (woman)</option>
        <option value="a Black man with deep brown skin and a neat short fade">Person — Black / melanin-rich (man)</option>
        <option value="a Black child with deep brown skin and puffy curly hair">Child — Black / melanin-rich</option>
        <option value="a Latina woman with warm tan skin and long wavy dark hair">Person — Latina</option>
        <option value="a Latino man with warm tan skin and short dark hair">Person — Latino</option>
        <option value="a white woman with fair skin and shoulder-length hair">Person — Caucasian (woman)</option>
        <option value="a white man with fair skin and short hair">Person — Caucasian (man)</option>
        <option value="an Asian woman with straight black hair">Person — Asian</option>
        <option value="a smiling elderly grandmother with silver hair">Senior — grandmother</option>
        <option value="a smiling elderly grandfather">Senior — grandfather</option>
        <option value="an athlete in action">Athlete</option>
        <option value="a happy cartoon child">Kid — cartoon child</option>
        <option value="a cute friendly animal">Animal</option>
        <option value="an everyday object">Object</option>
        <option value="a place with buildings">Location / city</option>
        <option value="a landscape scene">Landscape</option>
      </select>
      <label class="f-label">What they're doing / what's in the scene</label>
      <input type="text" id="ai-scene" placeholder="e.g. watering flowers in a garden · a corner café in Madrid · a lighthouse at sunset">
      <div class="row mt" style="gap:14px;flex-wrap:wrap">
        <label>Model <select id="ai-model"><option value="pollinations:flux">FREE — Pollinations Flux</option><option value="fal-ai/flux/schnell">FLUX Schnell (~$0.003, needs fal key)</option></select></label>
        <label>Detail <input type="range" id="ai-detail" min="40" max="200" value="90"></label>
        <label>Line thickness <input type="range" id="ai-thick" min="0" max="3" value="2"></label>
        <button class="btn primary fixed" id="ai-go">🎨 Make coloring page</button>
      </div>
      <div class="status" id="ai-status"></div><div id="ai-out" class="mt"></div>
      <div class="mt row" id="ai-act" style="display:none"><button class="btn sm fixed" id="ai-dl">⬇ PNG</button><button class="btn sm fixed" id="ai-add">➕ Add to book</button></div>
    </div>

    <div class="card"><h3>📖 Book — everything you added</h3>
      <label class="f-label">Book title</label><input type="text" id="bk-title" placeholder="e.g. Brain Boost Activity Book">
      <div id="bk-list" class="mt"></div>
      <div class="mt row" id="bk-act" style="display:none"><button class="btn primary fixed" id="bk-print">🖨 Print / save as PDF (answer keys at the back)</button></div>
    </div>`;

  /* ================= BIND ================= */
  Bind.puzzles = () => {
    const cur = {}; // last canvas per tool: {cv, key, title, kind}
    const wire = (p, kind) => {
      q(`#${p}-dl`).onclick = () => cur[kind] && downloadCanvas(cur[kind].cv, cur[kind].title);
      q(`#${p}-add`).onclick = () => {
        const c = cur[kind]; if (!c) return;
        book.push({ kind, title: c.title, img: c.cv.toDataURL("image/png"), key: c.key ? c.key.toDataURL("image/png") : null });
        renderBook(); say(`${p}-status`, "ok", `Added "${c.title}" to the book — ${book.length} page(s).`);
      };
    };
    const finish = (p, kind, cv, key, title) => {
      cur[kind] = { cv, key, title, kind }; showPreview(`${p}-out`, cv); q(`#${p}-act`).style.display = "";
    };
    const renderBook = () => {
      q("#bk-list").innerHTML = book.length
        ? `<table class="plain">${book.map((b, i) => `<tr><td><b>${i + 1}.</b> ${escH(b.title)}</td><td class="muted">${b.kind}${b.key ? " + answer key" : ""}</td><td class="right"><button class="btn sm danger" data-bk-del="${i}">Remove</button></td></tr>`).join("")}</table>`
        : `<p class="muted">Nothing added yet — use “Add to book” under any page above. The book stays until you close or reload this page.</p>`;
      qa("[data-bk-del]").forEach(b => b.onclick = () => { book.splice(+b.dataset.bkDel, 1); renderBook(); });
      q("#bk-act").style.display = book.length ? "" : "none";
    };

    q("#ws-go").onclick = () => {
      const words = q("#ws-words").value.split(/[\n,]+/).map(s => s.trim()).filter(Boolean);
      if (words.length < 3) return say("ws-status", "err", "Add at least 3 words.");
      const size = +q("#ws-size").value, ws = makeWordSearch(words, size, q("#ws-level").value);
      const title = q("#ws-title").value.trim() || "Word Search", large = q("#ws-large").checked;
      finish("ws", "wordsearch", drawWordSearch(ws, false, title, large), drawWordSearch(ws, true, title + " — Answers", large), title);
      say("ws-status", ws.skipped.length ? "err" : "ok", ws.skipped.length ? `Placed ${ws.placed.length}. These didn't fit — use a bigger grid or shorter words: ${ws.skipped.join(", ")}` : `All ${ws.placed.length} words placed. Cost: $0.00.`);
    };
    q("#su-go").onclick = () => {
      say("su-status", "info", "Building a puzzle with exactly one solution…");
      setTimeout(() => {
        const s = makeSudoku(+q("#su-level").value), title = q("#su-title").value.trim() || "Sudoku", large = q("#su-large").checked;
        finish("su", "sudoku", drawSudoku(s.puzzle, title, large), drawSudoku(s.solution, title + " — Solution", large), title);
        say("su-status", "ok", `${s.clues} starting numbers. Cost: $0.00.`);
      }, 30);
    };
    q("#mz-go").onclick = () => {
      const m = makeMaze(+q("#mz-size").value), title = q("#mz-title").value.trim() || "Maze", thick = q("#mz-thick").checked;
      finish("mz", "maze", drawMaze(m, false, title, thick), drawMaze(m, true, title + " — Solution", thick), title);
      say("mz-status", "ok", "Maze ready — always solvable. Cost: $0.00.");
    };
    q("#md-go").onclick = () => {
      const st = q("#md-style").value, title = q("#md-title").value.trim();
      const cv = drawMandala({ petals: +q("#md-petals").value, rings: +q("#md-rings").value, complexity: st === "mid" ? "mid" : st, thick: st === "bold", title });
      finish("md", "mandala", cv, null, title || "Mandala");
      say("md-status", "ok", "Click again for a different design. Cost: $0.00.");
    };
    const doPhoto = () => {
      const f = q("#ph-file").files[0]; if (!f) return;
      const img = new Image(); img.onload = () => {
        const cv = photoToLineArt(img, +q("#ph-detail").value, +q("#ph-thick").value);
        finish("ph", "photo", cv, null, q("#ph-title").value.trim() || "Coloring page"); say("ph-status", "ok", "Done. Adjust the sliders to add or remove lines. Cost: $0.00.");
        URL.revokeObjectURL(img.src);
      }; img.onerror = () => say("ph-status", "err", "Couldn't read that image."); img.src = URL.createObjectURL(f);
    };
    q("#ph-file").onchange = doPhoto; q("#ph-detail").onchange = doPhoto; q("#ph-thick").onchange = doPhoto;

    q("#ai-go").onclick = async () => {
      const kind = q("#ai-kind").value, scene = q("#ai-scene").value.trim(), model = q("#ai-model").value;
      const prompt = `${kind}${scene ? ", " + scene : ""}. Simple clear children's-book style flat illustration, well-defined shapes, even soft lighting, plain light background, full subject in frame, no text, no watermark.`;
      say("ai-status", "info", "Step 1/2 — drawing the picture…");
      try {
        let blob;
        if (model.startsWith("pollinations:")) {
          blob = (await Providers.freeImage(prompt, { width: 768, height: 1024, model: model.split(":")[1] })).blob;
        } else {
          const res = await Providers.falRun(model, { prompt, aspect_ratio: "3:4" }, s => say("ai-status", "info", s));
          const r = await fetch(Providers.extractMedia(res)); blob = await r.blob();
        }
        const img = new Image();
        await new Promise((ok, bad) => { img.onload = ok; img.onerror = () => bad(new Error("Couldn't read the picture that came back.")); img.src = URL.createObjectURL(blob); });
        say("ai-status", "info", "Step 2/2 — converting to line art…");
        const redo = () => finish("ai", "subject", photoToLineArt(img, +q("#ai-detail").value, +q("#ai-thick").value), null, scene || "Coloring page");
        redo(); q("#ai-detail").onchange = redo; q("#ai-thick").onchange = redo;
        say("ai-status", "ok", "Done. Move Detail / Line thickness to adjust without paying again.");
      } catch (e) { say("ai-status", "err", e.message); }
    };
    q("#sc-go").onclick = () => {
      const items = parseWC(q("#sc-words").value); if (!items.length) return say("sc-status", "err", "Add at least one word.");
      const mode = q("#sc-mode").value, large = q("#sc-large").checked;
      items.forEach(it => { it.scr = scrambleOf(it.word); it.blank = blanked(it.word, 0.45); });
      const title = q("#sc-title").value.trim() || (mode === "scramble" ? "Word Scramble" : "Missing Letters");
      finish("sc", "wordlist", drawWordList(items, title, large, mode, false), drawWordList(items, title + " — Answers", large, mode, true), title);
      say("sc-status", "ok", `${items.length} word(s). Cost: $0.00.`);
    };
    q("#cr-go").onclick = () => {
      const t = q("#cr-text").value.trim(); if (t.length < 8) return say("cr-status", "err", "Type a longer message.");
      const cr = makeCrypto(t, +q("#cr-hints").value), title = q("#cr-title").value.trim() || "Secret Message", large = q("#cr-large").checked;
      finish("cr", "cryptogram", drawCrypto(cr, title, large, false), drawCrypto(cr, title + " — Answer", large, true), title);
      say("cr-status", "ok", "Accents are removed from the puzzle text. Cost: $0.00.");
    };
    q("#mm-go").onclick = () => { const title = "Memory Match"; finish("mm", "memory", drawMemory(+q("#mm-pairs").value, q("#mm-theme").value, title, true), null, title); say("mm-status", "ok", "Emoji look depends on your device; they print as shown on your screen. Cost: $0.00."); };
    q("#sd-go").onclick = () => { const sp = makeSpot(+q("#sd-n").value, +q("#sd-d").value), title = "Spot the Difference"; finish("sd", "spot", drawSpot(sp, title, false), drawSpot(sp, title + " — Answers", true), title); say("sd-status", "ok", `${sp.marks.length} differences hidden. Cost: $0.00.`); };
    ["ws:wordsearch", "su:sudoku", "mz:maze", "md:mandala", "ph:photo", "ai:subject", "sc:wordlist", "cr:cryptogram", "mm:memory", "sd:spot"].forEach(s => { const [p, k] = s.split(":"); wire(p, k); });

    q("#bk-print").onclick = () => {
      if (!book.length) return;
      const title = q("#bk-title").value.trim() || "Activity Book", keys = book.filter(b => b.key);
      const w = window.open("", "_blank");
      w.document.write(`<!DOCTYPE html><html><head><title>${escH(title)}</title><style>
        @page{size:8.5in 11in;margin:.5in} body{font-family:Georgia,serif;margin:0;color:#000}
        .pg{page-break-after:always;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:9.8in}
        .pg img{max-width:100%;max-height:9.4in} .cover h1{font-size:40px;margin:0 0 10px} .pn{font-size:12px;color:#666;margin-top:4px}
        .keys{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-content:start;min-height:9.8in} .keys h2{grid-column:1/-1;text-align:center} .keys img{width:100%} .keys div{font-size:11px;text-align:center}
      </style></head><body>
        <div class="pg cover"><h1>${escH(title)}</h1><p>${book.length} pages</p></div>
        ${book.map((b, i) => `<div class="pg"><img src="${b.img}"><div class="pn">${i + 1}</div></div>`).join("")}
        ${keys.length ? `<div class="keys"><h2>Answer Keys</h2>${keys.map(b => `<div><img src="${b.key}">${escH(b.title)}</div>`).join("")}</div>` : ""}
        <script>window.onload=()=>setTimeout(()=>window.print(),700)<\/script></body></html>`);
      w.document.close();
    };
    renderBook();
  };

  // Register in the sidebar, just above Crossword Studio
  const i = NAV.findIndex(n => n[0] === "crossword");
  NAV.splice(i < 0 ? NAV.length : i, 0, ["puzzles", "🧠", "Puzzle & Coloring Pack", null]);
})();
