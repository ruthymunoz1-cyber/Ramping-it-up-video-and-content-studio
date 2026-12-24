#!/usr/bin/env python3
"""Kaizen's personalized bilingual trains-and-cars booklet (US Letter, 52 pages, double-sided).
Age 4: one big thick-line picture per page, one word, simple activities."""
import os, sys
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/kaizen/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"
OUT = HERE + "/kaizen/kaizen-booklet.pdf"
NAME = "Kaizen"
FROM = "Lita"   # what the grandkids call her

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GRAY = (.45, .45, .45)
RAINBOW = [(.93, .25, .25), (.93, .25, .25), (1, .6, .1), (.98, .8, .1), (.25, .7, .35), (.2, .5, .9)]

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle(f"El libro de {NAME} / {NAME}'s Coloring Book")
c.setAuthor("RAMP Linguistic Society Publishing")
pages = [0]

def col(r): c.setFillColorRGB(*r)
def ctext(y, s, font="DVB", size=20, rgb=(0, 0, 0), x=W / 2):
    c.setFont(font, size); col(rgb); c.drawCentredString(x, y, s)
def end():
    c.showPage(); pages[0] += 1

_cache = {}
def img(name):
    if name not in _cache:
        im = Image.open(PIC + name + ".jpg").convert("RGB")
        _cache[name] = im
    return _cache[name]
def cropped(name):
    key = "c_" + name
    if key not in _cache:
        im = img(name)
        bb = ImageOps.invert(im.convert("L")).point(lambda p: 255 if p > 40 else 0).getbbox()
        _cache[key] = im.crop(bb)
    return _cache[key]
def put(im, x, y, w=None, h=None):
    iw, ih = im.size
    if w and not h: h = w * ih / iw
    if h and not w: w = h * iw / ih
    c.drawImage(ImageReader(im), x, y, w, h)

# (file, ES, EN, count on activity page)
ITEMS = [("k_race", "KAIZEN Y SU CARRO DE CARRERAS", "Kaizen and his race car", 3, "c"), ("k_tren", "KAIZEN EN EL TREN", "Kaizen on the train", 0, "t"),
         ("tren", "TREN", "train", 0, "m"), ("trencarga", "TREN DE CARGA", "freight train", 4, "c"),
         ("auto", "CARRO (AUTO) DE CARRERAS", "race car", 0, "t"), ("volquete", "VOLTEO (VOLQUETE)", "dump truck", 0, "m"),
         ("bomberos", "CAMIÓN DE BOMBEROS", "fire truck", 2, "c"), ("bus", "GUAGUA (AUTOBÚS) ESCOLAR", "school bus", 0, "t"),
         ("patrulla", "PATRULLA", "police car", 0, "m"), ("tractor", "TRACTOR", "tractor", 5, "c"),
         ("semaforo", "SEMÁFORO", "traffic light", 0, "s"), ("bandera", "LA COPA", "the trophy", 0, "m"),
         ("estacion", "ESTACIÓN DE TREN", "train station", 0, "t"), ("k_bombero", "KAIZEN, EL BOMBERO", "Kaizen the firefighter", 0, "m"), ("k_tractor", "KAIZEN, EL GRANJERO", "Kaizen the farmer", 0, "t"),
         ("k_policia", "KAIZEN, EL POLICÍA", "Kaizen the police officer", 0, "m"), ("k_copa", "¡KAIZEN, EL CAMPEÓN!", "Kaizen the champion", 0, "t")]
NUM = {1: ("1", "uno", "one"), 2: ("2", "dos", "two"), 3: ("3", "tres", "three"), 4: ("4", "cuatro", "four"), 5: ("5", "cinco", "five")}

def frame_border(rgb=TEAL):
    c.setStrokeColorRGB(*rgb); c.setLineWidth(6); c.roundRect(24, 24, W - 48, H - 48, 28)

