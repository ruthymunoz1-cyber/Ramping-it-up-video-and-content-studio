import os, random, math, itertools
from collections import deque
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/samples/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold"), ("DVS", "DejaVuSerif-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GOLD = (.96, .73, .13); CORAL = (1, .42, .35)
GRAY = (.4, .4, .4); PURPLE = (.5, .3, .75); GREEN = (.2, .65, .35); BLUE = (.2, .45, .9); PINK = (.93, .32, .62)
SPC = (.35, .2, .55)

c = None
def start(path, title):
    global c
    c = canvas.Canvas(path, pagesize=(W, H)); c.setTitle(title); c.setAuthor("RAMP Linguistic Society Publishing"); pg[0] = 0; return c
pg = [0]
ANS = {}

def col(rgb): c.setFillColorRGB(*rgb)
def ctext(y, s, font="DV", size=12, rgb=(0, 0, 0), x=W / 2):
    size = max(size, 11)
    c.setFont(font, size); col(rgb); c.drawCentredString(x, y, s)
def text(x, y, s, font="DV", size=12, rgb=(0, 0, 0)):
    size = max(size, 11)
    c.setFont(font, size); col(rgb); c.drawString(x, y, s)
def wrap(s, font, size, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def para(x, y, s, font="DV", size=14, width=480, lead=None, rgb=(0, 0, 0), center=False):
    size = max(size, 11); lead = max(lead, size * 1.2) if lead else lead
    lead = lead or size * 1.35
    for ln in wrap(s, font, size, width):
        c.setFont(font, size); col(rgb)
        (c.drawCentredString(W / 2, y, ln) if center else c.drawString(x, y, ln)); y -= lead
    return y
def new():
    if pg[0]: c.showPage()
    pg[0] += 1
def number():
    c.setFont("DV", 11); col(GRAY); c.drawCentredString(W / 2, 22, str(pg[0]))
def tag(label, rgb):
    w = pdfmetrics.stringWidth(label, "DVB", 11) + 30
    c.setFillColorRGB(*rgb); c.roundRect(48, H - 62, w, 24, 12, fill=1, stroke=0)
    ctext(H - 54, label, "DVB", 11, (1, 1, 1), x=48 + w / 2)
def header(tg, rgb, en, es, size=30):
    tag(tg, rgb)
    ctext(H - 110, en, "DVB", size, NAVY); ctext(H - 136, es, "DVB", 18, PURPLE)
    return H - 160
def instr(y, en, es):
    y = para(66, y, en, "DVB", 14, 480, rgb=NAVY, center=True)
    y = para(66, y - 1, es, "DV", 12.5, 480, rgb=SPC, center=True)
    return y - 8
def dk(rgb): return (.85, .6, 0) if rgb == GOLD else rgb
def picture(name): return ImageReader(PIC + name + ".jpg")
def simple_logo(x, y, w):
    im = Image.open(LOGO); h = w * im.height / im.width
    c.drawImage(ImageReader(LOGO), x - w / 2, y, w, h, mask="auto"); return h
def star(cx, cy, s):
    p = c.beginPath()
    for k in range(10):
        r = s if k % 2 == 0 else s * .42; a = math.pi / 2 + k * math.pi / 5
        (p.moveTo if k == 0 else p.lineTo)(cx + r * math.cos(a), cy + r * math.sin(a))
    p.close(); c.drawPath(p, fill=1, stroke=0)
def line_ans(x, y, w=120):
    c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.2); c.line(x, y, x + w, y)

# ------------------------------------------------------------------ puzzle engines
def make_maze(cols, rows, seed):
    rnd = random.Random(seed)
    walls = {(x, y): {"N", "S", "E", "W"} for x in range(cols) for y in range(rows)}
    seen = {(0, 0)}; stack = [(0, 0)]
    d = {"N": (0, 1, "S"), "S": (0, -1, "N"), "E": (1, 0, "W"), "W": (-1, 0, "E")}
    while stack:
        x, y = stack[-1]
        opts = [(k, (x + dx, y + dy)) for k, (dx, dy, _) in d.items() if 0 <= x + dx < cols and 0 <= y + dy < rows and (x + dx, y + dy) not in seen]
        if not opts: stack.pop(); continue
        k, nb = rnd.choice(opts)
        walls[(x, y)].discard(k); walls[nb].discard(d[k][2]); seen.add(nb); stack.append(nb)
    start, end = (0, rows - 1), (cols - 1, 0)
    prev = {start: None}; q = deque([start])
    while q:
        cur = q.popleft()
        if cur == end: break
        for k, (dx, dy, _) in d.items():
            nb = (cur[0] + dx, cur[1] + dy)
            if k not in walls[cur] and nb not in prev: prev[nb] = cur; q.append(nb)
    path, cur = [], end
    while cur: path.append(cur); cur = prev[cur]
    return walls, path[::-1]
