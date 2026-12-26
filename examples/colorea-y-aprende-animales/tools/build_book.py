#!/usr/bin/env python3
"""Builds the interior PDF, cover PDF and answer key data for
"Colorea y aprende español: Animales" (8.5 x 11 in, paperback, black ink / white paper).
Run:  python3 -I tools/build_book.py
All words and accents are typed by code; the AI only drew the pictures."""
import json, random, os, io, re, unicodedata
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/pictures/"
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVS", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))
W, H = 612, 792
random.seed(7)

# ---------- content ----------
# key: (article+word, English, Spanish sentence, English sentence)
A = {
 "perro": ("el perro", "the dog", "El perro está de pie.", "The dog is standing."),
 "gato": ("el gato", "the cat", "El gato está sentado.", "The cat is sitting."),
 "caballo": ("el caballo", "the horse", "El caballo está de pie.", "The horse is standing."),
 "vaca": ("la vaca", "the cow", "La vaca come hierba.", "The cow eats grass."),
 "cerdo": ("el cerdo", "the pig", "El cerdo está en la granja.", "The pig is on the farm."),
 "oveja": ("la oveja", "the sheep", "La oveja está en el campo.", "The sheep is in the field."),
 "gallina": ("la gallina", "the hen", "La gallina tiene plumas.", "The hen has feathers."),
 "pato": ("el pato", "the duck", "El pato nada.", "The duck swims."),
 "conejo": ("el conejo", "the rabbit", "El conejo tiene orejas largas.", "The rabbit has long ears."),
 "gallo": ("el gallo", "the rooster", "El gallo canta al amanecer.", "The rooster crows at dawn."),
 "elefante": ("el elefante", "the elephant", "El elefante camina despacio.", "The elephant walks slowly."),
 "jirafa": ("la jirafa", "the giraffe", "La jirafa come hojas.", "The giraffe eats leaves."),
 "león": ("el león", "the lion", "El león está sentado.", "The lion is sitting."),
 "tigre": ("el tigre", "the tiger", "El tigre es grande.", "The tiger is big."),
 "mono": ("el mono", "the monkey", "El mono trepa.", "The monkey climbs."),
 "cebra": ("la cebra", "the zebra", "La cebra tiene rayas.", "The zebra has stripes."),
 "hipopótamo": ("el hipopótamo", "the hippo", "El hipopótamo nada en el río.", "The hippo swims in the river."),
 "rinoceronte": ("el rinoceronte", "the rhino", "El rinoceronte es fuerte.", "The rhino is strong."),
 "camello": ("el camello", "the camel", "El camello vive en el desierto.", "The camel lives in the desert."),
 "canguro": ("el canguro", "the kangaroo", "El canguro lleva a su bebé.", "The kangaroo carries its baby."),
 "oso": ("el oso", "the bear", "El oso camina por el bosque.", "The bear walks through the forest."),
 "llama": ("la llama", "the llama", "La llama vive en los Andes.", "The llama lives in the Andes."),
 "zorro": ("el zorro", "the fox", "El zorro tiene una cola grande.", "The fox has a big tail."),
 "ciervo": ("el ciervo", "the deer", "El ciervo tiene astas grandes.", "The deer has big antlers."),
 "burro": ("el burro", "the donkey", "El burro tiene orejas largas.", "The donkey has long ears."),
 "cabra": ("la cabra", "the goat", "La cabra sube la montaña.", "The goat climbs the mountain."),
 "pavo": ("el pavo", "the turkey", "El pavo abre la cola.", "The turkey opens its tail."),
 "ardilla": ("la ardilla", "the squirrel", "La ardilla tiene una bellota.", "The squirrel has an acorn."),
 "panda": ("el panda", "the panda", "El panda come bambú.", "The panda eats bamboo."),
 "ratón": ("el ratón", "the mouse", "El ratón está en una rama.", "The mouse is on a branch."),
 "loro": ("el loro", "the parrot", "El loro tiene plumas de colores.", "The parrot has colorful feathers."),
 "búho": ("el búho", "the owl", "El búho tiene ojos muy grandes.", "The owl has very big eyes."),
 "águila": ("el águila", "the eagle", "El águila vuela alto.", "The eagle flies high."),
 "flamenco": ("el flamenco", "the flamingo", "El flamenco es rosado.", "The flamingo is pink."),
 "mariposa": ("la mariposa", "the butterfly", "La mariposa tiene alas de colores.", "The butterfly has colorful wings."),
 "abeja": ("la abeja", "the bee", "La abeja hace miel.", "The bee makes honey."),
 "araña": ("la araña", "the spider", "La araña hace una telaraña.", "The spider makes a web."),
 "caracol": ("el caracol", "the snail", "El caracol camina muy despacio.", "The snail walks very slowly."),
 "rana": ("la rana", "the frog", "La rana está sobre una hoja.", "The frog is on a leaf."),
 "tortuga": ("la tortuga", "the turtle", "La tortuga lleva su casa.", "The turtle carries its house."),
 "pingüino": ("el pingüino", "the penguin", "El pingüino vive en el hielo.", "The penguin lives on the ice."),
 "pez": ("el pez", "the fish", "El pez vive en el agua.", "The fish lives in the water."),
 "delfín": ("el delfín", "the dolphin", "El delfín salta en el mar.", "The dolphin jumps in the sea."),
 "ballena": ("la ballena", "the whale", "La ballena es enorme.", "The whale is huge."),
 "tiburón": ("el tiburón", "the shark", "El tiburón nada rápido.", "The shark swims fast."),
 "pulpo": ("el pulpo", "the octopus", "El pulpo tiene ocho brazos.", "The octopus has eight arms."),
 "cangrejo": ("el cangrejo", "the crab", "El cangrejo camina de lado.", "The crab walks sideways."),
 "foca": ("la foca", "the seal", "La foca descansa en una roca.", "The seal rests on a rock."),
 "cocodrilo": ("el cocodrilo", "the crocodile", "El cocodrilo vive en el río.", "The crocodile lives in the river."),
 "serpiente": ("la serpiente", "the snake", "La serpiente no tiene patas.", "The snake has no legs."),
}
CH = [
 ("La granja", "The farm", ["perro", "gato", "caballo", "vaca", "cerdo", "oveja", "gallina", "pato", "conejo", "gallo"]),
 ("La selva y la sabana", "Jungle and savanna", ["elefante", "jirafa", "león", "tigre", "mono", "cebra", "hipopótamo", "rinoceronte", "camello", "canguro"]),
 ("El bosque y la montaña", "Forest and mountain", ["oso", "llama", "zorro", "ciervo", "burro", "cabra", "pavo", "ardilla", "panda", "ratón"]),
 ("El aire y el jardín", "Sky and garden", ["loro", "búho", "águila", "flamenco", "mariposa", "abeja", "araña", "caracol", "rana", "tortuga"]),
 ("El mar y el río", "Sea and river", ["pingüino", "pez", "delfín", "ballena", "tiburón", "pulpo", "cangrejo", "foca", "cocodrilo", "serpiente"]),
]
assert sum(len(c[2]) for c in CH) == 50 and set(sum([c[2] for c in CH], [])) == set(A)
CLUES5 = {
 "pez": "Vive en el agua y tiene aletas.", "delfín": "Salta sobre las olas. Es muy inteligente.", "ballena": "Es el animal más grande del mar.",
 "tiburón": "Tiene muchos dientes. Nada rápido.", "pulpo": "Tiene ocho brazos.", "cangrejo": "Camina de lado en la playa.",
 "foca": "Juega con una pelota en la nariz.", "pingüino": "Vive en el hielo. No vuela.", "cocodrilo": "Vive en el río. Tiene la boca muy grande.",
 "serpiente": "No tiene patas. Se arrastra por el suelo.",
}
ODD = [  # (four words, odd one, reason)
 (["vaca", "cerdo", "oveja", "delfín"], "delfín", "vive en el mar"),
 (["águila", "loro", "búho", "ballena"], "ballena", "no vuela"),
 (["tiburón", "pulpo", "foca", "gato"], "gato", "no vive en el mar"),
 (["elefante", "jirafa", "león", "pez"], "pez", "vive en el agua"),
 (["mariposa", "abeja", "águila", "vaca"], "vaca", "no vuela"),
 (["perro", "gato", "conejo", "serpiente"], "serpiente", "no tiene patas"),
]