def cover():
    im = Image.open(PIC + "portada.jpg").convert("RGB")
    c.drawImage(ImageReader(im), 0, 0, W, H)
    # soft white fade at top for the title
    for i in range(63):
        a = 0.7 * (i / 60) ** 1.3
        c.setFillColorRGB(1, 1, 1, alpha=a)
        c.rect(0, H - 250 + i * 4, W, 4, stroke=0, fill=1)
    c.setFillAlpha(1)
    ctext(H - 62, "EL LIBRO DE", "DVB", 26, NAVY)
    # rainbow name with white outline
    size = 118
    while sum(pdfmetrics.stringWidth(ch, 'DVB', size) for ch in NAME.upper()) > W - 90: size -= 4
    c.setFont("DVB", size)
    widths = [pdfmetrics.stringWidth(ch, "DVB", size) for ch in NAME.upper()]
    x = (W - sum(widths)) / 2; y = H - 175
    c.saveState()
    for ch, w, rgb in zip(NAME.upper(), widths, RAINBOW):
        t = c.beginText(x, y); t.setFont("DVB", size); t.setTextRenderMode(2)
        c.setLineJoin(1); c.setStrokeColorRGB(1, 1, 1); c.setLineWidth(9); col(rgb)
        t.textOut(ch); c.drawText(t); x += w
    c.restoreState()
    c.setFillColorRGB(1, 1, 1); c.roundRect(110, 38, W - 220, 78, 22, stroke=0, fill=1)
    ctext(80, "de trenes y carros para colorear", "DVB", 18, NAVY); ctext(54, f"{NAME}'s Trains & Cars Coloring Book", "DV", 17, GRAY)
    end()

def hello():
    frame_border()
    ctext(640, "¡HOLA,", "DVB", 70, RAINBOW[4]); ctext(560, f"{NAME.upper()}!", "DVB", 84, RAINBOW[0])
    ctext(500, f"Hello, {NAME}!", "DV", 26, GRAY)
    n = len(NAME); x = (W - n * 84) / 2
    for i, ch in enumerate(NAME.upper()):
        c.setFillColorRGB(*RAINBOW[i % len(RAINBOW)]); c.roundRect(x + i * 84 + 4, 300, 76, 100, 14, stroke=0, fill=1)
        ctext(322, ch, "DVB", 56, (1, 1, 1), x=x + i * 84 + 42)
    ctext(200, "Este libro es para ti.", "DVB", 26, NAVY); ctext(168, "This book is for you.", "DV", 18, GRAY)
    ctext(110, f"Con cariño, {FROM}", "DV", 18, NAVY)
    end()

def you():
    ctext(730, "ESTE ERES TÚ", "DVB", 38, RAINBOW[0]); ctext(700, "This is you!", "DV", 20, GRAY)
    put(img("kaizen"), 66, 70, h=610)
    end()

def trace_name():
    frame_border()
    ctext(715, "Sigue las letras", "DVB", 30, NAVY); ctext(688, "Trace the letters", "DV", 18, GRAY)
    size = 112
    for row, y in enumerate((520, 340, 160)):
        widths = [pdfmetrics.stringWidth(ch, "DVB", size) for ch in NAME.upper()]
        x = (W - sum(widths)) / 2
        for ch, w in zip(NAME.upper(), widths):
            t = c.beginText(x, y); t.setFont("DVB", size); t.setTextRenderMode(1)
            c.setStrokeColorRGB(*(GRAY if row == 0 else (.8, .8, .8))); c.setLineWidth(2.5); c.setDash(1, 6 if row == 0 else 9)
            c.setLineCap(1); t.textOut(ch); c.drawText(t); c.setDash(); x += w
    end()

def picture_page(f, es, en):
    put(img(f), (W - 450) / 2, 150, h=600)
    size = 60
    while pdfmetrics.stringWidth(es, "DVB", size) > W - 70: size -= 2
    ctext(88, es, "DVB", size, NAVY); ctext(52, en, "DV", 26, GRAY)
    end()

COUNTN = {"k_race": ("m", "carros", "cars"), "trencarga": ("m", "trenes", "trains"),
          "bomberos": ("m", "camiones de bomberos", "fire trucks"), "tractor": ("m", "tractores", "tractors")}

