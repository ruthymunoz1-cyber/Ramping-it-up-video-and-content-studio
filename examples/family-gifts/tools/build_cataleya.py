#!/usr/bin/env python3
"""Cataleya's personalized bilingual adventure booklet (US Letter, double-sided, Castilian + Dominican Spanish).
One theme per page. Spanish first, English beneath."""
import os, random, sys
from collections import deque
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/cataleya/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"
OUT = HERE + "/cataleya/cataleya-booklet.pdf"
NAME = "Cataleya"
FROM = "Lita"

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold"), ("DVS", "DejaVuSerif-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
PINK = (.93, .32, .62); NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GOLD = (.96, .73, .13); CORAL = (1, .42, .35)
GRAY = (.4, .4, .4); PURPLE = (.5, .3, .75); GREEN = (.2, .65, .35)

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle(f"Las aventuras de {NAME} / {NAME}'s Adventures")
c.setAuthor("RAMP Linguistic Society Publishing")
pg = [0]

def col(rgb): c.setFillColorRGB(*rgb)
def ctext(y, s, font="DV", size=12, rgb=(0, 0, 0), x=W / 2):
    c.setFont(font, size); col(rgb); c.drawCentredString(x, y, s)
def text(x, y, s, font="DV", size=12, rgb=(0, 0, 0)):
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
    lead = lead or size * 1.35
    for ln in wrap(s, font, size, width):
        c.setFont(font, size); col(rgb)
        (c.drawCentredString(W / 2, y, ln) if center else c.drawString(x, y, ln)); y -= lead
    return y
def new():
    if pg[0]: c.showPage()
    pg[0] += 1
def number():
    c.setFont("DV", 9); col(GRAY); c.drawCentredString(W / 2, 24, str(pg[0]))
def tag(label, rgb):
    c.setFillColorRGB(*rgb); c.roundRect(48, H - 62, 120, 24, 12, fill=1, stroke=0)
    ctext(H - 54, label, "DVB", 11, (1, 1, 1), x=108)
def header(tg, rgb, es, en, es_size=30):
    tag(tg, rgb)
    ctext(H - 110, es, "DVB", es_size, NAVY)
    ctext(H - 134, en, "DV", 15, GRAY)
    return H - 160
def instr(y, es, en):
    y = para(66, y, es, "DVB", 15, 480, rgb=NAVY, center=True)
    y = para(66, y - 1, en, "DV", 12, 480, rgb=GRAY, center=True)
    return y - 8
def picture(name):
    return ImageReader(PIC + name + ".jpg")
def simple_logo(x, y, w):
    im = Image.open(LOGO); h = w * im.height / im.width
    c.drawImage(ImageReader(LOGO), x - w / 2, y, w, h, mask="auto"); return h

# ------------------------------------------------------------------ puzzles
def make_maze(cols, rows, seed):
    rnd = random.Random(seed)
    walls = {(x, y): {"N", "S", "E", "W"} for x in range(cols) for y in range(rows)}
    seen = {(0, 0)}; stack = [(0, 0)]
    d = {"N": (0, 1, "S"), "S": (0, -1, "N"), "E": (1, 0, "W"), "W": (-1, 0, "E")}
    while stack:
        x, y = stack[-1]
        opts = [(k, (x + dx, y + dy)) for k, (dx, dy, _) in d.items()
                if 0 <= x + dx < cols and 0 <= y + dy < rows and (x + dx, y + dy) not in seen]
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

def draw_maze(walls, cols, rows, x0, y0, cell, path=None, lw=2.2):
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