def plain(w):
    w = w.replace("ñ", "\x01").replace("Ñ", "\x01")
    return unicodedata.normalize("NFD", w).encode("ascii", "ignore").decode().upper().replace("\x01", "Ñ")

# ---------- picture helpers ----------
_cache = {}
def line_art(k, scale=2):
    key = (k, scale)
    if key not in _cache:
        im = Image.open(PIC + k + ".jpg").convert("L")
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
        lut = [0 if v < 110 else 255 if v > 205 else int((v - 110) / 95 * 255) for v in range(256)]
        im = im.point(lut)
        _cache[key] = im
    return _cache[key]

_readers = {}
def draw_art(c, k, x, y, w, h, scale=2):
    if (k, scale) not in _readers:
        buf = io.BytesIO(); line_art(k, scale).save(buf, "JPEG", quality=82); buf.seek(0)
        _readers[(k, scale)] = ImageReader(buf)
    c.drawImage(_readers[(k, scale)], x, y, w, h)

def thumb(c, k, x, y, h):  # keeps 3:4 aspect, height h
    draw_art(c, k, x, y, h * 0.75, h, scale=1)

# ---------- text helpers ----------
def ctext(c, s, x, y, font="DV", size=12, color=(0, 0, 0)):
    c.setFont(font, size); c.setFillColorRGB(*color); c.drawCentredString(x, y, s)

def subline(c, sub, y):
    parts = [sub]
    if pdfmetrics.stringWidth(sub, "DV", 11.5) > 540:
        for sep in (".   ", ". ", " · "):
            if sep in sub:
                a, b = sub.split(sep, 1); parts = [a.strip() + ("." if sep.startswith(".") else ""), b.strip()]; break
    for i, t in enumerate(parts):
        ctext(c, t, W / 2, y - i * 15, "DV", 11.5, (.35, .35, .35))

def fit(s, font, size, maxw):
    while pdfmetrics.stringWidth(s, font, size) > maxw and size > 8: size -= 1
    return size

def outline_text(c, s, x, y, size, maxw=540):
    size = fit(s, "DVS", size, maxw)
    c.saveState()
    t = c.beginText(); t.setFont("DVS", size); t.setTextRenderMode(1)
    w = pdfmetrics.stringWidth(s, "DVS", size)
    t.setTextOrigin(x - w / 2, y)
    c.setLineWidth(1.1); c.setStrokeColorRGB(.1, .15, .3); c.setFillColorRGB(1, 1, 1)
    t.textOut(s); c.drawText(t)
    c.restoreState()
    c.setFillColorRGB(0, 0, 0)

LOGO_H = HERE + "/branding/imprint-horizontal.png"
def logo(c, x, y, w):
    im = Image.open(LOGO_H); h = w * im.height / im.width
    c.drawImage(ImageReader(LOGO_H), x - w / 2, y, w, h, mask="auto")
    return h

page_no = [0]
def footer(c, label=""):
    c.setFont("DV", 11); c.setFillColorRGB(.35, .35, .35)
    c.drawCentredString(W / 2, 20, f"{page_no[0]}")
    if label: c.drawString(36, 20, label)
    c.setFillColorRGB(0, 0, 0)

pages = []  # list of callables(c)
def page(fn): pages.append(fn); return fn