def draw_maze(walls, x0, y0, cell, path=None, lw=2.2):
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(lw)
    for (x, y), ws in walls.items():
        px, py = x0 + x * cell, y0 + y * cell
        if "S" in ws: c.line(px, py, px + cell, py)
        if "W" in ws: c.line(px, py, px, py + cell)
        if "N" in ws: c.line(px, py + cell, px + cell, py + cell)
        if "E" in ws: c.line(px + cell, py, px + cell, py + cell)
    if path:
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(3)
        pts = [(x0 + x * cell + cell / 2, y0 + y * cell + cell / 2) for x, y in path]
        for a, b in zip(pts, pts[1:]): c.line(*a, *b)

def sudoku9(seed):
    rnd = random.Random(seed)
    base = [[(3 * (r % 3) + r // 3 + cc) % 9 for cc in range(9)] for r in range(9)]
    digs = list(range(1, 10)); rnd.shuffle(digs)
    def order():
        bands = [0, 1, 2]; rnd.shuffle(bands)
        return [b * 3 + i for b in bands for i in rnd.sample(range(3), 3)]
    rows, cols = order(), order()
    sol = [[digs[base[r][cc]] for cc in cols] for r in rows]
    def cands(g, r, cc):
        return [v for v in range(1, 10) if all(g[r][k] != v for k in range(9)) and all(g[k][cc] != v for k in range(9))
                and all(g[(r // 3) * 3 + i][(cc // 3) * 3 + j] != v for i in range(3) for j in range(3))]
    def count(g, lim=2):
        best = None
        for r in range(9):
            for cc in range(9):
                if g[r][cc] == 0:
                    cs = cands(g, r, cc)
                    if best is None or len(cs) < len(best[2]): best = (r, cc, cs)
        if best is None: return 1
        r, cc, cs = best; n = 0
        for v in cs:
            g[r][cc] = v; n += count(g, lim - n); g[r][cc] = 0
            if n >= lim: break
        return n
    puz = [r[:] for r in sol]; cells = [(r, cc) for r in range(9) for cc in range(9)]; rnd.shuffle(cells)
    for r, cc in cells:
        keep = puz[r][cc]; puz[r][cc] = 0
        if count([x[:] for x in puz]) != 1: puz[r][cc] = keep
        if sum(v == 0 for row in puz for v in row) >= 50: break
    return puz, sol

def wordsearch(words, n, seed, filler="AEIOULNRSTCDMP"):
    rnd = random.Random(seed); g = [[""] * n for _ in range(n)]; pos = {}
    dirs = [(1, 0), (0, 1), (1, 1)]
    for w in sorted(words, key=len, reverse=True):
        for _ in range(800):
            dx, dy = rnd.choice(dirs); x, y = rnd.randrange(n), rnd.randrange(n)
            ex, ey = x + dx * (len(w) - 1), y + dy * (len(w) - 1)
            if ex >= n or ey >= n: continue
            if all(g[y + dy * i][x + dx * i] in ("", w[i]) for i in range(len(w))):
                for i in range(len(w)): g[y + dy * i][x + dx * i] = w[i]
                pos[w] = (x, y, dx, dy); break
        else: raise SystemExit("placement failed " + w)
    for y in range(n):
        for x in range(n):
            if not g[y][x]: g[y][x] = rnd.choice(filler)
    return g, pos
def draw_grid(g, x0, ytop, cell, size=15):
    n = len(g)
    c.setStrokeColorRGB(.8, .8, .8); c.setLineWidth(.6)
    for i in range(n + 1):
        c.line(x0, ytop - i * cell, x0 + n * cell, ytop - i * cell); c.line(x0 + i * cell, ytop, x0 + i * cell, ytop - n * cell)
    for y in range(n):
        for x in range(n): ctext(ytop - y * cell - cell * .72, g[y][x], "DVB", size, NAVY, x=x0 + x * cell + cell / 2)
def pos_text(pos):
    nm = {(1, 0): "across", (0, 1): "down", (1, 1): "diagonal"}
    return "; ".join(f"{w} ({x + 1},{y + 1} {nm[(dx, dy)]})" for w, (x, y, dx, dy) in pos.items()) + "  [col, row]"

def caesar(s, k): return "".join(chr((ord(ch) - 65 + k) % 26 + 65) if ch.isalpha() else ch for ch in s)