def sudoku6(seed):
    rnd = random.Random(seed)
    base = [[(3 * (r % 2) + r // 2 + cc) % 6 for cc in range(6)] for r in range(6)]
    digs = list(range(1, 7)); rnd.shuffle(digs)
    rows = [0, 1, 2, 3, 4, 5]
    rb = [[0, 1], [2, 3], [4, 5]]; rnd.shuffle(rb); rows = [r for b in rb for r in rnd.sample(b, 2)]
    cb = [[0, 1, 2], [3, 4, 5]]; rnd.shuffle(cb); cols = [cc for b in cb for cc in rnd.sample(b, 3)]
    sol = [[digs[base[r][cc]] for cc in cols] for r in rows]
    def count(g, lim=2):
        for r in range(6):
            for cc in range(6):
                if g[r][cc] == 0:
                    n = 0
                    for v in range(1, 7):
                        if all(g[r][k] != v for k in range(6)) and all(g[k][cc] != v for k in range(6)) and \
                           all(g[(r // 2) * 2 + i][(cc // 3) * 3 + j] != v for i in range(2) for j in range(3)):
                            g[r][cc] = v; n += count(g, lim - n); g[r][cc] = 0
                            if n >= lim: break
                    return n
        return 1
    puz = [r[:] for r in sol]; cells = [(r, cc) for r in range(6) for cc in range(6)]; rnd.shuffle(cells)
    for r, cc in cells:
        keep = puz[r][cc]; puz[r][cc] = 0
        if count([x[:] for x in puz]) != 1: puz[r][cc] = keep
        if sum(v == 0 for row in puz for v in row) >= 20: break
    return puz, sol

def wordsearch(words, n, seed):
    rnd = random.Random(seed); g = [[""] * n for _ in range(n)]; pos = {}
    dirs = [(1, 0), (0, 1), (1, 1)]
    for w in sorted(words, key=len, reverse=True):
        for _ in range(500):
            dx, dy = rnd.choice(dirs); x, y = rnd.randrange(n), rnd.randrange(n)
            ex, ey = x + dx * (len(w) - 1), y + dy * (len(w) - 1)
            if ex >= n or ey >= n: continue
            if all(g[y + dy * i][x + dx * i] in ("", w[i]) for i in range(len(w))):
                for i in range(len(w)): g[y + dy * i][x + dx * i] = w[i]
                pos[w] = (x, y, dx, dy); break
        else: raise SystemExit("placement failed " + w)
    for y in range(n):
        for x in range(n):
            if not g[y][x]: g[y][x] = rnd.choice("AEIOULNRSTCDMP")
    return g, pos

def scramble(w, seed):
    rnd = random.Random(seed); l = list(w)
    for _ in range(50):
        rnd.shuffle(l)
        if "".join(l) != w: break
    return "".join(l)


# ---- small picture icons (visual guides)
import math as _m
def _fill(r, g, b): c.setFillColorRGB(r, g, b)
def icon_boat(cx, cy, s=20):
    c.saveState(); c.setLineWidth(1.4); c.setStrokeColorRGB(*NAVY)
    _fill(.1, .25, .5); p = c.beginPath(); p.moveTo(cx - s, cy - s * .2); p.lineTo(cx + s, cy - s * .2); p.lineTo(cx + s * .65, cy - s * .7); p.lineTo(cx - s * .65, cy - s * .7); p.close(); c.drawPath(p, fill=1, stroke=1)
    c.line(cx, cy - s * .2, cx, cy + s * 1.05)
    _fill(1, 1, 1); p = c.beginPath(); p.moveTo(cx + 2, cy + s); p.lineTo(cx + s * .8, cy - s * .1); p.lineTo(cx + 2, cy - s * .1); p.close(); c.drawPath(p, fill=1, stroke=1)
    _fill(*CORAL); p = c.beginPath(); p.moveTo(cx - 2, cy + s * .8); p.lineTo(cx - s * .6, cy - s * .1); p.lineTo(cx - 2, cy - s * .1); p.close(); c.drawPath(p, fill=1, stroke=1)
    c.setStrokeColorRGB(.3, .5, .8); c.setLineWidth(1.6)
    for k in (-1, 0, 1): c.line(cx + k * s * .8 - 6, cy - s * .95, cx + k * s * .8 + 6, cy - s * .95)
    c.restoreState()
def icon_palm(cx, cy, s=20):
    c.saveState(); c.setStrokeColorRGB(.45, .28, .1); c.setLineWidth(3); c.line(cx, cy - s * .6, cx + 2, cy + s * .5)
    c.setStrokeColorRGB(.1, .5, .2); c.setLineWidth(3)
    for dx, dy in ((-s * .8, -s * .2), (s * .8, -s * .2), (-s * .5, s * .3), (s * .5, s * .3), (0, s * .45)): c.line(cx + 2, cy + s * .5, cx + 2 + dx, cy + s * .5 + dy)
    c.restoreState()
def icon_island(cx, cy, s=20):
    c.saveState(); _fill(.95, .85, .55); c.setStrokeColorRGB(.7, .55, .25); c.setLineWidth(1.2)
    p = c.beginPath(); p.moveTo(cx - s, cy - s * .6); p.curveTo(cx - s * .6, cy - s * .1, cx + s * .6, cy - s * .1, cx + s, cy - s * .6); p.close(); c.drawPath(p, fill=1, stroke=1)
    c.restoreState(); icon_palm(cx, cy + s * .1, s * .8)
    c.saveState(); c.setStrokeColorRGB(.3, .5, .8); c.setLineWidth(1.6)
    for k in (-1, 0, 1): c.line(cx + k * s * .9 - 6, cy - s * .8, cx + k * s * .9 + 6, cy - s * .8)
    c.restoreState()
def icon_gull(cx, cy, s=20):
    c.saveState(); c.setStrokeColorRGB(*NAVY); c.setLineWidth(2.6); c.setLineCap(1)
    p = c.beginPath(); p.moveTo(cx - s, cy); p.curveTo(cx - s * .6, cy + s * .7, cx - s * .1, cy + s * .5, cx, cy); p.curveTo(cx + s * .1, cy + s * .5, cx + s * .6, cy + s * .7, cx + s, cy); c.drawPath(p, fill=0, stroke=1); c.restoreState()
def icon_sunset(cx, cy, s=20):
    c.saveState(); _fill(1, .6, .2); c.circle(cx, cy - s * .1, s * .7, fill=1, stroke=0)
    _fill(1, 1, 1); c.rect(cx - s, cy - s * .9, s * 2, s * .8, fill=1, stroke=0)
    c.setStrokeColorRGB(.3, .5, .8); c.setLineWidth(1.8)
    for k in range(3): c.line(cx - s + k * s * .7, cy - s * .2 - k * 5, cx - s * .4 + k * s * .7, cy - s * .2 - k * 5)
    c.restoreState()
def icon_flag(cx, cy, s=20):
    c.saveState(); c.setStrokeColorRGB(.3, .3, .3); c.setLineWidth(2.2); c.line(cx - s * .6, cy - s, cx - s * .6, cy + s)
    _fill(*CORAL); p = c.beginPath(); p.moveTo(cx - s * .6, cy + s); p.lineTo(cx + s * .9, cy + s * .55); p.lineTo(cx - s * .6, cy + s * .1); p.close(); c.drawPath(p, fill=1, stroke=0); c.restoreState()
def icon_dolphin(cx, cy, s=20):
    c.saveState(); _fill(.35, .6, .85); c.setStrokeColorRGB(*NAVY); c.setLineWidth(1.4)
    p = c.beginPath(); p.moveTo(cx - s, cy - s * .4); p.curveTo(cx - s * .6, cy + s * .8, cx + s * .5, cy + s * .8, cx + s, cy + s * .1)
    p.curveTo(cx + s * .5, cy + s * .2, cx + s * .1, cy - s * .2, cx - s * .2, cy - s * .5); p.curveTo(cx - s * .5, cy - s * .7, cx - s * .8, cy - s * .7, cx - s, cy - s * .4); p.close(); c.drawPath(p, fill=1, stroke=1)
    _fill(*NAVY); c.circle(cx + s * .35, cy + s * .35, 1.8, fill=1, stroke=0); c.restoreState()
def icon_star(cx, cy, s=20):
    c.saveState(); _fill(.98, .8, .1); c.setStrokeColorRGB(.8, .6, 0); c.setLineWidth(1.5); p = c.beginPath()
    for k in range(10):
        r = s if k % 2 == 0 else s * .45; a = _m.pi / 2 + k * _m.pi / 5
        (p.moveTo if k == 0 else p.lineTo)(cx + r * _m.cos(a), cy + r * _m.sin(a))
    p.close(); c.drawPath(p, fill=1, stroke=1); c.restoreState()
SCAV_ICON = {"una gaviota": icon_gull, "una isla": icon_island, "un atardecer": icon_sunset, "una bandera": icon_flag,
             "un delfín": icon_dolphin, "una palmera": icon_palm, "una estrella": icon_star}


# ------------------------------------------------------------------ Cataleya content
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pronounce
LOGO_W = LOGO
SW = {"rojo": (.9, .15, .15), "rosado · rosa": (.95, .45, .7), "morado": (.55, .3, .75), "azul": (.2, .45, .9), "verde": (.2, .7, .35),
      "amarillo": (1, .85, .2), "naranja": (1, .55, .1), "negro": (.1, .1, .1), "blanco": (1, 1, 1)}
SW_EN = {"rojo": "red", "rosado · rosa": "pink (also: rosa)", "morado": "purple", "azul": "blue", "verde": "green",
         "amarillo": "yellow", "naranja": "orange", "negro": "black", "blanco": "white"}

# name: (ES title, EN title, ES text, EN text, words, color, kind, prompt ES, prompt EN, prompt kind)
D = {
 "a_disenadora": ("Cataleya, la diseñadora", "Cataleya the designer",
   "Cataleya dibuja vestidos en su mesa de diseño. Primero hace el dibujo y después elige los colores y las telas.",
   "Cataleya draws dresses at her design table. First she makes the sketch, then she chooses the colors and fabrics.",
   [("la diseñadora", "the designer"), ("el dibujo", "the drawing"), ("la tela", "the fabric")], PINK, "N",
   "Dibuja el vestido de tus sueños.", "Draw your dream dress.", "box"),
 "pasarela": ("La pasarela", "The runway", "En un desfile de moda, las modelos caminan por la pasarela con vestidos y trajes nuevos.",
   "At a fashion show, the models walk down the runway in new dresses and outfits.",
   [("el vestido", "the dress"), ("el desfile", "the fashion show"), ("el pantalón", "the pants")], PINK, "P"),
 "zapatillas": ("Zapatos deportivos", "Sports shoes", "Cataleya tiene unos tenis altos para pasear y unos zapatos con clavos para correr en la pista.",
   "Cataleya has high-top sneakers for walking around and shoes with spikes for running on the track.",
   [("los tenis", "the sneakers", "las zapatillas"), ("los cordones", "the shoelaces"), ("los clavos", "the spikes")], PURPLE, "P"),
 "accesorios": ("Los accesorios", "Accessories", "Una cartera, un sombrero, unos lentes de sol, una bufanda, una pulsera y unos aretes: ¡qué estilo!",
   "A handbag, a hat, sunglasses, a scarf, a bracelet and earrings: what style!",
   [("la cartera", "the handbag", "el bolso"), ("los lentes de sol", "the sunglasses", "las gafas de sol"), ("los aretes", "the earrings", "los pendientes")], GOLD, "P"),
 "maquillaje": ("El maquillaje", "Makeup", "Para una fiesta, Cataleya usa un poco de maquillaje, un labial rosado y su perfume favorito.",
   "For a party, Cataleya uses a little makeup, pink lipstick and her favorite perfume.",
   [("el labial", "the lipstick", "el pintalabios"), ("el espejo", "the mirror"), ("el perfume", "the perfume")], CORAL, "P"),
 "unas": ("Las uñas", "Nails", "A Cataleya le gusta pintarse las uñas con diseños y colores divertidos.",
   "Cataleya likes to paint her nails with fun designs and colors.",
   [("las uñas", "the nails"), ("el esmalte", "the nail polish"), ("la pulsera", "the bracelet")], PINK, "P"),
 "peinados": ("Los peinados", "Hairstyles", "Con el pelo largo hay muchos peinados: suelto, con trenza, con cola de caballo o con moño.",
   "With long hair there are many hairstyles: down, in a braid, in a ponytail or in a bun.",
   [("la trenza", "the braid"), ("la cola de caballo", "the ponytail", "la coleta"), ("el moño", "the bun")], PURPLE, "P"),
 "tocador": ("El tocador", "The vanity", "En el cuarto de Cataleya hay un tocador con espejo, flores y un joyero.",
   "In Cataleya's room there is a vanity with a mirror, flowers and a jewelry box.",
   [("el tocador", "the vanity"), ("el taburete", "the stool"), ("el joyero", "the jewelry box")], GREEN, "P"),
 "a_corredora": ("Cataleya, la corredora", "Cataleya the runner",
   "Cataleya corre en el equipo de atletismo. Entrena mucho y corre muy rápido.",
   "Cataleya runs on the track team. She trains a lot and runs very fast.",
   [("correr", "to run"), ("rápido", "fast"), ("el equipo", "the team")], TEAL, "N",
   "¿Qué tan rápido corres tú? Escribe tu mejor tiempo.", "How fast do you run? Write your best time.", "lines"),
 "a_podio": ("¡Cataleya gana!", "Cataleya wins!",
   "¡Cataleya gana la carrera! Sube al podio, recibe una medalla y todos aplauden.",
   "Cataleya wins the race! She steps onto the podium, gets a medal and everybody claps.",
   [("el podio", "the podium"), ("la medalla", "the medal"), ("ganar", "to win")], GOLD, "N",
   "Dibuja tu propia medalla.", "Design your own medal.", "box"),
 "pista": ("El material de atletismo", "Track gear", "En la pista hay vallas, un cronómetro, medallas y trofeos.",
   "On the track there are hurdles, a stopwatch, medals and trophies.",
   [("la valla", "the hurdle"), ("el cronómetro", "the stopwatch"), ("el trofeo", "the trophy")], TEAL, "P"),
 "a_relevo": ("La carrera de relevos", "The relay race",
   "Cataleya y sus compañeras de equipo corren en la carrera de relevos. Cataleya le pasa el testigo a una amiga.",
   "Cataleya and her teammates run in the relay race. Cataleya passes the baton to a friend.",
   [("el relevo", "the relay"), ("la compañera de equipo", "the teammate"), ("el testigo", "the baton")], GREEN, "N",
   "Escribe el nombre de tu mejor amiga o amigo.", "Write the name of your best friend.", "lines"),
 "a_violin": ("Cataleya toca el violín", "Cataleya plays the violin",
   "Cataleya toca el violín. Lee la partitura y la música suena muy bonita.",
   "Cataleya plays the violin. She reads the sheet music and the music sounds beautiful.",
   [("el violín", "the violin"), ("la partitura", "the sheet music"), ("la nota", "the note")], PURPLE, "N",
   "Escribe el título de tu canción favorita.", "Write the title of your favorite song.", "lines"),
 "a_ballet": ("Cataleya y el ballet", "Cataleya and ballet",
   "Cuando era más pequeña, Cataleya bailaba ballet en clase. Se apoyaba en la barra y movía los brazos con gracia.",
   "When she was younger, Cataleya danced ballet in class. She rested on the barre and moved her arms gracefully.",
   [("el ballet", "ballet"), ("el tutú", "the tutu"), ("la barra", "the barre")], PINK, "N",
   "Dibuja otra bailarina en el espejo.", "Draw another dancer in the mirror.", "box"),
 "a_teatro": ("Cataleya canta en el teatro", "Cataleya sings at the theater",
   "Cataleya canta en el escenario. Las luces brillan y el público aplaude.",
   "Cataleya sings on the stage. The lights shine and the audience applauds.",
   [("el escenario", "the stage"), ("el micrófono", "the microphone"), ("el público", "the audience")], CORAL, "N",
   "Dibuja las luces y el telón de tu función.", "Draw the lights and curtain for your show.", "box"),
 "a_danza": ("La danza moderna", "Modern dance",
   "Cataleya también bailaba danza moderna. Saltaba y movía una cinta larga como si volara.",
   "Cataleya also did modern dance. She leaped and moved a long ribbon as if she were flying.",
   [("la danza", "dance"), ("saltar", "to leap"), ("la cinta", "the ribbon")], PURPLE, "N",
   "Escribe tres palabras que describan tu baile.", "Write three words that describe your dancing.", "lines"),
 "musica": ("Música y teatro", "Music and theater", "Un violín con su arco, la partitura, un micrófono, dos máscaras y unas zapatillas de punta.",
   "A violin with its bow, sheet music, a microphone, two masks and pointe shoes.",
   [("la máscara", "the mask"), ("el arco", "the bow"), ("las zapatillas de punta", "the pointe shoes")], PINK, "P"),
 "a_amigas": ("Cataleya y sus amigas", "Cataleya and her friends",
   "Cataleya tiene amigas de muchos lugares y culturas. Son diferentes, pero se divierten juntas.",
   "Cataleya has friends from many places and cultures. They are different, but they have fun together.",
   [("la amiga", "the friend"), ("juntas", "together"), ("sonreír", "to smile")], PINK, "N",
   "Escribe una cosa que te gusta de tus amigas.", "Write one thing you like about your friends.", "lines"),
 "a_aeropuerto": ("Rumbo a Barcelona", "Off to Barcelona",
   "Las amigas van al aeropuerto con sus maletas y sus pasaportes. ¡Vamos de viaje!",
   "The friends go to the airport with their suitcases and passports. We're going on a trip!",
   [("el aeropuerto", "the airport"), ("la maleta", "the suitcase"), ("el pasaporte", "the passport")], TEAL, "N",
   "¿Qué llevas tú en tu maleta? Dibújalo.", "What do you pack in your suitcase? Draw it.", "box"),
 "a_barcelona": ("Cataleya en Barcelona", "Cataleya in Barcelona",
   "Cataleya se toma una selfi frente a la Sagrada Familia, una iglesia muy famosa de Barcelona.",
   "Cataleya takes a selfie in front of the Sagrada Familia, a very famous church in Barcelona.",
   [("la selfi", "the selfie"), ("la iglesia", "the church"), ("famosa", "famous")], GOLD, "N",
   "Dibuja la foto que tú tomarías.", "Draw the photo you would take.", "box"),
 "sagrada": ("La Sagrada Familia", "The Sagrada Familia", "La Sagrada Familia tiene torres muy altas. El arquitecto Antoni Gaudí trabajó en ella durante muchos años.",
   "The Sagrada Familia has very tall towers. The architect Antoni Gaudí worked on it for many years.",
   [("la torre", "the tower"), ("alta", "tall"), ("el arquitecto", "the architect")], GOLD, "P"),
 "parque_guell": ("El Parque Güell", "Park Güell", "En el Parque Güell hay un lagarto de mosaicos de colores y muchas palmeras. Gaudí también lo diseñó.",
   "In Park Güell there is a lizard made of colorful mosaics and many palm trees. Gaudí designed it too.",
   [("el mosaico", "the mosaic"), ("el lagarto", "the lizard"), ("la palmera", "the palm tree")], GREEN, "P"),
 "a_playa": ("Cataleya en la playa", "Cataleya at the beach",
   "Cataleya también visita las playas de la República Dominicana. Lleva una flor de hibisco en el pelo y mira el mar.",
   "Cataleya also visits the beaches of the Dominican Republic. She wears a hibiscus flower in her hair and looks at the sea.",
   [("la playa", "the beach"), ("la caracola", "the seashell"), ("el mar", "the sea")], TEAL, "N",
   "Dibuja lo que ves en el mar.", "Draw what you see in the sea.", "box"),
 "rd_colonial": ("La Zona Colonial", "The Colonial Zone", "En Santo Domingo, la Zona Colonial tiene calles de piedra, balcones con flores y una iglesia antigua. ¡Y un carro pequeño!",
   "In Santo Domingo, the Colonial Zone has stone streets, balconies with flowers and an old church. And a little car!",
   [("la calle", "the street"), ("el balcón", "the balcony"), ("el carro", "the car", "el coche")], CORAL, "P"),
 "a_merengue": ("Cataleya baila merengue", "Cataleya dances merengue",
   "El merengue es un baile típico de la República Dominicana. Se toca con la tambora y la güira.",
   "Merengue is a traditional dance of the Dominican Republic. It is played with the tambora drum and the güira scraper.",
   [("el merengue", "merengue"), ("la tambora", "the drum"), ("la güira", "the metal scraper")], PINK, "N",
   "Escribe el nombre de un baile que te gusta.", "Write the name of a dance you like.", "lines"),
 "comidas": ("Comidas de dos mundos", "Foods from two worlds", "En España comen paella y tapas. En la República Dominicana comen mangú, mangos y coco.",
   "In Spain they eat paella and tapas. In the Dominican Republic they eat mangú, mangoes and coconut.",
   [("la paella", "the paella"), ("el mangú", "the mashed plantains"), ("el mango", "the mango")], GOLD, "P"),
}
CH = {
 1: ("Moda y belleza", "Fashion and beauty", "Cataleya es muy elegante. Le encantan el rosado y el morado.", "Cataleya is very stylish. She loves pink and purple.",
     [("la moda", "fashion"), ("el estilo", "style"), ("elegante", "elegant"), ("rosado · rosa", "pink (also: rosa)"), ("morado", "purple"), ("el color", "color")], PINK),
 2: ("Atletismo", "Track and field", "Cataleya corre en el equipo de atletismo. ¡Preparados, listos, ya!", "Cataleya runs on the track team. Ready, set, go!",
     [("correr", "to run"), ("la pista", "the track"), ("la carrera", "the race"), ("el equipo", "the team"), ("rápido", "fast"), ("ganar", "to win")], TEAL),
 3: ("Las artes", "The arts", "Cataleya toca, canta y actúa. También bailaba ballet y danza moderna.", "Cataleya plays, sings and acts. She also danced ballet and modern dance.",
     [("tocar", "to play an instrument"), ("cantar", "to sing"), ("bailar", "to dance"), ("el teatro", "the theater"), ("la música", "music"), ("el arte", "art")], PURPLE),
 4: ("Viajera del mundo", "World traveler", "Cataleya y sus amigas viajan a España y a la República Dominicana.", "Cataleya and her friends travel to Spain and the Dominican Republic.",
     [("viajar", "to travel"), ("el viaje", "the trip"), ("el mapa", "the map"), ("el mundo", "the world"), ("el país", "the country"), ("la ciudad", "the city")], GOLD),
}
PNUM = list(D.keys())
def dk(rgb): return rgb if rgb != GOLD else (.85, .6, 0)

def thumb(name, x, y, w=30, h=40):
    c.drawImage(picture(name), x, y, w, h)

def word_box(x, yy, w, es, en, es2=None):
    c.setFillColorRGB(.96, .96, .96); c.roundRect(x, yy - 24, w, 72 if es2 else 56, 14, fill=1, stroke=0)
    cx = x + w / 2
    if es2:
        ctext(yy + 30, es, "DVB", 19, NAVY, x=cx); ctext(yy + 8, es2, "DVB", 19, PURPLE, x=cx); ctext(yy - 12, en, "DV", 12, GRAY, x=cx)
        c.setFillColorRGB(*PINK); c.roundRect(x + 10, yy + 27, 26, 15, 7, fill=1, stroke=0); ctext(yy + 31, "RD", "DVB", 8.5, (1, 1, 1), x=x + 23)
        c.setFillColorRGB(*PURPLE); c.roundRect(x + 10, yy + 5, 26, 15, 7, fill=1, stroke=0); ctext(yy + 9, "ES", "DVB", 8.5, (1, 1, 1), x=x + 23)
    else:
        ctext(yy + 8, es, "DVB", 19 if len(es) < 22 else 15, NAVY, x=cx); ctext(yy - 10, en, "DV", 12, GRAY, x=cx)

def picture_unit(name):
    es, en, fes, fen, words, rgb = D[name][:6]
    new(); c.drawImage(picture(name), 54, 62, 504, 672); ctext(H - 40, es, "DVB", 20, NAVY); number()
    new()
    tag("DESCUBRE", dk(rgb))
    ctext(H - 120, es, "DVB", 28 if len(es) < 22 else 23, NAVY); ctext(H - 146, en, "DV", 15, GRAY)
    c.setStrokeColorRGB(*rgb); c.setLineWidth(3); c.roundRect(66, H - 400, W - 132, 190, 18, fill=0, stroke=1)
    ctext(H - 236, "DATO · FACT", "DVB", 11, dk(rgb))
    y = para(0, H - 268, fes, "DVB", 15, 440, center=True, lead=21, rgb=NAVY)
    para(0, y - 6, fen, "DV", 11.5, 440, center=True, rgb=GRAY, lead=16)
    ctext(H - 436, "PALABRAS NUEVAS · NEW WORDS", "DVB", 12, GRAY)
    yy = H - 480
    for wd in words:
        word_box(96, yy - (14 if len(wd) > 2 else 0), W - 192, *wd); yy -= 86 if len(wd) > 2 else 70
    number()

def adv_unit(name):
    es, en, fes, fen, words, rgb, kind, pes, pen, pk = D[name]
    new(); c.drawImage(picture(name), 54, 62, 504, 672); ctext(H - 40, es, "DVB", 20, NAVY); number()
    new()
    tag("TU AVENTURA", rgb)
    ctext(H - 120, es, "DVB", 28 if len(es) < 22 else 23, NAVY); ctext(H - 146, en, "DV", 15, GRAY)
    y = para(0, H - 192, fes, "DV", 15, 450, center=True, lead=22, rgb=NAVY)
    y = para(0, y - 6, fen, "DV", 11.5, 450, center=True, rgb=GRAY, lead=16)
    y -= 26
    for k, wd in enumerate(words):
        x = 50 + k * 176
        c.setFillColorRGB(.96, .96, .96); c.roundRect(x, y - 38, 166, 52, 12, fill=1, stroke=0)
        ctext(y - 8 + 6, wd[0], "DVB", 12.5 if len(wd[0]) < 17 else 10, NAVY, x=x + 83); ctext(y - 26 + 6, wd[1], "DV", 10, GRAY, x=x + 83)
    y -= 78
    ctext(y, pes, "DVB", 15, dk(rgb)); ctext(y - 19, pen, "DV", 11.5, GRAY)
    top = y - 42
    c.setStrokeColorRGB(*rgb); c.setLineWidth(3)
    if pk == "box":
        c.setDash(3, 8); c.setLineCap(1); c.roundRect(80, 70, W - 160, top - 70, 18, fill=0, stroke=1); c.setDash()
    else:
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5)
        for k in range(3):
            yy = top - 40 - k * 60; text(80, yy + 6, f"{k + 1}.", "DVB", 18, NAVY); c.line(110, yy, W - 80, yy)
    number()

def chapter_opener(n):
    es, en, ies, ien, words, rgb = CH[n]
    new()
    c.setFillColorRGB(*rgb); c.rect(0, H - 330, W, 330, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.circle(W / 2, H - 110, 52, fill=1, stroke=0)
    ctext(H - 128, str(n), "DVB", 52, rgb)
    ctext(H - 232, es, "DVB", 40 if len(es) < 12 else 32, (1, 1, 1)); ctext(H - 262, en, "DV", 20, (1, 1, 1))
    para(0, H - 400, ies, "DVB", 18, 430, center=True, rgb=NAVY, lead=26)
    para(0, H - 470, ien, "DV", 14, 430, center=True, rgb=GRAY, lead=20)
    ctext(H - 600, f"CAPÍTULO {n} · CHAPTER {n}", "DVB", 13, dk(rgb)); number()
    new(); tag("DESCUBRE", dk(rgb))
    ctext(H - 120, "Palabras clave", "DVB", 30, NAVY); ctext(H - 146, "Key words · " + en, "DV", 15, GRAY)
    for k, (e, w) in enumerate(words):
        x = 78 + (k % 2) * 245; yy = H - 230 - (k // 2) * 120
        c.setFillColorRGB(.96, .96, .96); c.roundRect(x, yy - 24, 228, 86, 14, fill=1, stroke=0)
        ctext(yy + 18, e, "DVB", 19, NAVY, x=x + 114); ctext(yy - 6, w, "DV", 12, GRAY, x=x + 114)
    number()

# ---------------------------------------------------------------- cover & front matter
def cover():
    new()
    for i in range(80):
        t = i / 79; c.setFillColorRGB(PINK[0] * (1 - t) + .45 * t, PINK[1] * (1 - t) + .2 * t, PINK[2] * (1 - t) + .75 * t)
        c.rect(0, H - (i + 1) * H / 80, W, H / 80 + 1, fill=1, stroke=0)
    cx, cy = W / 2, 400
    c.saveState(); c.setFillColorRGB(1, 1, 1); c.setFillAlpha(.13)
    for k in range(0, 36, 2):
        a0 = _m.radians(k * 10); a1 = _m.radians(k * 10 + 10)
        p = c.beginPath(); p.moveTo(cx, cy); p.lineTo(cx + 900 * _m.cos(a0), cy + 900 * _m.sin(a0)); p.lineTo(cx + 900 * _m.cos(a1), cy + 900 * _m.sin(a1)); p.close(); c.drawPath(p, fill=1, stroke=0)
    c.restoreState()
    rnd = random.Random(5)
    cols = [GOLD, TEAL, (1, 1, 1), CORAL, (.6, .9, .4)]
    for _ in range(46):
        x, y = rnd.uniform(15, W - 15), rnd.uniform(15, H - 15)
        if (x - cx) ** 2 + (y - cy) ** 2 < 150 ** 2 or y > H - 215: continue
        c.saveState(); c.setFillColorRGB(*rnd.choice(cols)); c.setFillAlpha(.9)
        if rnd.random() < .5: c.circle(x, y, rnd.uniform(4, 9), fill=1, stroke=0)
        else: c.setStrokeColorRGB(1, 1, 1); c.setLineWidth(.6); icon_star(x, y, rnd.uniform(9, 16))
        c.restoreState()
    c.setFillColorRGB(*GOLD); c.circle(cx, cy, 125, fill=1, stroke=0); c.setFillColorRGB(1, 1, 1); c.circle(cx, cy, 117, fill=1, stroke=0)
    c.saveState(); p = c.beginPath(); p.circle(cx, cy, 110); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(picture("c_color"), cx - 125, cy - 110 - 60, 250, 333); c.restoreState()
    for dx, dy in ((2, -2), (0, 0)):
        rgb = NAVY if dx else (1, 1, 1)
        ctext(H - 62 + dy, "¡LAS AVENTURAS", "DVB", 38, rgb, x=W / 2 + dx)
        ctext(H - 128 + dy, "DE CATALEYA!", "DVB", 64, NAVY if dx else GOLD, x=W / 2 + dx)
    ctext(H - 166, "Cataleya's Adventures", "DV", 24, (1, 1, 1))
    c.saveState(); c.setFillColorRGB(*NAVY); c.setFillAlpha(.85); c.roundRect(60, 28, W - 120, 56, 28, fill=1, stroke=0); c.restoreState()
    ctext(63, "Colorea · Descubre · Resuelve · Viaja", "DVB", 16, (1, 1, 1)); ctext(42, "Color · Discover · Solve · Travel", "DV", 11, (1, 1, 1))

def welcome():
    new()
    ctext(H - 130, f"¡Hola, {NAME}!", "DVB", 44, NAVY); ctext(H - 168, f"Hello, {NAME}!", "DV", 22, GRAY)
    y = para(0, H - 245, "Este libro es solo para ti. Aquí vas a colorear, descubrir palabras nuevas, resolver acertijos y viajar por el mundo. Toma tu tiempo: no hay prisa.",
             "DV", 16, 450, center=True, lead=24)
    y = para(0, y - 6, "This book is just for you. Here you will color, discover new words, solve puzzles and travel the world. Take your time. There is no rush.",
             "DV", 12.5, 450, center=True, rgb=GRAY, lead=19)
    for i, (lab, en, rgb) in enumerate([("COLOREA", "color", PINK), ("DESCUBRE", "discover", PURPLE), ("RESUELVE", "solve", TEAL), ("VIAJA", "travel", GOLD)]):
        x = 90 + i * 144
        c.setFillColorRGB(*rgb); c.circle(x, y - 66, 34, fill=1, stroke=0)
        ctext(y - 76, lab[0], "DVB", 30, (1, 1, 1), x=x); ctext(y - 122, lab, "DVB", 12, NAVY, x=x); ctext(y - 137, en, "DV", 10.5, GRAY, x=x)
    ctext(150, f"Con cariño, {FROM}.", "DVB", 18, PINK); ctext(128, "With love, your grandmother.", "DV", 12, GRAY)

def p_portrait():
    new()
    ctext(H - 90, "¡ESTA ES CATALEYA!", "DVB", 34, PINK); ctext(H - 118, "This is Cataleya!", "DV", 17, GRAY)
    x, y, w, h = (W - 300) / 2, 250, 300, 400
    c.setFillColorRGB(*GOLD); c.roundRect(x - 10, y - 10, w + 20, h + 20, 26, fill=1, stroke=0)
    c.saveState(); p = c.beginPath(); p.roundRect(x, y, w, h, 20); c.clipPath(p, stroke=0, fill=0); c.drawImage(picture("c_color"), x, y, w, h); c.restoreState()
    ctext(200, "Atleta, artista y viajera del mundo", "DVB", 16, NAVY); ctext(180, "Athlete, artist and world traveler", "DV", 12, GRAY)
    ctext(140, "Tiene el pelo largo y ondulado, ojos grandes y una sonrisa bonita.", "DV", 11, NAVY)
    ctext(124, "She has long wavy hair, big eyes and a lovely smile.", "DV", 10, GRAY)
    number()

def p_story():
    new()
    tag("LA HISTORIA", PURPLE)
    ctext(H - 110, "Tu historia", "DVB", 30, NAVY); ctext(H - 134, "Your story", "DV", 15, GRAY)
    y = para(0, H - 190, "Cataleya corre rápido, toca el violín, canta, actúa y diseña ropa. Tiene amigas de muchos lugares y culturas. En este libro viaja con ellas a Barcelona y a la República Dominicana, los países de su familia.",
             "DV", 15, 450, center=True, lead=23, rgb=NAVY)
    y = para(0, y - 6, "Cataleya runs fast, plays the violin, sings, acts and designs clothes. She has friends from many places and cultures. In this book she travels with them to Barcelona and the Dominican Republic, the countries her family is from.",
             "DV", 11.5, 450, center=True, lead=16, rgb=GRAY)
    y -= 36
    for es, en, rgb in [("En España dicen «coche», «móvil» y «vosotras».", "In Spain they say “coche”, “móvil” and “vosotras”.", PURPLE),
                        ("En la República Dominicana dicen «carro», «celular» y «ustedes».", "In the Dominican Republic they say “carro”, “celular” and “ustedes”.", PINK),
                        ("En Barcelona también se habla catalán. ¡Aprende diez palabras!", "In Barcelona people also speak Catalan. Learn ten words!", TEAL)]:
        c.setFillColorRGB(*rgb); c.roundRect(60, y - 44, W - 120, 62, 14, fill=1, stroke=0)
        ctext(y - 10 + 14, es, "DVB", 12, (1, 1, 1)); ctext(y - 26 + 14, en, "DV", 10, (1, 1, 1)); y -= 82
    number()

# ---------------------------------------------------------------- puzzles
MS_WORDS = ["VESTIDO", "TENIS", "PERFUME", "TRENZA", "CARTERA", "ESPEJO", "TELA", "PULSERA"]
MS_PIC = {"VESTIDO": "pasarela", "TENIS": "zapatillas", "PERFUME": "maquillaje", "TRENZA": "peinados", "CARTERA": "accesorios", "ESPEJO": "tocador", "TELA": "a_disenadora", "PULSERA": "unas"}
MS_EN = {"VESTIDO": "dress", "TENIS": "sneakers", "PERFUME": "perfume", "TRENZA": "braid", "CARTERA": "handbag", "ESPEJO": "mirror", "TELA": "fabric", "PULSERA": "bracelet"}
WSG, WSP = wordsearch(MS_WORDS, 11, 7)
def p_wordsearch():
    y = header("RESUELVE", CORAL, "Sopa de letras", "Word search")
    y = instr(y, "Encuentra las 8 palabras de moda. Van a la derecha, hacia abajo o en diagonal.", "Find the 8 fashion words. They go right, down or diagonally.")
    cell = 32; x0 = (W - 11 * cell) / 2; y0 = y - 11 * cell - 10
    for r in range(11):
        for k in range(11): ctext(y0 + (10 - r) * cell + 9, WSG[r][k], "DVB", 18, NAVY, x=x0 + k * cell + cell / 2)
    ty = y0 - 28
    for i, w in enumerate(MS_WORDS):
        x = 34 + (i % 4) * 142; yy = ty - (i // 4) * 46
        ctext(yy, w, "DVB", 12, NAVY, x=x + 86); ctext(yy - 13, MS_EN[w], "DV", 9, GRAY, x=x + 86); thumb(MS_PIC[w], x + 12, yy - 20, 30, 40)

def p_colors():
    y = header("DESCUBRE", PINK, "Los colores", "The colors")
    y = instr(y, "Mira cada color y aprende su nombre. Luego diseña tu estilo.", "Look at each color and learn its name. Then design your style.")
    for k, (nm, rgb) in enumerate(SW.items()):
        x = 60 + (k % 3) * 168; yy = y - 56 - (k // 3) * 92
        c.setFillColorRGB(*rgb); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1); c.roundRect(x, yy, 150, 56, 12, fill=1, stroke=1)
        ctext(yy - 16, nm, "DVB", 14, NAVY, x=x + 75); ctext(yy - 30, SW_EN[nm], "DV", 10, GRAY, x=x + 75)
    top = y - 56 - 2 * 92 - 60
    ctext(top, "MI ESTILO · MY STYLE", "DVB", 13, PINK)
    c.setStrokeColorRGB(*PINK); c.setLineWidth(3); c.setDash(3, 8); c.setLineCap(1); c.roundRect(70, 70, W - 140, top - 90, 18, fill=0, stroke=1); c.setDash()

MAZE_C = MAZE_R = 16
MAZE, MAZE_PATH = make_maze(MAZE_C, MAZE_R, 11)
def p_maze():
    y = header("RESUELVE", CORAL, "El laberinto", "The maze")
    y = instr(y, "Ayuda a Cataleya a llegar a la meta.", "Help Cataleya reach the finish line.")
    cell = 26; x0 = (W - MAZE_C * cell) / 2; y0 = y - MAZE_R * cell - 52
    draw_maze(MAZE, MAZE_C, MAZE_R, x0, y0, cell)
    top = y0 + MAZE_R * cell
    icon_flag(x0 + cell / 2, top + 24, 17)
    text(x0 + cell / 2 + 24, top + 22, "SALIDA · la salida", "DVB", 11, PINK); text(x0 + cell / 2 + 24, top + 9, "START", "DV", 9, GRAY)
    ex = x0 + (MAZE_C - 1) * cell + cell / 2
    icon_star(ex, y0 - 24, 17)
    c.setFont("DVB", 11); c.setFillColorRGB(*GREEN); c.drawRightString(ex - 26, y0 - 22, "META · la meta")
    c.setFont("DV", 9); c.setFillColorRGB(*GRAY); c.drawRightString(ex - 26, y0 - 35, "FINISH")
    c.setStrokeColorRGB(*PINK); c.setLineWidth(2.2); c.line(x0 + cell / 2, top + 2, x0 + cell / 2, top - 8)

MATHQ = [("Cataleya corre 4 vueltas. Cada vuelta tiene 400 metros. ¿Cuántos metros corre?", "Cataleya runs 4 laps. Each lap is 400 meters. How many meters does she run?", "1600"),
         ("Cataleya tiene 7 medallas y gana 3 más. ¿Cuántas medallas tiene ahora?", "Cataleya has 7 medals and wins 3 more. How many medals does she have now?", "10"),
         ("Un equipo tiene 4 corredoras. Hay 3 equipos. ¿Cuántas corredoras hay en total?", "A team has 4 runners. There are 3 teams. How many runners are there in all?", "12"),
         ("La carrera empieza a las 9:00 y dura 45 minutos. ¿A qué hora termina?", "The race starts at 9:00 and lasts 45 minutes. What time does it end?", "9:45"),
         ("El avión sale a las 8:30 y llega a las 11:00. ¿Cuánto dura el vuelo?", "The plane leaves at 8:30 and lands at 11:00. How long is the flight?", "2 h 30 min")]
def p_math():
    y = header("RESUELVE", CORAL, "Matemáticas de atletismo", "Track math", 26)
    y = instr(y, "Lee cada problema y escribe la respuesta.", "Read each problem and write the answer.")
    y -= 6
    for k, (es, en, ans) in enumerate(MATHQ):
        text(54, y, f"{k + 1}.", "DVB", 16, PINK)
        y2 = para(80, y, es, "DVB", 12.5, 400, lead=17, rgb=NAVY); y2 = para(80, y2 - 1, en, "DV", 10, 400, lead=13, rgb=GRAY)
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.3); c.roundRect(488, y - 30, 80, 34, 8, fill=0, stroke=1)
        y = y2 - 30

RIDQ = [("Tengo cuatro cuerdas y un arco. Con mis notas suena la música.", "I have four strings and a bow. My notes make music.", "el violín"),
        ("Estoy en la pista. Los corredores saltan sobre mí.", "I am on the track. Runners jump over me.", "la valla"),
        ("Nos pones en los ojos cuando hay mucho sol.", "You wear us over your eyes when it is very sunny.", "los lentes / las gafas de sol"),
        ("Soy una fruta dulce y amarilla. Tengo una semilla grande y crezco en un árbol tropical.", "I am a sweet yellow fruit. I have a big seed and I grow on a tropical tree.", "el mango")]
def p_riddles():
    y = header("RESUELVE", CORAL, "¿Qué soy?", "What am I?")
    y = instr(y, "Lee la pista y escribe la respuesta. ¡Mira las palabras nuevas del libro!", "Read the clue and write the answer. Look at the new words in the book!")
    y -= 14
    for k, (es, en, ans) in enumerate(RIDQ):
        c.setFillColorRGB(.96, .96, .96); c.roundRect(60, y - 92, W - 120, 108, 14, fill=1, stroke=0)
        text(76, y - 8, f"{k + 1}.", "DVB", 18, PINK)
        y2 = para(104, y - 8, es, "DVB", 13, 410, lead=18, rgb=NAVY); para(104, y2 - 1, en, "DV", 10.5, 410, lead=14, rgb=GRAY)
        c.setStrokeColorRGB(.55, .55, .55); c.setLineWidth(1.3); c.line(104, y - 78, W - 90, y - 78)
        y -= 124

UN_W = [("PLAYA", "beach", "a_playa"), ("PODIO", "podium", "a_podio"), ("VIOLÍN", "violin", "a_violin"), ("BALLET", "ballet", "a_ballet"), ("MERENGUE", "merengue dance", "a_merengue"), ("MALETA", "suitcase", "a_aeropuerto")]
UN_SH = [scramble(w[0], i + 3) for i, w in enumerate(UN_W)]
def p_unscramble():
    y = header("RESUELVE", CORAL, "Letras revueltas", "Scrambled letters")
    y = instr(y, "Mira el dibujo y ordena las letras.", "Look at the picture and unscramble the letters.")
    for k, (w, en, pic) in enumerate(UN_W):
        yy = y - 66 - k * 88
        c.setFillColorRGB(.96, .96, .96); c.roundRect(54, yy - 18, W - 108, 80, 14, fill=1, stroke=0)
        thumb(pic, 66, yy - 14, 48, 64)
        ctext(yy + 30, "  ".join(UN_SH[k]), "DVB", 24, PINK, x=340); ctext(yy + 8, en, "DV", 10.5, GRAY, x=340)
        c.setStrokeColorRGB(.55, .55, .55); c.setLineWidth(1.3); c.line(150, yy - 6, W - 76, yy - 6)

LOG_D = [("lunes", "Monday"), ("martes", "Tuesday"), ("miércoles", "Wednesday"), ("jueves", "Thursday"), ("viernes", "Friday"), ("sábado", "Saturday"), ("domingo", "Sunday")]
def p_log():
    y = header("ENTRENA", TEAL, "Mi registro de entrenamiento", "My training log", 22)
    y = instr(y, "Escribe cuánto corres cada día y cómo te sientes.", "Write how far you run each day and how you feel.")
    x0 = 50; cw = [120, 110, 110, 172]
    heads = [("Día", "Day"), ("Distancia", "Distance"), ("Tiempo", "Time"), ("¿Cómo me siento?", "How do I feel?")]
    x = x0
    for (a, b), w in zip(heads, cw):
        c.setFillColorRGB(*TEAL); c.rect(x, y - 36, w, 40, fill=1, stroke=0); ctext(y - 14, a, "DVB", 12, (1, 1, 1), x=x + w / 2); ctext(y - 28, b, "DV", 9, (1, 1, 1), x=x + w / 2); x += w
    for k, (es, en) in enumerate(LOG_D):
        yy = y - 40 - (k + 1) * 58 + 22
        x = x0
        for j, w in enumerate(cw):
            c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1); c.rect(x, yy, w, 58, fill=0, stroke=1)
            if j == 0: ctext(yy + 32, es, "DVB", 12, NAVY, x=x + w / 2); ctext(yy + 18, en, "DV", 9, GRAY, x=x + w / 2)
            x += w

def p_lyrics():
    y = header("CREA", PURPLE, "Escribe una canción", "Write a song")
    y = instr(y, "Inventa una canción sobre tu día o sobre tus amigas.", "Make up a song about your day or your friends.")
    for lab, en, n in [("Título", "Title", 1), ("Verso", "Verse", 4), ("Estribillo", "Chorus", 4)]:
        y -= 20; text(66, y, lab + " · " + en, "DVB", 13, PURPLE)
        for k in range(n):
            y -= 34; c.setStrokeColorRGB(.65, .65, .65); c.setLineWidth(1.2); c.line(66, y, W - 66, y)
        y -= 8

def p_scavenger():
    y = header("DESCUBRE", PURPLE, "Búsqueda del tesoro", "Treasure hunt")
    y = instr(y, "Busca estas cosas en el libro. Marca la casilla cuando las encuentres.", "Find these things in the book. Check the box when you find them.")
    items = [("una medalla", "a medal", "a_podio"), ("un violín", "a violin", "a_violin"), ("una maleta", "a suitcase", "a_aeropuerto"), ("un lagarto de mosaico", "a mosaic lizard", "parque_guell"),
             ("un carro · un coche", "a car", "rd_colonial"), ("una tambora", "a drum", "a_merengue"), ("un micrófono", "a microphone", "a_teatro"), ("una flor de hibisco", "a hibiscus flower", "a_playa")]
    for k, (es, en, pic) in enumerate(items):
        x = 50 + (k % 2) * 262; yy = y - 106 - (k // 2) * 118
        c.setFillColorRGB(.96, .96, .96); c.roundRect(x, yy - 6, 250, 104, 14, fill=1, stroke=0)
        thumb(pic, x + 10, yy + 4, 60, 80)
        ctext(yy + 50, es, "DVB", 11.5 if len(es) < 18 else 10, NAVY, x=x + 160); ctext(yy + 32, en, "DV", 10, GRAY, x=x + 160)
        c.setStrokeColorRGB(*PURPLE); c.setLineWidth(2); c.roundRect(x + 146, yy + 2, 22, 22, 4, fill=0, stroke=1)

MT = [("La Sagrada Familia", "sagrada", "España"), ("La Zona Colonial", "rd_colonial", "RD"), ("El Parque Güell", "parque_guell", "España"),
      ("El merengue", "a_merengue", "RD"), ("La paella", "comidas", "España"), ("El mangú", "comidas", "RD")]
def p_match():
    y = header("DESCUBRE", PURPLE, "¿Dónde está?", "Where is it?")
    y = instr(y, "Marca el lugar: RD (República Dominicana) o España.", "Mark the place: RD (Dominican Republic) or Spain.")
    for k, (es, pic, ans) in enumerate(MT):
        yy = y - 74 - k * 88
        c.setFillColorRGB(.96, .96, .96); c.roundRect(54, yy - 8, W - 108, 78, 14, fill=1, stroke=0)
        thumb(pic, 64, yy - 2, 46, 64)
        text(124, yy + 28, es, "DVB", 15, NAVY)
        if es in ("La paella", "El mangú"): text(124, yy + 10, "(mira el dibujo de las comidas)", "DV", 9, GRAY)
        for j, lab in enumerate(["RD", "España"]):
            bx = 390 + j * 90; c.setStrokeColorRGB(*(PINK if j == 0 else PURPLE)); c.setLineWidth(2); c.roundRect(bx, yy + 20, 20, 20, 4, fill=0, stroke=1); text(bx + 26, yy + 26, lab, "DVB", 12, NAVY)

SUD_P, SUD_S = sudoku6(5)
def p_sudoku():
    y = header("RESUELVE", CORAL, "Sudoku", "Sudoku")
    y = instr(y, "Usa los números del 1 al 6. Sin repetir en filas, columnas ni cajas.", "Use numbers 1 to 6. No repeats in rows, columns or boxes.")
    cell = 62; x0 = (W - 6 * cell) / 2; y0 = y - 6 * cell - 20
    for r in range(6):
        for k in range(6):
            if SUD_P[r][k]: ctext(y0 + (5 - r) * cell + 20, str(SUD_P[r][k]), "DVB", 28, NAVY, x=x0 + k * cell + cell / 2)
    c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1)
    for i in range(7): c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell); c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3.5)
    for i in range(0, 7, 2): c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell)
    for i in (0, 3, 6): c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)

TEASE = [("What has keys but can't open a door?", "a piano"), ("What has hands but can't clap?", "a clock"), ("What gets wetter the more it dries?", "a towel"), ("What can you catch but not throw?", "a cold")]
def p_teasers():
    y = header("RESUELVE", CORAL, "Acertijos", "Brain teasers")
    y = instr(y, "Estos acertijos están en inglés. ¡Piensa y escribe tu respuesta!", "These brain teasers are in English. Think and write your answer!")
    y -= 14
    for k, (q, a) in enumerate(TEASE):
        c.setFillColorRGB(.96, .96, .96); c.roundRect(60, y - 92, W - 120, 108, 14, fill=1, stroke=0)
        text(76, y - 8, f"{k + 1}.", "DVB", 18, PINK); para(104, y - 8, q, "DVB", 14, 410, lead=19, rgb=NAVY)
        c.setStrokeColorRGB(.55, .55, .55); c.setLineWidth(1.3); c.line(104, y - 70, W - 90, y - 70); y -= 124

CAT = [("Hola", "OH-lah", "hola", "hello"), ("Bon dia", "bohn DEE-ah", "buenos días", "good morning"), ("Bona nit", "BOH-nah neet", "buenas noches", "good night"),
       ("Adéu", "ah-DEH-oo", "adiós", "goodbye"), ("Si us plau", "see oos plow", "por favor", "please"), ("Gràcies", "GRAH-see-ahs", "gracias", "thank you"),
       ("Perdó", "pehr-DOH", "perdón", "sorry / excuse me"), ("On és el lavabo?", "ohn ehs ehl lah-VAH-boo", "¿Dónde está el baño?", "Where is the bathroom?"),
       ("Quant costa?", "kwahnt KOHS-tah", "¿Cuánto cuesta?", "How much is it?"), ("Ajuda!", "ah-ZHOO-dah", "¡Ayuda!", "Help!")]
def p_catalan1():
    y = header("SUPERVIVENCIA", TEAL, "Kit de supervivencia", "Survival kit: Catalan", 28)
    y = instr(y, "En Barcelona también se habla catalán. ¡Aprende estas 10 palabras de agente secreta!", "In Barcelona people also speak Catalan. Learn these 10 secret-agent words!")
    for k, (ca, rs, es, en) in enumerate(CAT):
        x = 46 + (k % 2) * 268; yy = y - 76 - (k // 2) * 84
        c.setFillColorRGB(*[TEAL, PINK, PURPLE, GOLD, CORAL][(k // 2) % 5]); c.roundRect(x, yy - 8, 256, 76, 12, fill=1, stroke=0)
        ctext(yy + 46, ca, "DVB", 16 if len(ca) < 14 else 13, (1, 1, 1), x=x + 128); ctext(yy + 30, rs, "DVB", 10, (1, 1, 1), x=x + 128)
        ctext(yy + 15, es, "DV", 10.5, (1, 1, 1), x=x + 128); ctext(yy + 2, en, "DV", 9, (1, 1, 1), x=x + 128)
    ctext(70, "Catalán central, el de Barcelona. La pronunciación escrita es aproximada.", "DV", 9.5, GRAY)
    ctext(56, "Central Catalan, as spoken in Barcelona. The written pronunciation is approximate.", "DV", 9.5, GRAY)

CATM = [("Bon dia", "E"), ("Gràcies", "C"), ("Adéu", "F"), ("Si us plau", "D"), ("Perdó", "B"), ("Ajuda!", "A")]
CATB = [("A", "¡ayuda!"), ("B", "perdón"), ("C", "gracias"), ("D", "por favor"), ("E", "buenos días"), ("F", "adiós")]
def p_catalan2():
    y = header("SUPERVIVENCIA", TEAL, "Misión secreta", "Secret mission", 28)
    y = instr(y, "Une cada palabra en catalán con su significado. Escribe la letra.", "Match each Catalan word to its meaning. Write the letter.")
    for k, (ca, _) in enumerate(CATM):
        yy = y - 50 - k * 62
        text(70, yy, f"{k + 1}.", "DVB", 16, PINK); text(100, yy, ca, "DVB", 18, NAVY)
        c.setStrokeColorRGB(*TEAL); c.setLineWidth(2); c.roundRect(236, yy - 10, 40, 32, 6, fill=0, stroke=1)
        L, es = CATB[k]; text(370, yy, f"{L}.", "DVB", 16, PURPLE); text(396, yy, es, "DV", 15, NAVY)
    yy = y - 50 - 6 * 62 - 16
    c.setFillColorRGB(*GOLD); c.roundRect(60, yy - 70, W - 120, 84, 14, fill=1, stroke=0)
    ctext(yy - 8, "MISIÓN: di «Bon dia» a alguien hoy.", "DVB", 14, NAVY); ctext(yy - 26, "MISSION: say “Bon dia” to someone today.", "DV", 11, NAVY)
    ctext(yy - 48, "¡Las agentes secretas siempre saludan con una sonrisa!", "DV", 10.5, NAVY); ctext(yy - 62, "Secret agents always greet with a smile!", "DV", 9.5, NAVY)

DOS = [("el carro", "el coche", "car"), ("la guagua", "el autobús", "bus"), ("el celular", "el móvil", "cell phone"), ("la computadora", "el ordenador", "computer"),
       ("los tenis", "las zapatillas", "sneakers"), ("el jugo", "el zumo", "juice"), ("rosado", "rosa", "pink"), ("la cartera", "el bolso", "handbag"),
       ("los aretes", "los pendientes", "earrings"), ("el labial", "el pintalabios", "lipstick"), ("los lentes", "las gafas", "glasses"), ("la cola de caballo", "la coleta", "ponytail")]
def p_dos1():
    y = header("DESCUBRE", PURPLE, "Dos mundos, dos palabras", "Two worlds, two words", 24)
    y = instr(y, "La familia de Cataleya habla dos tipos de español. ¡Las dos formas son correctas!", "Cataleya's family speaks two kinds of Spanish. Both ways are correct!")
    c.setFillColorRGB(*PINK); c.roundRect(46, y - 22, 200, 30, 10, fill=1, stroke=0); ctext(y - 12, "República Dominicana (RD)", "DVB", 11.5, (1, 1, 1), x=146)
    c.setFillColorRGB(*PURPLE); c.roundRect(366, y - 22, 200, 30, 10, fill=1, stroke=0); ctext(y - 12, "España", "DVB", 12, (1, 1, 1), x=466)
    ctext(y - 12, "English", "DVB", 11, GRAY)
    for k, (a, b, en) in enumerate(DOS):
        yy = y - 58 - k * 41
        c.setFillColorRGB(.96, .96, .96); c.roundRect(46, yy - 12, 520, 34, 8, fill=1, stroke=0)
        ctext(yy, a, "DVB", 14, NAVY, x=146); ctext(yy, en, "DV", 11, GRAY); ctext(yy, b, "DVB", 14, PURPLE, x=466)

def p_dos2():
    y = header("DESCUBRE", PURPLE, "Ustedes y vosotras", "“You all” in two worlds", 26)
    y = instr(y, "Para hablar con varias personas, en España dicen «vosotros» o «vosotras». En la República Dominicana dicen «ustedes».", "To talk to several people, Spain says “vosotros/vosotras”. The Dominican Republic says “ustedes”.")
    rows = [("RD", "¿Ustedes quieren ir a la playa?", "Do you all want to go to the beach?", PINK), ("ES", "¿Vosotras queréis ir a la playa?", "Do you all want to go to the beach?", PURPLE),
            ("RD", "Ustedes hablan muy bien.", "You all speak very well.", PINK), ("ES", "Vosotras habláis muy bien.", "You all speak very well.", PURPLE)]
    for k, (t, s, en, rgb) in enumerate(rows):
        yy = y - 40 - k * 50
        c.setFillColorRGB(*rgb); c.roundRect(60, yy - 12, 44, 32, 8, fill=1, stroke=0); ctext(yy, t, "DVB", 12, (1, 1, 1), x=82); text(120, yy + 3, s, "DVB", 13.5, NAVY); text(120, yy - 10, en, "DV", 9.5, GRAY)
    y2 = y - 40 - 4 * 50 - 20
    c.setFillColorRGB(.96, .96, .96); c.roundRect(60, y2 - 150, W - 120, 168, 14, fill=1, stroke=0)
    ctext(y2 - 12, "En gran parte de España, la z y la c (con e, i) suenan «th»", "DVB", 13, PURPLE); ctext(y2 - 28, "In most of Spain, z and c (before e, i) sound like English “th”", "DV", 10.5, GRAY)
    for k, (w, rd, es) in enumerate([("gracias", "GRAH-syahs", "GRAH-thyahs"), ("zapatillas", "sah-pah-TEE-yahs", "thah-pah-TEE-yahs"), ("cinco", "SEEN-koh", "THEEN-koh"), ("danza", "DAHN-sah", "DAHN-thah")]):
        yy = y2 - 56 - k * 26
        text(90, yy, w, "DVB", 13, NAVY); text(200, yy, "RD: " + rd, "DV", 11, PINK); text(365, yy, "España: " + es, "DV", 11, PURPLE)
    ctext(y2 - 190, "¡Elige tu favorita y dila en voz alta!", "DVB", 13, NAVY); ctext(y2 - 207, "Pick your favorite way and say it out loud!", "DV", 10.5, GRAY)

def p_postcard():
    y = header("ESCRIBE", CORAL, "Una postal", "A postcard", 30)
    y = instr(y, "Escríbele una postal a Lita desde Barcelona o desde la República Dominicana.", "Write Lita a postcard from Barcelona or the Dominican Republic.")
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(3); c.roundRect(54, 90, W - 108, y - 110, 16, fill=0, stroke=1)
    c.setDash(3, 5); c.line(W / 2 + 20, 110, W / 2 + 20, y - 40); c.setDash()
    text(74, y - 50, "Querida Lita:", "DVB", 14, NAVY)
    for k in range(7): c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1); c.line(74, y - 90 - k * 38, W / 2 + 4, y - 90 - k * 38)
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(2); c.rect(W - 130, y - 100, 60, 70, fill=0, stroke=1); ctext(y - 70, "sello", "DV", 10, GRAY, x=W - 100)
    for k in range(4): c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1); c.line(W / 2 + 40, y - 150 - k * 40, W - 74, y - 150 - k * 40)

def p_mydraw():
    tag("MIS IDEAS", TEAL); ctext(H - 110, "Mis dibujos", "DVB", 30, NAVY); ctext(H - 134, "My drawings", "DV", 15, GRAY)
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(3); c.setDash(3, 8); c.setLineCap(1); c.roundRect(70, 80, W - 140, H - 260, 18, fill=0, stroke=1); c.setDash()

def p_certificate():
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(8); c.rect(36, 36, W - 72, H - 72, fill=0, stroke=1)
    c.setStrokeColorRGB(*PINK); c.setLineWidth(2); c.rect(50, 50, W - 100, H - 100, fill=0, stroke=1)
    ctext(H - 140, "CERTIFICADO", "DVB", 38, PINK); ctext(H - 176, "DE VIAJERA DEL MUNDO", "DVB", 26, PURPLE); ctext(H - 204, "World Traveler Certificate", "DV", 16, GRAY)
    ctext(H - 300, "Este certificado es para / Awarded to", "DV", 14, GRAY); ctext(H - 370, NAME, "DVB", 64, PINK)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.line(150, H - 384, W - 150, H - 384)
    para(0, H - 440, "por correr, cantar, bailar, diseñar, viajar y resolver retos en dos idiomas.", "DV", 16, 400, center=True, lead=24, rgb=NAVY)
    para(0, H - 500, "for running, singing, dancing, designing, traveling and solving challenges in two languages.", "DV", 12, 400, center=True, lead=18, rgb=GRAY)
    ctext(200, f"Con cariño, {FROM}", "DVB", 17, NAVY); c.setStrokeColorRGB(*NAVY); c.line(190, 192, W - 190, 192); ctext(172, "With love, your grandmother", "DV", 11, GRAY)
    simple_logo(W / 2, 80, 150)

def p_passport():
    tag("VIAJA", GOLD)
    ctext(H - 110, "Pasaporte de viajera", "DVB", 26, NAVY); ctext(H - 132, "Traveler passport", "DV", 14, GRAY)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.rect(66, H - 380, 150, 176, fill=0, stroke=1)
    c.saveState(); p = c.beginPath(); p.rect(68, H - 378, 146, 172); c.clipPath(p, stroke=0, fill=0); c.drawImage(picture("c_color"), 68, H - 378, 146, 195); c.restoreState()
    for k, (es, en, v) in enumerate([("Nombre", "Name", NAME), ("País favorito", "Favorite country", ""), ("Mi sueño", "My dream", "")]):
        yy = H - 232 - k * 52
        text(240, yy, es + " / " + en, "DV", 10.5, GRAY); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.3); c.line(240, yy - 20, W - 66, yy - 20)
        if v: text(246, yy - 16, v, "DVB", 16, NAVY)
    ctext(H - 430, "SELLOS · STAMPS", "DVB", 12, GRAY)
    for k, s in enumerate(["España", "República Dominicana", "Francia", "Italia", "México", "Estados Unidos", "Japón", "Brasil", "Mi próximo viaje"]):
        x = 66 + (k % 4) * 128; yy = H - 540 - (k // 4) * 120
        c.setStrokeColorRGB(*PINK); c.setLineWidth(2.5); c.setDash(5, 4); c.roundRect(x, yy, 116, 100, 10, fill=0, stroke=1); c.setDash()
        ctext(yy + 8, s, "DV", 8.5 if len(s) > 14 else 10, NAVY, x=x + 58)

def notes():
    tag("MIS IDEAS", TEAL); ctext(H - 110, "Mis notas", "DVB", 30, NAVY); ctext(H - 134, "My notes", "DV", 15, GRAY)
    for k in range(14): c.setStrokeColorRGB(.75, .75, .75); c.setLineWidth(1.2); c.line(70, H - 190 - k * 38, W - 70, H - 190 - k * 38)

def back():
    c.setFillColorRGB(*PURPLE); c.rect(0, 0, W, H, fill=1, stroke=0)
    ctext(H - 150, f"Las aventuras de {NAME}", "DVB", 26, (1, 1, 1)); ctext(H - 178, f"{NAME}'s Adventures", "DV", 16, GOLD)
    para(0, H - 250, "Un libro hecho con amor, solo para ti.", "DV", 15, 380, center=True, rgb=(1, 1, 1))
    para(0, H - 274, "A book made with love, just for you.", "DV", 12, 380, center=True, rgb=(.9, .85, .95))
    c.setFillColorRGB(1, 1, 1); c.roundRect(W / 2 - 150, 150, 300, 110, 18, fill=1, stroke=0); simple_logo(W / 2, 170, 250)
    ctext(110, "RAMP Linguistic Society Publishing", "DV", 11, (1, 1, 1)); ctext(92, "info@ramplinguistic.com", "DV", 10, (.9, .85, .95))

# ---------------------------------------------------------------- answer keys
def key_page(n, title_en, lines, extra=None):
    new(); tag("RESPUESTAS", GRAY)
    ctext(H - 110, f"Respuestas · parte {n}", "DVB", 24, NAVY); ctext(H - 130, f"Answer key · part {n}", "DV", 13, GRAY)
    y = H - 168
    for label, s in lines:
        text(60, y, label, "DVB", 11, NAVY); y = para(190, y, s, "DV", 11, 360, lead=14) - 8
    if extra: extra(y)
    number()
def key1_extra(y):
    ctext(y - 14, "Sudoku", "DVB", 12, NAVY)
    cell = 30; x0 = (W - 6 * cell) / 2; y0 = y - 24 - 6 * cell
    for r in range(6):
        for k in range(6): ctext(y0 + (5 - r) * cell + 9, str(SUD_S[r][k]), "DVB" if not SUD_P[r][k] else "DV", 14, CORAL if not SUD_P[r][k] else NAVY, x=x0 + k * cell + cell / 2)
    c.setStrokeColorRGB(.5, .5, .5); c.setLineWidth(1)
    for i in range(7): c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell); c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)
def key2_extra(y):
    ctext(y - 14, "El laberinto", "DVB", 12, NAVY)
    cell = 16; x0 = (W - MAZE_C * cell) / 2; y0 = y - 24 - MAZE_R * cell
    draw_maze(MAZE, MAZE_C, MAZE_R, x0, y0, cell, MAZE_PATH, lw=1.3)
def keys():
    key_page(1, "", [("Sopa de letras", "; ".join(f"{w} ({x + 1},{yy + 1} → {['derecha', 'abajo', 'diagonal'][[(1,0),(0,1),(1,1)].index((dx, dy))]})" for w, (x, yy, dx, dy) in WSP.items()) + "  [columna, fila]"),
        ("Letras revueltas", ", ".join(w for w, _, _ in UN_W)), ("Matemáticas", ", ".join(f"{i + 1} = {a}" for i, (_, _, a) in enumerate(MATHQ))),
        ("¿Qué soy?", ", ".join(f"{i + 1} {a}" for i, (_, _, a) in enumerate(RIDQ)))], key1_extra)
    key_page(2, "", [("¿Dónde está?", ", ".join(f"{m[0]} = {m[2]}" for m in MT)), ("Misión secreta", ", ".join(f"{i + 1} = {a}" for i, (_, a) in enumerate(CATM))),
        ("Acertijos", ", ".join(f"{i + 1} {a}" for i, (_, a) in enumerate(TEASE))), ("Búsqueda del tesoro", "¡Mira las páginas de las aventuras para encontrar cada cosa!")], key2_extra)

# ---------------------------------------------------------------- pronunciation guide
SPAIN = {"el coche": "ehl KOH-cheh", "el bolso": "ehl BOHL-soh", "las gafas de sol": "lahs GAH-fahs deh sohl", "los pendientes": "lohs pehn-dee-EHN-tehs",
         "el pintalabios": "ehl peen-tah-LAH-byohs", "la coleta": "lah koh-LEH-tah", "las zapatillas": "lahs thah-pah-TEE-yahs", "las zapatillas de punta": "lahs thah-pah-TEE-yahs deh POON-tah",
         "la danza": "lah DAHN-thah", "la cinta": "lah THEEN-tah", "el escenario": "ehl ehs-theh-NAH-ryoh", "la ciudad": "lah thyoo-DAHD", "el carro": None}
RESP = {"el mosaico": "ehl moh-SAH-ee-koh", "el ballet": "ehl bah-LEH", "la caracola": "lah kah-rah-KOH-lah"}
def guide_rows():
    seen = set(); rows = []
    def add(es, en, es2=None):
        if es in seen: return
        seen.add(es)
        rd = RESP.get(es) or pronounce.respell(es)
        if es2:
            rows.append((es, rd, en, "RD")); rows.append((es2, SPAIN.get(es2) or pronounce.respell(es2), en, "ES"))
        elif es in SPAIN and SPAIN[es]:
            rows.append((es, rd, en, "RD")); rows.append((es, SPAIN[es], en, "ES"))
        else: rows.append((es, rd, en, ""))
    for n in D:
        for wd in D[n][4]: add(*wd)
    for n in CH:
        for e, w in CH[n][4]:
            if e == "rosado · rosa": add("rosado", "pink", "rosa")
            else: add(e, w)
    return rows
def guide():
    rows = guide_rows(); per = 21
    new()
    ctext(H - 70, "¿CÓMO SE DICE?", "DVB", 34, PINK); ctext(H - 96, "How to say it!", "DV", 16, GRAY)
    ctext(H - 130, "Las vocales siempre suenan igual · Vowels always sound the same", "DV", 12, GRAY)
    cols = [TEAL, CORAL, GOLD, NAVY, GREEN, PURPLE]
    for k, (L, snd, ex) in enumerate([("A", "ah", "mamá"), ("E", "eh", "peso"), ("I", "ee", "sí"), ("O", "oh", "sol"), ("U", "oo", "luna")]):
        x = 72 + k * 100; c.setFillColorRGB(*cols[k % 6]); c.roundRect(x, H - 250, 88, 100, 14, stroke=0, fill=1)
        ctext(H - 205, L, "DVB", 52, (1, 1, 1), x=x + 44); ctext(H - 232, snd, "DVB", 15, (1, 1, 1), x=x + 44); ctext(H - 270, ex, "DV", 12, NAVY, x=x + 44)
    tips = [("LL", "suena como la \"y\" en yo", "sounds like English \"y\"  (calle → KAH-yeh)"), ("Ñ", "suena \"ny\"", "like \"ny\" in canyon  (niño → NEE-nyoh)"),
            ("RR", "la erre vibra", "roll your tongue  (perro → PEH-rroh)"), ("J / G+e,i", "suena \"h\"", "like English \"h\"  (jugo → HOO-goh)"),
            ("H", "es muda", "silent  (helado → eh-LAH-doh)"), ("Z / C+e,i", "RD: suena \"s\" · España: suena \"th\"", "RD: like \"s\" (cena → SEH-nah) · Spain: like \"th\" (cena → THEH-nah)"),
            ("QU", "suena \"k\"", "like \"k\"  (queso → KEH-soh)"), ("V", "suena igual que la \"b\"", "same sound as \"b\"  (vaca → BAH-kah)")]
    for k, (a, b, d) in enumerate(tips):
        yy = H - 325 - k * 46; c.setFillColorRGB(*cols[(k + 2) % 6]); c.roundRect(60, yy - 10, 80, 34, 8, stroke=0, fill=1)
        ctext(yy + 1, a, "DVB", 15, (1, 1, 1), x=100); text(158, yy + 10, b, "DVB", 13, NAVY); text(158, yy - 4, d, "DV", 9.5, GRAY)
    ctext(60, "Las mayúsculas muestran la sílaba fuerte · CAPITALS show the stressed syllable", "DV", 11, GRAY); number()
    for s in range(0, len(rows), per):
        new(); ctext(H - 62, "¡DILO EN VOZ ALTA!", "DVB", 26, PURPLE); ctext(H - 84, "Say it out loud! · RD = Dominican Republic · ES = España", "DV", 11, GRAY)
        for k, (es, rs, en, t) in enumerate(rows[s:s + per]):
            yy = H - 122 - k * 30
            if k % 2 == 0: c.setFillColorRGB(.96, .96, .96); c.rect(40, yy - 9, W - 80, 28, fill=1, stroke=0)
            if t: c.setFillColorRGB(*(PINK if t == "RD" else PURPLE)); c.roundRect(46, yy - 4, 24, 15, 7, fill=1, stroke=0); ctext(yy, t, "DVB", 8.5, (1, 1, 1), x=58)
            text(78, yy, es, "DVB", 12.5 if len(es) < 22 else 10.5, NAVY)
            text(262, yy, rs, "DV", 11 if len(rs) < 24 else 9.5, PINK if t != "ES" else PURPLE)
            text(470, yy, en, "DV", 9.5, GRAY)
        number()

# ---------------------------------------------------------------- assemble
def act_page(fn):
    new(); fn(); number()
cover(); welcome(); p_portrait(); p_story()
SEQ = [("O", 1), "a_disenadora", "pasarela", "zapatillas", "accesorios", "maquillaje", "unas", "peinados", "tocador", ("A", p_colors, p_wordsearch),
       ("O", 2), "a_corredora", "a_podio", "pista", "a_relevo", ("A", p_log, p_math), ("A", p_maze, p_riddles),
       ("O", 3), "a_violin", "a_ballet", "a_teatro", "a_danza", "musica", ("A", p_lyrics, p_unscramble),
       ("O", 4), "a_amigas", "a_aeropuerto", "a_barcelona", "sagrada", "parque_guell", ("A", p_catalan1, p_catalan2), "a_playa", "rd_colonial", "a_merengue", "comidas",
       ("A", p_scavenger, p_match), ("A", p_sudoku, p_teasers), ("A", p_dos1, p_dos2), ("A", p_postcard, None)]
for u in SEQ:
    if isinstance(u, str): (adv_unit if D[u][6] == "N" else picture_unit)(u)
    elif u[0] == "O": chapter_opener(u[1])
    else:
        act_page(u[1])
        if u[2]: act_page(u[2])
        else: act_page(p_mydraw)
keys(); guide()
act_page(p_certificate); act_page(p_passport)
while (pg[0] + 2) % 4:
    act_page(p_mydraw)
new(); notes(); number()
new(); back()
c.save()
print("pages", pg[0], "->", OUT)
if pg[0] % 4: sys.exit("page count not multiple of 4")