# ---------- puzzle generators ----------
DIRS = {"R": (0, 1), "D": (1, 0), "DR": (1, 1), "L": (0, -1), "U": (-1, 0), "DL": (1, -1), "UR": (-1, 1), "UL": (-1, -1)}
def _dup_words(g, words, n):
    D8 = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for w in words:
        cnt = 0
        for r in range(n):
            for c0 in range(n):
                for dr, dc in D8:
                    er, ec = r + dr * (len(w) - 1), c0 + dc * (len(w) - 1)
                    if 0 <= er < n and 0 <= ec < n and all(g[r + dr * i][c0 + dc * i] == w[i] for i in range(len(w))): cnt += 1
        if cnt > (2 if w == w[::-1] else 1): return True
    return False

def wordsearch(words, n, dirs, seed):
    rnd = random.Random(seed)
    for attempt in range(500):
        g = [[""] * n for _ in range(n)]; place = {}; ok = True
        for w in sorted(words, key=len, reverse=True):
            done = False
            for _ in range(300):
                d = rnd.choice(dirs); dr, dc = DIRS[d]
                r = rnd.randrange(n); cc = rnd.randrange(n)
                er, ec = r + dr * (len(w) - 1), cc + dc * (len(w) - 1)
                if not (0 <= er < n and 0 <= ec < n): continue
                cells = [(r + dr * i, cc + dc * i) for i in range(len(w))]
                if all(g[a][b] in ("", w[i]) for i, (a, b) in enumerate(cells)):
                    for i, (a, b) in enumerate(cells): g[a][b] = w[i]
                    place[w] = cells; done = True; break
            if not done: ok = False; break
        if ok:
            fill = "AAAEEEIIOOUULNRSTCDMPB"
            for r in range(n):
                for cc in range(n):
                    if not g[r][cc]: g[r][cc] = rnd.choice(fill)
            if _dup_words(g, words, n): continue
            return g, place
    raise RuntimeError("wordsearch failed")

def crossword(words, seed):
    best = None
    for t in range(1500):
        rnd = random.Random(seed * 100000 + t)
        ws = words[:]; rnd.shuffle(ws)
        ws.sort(key=lambda w: -len(w) if rnd.random() < .6 else 0)
        grid = {}; placed = []
        def fits(w, r, c, horiz):
            dr, dc = (0, 1) if horiz else (1, 0)
            if (r - dr, c - dc) in grid or (r + dr * len(w), c + dc * len(w)) in grid: return -1
            cross = 0
            for i, ch in enumerate(w):
                p = (r + dr * i, c + dc * i)
                if p in grid:
                    if grid[p] != ch: return -1
                    cross += 1
                else:
                    n1 = (p[0] + dc, p[1] + dr); n2 = (p[0] - dc, p[1] - dr)
                    if n1 in grid or n2 in grid: return -1
            return cross
        w0 = ws[0];
        for i, ch in enumerate(w0): grid[(0, i)] = ch
        placed.append((w0, 0, 0, True))
        for w in ws[1:]:
            cands = []
            for (pr, pc), pch in list(grid.items()):
                for i, ch in enumerate(w):
                    if ch != pch: continue
                    for horiz in (True, False):
                        r, c = (pr, pc - i) if horiz else (pr - i, pc)
                        # must be perpendicular to the word currently on that cell
                        s = fits(w, r, c, horiz)
                        if s >= 1: cands.append((s, r, c, horiz))
            if cands:
                cands.sort(key=lambda x: -x[0] + rnd.random())
                s, r, c, horiz = cands[0]
                dr, dc = (0, 1) if horiz else (1, 0)
                for i, ch in enumerate(w): grid[(r + dr * i, c + dc * i)] = ch
                placed.append((w, r, c, horiz))
        rs = [p[0] for p in grid]; cs = [p[1] for p in grid]
        h = max(rs) - min(rs) + 1; wd = max(cs) - min(cs) + 1
        runs = set()
        for (r, c), ch in grid.items():
            if (r, c - 1) not in grid:
                w = ""; cc = c
                while (r, cc) in grid: w += grid[(r, cc)]; cc += 1
                if len(w) > 1: runs.add(w)
            if (r - 1, c) not in grid:
                w = ""; rr = r
                while (rr, c) in grid: w += grid[(rr, c)]; rr += 1
                if len(w) > 1: runs.add(w)
        if runs != {p[0] for p in placed}: continue
        score = (len(placed), -(max(h, wd)), -(h * wd))
        if wd <= 13 and h <= 13 and (best is None or score > best[0]): best = (score, dict(grid), list(placed))
    score, grid, placed = best
    r0 = min(p[0] for p in grid); c0 = min(p[1] for p in grid)
    grid = {(r - r0, c - c0): ch for (r, c), ch in grid.items()}
    placed = [(w, r - r0, c - c0, h) for (w, r, c, h) in placed]
    return grid, placed

def number_crossword(grid, placed):
    starts = {}; num = 0
    for r in range(0, 30):
        for c in range(0, 30):
            if (r, c) not in grid: continue
            hs = any(p[0] and (p[1], p[2], p[3]) == (r, c, True) for p in placed)
            ds = any((p[1], p[2], p[3]) == (r, c, False) for p in placed)
            if hs or ds:
                num += 1; starts[(r, c)] = num
    out = []
    for w, r, c, horiz in placed: out.append((starts[(r, c)], w, r, c, horiz))
    return sorted(out, key=lambda x: (not x[4], x[0])), starts

# ---------- build pages ----------
ANS = []  # answer key items filled while building
TRACK = []

def title_page(c):
    c.setFillColorRGB(.97, .95, .9); c.rect(0, 0, W, H, stroke=0, fill=1)
    ctext(c, "Colorea y aprende español", W / 2, 600, "DVS", 34, (.1, .15, .3))
    ctext(c, "Animales", W / 2, 540, "DVS", 56, (0, .55, .55))
    ctext(c, "Color and Learn Spanish: Animals", W / 2, 495, "DV", 18, (.25, .25, .25))
    for i, k in enumerate(["elefante", "loro", "tortuga"]):
        draw_art(c, k, 70 + i * 165, 250, 150, 200, scale=1)
    ctext(c, "50 dibujos para colorear · sopas de letras · crucigramas fáciles · retos de palabras", W / 2, 200, "DV", 12, (.2, .2, .2))
    ctext(c, "Dibujos grandes · Español fácil · Para adultos", W / 2, 178, "DVB", 14, (.1, .15, .3))
    logo(c, W / 2, 55, 270)
    c.setFillColorRGB(0, 0, 0)