def count_page(f, es, en, n):
    sm = cropped(f)
    g, pes, pen = COUNTN[f]
    q = ("¿CUÁNTAS " if g == "f" else "¿CUÁNTOS ") + pes.upper() + " HAY?"
    qs = 38
    while pdfmetrics.stringWidth(q, "DVB", qs) > W - 50: qs -= 2
    ctext(722, q, "DVB", qs, RAINBOW[4]); ctext(692, f"How many {pen} are there?", "DV", 20, GRAY)
    # arrange n pictures in a grid inside a rounded box
    box = (60, 330, W - 120, 330)
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(5); c.roundRect(60, 310, W - 120, 350, 24)
    size = 125
    layout = {1: [(0.5, 0.5)], 2: [(0.3, 0.5), (0.7, 0.5)], 3: [(0.25, 0.7), (0.75, 0.7), (0.5, 0.3)],
              4: [(0.3, 0.72), (0.7, 0.72), (0.3, 0.28), (0.7, 0.28)], 5: [(0.25, 0.72), (0.75, 0.72), (0.5, 0.5), (0.25, 0.28), (0.75, 0.28)]}[n]
    ih = size if n > 1 else 190
    for fx, fy in layout:
        iw = ih * sm.size[0] / sm.size[1]
        if iw > 150: iw = 150; ih2 = iw * sm.size[1] / sm.size[0]
        else: ih2 = ih
        put(sm, 60 + fx * (W - 120) - iw / 2, 310 + fy * 350 - ih2 / 2, w=iw, h=ih2)
    def blank_line(y, pre, post, size, rgb):
        wpre = pdfmetrics.stringWidth(pre, "DVB", size); wb = 80; wpost = pdfmetrics.stringWidth(post, "DVB", size)
        x = (W - (wpre + wb + 10 + wpost)) / 2
        c.setFont("DVB", size); col(rgb); c.drawString(x, y, pre)
        c.setStrokeColorRGB(*rgb); c.setLineWidth(2); c.line(x + wpre + 5, y - 3, x + wpre + 5 + wb, y - 3)
        c.drawString(x + wpre + wb + 10, y, post)
    blank_line(282, "Hay", pes + ".", 26, NAVY)
    blank_line(254, "There are", pen + ".", 18, GRAY)
    ctext(206, "Escribe el número o enciérralo  ·  Write it or circle it", "DV", 13, GRAY)
    for i in range(1, 6):
        cx = 106 + (i - 1) * 100
        c.setStrokeColorRGB(*RAINBOW[i - 1]); c.setLineWidth(7); c.circle(cx, 130, 42)
        ctext(114, str(i), "DVB", 54, RAINBOW[i - 1], x=cx)
    ctext(48, f"{NUM[n][1]} = {NUM[n][2]}  (el número correcto)" if False else "", "DV", 10)
    end()

def trace_line_page(f, es, en, variant):
    sm = cropped(f)
    ctext(722, "SIGUE LA LÍNEA", "DVB", 38, RAINBOW[3]); ctext(692, "Follow the line", "DV", 20, GRAY)
    ih = 130; iw = ih * sm.size[0] / sm.size[1]
    if iw > 150: iw = 150; ih = iw * sm.size[1] / sm.size[0]
    put(sm, 70, 560 - ih / 2, w=iw, h=ih)
    # star at end
    sx, sy = 500, 150
    import math
    c.setFillColorRGB(.98, .8, .1); c.setStrokeColorRGB(.8, .6, 0); c.setLineWidth(3)
    p = c.beginPath()
    for k in range(10):
        r = 45 if k % 2 == 0 else 20
        a = math.pi / 2 + k * math.pi / 5
        (p.moveTo if k == 0 else p.lineTo)(sx + r * math.cos(a), sy + r * math.sin(a))
    p.close(); c.drawPath(p, stroke=1, fill=1)
    c.setStrokeColorRGB(*RAINBOW[4 if variant else 0]); c.setLineWidth(9); c.setDash(2, 14); c.setLineCap(1)
    p = c.beginPath(); p.moveTo(70 + iw + 10, 560)
    if variant == 0:      # wavy
        p.curveTo(300, 640, 360, 470, 250, 430); p.curveTo(120, 390, 120, 300, 250, 270)
        p.curveTo(380, 240, 380, 190, 450, 160)
    else:                 # zigzag
        pts = [(180, 560), (260, 470), (190, 380), (300, 290), (240, 210), (400, 190), (455, 160)]
        for q in pts: p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0); c.setDash()
    ctext(60, "Empieza aquí  →  ★", "DVB", 18, NAVY); ctext(38, "Start here → star", "DV", 14, GRAY)
    end()

