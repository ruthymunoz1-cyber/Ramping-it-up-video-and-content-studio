#!/usr/bin/env python3
"""Laila's personalized bilingual coloring booklet (US Letter, 56 pages, double-sided).
Toddler level (2.5 yrs): one big thick-line picture per page, one word, simple activities."""
import os, sys
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/laila/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"
OUT = HERE + "/laila/laila-booklet.pdf"
NAME = "Laila"
FROM = "Lita"   # what the grandkids call her

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GRAY = (.45, .45, .45)
RAINBOW = [(.93, .25, .25), (1, .6, .1), (.98, .8, .1), (.25, .7, .35), (.2, .5, .9)]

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
ITEMS = [("gatito", "GATITO", "kitten", 3), ("perrito", "PERRITO", "puppy", 2), ("patito", "PATITO", "duckling", 4),
         ("mariposa", "MARIPOSA", "butterfly", 1), ("flor", "FLOR", "flower", 5), ("sol", "SOL", "sun", 3),
         ("corazon", "CORAZÓN", "heart", 2), ("manzana", "MANZANA", "apple", 4), ("pez", "PEZ", "fish", 2),
         ("conejo", "CONEJITO", "bunny", 5), ("helado", "HELADO", "ice cream", 3), ("globo", "GLOBO", "balloon", 2),
         ("pastor", "PASTOR ALEMÁN", "German Shepherd", 2), ("muneca", "MUÑECA", "doll", 0), ("princesa", "PRINCESA", "princess", 3),
         ("castillo", "PRINCESA Y CASTILLO", "princess and castle", 2), ("jardin", "PRINCESA Y MARIPOSAS", "princess and butterflies", 4),
         ("baila", "PRINCESA BAILARINA", "dancing princess", 3), ("trono", "PRINCESA Y PERRITO", "princess and puppy", 5),
         ("canta", "¡A CANTAR!", "Let's sing!", 0), ("laila_perro", "LAILA Y SU PERRO", "Laila and her dog", 0)]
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
    size = 118; c.setFont("DVB", size)
    widths = [pdfmetrics.stringWidth(ch, "DVB", size) for ch in NAME.upper()]
    x = (W - sum(widths)) / 2; y = H - 175
    c.saveState()
    for ch, w, rgb in zip(NAME.upper(), widths, RAINBOW):
        t = c.beginText(x, y); t.setFont("DVB", size); t.setTextRenderMode(2)
        c.setLineJoin(1); c.setStrokeColorRGB(1, 1, 1); c.setLineWidth(9); col(rgb)
        t.textOut(ch); c.drawText(t); x += w
    c.restoreState()
    c.setFillColorRGB(1, 1, 1); c.roundRect(110, 38, W - 220, 78, 22, stroke=0, fill=1)
    ctext(80, "para colorear", "DVB", 26, NAVY); ctext(54, f"{NAME}'s Coloring Book", "DV", 17, GRAY)
    end()

def hello():
    frame_border()
    ctext(640, "¡HOLA,", "DVB", 70, RAINBOW[4]); ctext(560, f"{NAME.upper()}!", "DVB", 90, RAINBOW[0])
    ctext(500, f"Hello, {NAME}!", "DV", 26, GRAY)
    x = (W - 5 * 90) / 2
    for i, ch in enumerate(NAME.upper()):
        c.setFillColorRGB(*RAINBOW[i]); c.roundRect(x + i * 90 + 4, 300, 82, 100, 14, stroke=0, fill=1)
        ctext(322, ch, "DVB", 60, (1, 1, 1), x=x + i * 90 + 45)
    ctext(200, "Este libro es para ti.", "DVB", 26, NAVY); ctext(168, "This book is for you.", "DV", 18, GRAY)
    ctext(110, f"Con cariño, {FROM}", "DV", 18, NAVY)
    end()

def you():
    ctext(730, "ESTA ERES TÚ", "DVB", 38, RAINBOW[0]); ctext(700, "This is you!", "DV", 20, GRAY)
    put(img("laila"), 66, 70, h=610)
    end()

def trace_name():
    frame_border()
    ctext(715, "Sigue las letras", "DVB", 30, NAVY); ctext(688, "Trace the letters", "DV", 18, GRAY)
    size = 128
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