def copyright_page(c):
    y = 640
    for line in ["Colorea y aprende español: Animales", "Color and Learn Spanish: Animals", "",
                 "Published by RAMP Linguistic Society Publishing", "© 2026 RAMP Linguistic Society LLC. All rights reserved.", "West Palm Beach, Florida, USA",
                 "info@ramplinguistic.com", "",
                 "No part of this book may be reproduced without written permission, except for",
                 "personal use by the original purchaser (coloring and practice).", "",
                 "Illustrations created with the help of AI tools and edited by RAMP Linguistic Society.",
                 "Words, puzzles and layout by RAMP Linguistic Society.", "",
                 "First edition, 2026."]:
        ctext(c, line, W / 2, y, "DVB" if y == 640 else "DV", 12 if line else 12); y -= 22
    footer(c)

def howto_page(c):
    ctext(c, "Cómo usar este libro", W / 2, 720, "DVS", 30, (.1, .15, .3))
    ctext(c, "How to use this book", W / 2, 695, "DV", 14, (.3, .3, .3))
    steps = [("1. Colorea", "Color the picture. Colored pencils or crayons work best.", "Usa lápices de colores o crayones."),
             ("2. Dilo en voz alta", "Say the word and the sentence out loud, 3 times.", "Di la palabra y la oración en voz alta, 3 veces."),
             ("3. Escribe", "Cover the word and write it from memory on the line.", "Tapa la palabra y escríbela."),
             ("4. Juega", "Do the puzzles at the end of each chapter.", "Haz los juegos al final de cada capítulo.")]
    y = 640
    for t, en, es in steps:
        c.setFont("DVB", 20); c.setFillColorRGB(0, .5, .5); c.drawString(70, y, t)
        c.setFont("DV", 14); c.setFillColorRGB(0, 0, 0); c.drawString(90, y - 24, es)
        c.setFont("DV", 12); c.setFillColorRGB(.35, .35, .35); c.drawString(90, y - 44, en); y -= 78
    c.setFillColorRGB(0, 0, 0)
    c.setFont("DV", 12)
    tips = ["Los pasatiempos empiezan fáciles y se vuelven un poco más difíciles. Tómate tu tiempo y disfruta.",
            "The puzzles start easy and get a little harder. Take your time and enjoy.",
            "En las sopas de letras y los crucigramas no usamos acentos; la Ñ sí se usa.",
            "We leave out accents in the word searches and crosswords; Ñ is used.",
            "Recomendamos lápices de colores o crayones: las páginas se imprimen por ambos lados y los marcadores pueden traspasar el papel.",
            "We recommend colored pencils or crayons: pages are printed on both sides, and markers can show through.",
            "Las respuestas están al final del libro."]
    y = 318
    def wrap(t, maxw=480):
        out, cur = [], ""
        for wd in t.split():
            if pdfmetrics.stringWidth((cur + " " + wd).strip(), "DV", 11.5) > maxw: out.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        return out + [cur]
    for i, t in enumerate(tips):
        c.setFillColorRGB(*(.35, .35, .35) if i % 2 else (0, 0, 0)); c.setFont("DV", 11.5)
        for ln in wrap(t): c.drawString(70, y, ln); y -= 16
        y -= 5
    c.setFillColorRGB(0, 0, 0)
    footer(c)

def divider_page(ci):
    name, en, ks = CH[ci]
    def f(c):
        ctext(c, f"Capítulo {ci + 1}", W / 2, 735, "DV", 16, (.4, .4, .4))
        ctext(c, name, W / 2, 695, "DVS", fit(name, "DVS", 36, 520), (.1, .15, .3))
        ctext(c, en, W / 2, 668, "DV", 14, (.35, .35, .35))
        ctext(c, "Palabras de este capítulo", W / 2, 630, "DVB", 13, (0, .5, .5))
        for i, k in enumerate(ks):
            col, row = i % 2, i // 2
            x = 70 + col * 260; y = 580 - row * 108
            thumb(c, k, x, y - 70, 92)
            c.setFont("DVB", 17); c.setFillColorRGB(0, 0, 0); c.drawString(x + 78, y - 20, A[k][0])
            c.setFont("DV", 12); c.setFillColorRGB(.35, .35, .35); c.drawString(x + 78, y - 40, A[k][1])
        c.setFillColorRGB(0, 0, 0); footer(c)
    return f

def color_page(ci, k):
    def f(c):
        art, en, ses, sen = A[k]
        outline_text(c, art, W / 2, 738, 52)
        ctext(c, en, W / 2, 712, "DV", 13, (.4, .4, .4))
        draw_art(c, k, 87, 108, 438, 584)
        ctext(c, ses, W / 2, 80, "DVB", fit(ses, "DVB", 18, 540), (0, 0, 0))
        ctext(c, sen, W / 2, 56, "DV", 13, (.35, .35, .35))
        c.setFont("DV", 11); c.setFillColorRGB(.5, .5, .5); c.drawString(36, 20, CH[ci][0]); c.setFillColorRGB(0, 0, 0)
        c.drawCentredString(W / 2, 20, str(page_no[0]))
        TRACK.append(k)
    return f