def colors_page():
    ctext(725, "LOS COLORES", "DVB", 44, RAINBOW[4]); ctext(695, "The colors", "DV", 22, GRAY)
    cols = [("ROJO", "red", (.93, .2, .2)), ("AZUL", "blue", (.2, .45, .9)), ("AMARILLO", "yellow", (.98, .82, .1)),
            ("VERDE", "green", (.2, .7, .3)), ("ROSADO", "pink", (1, .5, .75)), ("MORADO", "purple", (.55, .3, .8))]
    for i, (es, en, rgb) in enumerate(cols):
        x = 70 + (i % 2) * 245; y = 520 - (i // 2) * 200
        c.setFillColorRGB(*rgb); c.circle(x + 70, y + 40, 62, stroke=0, fill=1)
        ctext(y - 52, es, "DVB", 22, NAVY, x=x + 70); ctext(y - 74, en, "DV", 15, GRAY, x=x + 70)
    end()

def certificate():
    frame_border((.98, .75, .1))
    ctext(640, "¡MUY BIEN,", "DVB", 54, RAINBOW[0]); ctext(570, f"{NAME.upper()}!", "DVB", 74, RAINBOW[4])
    ctext(525, f"Great job, {NAME}!", "DV", 26, GRAY)
    put(cropped("bandera"), 231, 290, h=170)
    ctext(240, "Coloreaste todo el libro.", "DVB", 24, NAVY); ctext(212, "You colored the whole book.", "DV", 18, GRAY)
    ctext(110, f"Con cariño, {FROM}", "DV", 18, NAVY)
    end()

def draw_page(es, en, shape=None):
    ctext(725, es, "DVB", 34, RAINBOW[1]); ctext(697, en, "DV", 20, GRAY)
    c.saveState(); c.setStrokeColorRGB(*RAINBOW[1]); c.setLineWidth(10); c.setDash(3, 14); c.setLineCap(1)
    c.roundRect(90, 110, W - 180, 540, 20); c.restoreState()
    if shape:
        import trace_shapes; getattr(trace_shapes, shape)(c)
        ctext(80, "¡Sigue los puntos con tu lápiz!", "DVB", 18, NAVY); ctext(58, "Trace the dots with your pencil!", "DV", 13, GRAY)
    end()

PORTRAIT = "k_copa"
def photo_frame():
    ctext(725, f"¡ESTE ES {NAME.upper()}!", "DVB", 34, RAINBOW[2]); ctext(697, f"This is {NAME}!", "DV", 20, GRAY)
    c.setStrokeColorRGB(*RAINBOW[2]); c.setLineWidth(10); c.setDash(3, 14); c.setLineCap(1)
    c.roundRect(90, 150, W - 180, 500, 20); c.setDash()
    sm = img("kaizen_color"); ih = 470; iw = ih * sm.size[0] / sm.size[1]
    c.saveState(); p = c.beginPath(); p.roundRect((W - iw) / 2, 165, iw, ih, 14); c.clipPath(p, stroke=0)
    put(sm, (W - iw) / 2, 165, w=iw, h=ih); c.restoreState()
    ctext(92, "Tú eres la estrella del libro.", "DVB", 20, NAVY); ctext(68, "You are the star of the book.", "DV", 14, GRAY)
    end()

def back():
    c.setFillColorRGB(*NAVY); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1); c.roundRect(76, 330, W - 152, 150, 20, stroke=0, fill=1)
    lg = Image.open(LOGO).convert("RGBA")
    bg = Image.new("RGB", lg.size, "white"); bg.paste(lg, mask=lg.split()[3])
    put(bg, 96, 350, w=W - 192)
    ctext(260, f"Hecho con amor para {NAME}", "DVB", 22, (1, 1, 1)); ctext(234, f"Made with love for {NAME}", "DV", 16, (.8, .85, .9))
    end()

# ---- extra pages ----
def maze_page(f, es, en, seed):
    import random
    random.seed(seed)
    cols, rows = 5, 6; cs = 88; ox, oy = (W - cols * cs) / 2, 130
    ctext(722, "AYUDA AL VEHÍCULO", "DVB", 34, RAINBOW[5]); ctext(692, "Help the vehicle get to the finish", "DV", 19, GRAY)
    walls_r = [[True] * cols for _ in range(rows)]; walls_d = [[True] * cols for _ in range(rows)]
    seen = {(0, 0)}; stack = [(0, 0)]
    while stack:
        r, cc = stack[-1]
        nb = [(r + dr, cc + dc2) for dr, dc2 in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < rows and 0 <= cc + dc2 < cols and (r + dr, cc + dc2) not in seen]
        if not nb: stack.pop(); continue
        nr, nc = random.choice(nb); seen.add((nr, nc)); stack.append((nr, nc))
        if nr == r + 1: walls_d[r][cc] = False
        elif nr == r - 1: walls_d[nr][nc] = False
        elif nc == cc + 1: walls_r[r][cc] = False
        else: walls_r[nr][nc] = False
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(8); c.setLineCap(1)
    top = oy + rows * cs
    c.line(ox, top, ox + cols * cs, top); c.line(ox, oy, ox + cols * cs, oy)
    c.line(ox, oy, ox, top - cs); c.line(ox + cols * cs, oy + cs, ox + cols * cs, top)  # openings at start (top-left) and finish (bottom-right)
    for r in range(rows):
        for cc in range(cols):
            x0 = ox + cc * cs; y0 = top - (r + 1) * cs
            if walls_r[r][cc] and cc < cols - 1: c.line(x0 + cs, y0, x0 + cs, y0 + cs)
            if walls_d[r][cc] and r < rows - 1: c.line(x0, y0, x0 + cs, y0)
    sm = cropped(f); ih = 62; iw = ih * sm.size[0] / sm.size[1]
    if iw > 76: iw = 76; ih = iw * sm.size[1] / sm.size[0]
    put(sm, ox + (cs - iw) / 2, top - cs + (cs - ih) / 2, w=iw, h=ih)
    for k in range(4):   # checkered finish square
        for j in range(4):
            c.setFillColorRGB(*((0, 0, 0) if (k + j) % 2 == 0 else (1, 1, 1)))
            c.rect(ox + (cols - 1) * cs + 14 + k * 15, oy + 14 + j * 15, 15, 15, stroke=0, fill=1)
    ctext(70, "Empieza en el dibujo  →  llega a la meta", "DVB", 17, NAVY); ctext(46, "Start at the picture → reach the finish", "DV", 14, GRAY)
    end()