COUNTN = {"gatito": ("m", "gatitos", "kittens"), "patito": ("m", "patitos", "ducklings"), "flor": ("f", "flores", "flowers"),
          "corazon": ("m", "corazones", "hearts"), "pez": ("m", "peces", "fish"), "helado": ("m", "helados", "ice creams"),
          "pastor": ("m", "pastores alemanes", "German Shepherds"), "princesa": ("f", "princesas", "princesses"),
          "castillo": ("f", "princesas", "princesses"), "jardin": ("f", "princesas", "princesses"),
          "baila": ("f", "princesas", "princesses"), "trono": ("f", "princesas", "princesses")}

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
    ctext(640, "¡MUY BIEN,", "DVB", 54, RAINBOW[0]); ctext(570, f"{NAME.upper()}!", "DVB", 80, RAINBOW[4])
    ctext(525, f"Great job, {NAME}!", "DV", 26, GRAY)
    put(cropped("sol"), 241, 300, w=130)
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

PORTRAIT = "canta"
def photo_frame():
    ctext(725, f"¡ESTA ES {NAME.upper()}!", "DVB", 34, RAINBOW[2]); ctext(697, f"This is {NAME}!", "DV", 20, GRAY)
    c.setStrokeColorRGB(*RAINBOW[2]); c.setLineWidth(10); c.setDash(3, 14); c.setLineCap(1)
    c.roundRect(90, 150, W - 180, 500, 20); c.setDash()
    sm = img("laila_color"); ih = 470; iw = ih * sm.size[0] / sm.size[1]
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

import trace_pages as tp
tp.init(c, end, ctext, W, H, NAVY, GRAY, RAINBOW + [RAINBOW[0]])
NUMW = [("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"), ("cinco", "five"), ("rojo", "red"), ("azul", "blue"), ("amarillo", "yellow"), ("verde", "green"), ("rosado", "pink"), ("morado", "purple")]

PRON = [("gatito", "kitten"), ("perrito", "puppy"), ("patito", "duckling"), ("mariposa", "butterfly"), ("flor", "flower"), ("sol", "sun"),
        ("corazón", "heart"), ("manzana", "apple"), ("pez", "fish"), ("conejito", "bunny"), ("helado", "ice cream"), ("globo", "balloon"),
        ("pastor alemán", "German Shepherd"), ("muñeca", "doll"), ("princesa", "princess"), ("castillo", "castle"), ("bailarina", "dancer"),
        ("trono", "throne"), ("cantar", "to sing"), ("uno", "one"), ("dos", "two"), ("tres", "three"), ("cuatro", "four"), ("cinco", "five"), ("rojo", "red"), ("azul", "blue"), ("amarillo", "yellow"), ("verde", "green"), ("rosado", "pink"), ("morado", "purple")]

# ---- assembly ----
cover(); hello(); you(); trace_name()
for i, (f, es, en, n) in enumerate(ITEMS):
    picture_page(f, es, en)
    if (i < 12 and i % 2 == 0) or (i >= 12 and n): count_page(f, es, en, n)
    else: trace_line_page(f, es, en, (i // 2) % 2)
draw_page("¡DIBUJA UNA FLOR!", "Draw a flower!", "flower")
draw_page("¡DIBUJA UN PERRITO!", "Draw a puppy!", "dog")
draw_page("¡DIBUJA UNA PRINCESA!", "Draw a princess!", "princess")
tp.numbers_page([1, 2, 3], NUMW[:3], 0); tp.numbers_page([4, 5], NUMW[3:], 3)
tp.letters_page("LAI", 1, "LAS LETRAS DE LAILA", "The letters in LAILA:  L - A - I - L - A"); tp.alphabet_chart()
import pronounce
pronounce.guide_pages(c, lambda: None, end, ctext, None, W, H, NAVY, GRAY, RAINBOW, PRON, per_page=16, row=34, parent=True)
while (pages[0] + 4) % 4: draw_page("¡DIBUJA LO QUE QUIERAS!", "Draw whatever you like!")
certificate(); colors_page(); photo_frame(); back()
c.save()
n = pages[0]
print("pages:", n)
if n % 4: sys.exit("page count not a multiple of 4")