def draw_ws(c, g, place, x0, ytop, cell, hilite=False, font=20):
    n = len(g)
    for r in range(n):
        for cc in range(n):
            x = x0 + cc * cell; y = ytop - (r + 1) * cell
            c.setStrokeColorRGB(.75, .75, .75); c.setLineWidth(.5); c.rect(x, y, cell, cell, stroke=1, fill=0)
    if hilite:
        c.setFillColorRGB(.8, .93, .93)
        for w, cells in place.items():
            for (r, cc) in cells: c.rect(x0 + cc * cell, ytop - (r + 1) * cell, cell, cell, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); c.setFont("DVB" if hilite else "DV", font)
    for r in range(n):
        for cc in range(n):
            c.drawCentredString(x0 + cc * cell + cell / 2, ytop - (r + 1) * cell + cell * 0.27, g[r][cc])

WS_CFG = [(10, ["R", "D"]), (12, ["R", "D", "DR"]), (12, ["R", "D", "DR", "L"]), (12, ["R", "D", "DR", "L", "U"]), (13, list(DIRS))]
WS_TITLE = ["→ y ↓", "→ ↓ y ↘", "→ ↓ ↘ y ←", "→ ↓ ↘ ← y ↑", "todas las direcciones"]

def wordsearch_page(ci):
    ks = CH[ci][2]; n, dirs = WS_CFG[ci]
    words = [plain(k) for k in ks]
    g, place = wordsearch(words, n, dirs, ci + 11)
    ANS.append(("ws", ci, g, place))
    def f(c):
        ctext(c, f"Sopa de letras · Capítulo {ci + 1}", W / 2, 745, "DVS", 24, (.1, .15, .3))
        ctext(c, f"Busca las palabras. Direcciones: {WS_TITLE[ci]}.   Find the words.", W / 2, 722, "DV", 12, (.35, .35, .35))
        cell = min(36, 500 / n); x0 = (W - cell * n) / 2
        draw_ws(c, g, place, x0, 700, cell, font=int(cell * 0.6))
        y = 700 - cell * n - 28
        c.setFont("DVB", 13); c.setFillColorRGB(0, .5, .5); c.drawString(54, y, "Palabras"); y -= 20
        for i, k in enumerate(ks):
            col, row = i % 2, i // 2
            c.setFont("DVB", 15); c.setFillColorRGB(0, 0, 0)
            c.drawString(54 + col * 270, y - row * 26, "☐ " if False else "")
            c.rect(54 + col * 270, y - row * 26 - 2, 11, 11, stroke=1, fill=0)
            c.drawString(74 + col * 270, y - row * 26, plain(k))
            c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4)
            c.drawString(74 + col * 270 + pdfmetrics.stringWidth(plain(k), "DVB", 15) + 10, y - row * 26, A[k][1])
        c.setFillColorRGB(0, 0, 0); footer(c, CH[ci][0])
    return f

CWMODE = ["picture+english", "picture+english", "picture only", "english only", "spanish clue"]

def crossword_page(ci):
    ks = CH[ci][2]; words = {plain(k): k for k in ks}
    grid, placed = crossword(list(words), ci + 3)
    ordered, starts = number_crossword(grid, placed)
    ANS.append(("cw", ci, grid, ordered, starts))
    rows = max(p[0] for p in grid) + 1; cols = max(p[1] for p in grid) + 1
    def f(c):
        ctext(c, f"Crucigrama · Capítulo {ci + 1}", W / 2, 745, "DVS", 24, (.1, .15, .3))
        sub = {"picture+english": "Mira el dibujo y escribe la palabra en español.   Look at the picture; write the Spanish word.",
               "picture only": "Mira el dibujo y escribe la palabra en español.",
               "english only": "Lee la palabra en inglés y escribe la palabra en español.   English clue, Spanish answer.",
               "spanish clue": "Lee la pista en español. ¡Tú puedes!"}[CWMODE[ci]]
        subline(c, sub, 722)
        cell = min(32, 500 / max(rows, cols)); gw = cols * cell; x0 = (W - gw) / 2; ytop = 705
        for (r, cc), ch in grid.items():
            x = x0 + cc * cell; y = ytop - (r + 1) * cell
            c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(1); c.rect(x, y, cell, cell, stroke=1, fill=0)
            if (r, cc) in starts:
                c.setFont("DVB", 11); c.drawString(x + 2, y + cell - 9, str(starts[(r, cc)]))
        ytop2 = ytop - rows * cell - 24
        # clues in two columns
        n = len(ordered); per = (n + 1) // 2
        rowh = min(78, (ytop2 - 40) / per)
        for i, (num, w, r, cc, horiz) in enumerate(ordered):
            col, row = i // per, i % per
            x = 50 + col * 280; y = ytop2 - row * rowh
            c.setFont("DVB", 14); c.setFillColorRGB(0, 0, 0)
            c.drawString(x, y - 14, f"{num}{'→' if horiz else '↓'}")
            k = words[w]
            tx = x + 40
            if CWMODE[ci] in ("picture+english", "picture only"):
                th = min(rowh - 6, 62); thumb(c, k, tx, y - th, th); tx += th * .75 + 8
            if CWMODE[ci] == "spanish clue":
                c.setFont("DV", 11); c.setFillColorRGB(.15, .15, .15)
                words_ = CLUES5[k].split(); line = ""; yy = y - 12
                for wd in words_:
                    if pdfmetrics.stringWidth(line + " " + wd, "DV", 11) > 200: c.drawString(tx, yy, line.strip()); yy -= 13; line = wd
                    else: line += " " + wd
                c.drawString(tx, yy, line.strip()); yy -= 14
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(tx, yy, f"({len(w)} letras)")
            elif CWMODE[ci] == "picture only":
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(tx, y - 20, f"({len(w)} letras)")
            else:
                c.setFont("DVB", 13); c.setFillColorRGB(.1, .15, .3); c.drawString(tx, y - 14, A[k][1])
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(tx, y - 30, f"({len(w)} letras)")
        c.setFillColorRGB(0, 0, 0); footer(c, CH[ci][0])
    return f

def scramble(w, rnd):
    for _ in range(50):
        l = list(w); rnd.shuffle(l)
        if "".join(l) != w: return "".join(l)
    return w[::-1]