def lights_page():
    ctext(722, "LOS COLORES DEL SEMÁFORO", "DVB", 28, RAINBOW[5]); ctext(694, "Traffic light colors", "DV", 19, GRAY)
    rows_ = [("ROJO", "ALTO", "red: stop", (.93, .2, .2)), ("AMARILLO", "CUIDADO", "yellow: careful", (.98, .82, .1)), ("VERDE", "AVANZA", "green: go", (.2, .7, .3))]
    for i, (col_es, act, en, rgb) in enumerate(rows_):
        y = 520 - i * 200
        c.setFillColorRGB(*rgb); c.circle(130, y + 50, 62, stroke=0, fill=1)
        ctext(y + 62, act, "DVB", 46, NAVY, x=390); ctext(y + 24, f"{col_es.lower()}  =  {en}", "DV", 17, GRAY, x=390)
    end()

import trace_pages as tp
tp.init(c, end, ctext, W, H, NAVY, GRAY, RAINBOW + [RAINBOW[2]])
NUMW = [("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"), ("cinco", "five"),
        ("seis", "six"), ("siete", "seven"), ("ocho", "eight"), ("nueve", "nine"), ("diez", "ten"), ("rojo", "red"), ("azul", "blue"), ("amarillo", "yellow"), ("verde", "green"), ("rosado", "pink"), ("morado", "purple")]

PRON = [("tren", "train"), ("tren de carga", "freight train"), ("carro", "car"), ("auto", "car"), ("volteo", "dump truck"), ("volquete", "dump truck"), ("bombero", "firefighter"),
        ("camión de bomberos", "fire truck"), ("guagua escolar", "school bus"), ("autobús escolar", "school bus"), ("patrulla", "police car"), ("tractor", "tractor"),
        ("semáforo", "traffic light"), ("copa", "trophy"), ("estación", "station"), ("granjero", "farmer"), ("policía", "police officer"),
        ("campeón", "champion"), ("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"), ("cinco", "five"),
        ("seis", "six"), ("siete", "seven"), ("ocho", "eight"), ("nueve", "nine"), ("diez", "ten"), ("rojo", "red"), ("azul", "blue"), ("amarillo", "yellow"), ("verde", "green"), ("rosado", "pink"), ("morado", "purple")]

# ---- assembly ----
cover(); hello(); you(); trace_name(); tp.lines_page()
for i, (f, es, en, n, kind) in enumerate(ITEMS):
    picture_page(f, es, en)
    if kind == "c": count_page(f, es, en, n)
    elif kind == "t": trace_line_page(f, es, en, (i // 2) % 2)
    elif kind == "m": maze_page(f, es, en, 40 + i)
    else: lights_page()
maze_page("auto", "", "", 7)
for k in range(5): tp.numbers_page([2 * k + 1, 2 * k + 2], NUMW[2 * k:2 * k + 2], k)
tp.numbers_chart(10)
for k, grp in enumerate(["ABCD", "EFGH", "IJKL", "MNÑO", "PQRS", "TUVW", "XYZ"]): tp.letters_page(grp, k)
tp.alphabet_chart()
import pronounce
pronounce.guide_pages(c, lambda: None, end, ctext, None, W, H, NAVY, GRAY, RAINBOW, PRON, per_page=16, row=34, parent=True)
while (pages[0] + 6) % 4: draw_page("¡DIBUJA LO QUE QUIERAS!", "Draw whatever you like!")
colors_page()
draw_page("¡DIBUJA TU TREN!", "Draw your train!", "train")
draw_page("¡DIBUJA TU CARRO!", "Draw your car!", "car")
photo_frame()
certificate(); back()
c.save()
n = pages[0]
print("pages:", n)
if n % 4: sys.exit("page count not a multiple of 4")
