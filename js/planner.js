/* Book Planner — size chooser, season calendar, gap checklist, series planner, review card text.
   Sizes are common recommendations, NOT Amazon rules: confirm in KDP's cover calculator. $0, client-side. */
(function () {
  const q = (s, r = document) => r.querySelector(s);
  const escH = (s) => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const TYPES = [
    ["Word search / crossword / puzzles", "8.5 × 11", "Room for 15×15 to 20×20 grids", 100],
    ["Large print puzzles (seniors)", "8.5 × 11", "Big grids, big letters", 100],
    ["Extra large print", "8.5 × 11", "One puzzle per page, 20 pt+ text", 80],
    ["Sudoku", "8.5 × 11", "Cells need about 0.6 in+ to write in", 100],
    ["Coloring book (adult/kids)", "8.5 × 11", "Print on one side; add blank pages between", 50],
    ["Activity / learning book", "8.5 × 11", "Mixed pages: color, trace, match", 80],
    ["Journal / notebook", "6 × 9", "Comfortable to write in, lower print cost", 120],
    ["Novel / trade paperback", "6 × 9", "Common trade size (assumption, verify)", 250],
    ["Small travel puzzles", "5 × 8", "Small grids only", 100]
  ];
  const SEASONS = [["Valentine's Day", "Feb 14", "Nov-Dec"], ["Easter", "Mar 28, 2027", "Dec-Jan"], ["Mother's Day", "May 9, 2027", "Feb-Mar"], ["Father's Day", "Jun 20, 2027", "Mar-Apr"], ["Back to school", "Aug", "May-Jun"], ["Halloween", "Oct 31", "Jul-Aug"], ["Christmas", "Dec 25", "Aug-Sep (sales mostly mid-Oct to mid-Dec)"]];
  Views.planner = () => `
    <div class="page-head"><div class="page-title">🗓️ Book Planner</div><div class="page-desc">Pick a size, time your launch, find gaps, plan a series. Sizes and dates are guides: confirm sizes in KDP's cover calculator.</div></div>
    <div class="card"><h3>📏 What size?</h3><select id="pl-type">${TYPES.map((t, i) => `<option value="${i}">${t[0]}</option>`).join("")}</select><div id="pl-size" class="status show ok"></div></div>
    <div class="card"><h3>📅 When to publish</h3><table style="width:100%;font-size:14px"><tr><th align=left>Season</th><th align=left>Date</th><th align=left>Be live by</th></tr>${SEASONS.map(s => `<tr><td>${s[0]}</td><td>${s[1]}</td><td>${s[2]}</td></tr>`).join("")}</table></div>
    <div class="card"><h3>🔎 Gap finder (checklist)</h3><ol style="font-size:14px;line-height:1.6"><li>On Amazon, type your topic in the Books search box and write down the auto-suggestions.</li><li>Open the top 10 results. Note size, page count, price, and the BEST SELLERS RANK.</li><li>Read the 3-star and 2-star reviews. Paste the complaints and wishes below (e.g. "print too small", "no answer key", "no Spanish").</li></ol>
      <textarea id="pl-gaps" rows="5" placeholder="Paste review complaints / wishes here, one per line"></textarea><button class="btn" id="pl-an">Count what people want</button><div id="pl-gapout"></div></div>
    <div class="card"><h3>📚 Series planner</h3><input type="text" id="pl-ser" placeholder="Series name, e.g. Colorea y aprende español"><input type="text" id="pl-vols" placeholder="Volume themes, comma-separated: Animales, Comida, La casa, Navidad"><button class="btn" id="pl-sg">Plan the series</button><div id="pl-serout"></div></div>
    <div class="card"><h3>⭐ In-book review card (allowed wording)</h3><textarea rows="4" readonly>Thank you for choosing this book! If it helped you, an honest review on Amazon helps other learners find it. Questions or ideas for the next book? Email info@ramplinguistic.com.</textarea><div class="status show ok">Never offer gifts or payment for reviews, and never ask only for 5 stars: Amazon prohibits it.</div></div>`;
  Bind.planner = () => {
    const show = () => { const t = TYPES[+q("#pl-type").value]; q("#pl-size").innerHTML = `<b>${t[1]} in</b> · about ${t[3]} pages · ${escH(t[2])}`; };
    q("#pl-type").onchange = show; show();
    q("#pl-an").onclick = () => {
      const c = {}; q("#pl-gaps").value.split("\n").map(s => s.trim().toLowerCase()).filter(Boolean).forEach(l => l.split(/[^\p{L}\p{N}']+/u).filter(w => w.length > 3).forEach(w => c[w] = (c[w] || 0) + 1));
      const top = Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 15);
      q("#pl-gapout").innerHTML = top.length ? `<div class="status show ok">Most repeated words: ${top.map(x => `<b>${escH(x[0])}</b> (${x[1]})`).join(", ")}</div>` : "";
    };
    q("#pl-sg").onclick = () => {
      const n = q("#pl-ser").value.trim() || "My series", v = q("#pl-vols").value.split(",").map(s => s.trim()).filter(Boolean);
      q("#pl-serout").innerHTML = `<ol>${v.map((x, i) => `<li><b>${escH(n)}, Volume ${i + 1}: ${escH(x)}</b></li>`).join("")}</ol><div class="status show ok">Keep the same size, cover layout and colors across volumes so buyers recognise the series.</div>`;
    };
  };
  const i = NAV.findIndex(n => n[0] === "kdp");
  NAV.splice(i < 0 ? NAV.length : i + 1, 0, ["planner", "🗓️", "Book Planner", null]);
})();