BRAIN_TITLES = ["Letras desordenadas", "¿Qué animal es?", "Letras que faltan", "Reto de memoria", "¿Cuál no pertenece?"]

def brain_page(ci):
    ks = CH[ci][2]; rnd = random.Random(ci + 40)
    title = BRAIN_TITLES[ci]
    def head(c, sub):
        ctext(c, f"{title} · Capítulo {ci + 1}", W / 2, 745, "DVS", 24, (.1, .15, .3))
        subline(c, sub, 722)
    if ci == 0:
        pick = ks[:8]; items = [(k, scramble(plain(k), rnd)) for k in pick]
        ANS.append(("txt", ci, title, [f"{i+1}. {plain(k)}" for i, (k, s) in enumerate(items)]))
        def f(c):
            head(c, "Ordena las letras y escribe la palabra. Mira el dibujo.   Unscramble the letters; use the picture.")
            for i, (k, s) in enumerate(items):
                col, row = i % 2, i // 2; x = 50 + col * 280; y = 690 - row * 160
                thumb(c, k, x, y - 120, 120)
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 20); c.drawString(x + 100, y - 40, " ".join(s))
                c.setLineWidth(1); c.line(x + 100, y - 90, x + 250, y - 90)
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(x + 100, y - 103, A[k][1]); c.setFillColorRGB(0, 0, 0)
            footer(c, CH[ci][0])
    elif ci == 1:
        pick = ks[:8]; order = pick[:]; rnd.shuffle(order)
        letters = "ABCDEFGH"
        ANS.append(("txt", ci, title, [f"{i+1}. {A[k][0]} = {letters[order.index(k)]}" for i, k in enumerate(pick)]))
        def f(c):
            head(c, "Escribe la letra del dibujo junto a cada palabra.   Write the picture's letter next to each word.")
            for i, k in enumerate(order):
                col, row = i % 4, i // 4; x = 52 + col * 130; y = 700 - row * 190
                thumb(c, k, x, y - 150, 150)
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 20); c.drawCentredString(x + 56, y - 172, letters[i])
            for i, k in enumerate(pick):
                col, row = i % 2, i // 2; x = 70 + col * 270; y = 280 - row * 52
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 18); c.drawString(x, y, f"{i+1}. {A[k][0]}")
                c.setLineWidth(1); c.rect(x + 200, y - 6, 28, 28, stroke=1, fill=0)
            footer(c, CH[ci][0])
    elif ci == 2:
        pick = ks[:8]; items = []
        for k in pick:
            w = plain(k); idx = sorted(rnd.sample(range(1, len(w)), 2)); items.append((k, w, idx))
        ANS.append(("txt", ci, title, [f"{i+1}. {w}" for i, (k, w, idx) in enumerate(items)]))
        def f(c):
            head(c, "Escribe las letras que faltan. Mira el dibujo.   Fill in the missing letters.")
            for i, (k, w, idx) in enumerate(items):
                col, row = i % 2, i // 2; x = 50 + col * 280; y = 690 - row * 160
                thumb(c, k, x, y - 120, 120)
                shown = " ".join("_" if j in idx else ch for j, ch in enumerate(w))
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", fit(shown, "DVB", 20, 170)); c.drawString(x + 100, y - 60, shown)
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(x + 100, y - 85, A[k][1]); c.setFillColorRGB(0, 0, 0)
            footer(c, CH[ci][0])
    elif ci == 3:
        pick = ks[:8]
        ANS.append(("txt", ci, title, [", ".join(A[k][0] for k in pick)]))
        def study(c):
            head(c, "Mira estos animales durante 1 minuto. Luego da la vuelta a la página.   Study for 1 minute, then turn the page.")
            for i, k in enumerate(pick):
                col, row = i % 4, i // 4; x = 52 + col * 130; y = 700 - row * 215
                thumb(c, k, x, y - 150, 150)
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 12); c.drawCentredString(x + 56, y - 168, A[k][0])
            ctext(c, "👉 Da la vuelta · Turn the page", W / 2, 140, "DV", 12, (.3, .3, .3)) if False else ctext(c, "Da la vuelta a la página · Turn the page", W / 2, 140, "DVB", 13, (0, .5, .5))
            footer(c, CH[ci][0])
        def recall(c):
            ctext(c, "¿Qué recuerdas? · What do you remember?", W / 2, 745, "DVS", fit("¿Qué recuerdas? · What do you remember?", "DVS", 24, 520), (.1, .15, .3))
            ctext(c, "Escribe los animales que viste. Hay 8.   Write the animals you saw. There are 8.", W / 2, 722, "DV", 12, (.35, .35, .35))
            for i in range(8):
                y = 660 - i * 60
                c.setFont("DVB", 18); c.drawString(70, y, f"{i+1}."); c.setLineWidth(1); c.line(100, y - 4, 520, y - 4)
            ctext(c, "¡Bien hecho! Cuenta cuántos recordaste.  Count how many you remembered: ____ / 8", W / 2, 140, "DV", 12, (.2, .2, .2))
            footer(c, CH[ci][0])
        return [("study", study), ("recall", recall)]
    else:
        ANS.append(("txt", ci, title, [f"{i+1}. {A[o][0]} ({why})" for i, (ws, o, why) in enumerate(ODD)]))
        def f(c):
            head(c, "Encierra en un círculo la palabra que no pertenece.   Circle the one that doesn't belong.")
            for i, (ws, o, why) in enumerate(ODD):
                y = 680 - i * 92
                c.setFont("DVB", 15); c.setFillColorRGB(0, .5, .5); c.drawString(54, y, f"{i+1}.")
                c.setFillColorRGB(0, 0, 0);
                for j, w in enumerate(ws):
                    x = 90 + j * 118
                    c.setFont("DV", 14); c.drawString(x, y, A[w][0])
                    thumb(c, w, x, y - 66, 58)
            footer(c, CH[ci][0])
    return [("one", f)]

def build_pages():
    out = []  # (kind, fn)
    out += [("one", title_page), ("one", copyright_page), ("one", howto_page)]
    for ci in range(5):
        out.append(("one", divider_page(ci)))
        for k in CH[ci][2]: out.append(("one", color_page(ci, k)))
        out.append(("one", wordsearch_page(ci))); out.append(("one", crossword_page(ci)))
        out += brain_page(ci)
    return out

def answer_pages():
    res = []
    items = [a for a in ANS]
    ws = [a for a in items if a[0] == "ws"]; cw = [a for a in items if a[0] == "cw"]; tx = [a for a in items if a[0] == "txt"]
    for ci in range(5):
        def f(c, ci=ci):
            ctext(c, f"Respuestas · Capítulo {ci + 1}", W / 2, 745, "DVS", 22, (.1, .15, .3))
            a = ws[ci]; g, place = a[2], a[3]; n = len(g); cell = 19
            ctext(c, "Sopa de letras", 160, 715, "DVB", 11, (0, .5, .5)); draw_ws(c, g, place, 160 - cell * n / 2, 705, cell, hilite=True, font=11)
            b = cw[ci]; grid, ordered, starts = b[2], b[3], b[4]
            rows = max(p[0] for p in grid) + 1; cols = max(p[1] for p in grid) + 1; cell2 = min(20, 270 / max(rows, cols))
            ctext(c, "Crucigrama", 450, 715, "DVB", 11, (0, .5, .5))
            x0 = 450 - cols * cell2 / 2
            for (r, cc), ch in grid.items():
                x = x0 + cc * cell2; y = 705 - (r + 1) * cell2
                c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(.7); c.rect(x, y, cell2, cell2, stroke=1, fill=0)
                c.setFont("DVB", max(11, cell2 * .6)); c.drawCentredString(x + cell2 / 2, y + cell2 * .25, ch)
            t = tx[ci]
            ctext(c, t[2], W / 2, 400, "DVB", 12, (0, .5, .5))
            y = 378; c.setFont("DV", 11); c.setFillColorRGB(0, 0, 0)
            for line in t[3]:
                c.drawString(70, y, line[:95]); y -= 17
            c.setFont("DV", 11); c.setFillColorRGB(.3, .3, .3)
            footer(c, "Respuestas")
        res.append(("one", f))
    return res

def tracker_page(c):
    ctext(c, "Mi registro de animales", W / 2, 745, "DVS", 26, (.1, .15, .3))
    ctext(c, "Marca cada animal cuando lo colorees.   Check each animal when you color it.", W / 2, 722, "DV", 12, (.35, .35, .35))
    allk = sum([c_[2] for c_ in CH], [])
    for i, k in enumerate(allk):
        col, row = i % 2, i // 2; x = 70 + col * 260; y = 690 - row * 25.5
        c.rect(x, y - 3, 12, 12, stroke=1, fill=0)
        c.setFont("DV", 12); c.drawString(x + 20, y, f"{A[k][0]}"); c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4)
        c.drawString(x + 20 + pdfmetrics.stringWidth(A[k][0], "DV", 12) + 8, y, A[k][1]); c.setFillColorRGB(0, 0, 0)
    footer(c)

def thanks_page(c):
    ctext(c, "¡Gracias!", W / 2, 640, "DVS", 40, (.1, .15, .3))
    ctext(c, "Thank you for choosing this book.", W / 2, 600, "DV", 14, (.3, .3, .3))
    lines = ["¿Tienes ideas para el próximo volumen? Escríbenos:", "Ideas for the next volume? Email us:", "info@ramplinguistic.com", "",
             "RAMP Linguistic Society"]
    y = 520
    for l in lines:
        ctext(c, l, W / 2, y, "DVB" if "@" in l or l.startswith("RAMP") else "DV", 12); y -= 24
    footer(c)

def notes_page(c):
    ctext(c, "Mis palabras favoritas · My favorite words", W / 2, 745, "DVS", 22, (.1, .15, .3))
    for i in range(18):
        y = 700 - i * 36; c.setLineWidth(.6); c.setStrokeColorRGB(.6, .6, .6); c.line(60, y, 552, y)
    c.setStrokeColorRGB(0, 0, 0); footer(c)

def main():
    seq = build_pages()
    # parity: memory 'study' must be on a right-hand (odd) page; insert a notes page before it if needed
    final = []
    for kind, fn in seq:
        if kind == "study" and (len(final) + 1) % 2 == 0:
            final.append(("one", notes_page))
        final.append((kind, fn))
    final += answer_pages() if True else []
    final += [("one", tracker_page), ("one", thanks_page)]
    if len(final) % 2: final.append(("one", notes_page))
    # answers need ANS filled: ANS is populated during build_pages (before drawing), so OK
    buf_path = HERE + "/interior.pdf"
    c = canvas.Canvas(buf_path, pagesize=(W, H))
    c.setTitle("Colorea y aprende español: Animales"); c.setAuthor("RAMP Linguistic Society")
    page_no[0] = 0
    for idx, (kind, fn) in enumerate(final):
        page_no[0] = idx + 1
        fn(c); c.showPage()
    c.save()
    json.dump({"pages": len(final)}, open(HERE + "/pages.json", "w"))
    print("interior pages:", len(final))
    build_cover(len(final))

def halo(c, s, x, y, font, size, col, haloc=(1, 1, 1), w=3):
    c.saveState(); t = c.beginText(); t.setFont(font, size); t.setTextRenderMode(1)
    t.setTextOrigin(x - pdfmetrics.stringWidth(s, font, size) / 2, y)
    c.setLineWidth(w); c.setStrokeColorRGB(*haloc); c.setFillColorRGB(*haloc); t.textOut(s); c.drawText(t); c.restoreState()
    ctext(c, s, x, y, font, size, col)

def brand_text(c, x, y, size=7, color=(0.96, 0.93, 0.86), font="DV"):
    """Draws RAMP LINGUISTIC SOCIETY PUBLISHING with the A in RAMP always teal (#00C4C4)."""
    from reportlab.pdfbase import pdfmetrics
    parts = [("R", color), ("A", (0, .769, .769)), ("MP LINGUISTIC SOCIETY PUBLISHING", color)]
    c.setFont(font, size)
    for t, col in parts:
        c.setFillColorRGB(*col); c.drawString(x, y, t); x += pdfmetrics.stringWidth(t, font, size)


def build_cover(n_pages, paper_per_page=0.002252):
    spine = n_pages * paper_per_page * 72; bleed = 9
    total_w = 2 * 612 + spine + 2 * bleed; total_h = 792 + 2 * bleed
    c = canvas.Canvas(HERE + "/cover.pdf", pagesize=(total_w, total_h))
    c.setTitle("Cover: Colorea y aprende español: Animales")
    navy = (.04, .08, .18); gold = (.86, .72, .34); cream = (.96, .93, .86)
    backX = bleed; spineX = backX + 612; frontX = spineX + spine
    # back + spine: deep navy
    c.setFillColorRGB(*navy); c.rect(0, 0, spineX + spine, total_h, stroke=0, fill=1)
    # front art (full bleed on top/right/bottom)
    im = Image.open(PIC + "cover.jpg").convert("RGB"); buf = io.BytesIO(); im.save(buf, "JPEG", quality=92); buf.seek(0)
    fw = 612 + bleed; fh = fw / 0.75
    c.drawImage(ImageReader(buf), frontX, (total_h - fh) / 2, fw, fh)
    cx = frontX + 306
    ctext(c, "COLOREA Y APRENDE", cx, 750, "DVS", 32, gold)
    ctext(c, "ESPAÑOL", cx, 688, "DVS", 52, cream)
    c.setStrokeColorRGB(*gold); c.setLineWidth(1); c.line(cx - 150, 677, cx + 150, 677)
    ctext(c, "A N I M A L E S", cx, 654, "DVB", 22, gold)
    ctext(c, "Color and Learn Spanish: Animals", cx, 636, "DV", 12, cream)
    # bottom banner
    c.setFillColorRGB(*navy); c.setStrokeColorRGB(*gold); c.setLineWidth(1.2)
    c.roundRect(frontX + 56, 46, 500, 48, 8, stroke=1, fill=1)
    ctext(c, "50 dibujos para colorear · Sopas de letras · Crucigramas", cx, 76, "DVB", 12.5, cream)
    ctext(c, "Dibujos grandes · Español fácil · Para adultos", cx, 58, "DV", 11, gold)
    # spine (reads top to bottom, allowed over 79 pages)
    if False:  # spine text is under 11 pt at this thickness; left blank on purpose
        c.saveState(); c.translate(spineX + spine / 2 - 4, total_h - 40); c.rotate(-90)
        c.setFillColorRGB(*gold); c.setFont("DVB", min(11, spine * .62)); c.drawString(0, 0, "Colorea y aprende español: Animales")
        brand_text(c, 350, 0, 7, cream); c.restoreState()
    # back cover text
    bx = backX + 306
    ctext(c, "Colorea. Aprende. Juega.", bx, 690, "DVS", 28, gold)
    ctext(c, "Color. Learn. Play.", bx, 668, "DV", 13, cream)
    items = [("50 dibujos de animales para colorear", "50 detailed animal pictures to color"),
             ("Palabras y oraciones sencillas en español, con inglés", "Simple Spanish words and sentences, with English"),
             ("5 sopas de letras y 5 crucigramas", "5 word searches and 5 crosswords that grow in difficulty"),
             ("Pasatiempos: letras desordenadas, memoria y más", "Puzzles: unscramble, memory and more"),
             ("Dibujos grandes: ideales para lápices y crayones", "Large pictures, best with colored pencils or crayons")]
    y = 620
    for es, en in items:
        c.setFillColorRGB(*gold); c.circle(backX + 60, y + 4, 3.5, stroke=0, fill=1)
        c.setFillColorRGB(*cream); c.setFont("DVB", fit(es, "DVB", 13, 440)); c.drawString(backX + 74, y, es)
        c.setFont("DV", 11); c.setFillColorRGB(.7, .75, .85); c.drawString(backX + 74, y - 15, en); y -= 48
    ctext(c, "Un pasatiempo relajante para quienes quieren practicar español a su ritmo.", bx, 372, "DV", 11.5, cream)
    ctext(c, "A relaxing hobby for anyone who wants to practice Spanish at their own pace.", bx, 354, "DV", 11, (.7, .75, .85))
    for i, k in enumerate(["elefante", "mariposa", "gato", "ballena", "loro"]):
        c.setFillColorRGB(*gold); c.rect(backX + 50 + i * 106 - 2, 198, 96 * .75 + 4, 100, stroke=0, fill=1)
        draw_art(c, k, backX + 50 + i * 106, 200, 96 * .75, 96, scale=1)
    # imprint plate (the logo has dark lettering, so it sits on a cream plate)
    c.setFillColorRGB(*cream); c.roundRect(backX + 40, 36, 300, 78, 8, stroke=0, fill=1)
    logo(c, backX + 40 + 150, 36 + (78 - 280 * 914 / 3200) / 2, 280)
    c.setFillColor((1, 1, 1)); c.rect(backX + 612 - 36 - 144, 36, 144, 86, stroke=0, fill=1)  # barcode area (KDP places the barcode here)
    c.save()
    json.dump({"pages": n_pages, "spine_in": round(spine / 72, 4), "cover_in": [round(total_w / 72, 4), round(total_h / 72, 4)],
               "cover_px_300dpi": [round(total_w / 72 * 300), round(total_h / 72 * 300)]}, open(HERE + "/cover-specs.json", "w"))
    print("cover:", round(total_w / 72, 3), "x", round(total_h / 72, 3), "in; spine", round(spine / 72, 4), "in")

if __name__ == "__main__":
    main()
