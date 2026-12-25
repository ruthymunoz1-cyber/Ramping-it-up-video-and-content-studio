#!/usr/bin/env python3
"""Chase's personalized book: THE WORLD IS YOURS / EL MUNDO ES TUYO (US Letter, saddle-stitch, English-first).
Family gift only (not for sale): Dominican (RD) and Spain (ES) Spanish words are tagged."""
import os, random, math, itertools
from collections import deque
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
import pronounce

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/world/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"
OUT = HERE + "/world/chase-booklet.pdf"
NAME = "Chase"
FROM = "Lita"

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold"), ("DVS", "DejaVuSerif-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GOLD = (.96, .73, .13); CORAL = (1, .42, .35)
GRAY = (.4, .4, .4); PURPLE = (.5, .3, .75); GREEN = (.2, .65, .35); BLUE = (.2, .45, .9); PINK = (.93, .32, .62)
SPC = (.35, .2, .55)

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle("The World Is Yours, Chase / El mundo es tuyo, Chase")
c.setAuthor("RAMP Linguistic Society Publishing")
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

# ------------------------------------------------------------------ picture data
# name: (title_en, title_es, fact_en, fact_es, words[(es, en) or (es_RD, en, es_ES)], color)
D = {
 "ostra": ("The world is your oyster", "El mundo es tuyo",
           "Shakespeare wrote “the world’s mine oyster” in The Merry Wives of Windsor, around 1600. It means: the whole world is full of chances for you.",
           "Significa: el mundo entero está lleno de oportunidades para ti.",
           [("la ostra", "oyster"), ("la perla", "pearl"), ("el mundo", "world")], TEAL),
 "golf": ("Golf", "El golf", "A full golf course has 18 holes, and par is usually 72. Patience wins.", "Un campo de golf completo tiene 18 hoyos.",
          [("el hoyo", "hole"), ("el palo", "club"), ("la bandera", "flag")], GREEN),
 "tenis": ("Tennis", "El tenis", "Tennis points go 0 (called “love”), 15, 30, 40, and game.", "En tenis se cuenta: cero, 15, 30, 40 y juego.",
           [("la raqueta", "racket"), ("la pelota", "ball"), ("la red", "net")], GREEN),
 "pista": ("Track and field", "El atletismo", "One lap of an outdoor track is 400 meters. Four laps is almost a mile.", "Una vuelta a la pista mide 400 metros.",
           [("correr", "to run"), ("la meta", "finish line / goal"), ("la valla", "hurdle")], GREEN),
 "danza": ("Modern dance", "Baile moderno", "Chase used to be a modern dancer. Dance builds balance, strength and creativity, and the stage lights make it magic.", "Chase bailaba danza moderna. El baile da equilibrio, fuerza y creatividad.",
           [("el baile", "dance"), ("el escenario", "stage"), ("saltar", "to leap")], GREEN),
 "a_nino": ("Road trip to St. Augustine", "Viaje en carro a San Agustín", "Chase was only 3 or 4 on our first road trip to St. Augustine. We saw the lighthouse and ate ice cream!", "Chase tenía solo 3 o 4 años en nuestro primer viaje a San Agustín.",
            [("el viaje", "trip"), ("el helado", "ice cream"), ("el faro", "lighthouse")], PURPLE),
 "baloncesto": ("Basketball memories", "Recuerdos de baloncesto", "Basketball was invented in 1891 by James Naismith, who first used peach baskets.", "El baloncesto se inventó en 1891.",
                [("el balón", "ball"), ("el aro", "hoop"), ("la canasta", "basket")], GREEN),
 "equipo": ("Game-day gear", "El equipo deportivo", "Good gear helps, but good habits win games.", "El buen equipo ayuda, pero los buenos hábitos ganan.",
            [("el cronómetro", "stopwatch"), ("la botella", "bottle"), ("los tenis", "sneakers", "las zapatillas")], GREEN),
 "finanzas": ("The finance desk", "El escritorio de finanzas", "Money grows when you plan it: save, invest and keep learning.", "El dinero crece cuando lo planeas.",
              [("el dinero", "money"), ("el presupuesto", "budget"), ("el ahorro", "savings")], GOLD),
 "toro": ("Bull and bear", "El toro y el oso", "A bull market means prices are rising. A bear market means prices are falling.", "Mercado alcista: los precios suben. Bajista: bajan.",
          [("el toro", "bull"), ("el oso", "bear"), ("la bolsa", "stock market")], GOLD),
 "inversion": ("The money tree", "El árbol del dinero", "Compound interest means you earn interest on your interest. Time is the secret.", "El interés compuesto: ganas interés sobre tu interés.",
               [("la inversión", "investment"), ("el interés", "interest"), ("el crecimiento", "growth")], GOLD),
 "mesero": ("Fine-dining server", "El mesero", "Great service is a craft: timing, memory and kindness.", "El buen servicio es un arte: tiempo, memoria y amabilidad.",
            [("el mesero", "waiter", "el camarero"), ("la bandeja", "tray"), ("la propina", "tip")], CORAL),
 "mesa": ("The table setting", "La mesa", "At a formal table, you start with the fork farthest out and work in.", "En una mesa formal, empiezas por el tenedor de afuera.",
          [("el tenedor", "fork"), ("el cuchillo", "knife"), ("la servilleta", "napkin")], CORAL),
 "postre": ("Dessert time", "La hora del postre", "The word “dessert” comes from the French desservir, “to clear the table.”", "«Dessert» viene del francés desservir: «quitar la mesa».",
            [("el postre", "dessert"), ("el café", "coffee"), ("la fresa", "strawberry")], CORAL),
 "a_augustine": ("St. Augustine with Lita", "San Agustín con Lita", "St. Augustine, Florida, was founded in 1565. The old fort is called Castillo de San Marcos.", "San Agustín, Florida, se fundó en 1565.",
                 [("el castillo", "castle"), ("el cañón", "cannon"), ("la bahía", "bay")], PURPLE),
 "augustine": ("Old town, St. Augustine", "El casco antiguo", "The St. Augustine Lighthouse is painted with black and white spiral stripes.", "El faro de San Agustín tiene rayas en espiral.",
               [("el faro", "lighthouse"), ("la calle", "street"), ("el carruaje", "carriage")], PURPLE),
 "a_paris": ("Bucket list: coffee in Paris with Lita", "Lista de deseos: un café en París con Lita", "The Eiffel Tower was finished in 1889. It was meant to stand only 20 years.", "La torre Eiffel se terminó en 1889.",
             [("el cruasán", "croissant"), ("el café", "café"), ("el chocolate caliente", "hot chocolate")], PURPLE),
 "paris": ("Paris, city of light (our bucket list)", "París, ciudad luz (nuestra lista de deseos)", "The glass pyramid of the Louvre museum opened in 1989.", "La pirámide de cristal del Louvre se abrió en 1989.",
           [("la pirámide", "pyramid"), ("el río", "river"), ("la bicicleta", "bicycle")], PURPLE),
 "a_esqui": ("Skiing in Spain, last year", "Esquiando en España, el año pasado", "Sierra Nevada, near Granada, is one of the southernmost ski resorts in Europe.", "Sierra Nevada, cerca de Granada, tiene esquí.",
             [("esquiar", "to ski"), ("la nieve", "snow"), ("el telesilla", "chairlift")], PURPLE),
 "zona_colonial": ("Zona Colonial, Santo Domingo", "La Zona Colonial", "Santo Domingo’s old city is a UNESCO World Heritage Site.", "La ciudad vieja de Santo Domingo es Patrimonio Mundial.",
                   [("la catedral", "cathedral"), ("la calle", "street"), ("el carro", "car", "el coche")], TEAL),
 "playa_rd": ("A Dominican beach", "Una playa dominicana", "The Dominican Republic shares the island of Hispaniola with Haiti.", "La República Dominicana comparte la isla con Haití.",
              [("la playa", "beach"), ("la palmera", "palm tree"), ("la hamaca", "hammock")], TEAL),
 "machu": ("Machu Picchu, Peru", "Machu Picchu, Perú", "The Inca built Machu Picchu in the 1400s, high in the Andes mountains.", "Los incas construyeron Machu Picchu en los Andes.",
           [("la montaña", "mountain"), ("la llama", "llama"), ("la terraza", "terrace")], TEAL),
 "tokio": ("Japan", "Japón", "Japan’s bullet trains, the Shinkansen, started running in 1964.", "Los trenes bala de Japón empezaron en 1964.",
           [("el tren bala", "bullet train"), ("el cerezo", "cherry tree"), ("la pagoda", "pagoda")], TEAL),
 "santorini": ("Santorini, Greece", "Santorini, Grecia", "Santorini is a Greek island shaped by a giant volcanic eruption long ago.", "Santorini es una isla griega formada por un volcán.",
               [("la isla", "island"), ("el molino de viento", "windmill"), ("la cúpula", "dome")], TEAL),
 "cristo": ("Christ the Redeemer, Rio", "El Cristo Redentor, Río", "The statue in Rio de Janeiro is 30 meters tall (about 98 feet) and opened in 1931.", "La estatua de Río mide 30 metros y se inauguró en 1931.",
            [("el Cristo Redentor", "Christ the Redeemer"), ("la bahía", "bay"), ("el teleférico", "cable car")], TEAL),
 "pasaporte": ("Packed and ready", "Listo para viajar", "A passport is your ticket to adventure, and the stamps tell your story.", "El pasaporte es tu boleto a la aventura.",
               [("el pasaporte", "passport"), ("la maleta", "suitcase"), ("la brújula", "compass")], TEAL),
 "nueva_york": ("New York City", "Nueva York", "The Statue of Liberty was a gift from France, dedicated in 1886.", "La Estatua de la Libertad fue un regalo de Francia (1886).",
                [("la estatua", "statue"), ("el puente", "bridge"), ("el rascacielos", "skyscraper")], TEAL),
 "barcelona": ("Barcelona, Spain", "Barcelona, España", "Work on the Sagrada Família began in 1882 and is still going.", "La Sagrada Familia empezó en 1882 y sigue en obras.",
               [("la torre", "tower"), ("el banco", "bench"), ("el tranvía", "tram")], TEAL),
 "globo": ("Seven landmarks, one world", "Siete monumentos, un mundo", "Where will you go next? The world is waiting.", "¿Adónde irás ahora? El mundo te espera.",
           [("el globo terráqueo", "globe"), ("el avión", "airplane"), ("el mundo", "world")], TEAL),
}
FES = {
 "ostra": "Shakespeare escribió «el mundo es mi ostra» en Las alegres comadres de Windsor, hacia 1600. Significa: el mundo entero está lleno de oportunidades para ti.",
 "golf": "Un campo de golf completo tiene 18 hoyos y el par suele ser 72. La paciencia gana.",
 "tenis": "En tenis se cuenta: cero (en inglés, «love»), 15, 30, 40 y juego.",
 "pista": "Una vuelta a la pista mide 400 metros. Cuatro vueltas son casi una milla.",
 "danza": "Fuiste bailarín de danza moderna. El baile da equilibrio, fuerza y creatividad, y las luces del escenario lo hacen mágico.",
 "baloncesto": "El baloncesto lo inventó James Naismith en 1891; al principio usó cestos de duraznos.",
 "equipo": "El buen equipamiento ayuda, pero los buenos hábitos ganan.",
 "finanzas": "El dinero crece cuando lo planeas: ahorra, invierte y sigue aprendiendo.",
 "toro": "Mercado alcista: los precios suben. Mercado bajista: los precios bajan.",
 "inversion": "Interés compuesto: ganas interés sobre tu interés. El tiempo es el secreto.",
 "mesero": "El buen servicio es un arte: buen ritmo, memoria y amabilidad.",
 "mesa": "En una mesa formal, empiezas por el tenedor de afuera y sigues hacia adentro.",
 "a_nino": "Tenías solo 3 o 4 años en nuestro primer viaje por carretera a San Agustín. ¡Vimos el faro y comimos helado!",
 "a_augustine": "San Agustín, Florida, se fundó en 1565. El viejo fuerte se llama Castillo de San Marcos.",
 "augustine": "El faro de San Agustín está pintado con rayas espirales negras y blancas.",
 "a_paris": "La torre Eiffel se terminó en 1889. Debía durar solo 20 años.",
 "paris": "La pirámide de cristal del museo del Louvre se abrió en 1989.",
 "a_esqui": "Sierra Nevada, cerca de Granada, es una de las estaciones de esquí más al sur de Europa.",
 "zona_colonial": "La ciudad vieja de Santo Domingo es Patrimonio Mundial de la UNESCO.",
 "playa_rd": "La República Dominicana comparte la isla de La Española con Haití.",
 "machu": "Los incas construyeron Machu Picchu en el siglo XV, en lo alto de los Andes.",
 "tokio": "Los trenes bala de Japón, el Shinkansen, empezaron a funcionar en 1964.",
 "santorini": "Santorini es una isla griega formada por una gran erupción volcánica hace mucho tiempo.",
 "cristo": "La estatua de Río de Janeiro mide 30 metros (unos 98 pies) y se inauguró en 1931.",
 "pasaporte": "El pasaporte es tu boleto a la aventura, y los sellos cuentan tu historia.",
 "nueva_york": "La Estatua de la Libertad fue un regalo de Francia, inaugurada en 1886.",
 "barcelona": "Las obras de la Sagrada Familia empezaron en 1882 y siguen hoy.",
}
FEN = {"danza": "You used to be a modern dancer. Dance builds balance, strength and creativity, and the stage lights make it magic.",
       "a_nino": "You were only 3 or 4 on our first road trip to St. Augustine. We saw the lighthouse and ate ice cream!"}
TES = {"equipo": "El equipamiento deportivo", "augustine": "El centro histórico", "a_nino": "Viaje por carretera a San Agustín"}
for _k, _v in FES.items():
    _t = list(D[_k]); _t[3] = _v
    if _k in FEN: _t[2] = FEN[_k]
    if _k in TES: _t[1] = TES[_k]
    D[_k] = tuple(_t)
for _k in ("augustine", "equipo"):
    if _k in TES and D[_k][1] != TES[_k]:
        _t = list(D[_k]); _t[1] = TES[_k]; D[_k] = tuple(_t)
SPAIN = {"las zapatillas": "lahs thah-pah-TEE-yahs"}

def word_box(x, w, es, en, es2=None):
    top = 86; c.setFillColorRGB(.96, .96, .96); c.roundRect(x, 34, w, top - 34, 10, fill=1, stroke=0)
    cx = x + w / 2
    if es2:
        ctext(68, es + "  RD", "DVB", 10.5, NAVY, x=cx); ctext(56, es2 + "  ES", "DVB", 10.5, PURPLE, x=cx); ctext(42, en, "DV", 9, GRAY, x=cx)
    else:
        ctext(64, es, "DVB", 12.5 if len(es) < 19 else 10, NAVY, x=cx); ctext(46, en, "DV", 10, GRAY, x=cx)

def picture_page(name):
    en, es, fen, fes, words, rgb = D[name]
    new()
    ctext(H - 42, en, "DVB", 22 if len(en) < 28 else 18, NAVY); ctext(H - 64, es, "DVB", 16 if len(es) < 28 else 14, PURPLE)
    c.drawImage(picture(name), 101, 158, 410, 547)
    y = para(0, 142, fen, "DV", 11, 480, center=True, lead=13, rgb=NAVY)
    para(0, 112, fes, "DV", 11, 480, center=True, lead=13, rgb=SPC)
    for k, wd in enumerate(words): word_box(50 + k * 175, 166, *wd)
    number()

CH = {1: ("Sports and Dance", "Deporte y baile", "Golf, tennis, track, basketball and the stage: the moves that shaped you. Color them, then give your brain a workout.",
          "Golf, tenis, atletismo, baloncesto y el escenario: los movimientos que te formaron. Coloréalos y ejercita tu mente.",
          [("el deporte", "sport"), ("ganar", "to win"), ("el equipo", "team"), ("el reto", "challenge")], GREEN),
      2: ("Money and Mind", "Dinero y mente", "Numbers, markets and smart choices. Color a little, then solve a few puzzles that reward sharp thinking.",
          "Números, mercados y decisiones inteligentes. Colorea un poco y resuelve acertijos.",
          [("ahorrar", "to save"), ("invertir", "to invest"), ("el riesgo", "risk"), ("la meta", "goal")], GOLD),
      3: ("The Restaurant", "El restaurante", "Great service is an art, and you practice it every week. Color the scenes and play with food words.",
          "El buen servicio es un arte. Colorea las escenas y juega con las palabras de la comida.",
          [("la cena", "dinner"), ("el menú", "menu"), ("el plato", "plate"), ("la cuenta", "the check")], CORAL),
      4: ("Adventures with Lita", "Aventuras con Lita", "St. Augustine, the snowy mountains of Spain, and Paris, still on our bucket list. Some of the best trips are the ones we take together.",
          "San Agustín, las montañas nevadas de España y París, que sigue en nuestra lista de deseos. Los mejores viajes son los que hacemos juntos.",
          [("el viaje", "trip"), ("el recuerdo", "memory"), ("juntos", "together"), ("la abuela", "grandmother")], PURPLE),
      6: ("Secret Missions", "Misiones secretas", "Agent Chase, your mission is waiting! Crack four clues, open the vault and find what Lita hid for you.",
          "Agente Chase, ¡tu misión te espera! Descifra cuatro pistas, abre la caja fuerte y encuentra lo que Lita escondió para ti.",
          [("la misión", "mission"), ("la pista", "clue"), ("el tesoro", "treasure"), ("la clave", "password")], CORAL),
      5: ("The World Is Yours", "El mundo es tuyo", "Santo Domingo, Machu Picchu, Tokyo, Santorini, Rio, New York and Barcelona. Color the places on your list, then crack the codes.",
          "Santo Domingo, Machu Picchu, Tokio, Santorini, Río, Nueva York y Barcelona. Colorea los lugares de tu lista y descifra los códigos.",
          [("viajar", "to travel"), ("descubrir", "to discover"), ("el mundo", "world"), ("la aventura", "adventure")], TEAL)}

def chapter_opener(n):
    en, es, ien, ies, words, rgb = CH[n]
    new()
    c.setFillColorRGB(*rgb); c.rect(0, H - 330, W, 330, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.circle(W / 2, H - 110, 52, fill=1, stroke=0)
    ctext(H - 128, str(n), "DVB", 52, rgb)
    ctext(H - 226, en, "DVB", 36 if len(en) < 14 else 30, (1, 1, 1)); ctext(H - 266, es, "DVB", 36 if len(es) < 14 else 30, (1, 1, 1))
    para(0, H - 390, ien, "DVB", 16, 440, center=True, rgb=NAVY, lead=23)
    para(0, H - 480, ies, "DV", 14, 440, center=True, rgb=SPC, lead=20)
    for k, (e, w) in enumerate(words):
        x = 78 + (k % 2) * 245; yy = H - 600 - (k // 2) * 80
        c.setFillColorRGB(.96, .96, .96); c.roundRect(x, yy - 20, 228, 62, 12, fill=1, stroke=0)
        ctext(yy + 14, e, "DVB", 16, NAVY, x=x + 114); ctext(yy - 8, w, "DV", 11, GRAY, x=x + 114)
    number()

# ------------------------------------------------------------------ front matter
def cover():
    new()
    sc = W / 768; hh = 1024 * sc
    c.drawImage(picture("portada"), 0, H - hh + (hh - H) / 2, W, hh)
    c.saveState(); c.setFillColorRGB(*NAVY); c.setFillAlpha(.8); c.roundRect(34, H - 262, W - 68, 226, 22, fill=1, stroke=0); c.restoreState()
    ctext(H - 84, "THE WORLD IS YOURS,", "DVB", 36, (1, 1, 1)); ctext(H - 126, "EL MUNDO ES TUYO,", "DVB", 36, GOLD)
    ctext(H - 216, NAME.upper(), "DVB", 80, (1, 1, 1))
    c.saveState(); c.setFillColorRGB(*NAVY); c.setFillAlpha(.85); c.roundRect(60, 28, W - 120, 56, 28, fill=1, stroke=0); c.restoreState()
    ctext(63, "Color · Think · Travel · Rest", "DVB", 16, (1, 1, 1)); ctext(42, "Colorea · Piensa · Viaja · Descansa", "DVB", 16, (1, 1, 1))

def welcome():
    new()
    ctext(H - 120, f"Hello, {NAME}!", "DVB", 46, NAVY); ctext(H - 160, f"¡Hola, {NAME}!", "DVB", 46, PURPLE)
    y = para(0, H - 225, "This book is just for you. Color when you need a break. Solve a puzzle when you want a challenge. Dream about the next place on your list.",
             "DV", 15.5, 450, center=True, lead=23)
    y = para(0, y - 4, "Este libro es solo para ti. Colorea cuando necesites un descanso, resuelve un acertijo cuando quieras un reto y sueña con tu próximo destino.",
             "DV", 15.5, 450, center=True, rgb=SPC, lead=23)
    for i, (lab, es, rgb) in enumerate([("COLOR", "colorea", PINK), ("THINK", "piensa", PURPLE), ("TRAVEL", "viaja", GOLD), ("REST", "descansa", TEAL)]):
        x = 90 + i * 144
        c.setFillColorRGB(*rgb); c.circle(x, y - 66, 34, fill=1, stroke=0)
        ctext(y - 76, lab[0], "DVB", 30, (1, 1, 1), x=x); ctext(y - 122, lab, "DVB", 12, NAVY, x=x); ctext(y - 137, es, "DV", 10.5, GRAY, x=x)
    ctext(210, "This book belongs to / Este libro es de:", "DV", 12, GRAY)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(1.5); c.line(150, 170, W - 150, 170)
    ctext(122, f"With love, {FROM}", "DVB", 20, PINK); ctext(98, "Con cariño, Lita", "DVB", 20, PURPLE)
    number()

def p_portrait():
    new()
    ctext(H - 90, "MEET YOUR CARTOON TWIN!", "DVB", 28, PINK); ctext(H - 118, "¡Conoce a tu gemelo animado!", "DVB", 18, PURPLE)
    x, y, w, h = (W - 300) / 2, 250, 300, 400
    c.setFillColorRGB(*GOLD); c.roundRect(x - 10, y - 10, w + 20, h + 20, 26, fill=1, stroke=0)
    c.saveState(); p = c.beginPath(); p.roundRect(x, y, w, h, 20); c.clipPath(p, stroke=0, fill=0); c.drawImage(picture("retrato"), x, y, w, h); c.restoreState()
    para(0, 205, "You golf, serve, sprint, serve dinner with style and travel the world. Add your own sketch on a My Sketches page if you like.",
         "DV", 12.5, 430, center=True, lead=18, rgb=NAVY)
    para(0, 160, "Juegas golf, sacas en tenis, corres como un rayo, sirves la cena con estilo y viajas por el mundo. Si quieres, dibuja tu propio boceto en una página de dibujos.",
         "DV", 12.5, 430, center=True, lead=18, rgb=SPC)
    number()

def p_quote():
    new()
    ctext(H - 70, "A thought for the road", "DVB", 22, NAVY); ctext(H - 90, "Un pensamiento para el camino", "DV", 12, GRAY)
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(3); c.roundRect(60, 440, W - 120, 250, 20, fill=0, stroke=1)
    para(0, 645, "“The world is a book, and those who do not travel read only one page.”", "DVS", 21, 400, center=True, lead=30, rgb=NAVY)
    ctext(540, "Often attributed to Saint Augustine", "DV", 12, GRAY)
    ctext(522, "(yes, like the city we visited)", "DV", 11, GRAY)
    ctext(498, "Se le atribuye a menudo a san Agustín (sí, como la ciudad que visitamos)", "DV", 11, SPC)
    para(0, 400, "«El mundo es un libro, y quien no viaja lee solo una página.»", "DVS", 19, 400, center=True, rgb=PURPLE, lead=27)
    para(0, 305, "You have already turned a few pages. Keep reading.", "DVB", 15, 440, center=True, rgb=PURPLE, lead=21)
    para(0, 268, "Ya pasaste varias páginas. ¡Sigue leyendo!", "DV", 14, 440, center=True, rgb=SPC, lead=18)
    number()

# ------------------------------------------------------------------ brain games
def qpage(tg, rgb, en, es, ien, ies, qs, key):
    new(); y = header(tg, rgb, en, es, 28)
    y = instr(y, ien, ies)
    for k, item in enumerate(qs):
        q, a = item[0], item[1]; esq = item[2] if len(item) > 2 else None
        y -= 14
        c.setFillColorRGB(*rgb); c.circle(78, y + 4, 12, fill=1, stroke=0); ctext(y, str(k + 1), "DVB", 13, (1, 1, 1), x=78)
        y = para(102, y, q, "DV", 12.5, 450, lead=17.5, rgb=NAVY)
        if esq: y = para(102, y - 3, esq, "DV", 11.5, 450, lead=15.5, rgb=SPC)
        text(102, y - 8, "Answer / Respuesta:", "DVB", 11, GRAY); line_ans(230, y - 10, 200); y -= 34
    ANS[key] = [i[1] for i in qs]
    number()

def p_sportsmath():
    qpage("BRAIN GAME · ENGLISH", GREEN, "Sports Math", "Matemáticas deportivas", "Keep your pencil sharp. Show your work in the margins.", "Mantén el lápiz afilado. Muestra tu procedimiento en los márgenes.",
          [("A golf course has par 72. A friend shoots 38 on the front nine and 41 on the back nine. How many strokes over par did they shoot?", "7 over par (79 − 72)", "Un campo de golf tiene par 72. Un amigo hace 38 golpes en los primeros nueve hoyos y 41 en los últimos nueve. ¿Cuántos golpes sobre el par hizo?"),
           ("A hole is 400 yards long. Your drive goes 250 yards and your second shot goes 140 yards. How many yards are left to the hole?", "10 yards", "Un hoyo mide 400 yardas. Tu primer golpe llega a 250 yardas y el segundo a 140. ¿Cuántas yardas faltan para el hoyo?"),
           ("A tennis match: you win the first set 6–4, lose the second 3–6 and win the third 6–2. How many games did you win in total?", "15 games (6 + 3 + 6)", "En un partido de tenis ganas el primer set 6–4, pierdes el segundo 3–6 y ganas el tercero 6–2. ¿Cuántos juegos ganaste en total?"),
           ("You run 4 laps of a 400-meter track in 4 minutes and 40 seconds. What is your average time per lap, in seconds?", "70 seconds (280 ÷ 4)", "Corres 4 vueltas de una pista de 400 metros en 4 minutos y 40 segundos. ¿Cuál es tu tiempo promedio por vuelta, en segundos?")], "sportsmath")

def p_riddles_sports():
    new(); y = header("BRAIN GAME · ENGLISH", GREEN, "Sports Riddles", "Acertijos deportivos", 28)
    y = instr(y, "Think like a champion. Write your answers on the lines.", "Piensa como un campeón. Escribe tus respuestas en las líneas.")
    R = [("What has a net but catches no fish?", "A tennis court", "¿Qué tiene una red pero no atrapa peces?"), ("In tennis, what is the score of zero called?", "Love", "En tenis, ¿cómo se dice «cero» en inglés?"),
         ("I get bigger the more you take away from me. A golfer digs me. What am I?", "A hole", "Mientras más me quitan, más grande soy. Un golfista me cava. ¿Qué soy?"),
         ("You are running a race and you pass the runner in second place. What place are you in now?", "Second place (not first!)", "Corres una carrera y pasas al corredor que va en segundo lugar. ¿En qué lugar vas ahora?"),
         ("What has hands and a face, runs all day, but never goes anywhere? Coaches love to hold me.", "A stopwatch", "Tengo manos y cara, corro todo el día pero nunca llego a ninguna parte. A los entrenadores les encanta tenerme en la mano.")]
    for k, (q, a, esq) in enumerate(R):
        y -= 12
        c.setFillColorRGB(*GREEN); c.circle(78, y + 4, 12, fill=1, stroke=0); ctext(y, str(k + 1), "DVB", 13, (1, 1, 1), x=78)
        y = para(102, y, q, "DV", 12.5, 450, lead=17.5, rgb=NAVY); y = para(102, y - 2, esq, "DV", 11.5, 450, lead=15, rgb=SPC); line_ans(102, y - 10, 300); y -= 28
    ANS["riddles_sports"] = [a for _, a, _ in R]; number()

SPW = ["GOLF", "TENNIS", "TRACK", "HURDLE", "RACKET", "BIRDIE", "FAIRWAY", "SPRINT", "COURT", "MARATHON", "SWING", "RELAY"]
SPG, SPP = wordsearch(SPW, 14, 11, "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
def p_ws_sports():
    new(); y = header("BRAIN GAME · ENGLISH", GREEN, "Sports Word Search", "Sopa de letras deportiva", 26)
    y = instr(y, "Find all 12 words. They go across, down or diagonally (down-right).", "Encuentra las 12 palabras: en horizontal, vertical o diagonal (hacia abajo y a la derecha).")
    draw_grid(SPG, (W - 14 * 29) / 2, y - 6, 29, 15); yy = y - 6 - 14 * 29 - 24
    for k, w in enumerate(SPW): ctext(yy - (k // 6) * 22, w, "DVB", 11, NAVY, x=70 + (k % 6) * 94) if False else text(54 + (k % 6) * 88, yy - (k // 6) * 22, w, "DVB", 11, NAVY)
    ANS["ws_sports"] = [pos_text(SPP)]; number()

def p_finance():
    qpage("BRAIN GAME · ENGLISH", GOLD, "Money Math", "Matemáticas del dinero", "Smart investors do the math first.", "Los inversionistas inteligentes calculan primero.",
          [("You invest $1,000 at 10% interest per year, compounded yearly. How much do you have after 3 years?", "$1,331 ($1,100 → $1,210 → $1,331)", "Inviertes $1,000 al 10 % de interés anual compuesto. ¿Cuánto tienes después de 3 años?"),
           ("The Rule of 72 says money doubles in about 72 ÷ (interest rate) years. At 6% a year, about how many years to double?", "12 years (72 ÷ 6)", "La regla del 72 dice que el dinero se duplica en 72 ÷ (tasa de interés) años. Al 6 % anual, ¿en cuántos años se duplica?"),
           ("A stock costs $50. It rises 20%, then falls 20%. What does it cost now?", "$48 ($50 → $60 → $48)", "Una acción cuesta $50. Sube 20 % y luego baja 20 %. ¿Cuánto cuesta ahora?"),
           ("You save $200 every month for 2 years, with no interest. How much have you saved?", "$4,800 (200 × 24)", "Ahorras $200 cada mes durante 2 años, sin intereses. ¿Cuánto has ahorrado?")], "finance")

QUOTE = "THE WORLD IS A BOOK, AND THOSE WHO DO NOT TRAVEL READ ONLY ONE PAGE."
def p_crypto():
    rnd = random.Random(21); L = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    while True:
        P = L[:]; rnd.shuffle(P)
        if all(a != b for a, b in zip(L, P)): break
    enc = dict(zip(L, P))
    new(); y = header("BRAIN GAME · ENGLISH", GOLD, "Cryptogram", "Mensaje secreto", 28)
    y = instr(y, "Each letter has been swapped for another one. Crack the code to read the quote.", "Cada letra fue cambiada por otra.")
    y = para(0, y - 4, f"Clue: the coded letter {enc['T']} stands for T, and {enc['W']} stands for W.", "DVB", 12, 480, center=True, rgb=CORAL, lead=16)
    y -= 26; cw = 21; x = 56; lines = [[]]
    words = QUOTE.split(" "); cur = 0
    for wd in words:
        wl = len(wd) * cw + 14
        if cur + wl > 500: lines.append([]); cur = 0
        lines[-1].append(wd); cur += wl
    for ln in lines:
        x = 56
        for wd in ln:
            for ch in wd:
                if ch.isalpha(): ctext(y + 14, enc[ch], "DVB", 14, NAVY, x=x + cw / 2); c.setStrokeColorRGB(.5, .5, .5); c.setLineWidth(1.2); c.line(x + 2, y, x + cw - 2, y)
                else: ctext(y + 2, ch, "DVB", 14, NAVY, x=x + cw / 2)
                x += cw
            x += 14
        y -= 62
    ctext(y - 6, "Decoder (use it as scratch space)", "DVB", 12, GRAY); y -= 30
    for k, ch in enumerate(L):
        xx = 56 + (k % 13) * 38; yy = y - (k // 13) * 56
        c.setFillColorRGB(.96, .96, .96); c.roundRect(xx, yy - 22, 34, 44, 6, fill=1, stroke=0); ctext(yy + 8, enc[ch], "DVB", 13, NAVY, x=xx + 17)
        c.setStrokeColorRGB(.6, .6, .6); c.line(xx + 6, yy - 12, xx + 28, yy - 12)
    ANS["crypto"] = [QUOTE]; number()

def p_patterns():
    qs = [("2, 4, 8, 16, ___", "32 (double each time)"), ("1, 1, 2, 3, 5, 8, ___", "13 (add the last two)"), ("3, 6, 12, 24, ___", "48"),
          ("100, 90, 81, 73, 66, ___", "60 (subtract 10, 9, 8, 7, 6)"), ("1, 4, 9, 16, 25, ___", "36 (squares)"), ("2, 3, 5, 7, 11, ___", "13 (primes)")]
    new(); y = header("BRAIN GAME · NUMBERS", GOLD, "Number Patterns", "Patrones numéricos", 28)
    y = instr(y, "What number comes next? Say the rule out loud.", "¿Qué número sigue? Di la regla en voz alta.")
    for k, (q, a) in enumerate(qs):
        yy = y - 30 - k * 78
        c.setFillColorRGB(.96, .96, .96); c.roundRect(70, yy - 22, W - 140, 56, 12, fill=1, stroke=0)
        text(90, yy - 2, f"{k + 1}.", "DVB", 16, GOLD if False else (.85, .6, 0)); ctext(yy - 4, q, "DVB", 20, NAVY)
    ANS["patterns"] = [a for _, a in qs]; number()

MATCH_ES = [("la mesa", "table"), ("el tenedor", "fork"), ("la cuchara", "spoon"), ("el cuchillo", "knife"), ("la servilleta", "napkin"), ("el plato", "plate"), ("la propina", "tip"), ("la cuenta", "the check (bill)")]
def p_match():
    rnd = random.Random(5); en = [e for _, e in MATCH_ES]; order = list(range(8)); rnd.shuffle(order)
    new(); y = header("BRAIN GAME · ESPAÑOL", CORAL, "Restaurant Match", "Une las palabras", 28)
    y = instr(y, "Write the letter of the English word next to each Spanish word.", "Escribe la letra de la palabra en inglés.")
    for k, (es, _) in enumerate(MATCH_ES):
        yy = y - 28 - k * 52
        c.setFillColorRGB(.96, .96, .96); c.roundRect(60, yy - 14, 250, 40, 10, fill=1, stroke=0)
        text(74, yy, f"{k + 1}.  {es}", "DVB", 14, NAVY); line_ans(250, yy - 4, 44)
        c.setFillColorRGB(.96, .96, .96); c.roundRect(340, yy - 14, 210, 40, 10, fill=1, stroke=0)
        text(354, yy, f"{'ABCDEFGH'[k]}.  {en[order[k]]}", "DV", 13, GRAY)
    ANS["match"] = [f"{k + 1} = {'ABCDEFGH'[order.index(k)]}" for k in range(8)]
    ctext(y - 28 - 8 * 52 - 6, "Bonus: in Spain a waiter is “el camarero.” In the Dominican Republic, “el mesero.”", "DV", 10.5, PURPLE)
    ctext(y - 28 - 8 * 52 - 22, "Extra: en España, al mesero se le dice «camarero»; en la República Dominicana, «mesero».", "DV", 10.5, PURPLE); number()

def logic_solutions():
    P = ["Ana", "Beto", "Carlos", "Dani"]; Dh = ["soup", "salad", "steak", "fish"]; sols = []
    for perm in itertools.permutations(Dh):
        a = dict(zip(P, perm))
        if a["Ana"] in ("soup", "salad"): continue
        if a["Beto"] in ("steak", "fish"): continue
        if a["Carlos"] in ("fish",): continue
        if a["Dani"] in ("soup", "fish"): continue
        if a["Beto"] == "salad": continue
        if a["Carlos"] == "salad": continue
        sols.append(a)
    return sols
LOG = logic_solutions(); assert len(LOG) == 1, LOG
def p_logic():
    new(); y = header("BRAIN GAME · ENGLISH", CORAL, "Dinner Logic", "Lógica en la cena", 28)
    y = instr(y, "Four friends each ordered a different dish: soup, salad, steak or fish. Who ordered what?", "Cuatro amigos pidieron platos distintos: sopa, ensalada, carne o pescado. ¿Quién pidió qué?")
    cl = ["Ana ordered neither soup nor salad.", "Beto ordered neither steak nor fish.", "Carlos did not order fish.", "Dani ordered neither soup nor fish.",
          "Beto does not like cold food (salad is cold).", "Carlos was hungry, so he did not order the salad."]
    y -= 8
    cles = ["Ana no pidió ni sopa ni ensalada.", "Beto no pidió ni carne ni pescado.", "Carlos no pidió pescado.", "Dani no pidió ni sopa ni pescado.",
            "A Beto no le gusta la comida fría (la ensalada es fría).", "Carlos tenía hambre, así que no pidió ensalada."]
    for k, s in enumerate(cl): text(80, y - k * 32, f"{k + 1}.  {s}", "DV", 12.5, NAVY); text(98, y - k * 32 - 14, cles[k], "DV", 11, SPC)
    y -= len(cl) * 32 + 14
    cell = 84; x0 = (W - 5 * cell) / 2 + 0
    cols = ["", "soup", "salad", "steak", "fish"]; rows = ["Ana", "Beto", "Carlos", "Dani"]
    c.setStrokeColorRGB(.4, .4, .4); c.setLineWidth(1.5)
    for i in range(6): c.line(x0, y - i * 50 if i else y, x0 + 5 * cell, y - i * 50 if i else y) if False else None
    for r in range(5):
        for k in range(5):
            c.rect(x0 + k * cell, y - (r + 1) * 52, cell, 52, fill=0, stroke=1)
    for k, h in enumerate(cols): ctext(y - 32, h, "DVB", 13, NAVY, x=x0 + k * cell + cell / 2)
    for r, nm in enumerate(rows): ctext(y - (r + 1) * 52 - 32, nm, "DVB", 13, NAVY, x=x0 + cell / 2)
    ctext(y - 5 * 52 - 24, "Put ✕ for “no” and ○ for “yes”.", "DV", 11, GRAY)
    a = LOG[0]; ANS["logic"] = [", ".join(f"{k}: {v}" for k, v in a.items())]; number()

def p_ladders():
    new(); y = header("BRAIN GAME · ENGLISH", PURPLE, "Word Ladders", "Escaleras de palabras", 28)
    y = instr(y, "Change one letter at a time. Every step must be a real word.", "Cambia una letra a la vez.")
    L = [["COLD", "CORD", "CARD", "WARD", "WARM"], ["HEAD", "HEAL", "TEAL", "TELL", "TALL", "TAIL"]]
    for n, lad in enumerate(L):
        yy = y - 40 - n * 260
        for k, w in enumerate(lad):
            by = yy - k * 38
            c.setStrokeColorRGB(.5, .5, .5); c.setLineWidth(1.5); c.roundRect(W / 2 - 70, by - 8, 140, 32, 6, fill=0, stroke=1)
            if k in (0, len(lad) - 1): ctext(by + 2, w, "DVB", 18, PURPLE)
    ANS["ladders"] = [" → ".join(l) for l in L]; number()

def p_lateral():
    new(); y = header("BRAIN GAME · ENGLISH", PURPLE, "Lateral Thinking", "Pensamiento lateral", 28)
    y = instr(y, "The answer is never where you first look. Ask “what if?”", "La respuesta nunca está donde la buscas primero. Pregúntate «¿y si…?»")
    R = [("A man lives on the 20th floor. Every day he rides the elevator down. Coming home, he rides to the 10th floor and walks the rest, but on rainy days he rides all the way up. Why?",
          "He is too short to reach the 20th-floor button, but on rainy days he has an umbrella to press it."),
         ("Two men play chess five times. Each wins three games. There are no draws and no cheating. How?", "They were not playing each other."),
         ("A rooster lays an egg on top of a barn roof. Which way does it roll?", "Roosters do not lay eggs."),
         ("Forward I am heavy, but backward I am not. What am I?", "The word “ton” (backward: “not”).")]
    RES = ["Un hombre vive en el piso 20. Todos los días baja en el ascensor. Al volver, sube hasta el piso 10 y camina el resto, pero los días de lluvia sube hasta arriba. ¿Por qué?",
           "Dos hombres juegan ajedrez cinco veces. Cada uno gana tres partidas, sin empates y sin trampa. ¿Cómo?",
           "Un gallo pone un huevo en el techo de un granero. ¿Hacia qué lado rueda?",
           "Acertijo de palabras en inglés: hacia delante «ton» es una unidad de peso; al revés dice «not» (no)."]
    for k, (q, a) in enumerate(R):
        y -= 8
        c.setFillColorRGB(*PURPLE); c.circle(78, y + 4, 12, fill=1, stroke=0); ctext(y, str(k + 1), "DVB", 13, (1, 1, 1), x=78)
        y = para(102, y, q, "DV", 12, 455, lead=16.5, rgb=NAVY); y = para(102, y - 2, RES[k], "DV", 11, 455, lead=14.5, rgb=SPC); line_ans(102, y - 4, 340); y -= 22
    ANS["lateral"] = [a for _, a in R]; number()

SUD_P, SUD_S = sudoku9(7)
def p_sudoku():
    new(); y = header("BRAIN GAME · NUMBERS", TEAL, "Sudoku", "Sudoku", 30)
    y = instr(y, "Fill the grid so every row, column and 3×3 box holds 1 to 9 exactly once.", "Cada fila, columna y cuadro lleva del 1 al 9.")
    cell = 46; x0 = (W - 9 * cell) / 2; ytop = y - 10
    for r in range(9):
        for k in range(9):
            if SUD_P[r][k]: ctext(ytop - r * cell - cell * .68, str(SUD_P[r][k]), "DVB", 20, NAVY, x=x0 + k * cell + cell / 2)
    for i in range(10):
        c.setStrokeColorRGB(.2, .2, .2); c.setLineWidth(3 if i % 3 == 0 else .8)
        c.line(x0, ytop - i * cell, x0 + 9 * cell, ytop - i * cell); c.line(x0 + i * cell, ytop, x0 + i * cell, ytop - 9 * cell)
    number()

MZ, MZ_PATH = make_maze(16, 20, 9)
def p_maze():
    new(); y = header("BRAIN GAME · MAZE", TEAL, "Tee to Green", "Del tee al hoyo", 30)
    y = instr(y, "Find the path from the tee to the hole in one clean shot (no cheating through walls!).", "Encuentra el camino del tee al hoyo.")
    cell = 25; x0 = (W - 16 * cell) / 2; y0 = 70
    draw_maze(MZ, x0, y0, cell)
    ctext(y0 + 20 * cell + 6, "TEE", "DVB", 11, GREEN, x=x0 + cell / 2); ctext(y0 - 14, "HOLE", "DVB", 11, CORAL, x=x0 + 15.5 * cell)
    number()

CAES = [("Shift 3 (A becomes D)", caesar("THE WORLD IS YOUR OYSTER", 3), "THE WORLD IS YOUR OYSTER", 3),
        ("Shift 5, en español (sin Ñ)", caesar("VIAJA MUCHO Y APRENDE MUCHO", 5), "VIAJA MUCHO Y APRENDE MUCHO", 5),
        ("Find the shift! The last word is LITA.", caesar("I LOVE TRAVELING WITH LITA", 4), "I LOVE TRAVELING WITH LITA", 4)]
def p_caesar():
    new(); y = header("BRAIN GAME · EN / ES", TEAL, "Secret Codes", "Códigos secretos", 28)
    y = instr(y, "Each letter moved forward in the alphabet. Shift it back to decode.", "Cada letra avanzó en el alfabeto.")
    A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"; yy = y - 8
    for k, ch in enumerate(A): ctext(yy, ch, "DVB", 11, NAVY, x=62 + k * 18.8)
    for k, ch in enumerate(A): ctext(yy - 18, A[(k + 3) % 26], "DV", 11, CORAL, x=62 + k * 18.8)
    ctext(yy - 36, "(red row: shift 3)", "DV", 9.5, GRAY); yy -= 76
    for k, (lab, code, _, _) in enumerate(CAES):
        ctext(yy, f"{k + 1}.  {lab}", "DVB", 12, PURPLE); para(0, yy - 26, code, "DVB", 19, 470, center=True, lead=26, rgb=NAVY)
        line_ans(70, yy - 78, W - 140); yy -= 150
    ANS["caesar"] = [f"{k + 1}: {p} (shift {s})" for k, (_, _, p, s) in enumerate(CAES)]; number()

SW_ES = ["VIAJAR", "PLAYA", "MUNDO", "PASAPORTE", "MALETA", "AVION", "CIUDAD", "MONTAÑA", "ISLA", "MAPA"]
SW_EN = ["to travel", "beach", "world", "passport", "suitcase", "airplane", "city", "mountain", "island", "map"]
SEG, SEP = wordsearch(SW_ES, 13, 4)
def p_ws_es():
    new(); y = header("BRAIN GAME · ESPAÑOL", TEAL, "Sopa de letras", "Spanish word search", 28)
    y = instr(y, "Encuentra las 10 palabras de viaje. (No necesitas acentos, pero sí la Ñ.)", "Find the 10 travel words. (No accents needed, but keep the Ñ.)")
    draw_grid(SEG, (W - 13 * 30) / 2, y - 6, 30, 16); yy = y - 6 - 13 * 30 - 24
    for k, (w, e) in enumerate(zip(SW_ES, SW_EN)):
        text(54 + (k % 5) * 104, yy - (k // 5) * 34, w, "DVB", 11, NAVY); text(54 + (k % 5) * 104, yy - 12 - (k // 5) * 34, e, "DV", 8.5, GRAY)
    ANS["ws_es"] = [pos_text(SEP)]; number()

def p_riddles_es():
    new(); y = header("BRAIN GAME · ESPAÑOL", TEAL, "Adivinanzas", "Spanish riddles", 30)
    y = instr(y, "Lee, piensa y escribe la respuesta en español.", "Read, think and write the answer in Spanish.")
    R = [("Tengo ciudades pero no casas, bosques pero no árboles y ríos pero no agua. ¿Qué soy?", "I have cities but no houses, forests but no trees and rivers but no water.", "un mapa (a map)"),
         ("Tiene hojas pero no es un árbol, y cuenta historias. ¿Qué es?", "It has leaves but is not a tree, and it tells stories.", "un libro (a book)"),
         ("Vuelo sin alas y lloro sin ojos. ¿Qué soy?", "I fly without wings and I cry without eyes.", "una nube (a cloud)"),
         ("Si me nombras, desaparezco. ¿Qué soy?", "If you say my name, I disappear.", "el silencio (silence)")]
    for k, (q, en, a) in enumerate(R):
        y -= 10
        c.setFillColorRGB(*TEAL); c.circle(78, y + 4, 12, fill=1, stroke=0); ctext(y, str(k + 1), "DVB", 13, (1, 1, 1), x=78)
        y = para(102, y, q, "DVB", 12.5, 455, lead=17, rgb=NAVY); y = para(102, y - 1, en, "DV", 9.5, 455, lead=12.5, rgb=GRAY); line_ans(102, y - 8, 320); y -= 32
    ANS["riddles_es"] = [a for _, _, a in R]; number()

DOS = [("el carro", "el coche", "car"), ("la guagua", "el autobús", "bus"), ("el celular", "el móvil", "cell phone"), ("la computadora", "el ordenador", "computer"),
       ("los tenis", "las zapatillas", "sneakers"), ("el jugo", "el zumo", "juice"), ("el mesero", "el camarero", "waiter"), ("los lentes de sol", "las gafas de sol", "sunglasses"),
       ("el boleto", "el billete", "ticket")]
def p_dos1():
    new(); y = header("DISCOVER", PURPLE, "Two Worlds, Two Words", "Dos mundos, dos palabras", 26)
    y = instr(y, "Spanish changes from place to place. Both ways are correct! You have family in both worlds.", "El español cambia de un lugar a otro. ¡Las dos formas son correctas!")
    c.setFillColorRGB(*PINK); c.roundRect(46, y - 22, 200, 30, 10, fill=1, stroke=0); ctext(y - 12, "República Dominicana (RD)", "DVB", 11.5, (1, 1, 1), x=146)
    c.setFillColorRGB(*PURPLE); c.roundRect(366, y - 22, 200, 30, 10, fill=1, stroke=0); ctext(y - 12, "España (ES)", "DVB", 12, (1, 1, 1), x=466)
    ctext(y - 12, "English", "DVB", 11, GRAY)
    for k, (a, b, en) in enumerate(DOS):
        yy = y - 58 - k * 46
        c.setFillColorRGB(.96, .96, .96); c.roundRect(46, yy - 14, 520, 38, 8, fill=1, stroke=0)
        ctext(yy, a, "DVB", 14, NAVY, x=146); ctext(yy, en, "DV", 11, GRAY); ctext(yy, b, "DVB", 14, PURPLE, x=466)
    number()
DOSQ = [("el ordenador", "ES"), ("la guagua", "RD"), ("el zumo", "ES"), ("la computadora", "RD"), ("el coche", "ES"), ("el carro", "RD"), ("las zapatillas", "ES"), ("el mesero", "RD")]
def p_dos2():
    new(); y = header("BRAIN GAME · ESPAÑOL", PURPLE, "Who Says It?", "¿Quién lo dice?", 30)
    y = instr(y, "Write RD (Dominican Republic) or ES (Spain) next to each word.", "Escribe RD o ES.")
    for k, (w, a) in enumerate(DOSQ):
        yy = y - 34 - k * 56
        c.setFillColorRGB(.96, .96, .96); c.roundRect(110, yy - 16, 392, 44, 10, fill=1, stroke=0)
        text(130, yy, f"{k + 1}.  {w}", "DVB", 16, NAVY); line_ans(400, yy - 4, 80)
    ANS["dos2"] = [f"{w} = {a}" for w, a in DOSQ]; number()

MIS = [("MISSION 1 · MISIÓN 1", "The Striped Tower", "La torre de rayas",
        "I stand beside the sea with a light that spins at night. I am painted with black and white spirals, and I guide ships safely home. What am I?",
        "Estoy junto al mar con una luz que gira de noche. Tengo rayas en espiral y guío a los barcos a casa. ¿Qué soy? (answer in English / responde en inglés)", "LIGHTHOUSE", "L"),
       ("MISSION 2 · MISIÓN 2", "Surrounded by Water", "Rodeada de agua",
        "I am surrounded by water on every side. I have beaches and palm trees, and the Dominican Republic covers much of one like me. What am I? (answer in Spanish)",
        "Estoy rodeada de agua por todas partes. Tengo playas y palmeras. La República Dominicana ocupa buena parte de una como yo. ¿Qué soy? (responde en español)", "ISLA", "I"),
       ("MISSION 3 · MISIÓN 3", "Scrambled Postcard", "Postal revuelta",
        "Unscramble the letters to find what Chase loves to do around the world:   R A V E T L",
        "Ordena las letras para descubrir lo que a Chase le encanta hacer por el mundo (en inglés).", "TRAVEL", "T"),
       ("MISSION 4 · MISIÓN 4", "The Last Clue", "La última pista",
        "Unscramble these letters to form a Spanish word (what you live in this book!):   T U N A V E R A   (answer in Spanish)",
        "Ordena las letras para formar una palabra en español (¡lo que vives en este libro!).", "AVENTURA", "A")]
assert sorted("RAVETL") == sorted("TRAVEL") and sorted("TUNAVERA") == sorted("AVENTURA")
def p_mission_brief():
    new(); y = header("SECRET MISSION · MISIÓN SECRETA", CORAL, "The Golden Compass", "La brújula dorada", 30)
    y = instr(y, "Lita hid the Golden Compass in a vault. The vault opens with a four-letter password. Solve four missions: each gives you one letter.",
              "Lita escondió la brújula dorada en una caja fuerte. Se abre con una clave de cuatro letras. Cada misión te da una letra.")
    x0, y0, w, h = 70, 100, 470, y - 20 - 100
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.roundRect(x0, y0, w, h, 14, fill=0, stroke=1)
    pts = [(x0 + 90, y0 + 80), (x0 + 210, y0 + 170), (x0 + 280, y0 + 120), (x0 + 290, y0 + h - 90)]
    labs = ["Lighthouse / Faro", "Island / Isla", "Travel / Viaje", "Adventure / Aventura"]
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(3); c.setDash(6, 6)
    for a, b in zip(pts, pts[1:]): c.line(*a, *b)
    vx, vy = x0 + 100, y0 + h - 80
    c.line(*pts[-1], vx, vy); c.setDash()
    for k, ((px, py), lab) in enumerate(zip(pts, labs)):
        c.setStrokeColorRGB(*NAVY); c.setLineWidth(2.5); c.circle(px, py, 20, fill=0, stroke=1); ctext(py - 6, str(k + 1), "DVB", 18, NAVY, x=px)
        text(px + 26, py - 4, lab, "DVB", 10.5, PURPLE)
    cx, cy = x0 + w - 50, y0 + 52
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.circle(cx, cy, 34, fill=0, stroke=1)
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)): c.line(cx, cy, cx + dx * 34, cy + dy * 34)
    ctext(cy + 40, "N", "DVB", 11, NAVY, x=cx)
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(5)
    c.line(vx - 16, vy - 16, vx + 16, vy + 16); c.line(vx - 16, vy + 16, vx + 16, vy - 16); ctext(vy - 36, "VAULT / CAJA FUERTE", "DVB", 10.5, CORAL, x=vx)
    ctext(y0 - 20, "Color the map, then follow the dotted trail! / ¡Colorea el mapa y sigue el camino punteado!", "DV", 10.5, GRAY)
    number()
def p_mission(k):
    tg, en, es, q1, q2, ans, letter = MIS[k]
    new(); y = header(tg, CORAL, en, es, 30)
    y -= 10
    c.setFillColorRGB(.97, .95, .9); c.roundRect(60, y - 200, W - 120, 210, 16, fill=1, stroke=0)
    para(0, y - 28, q1, "DVB", 14.5, 440, center=True, lead=21, rgb=NAVY)
    para(0, y - 120, q2, "DV", 13, 440, center=True, lead=19, rgb=(.35, .2, .55))
    y -= 262
    ctext(y, "Your answer / Tu respuesta:", "DVB", 14, NAVY); line_ans(150, y - 40, W - 300)
    ctext(y - 100, "The FIRST letter of your answer goes in the vault.", "DV", 13, NAVY)
    ctext(y - 120, "La PRIMERA letra de tu respuesta va en la caja fuerte.", "DV", 13, PURPLE)
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(3); c.roundRect(W / 2 - 40, y - 240, 80, 80, 12, fill=0, stroke=1)
    ctext(y - 270, "Letter %d / Letra %d" % (k + 1, k + 1), "DVB", 12, CORAL)
    ANS["mission%d" % k] = ["%s -> letter %s" % (ans, letter)]; number()
def p_vault():
    new(); y = header("SECRET MISSION · MISIÓN SECRETA", CORAL, "The Vault", "La caja fuerte", 32)
    y = instr(y, "Write your four letters in order to open the vault.", "Escribe tus cuatro letras en orden para abrir la caja fuerte.")
    cx, cy = W / 2, y - 190
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(5); c.roundRect(cx - 190, cy - 160, 380, 330, 24, fill=0, stroke=1)
    c.setLineWidth(2); c.circle(cx + 120, cy + 100, 26, fill=0, stroke=1); c.circle(cx + 120, cy + 100, 8, fill=0, stroke=1)
    for k in range(4):
        bx = cx - 140 + k * 72; c.setStrokeColorRGB(*CORAL); c.setLineWidth(3); c.roundRect(bx, cy - 20, 60, 70, 10, fill=0, stroke=1)
        ctext(cy - 52, str(k + 1), "DVB", 12, GRAY, x=bx + 30)
    para(0, cy - 100, "When the vault opens, the Golden Compass points to your next adventure!", "DVB", 12.5, 340, center=True, lead=17, rgb=NAVY)
    para(0, cy - 140, "Cuando se abra la caja fuerte, ¡la brújula dorada te señalará tu próxima aventura!", "DV", 12, 340, center=True, lead=16, rgb=(.35, .2, .55))
    ctext(150, "A note from Lita is waiting inside / Adentro te espera una nota de Lita:", "DV", 11.5, GRAY)
    c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.2)
    for k in range(3): c.line(90, 120 - k * 28, W - 90, 120 - k * 28)
    ANS["vault"] = ["LITA (L: LIGHTHOUSE, I: ISLA, T: TRAVEL, A: AVENTURA)"]; number()

# ------------------------------------------------------------------ calm, goals, mementos
def p_calm():
    new(); tag("TAKE FIVE", TEAL)
    ctext(H - 110, "A Little Pause", "DVB", 30, NAVY); ctext(H - 136, "Una pequeña pausa", "DVB", 18, PURPLE)
    para(0, H - 178, "Trace the square with your finger. Breathe in for 4, hold for 4, breathe out for 4, hold for 4. Do it a few times, then pick up a pencil and color.", "DV", 13, 440, center=True, lead=19, rgb=NAVY)
    para(0, H - 250, "Traza el cuadrado con el dedo. Inhala 4, sostén 4, exhala 4, sostén 4. Repite y luego colorea.", "DV", 10.5, 440, center=True, lead=15, rgb=GRAY)
    x0, y0, s = 171, 170, 270
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(5); c.roundRect(x0, y0, s, s, 18, fill=0, stroke=1)
    for t, (lab, es, px, py) in enumerate([("BREATHE IN", "inhala", x0 + s / 2, y0 + s + 14), ("HOLD", "sostén", x0 + s + 14, y0 + s / 2), ("BREATHE OUT", "exhala", x0 + s / 2, y0 - 22), ("HOLD", "sostén", x0 - 14, y0 + s / 2)]):
        if t in (1, 3):
            c.saveState(); c.translate(px, py); c.rotate(-90 if t == 1 else 90); ctext(0, f"{lab} · {es}", "DVB", 11, TEAL, x=0); c.restoreState()
        else: ctext(py, f"{lab} · {es}", "DVB", 11, TEAL, x=px)
    ctext(y0 + s / 2 - 25, "4", "DVB", 80, (.72, .92, .92)); number()

def p_bucket():
    new(); y = header("DREAM BIG", GOLD, "My Next Adventures", "Mis próximas aventuras", 28)
    y = instr(y, "Ten places I want to see. Number one goes first!", "Diez lugares que quiero conocer.")
    for k in range(10):
        yy = y - 22 - k * 50; text(70, yy, f"{k + 1}.", "DVB", 16, (.85, .6, 0)); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.3); c.line(112, yy - 4, W - 70, yy - 4)
    number()

def p_postcard():
    new(); y = header("WRITE", CORAL, "A Postcard", "Una postal", 30)
    y = instr(y, "Write Lita a postcard from your next adventure.", "Escríbele una postal a Lita desde tu próxima aventura.")
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(3); c.roundRect(54, 90, W - 108, y - 110, 16, fill=0, stroke=1)
    c.setDash(3, 5); c.line(W / 2 + 20, 110, W / 2 + 20, y - 40); c.setDash()
    text(74, y - 50, "Dear Lita,  /  Querida Lita:", "DVB", 13, NAVY)
    for k in range(7): c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1); c.line(74, y - 90 - k * 38, W / 2 + 4, y - 90 - k * 38)
    c.setStrokeColorRGB(*CORAL); c.setLineWidth(2); c.rect(W - 130, y - 100, 60, 70, fill=0, stroke=1); ctext(y - 70, "stamp", "DV", 10, GRAY, x=W - 100)
    for k in range(4): c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1); c.line(W / 2 + 40, y - 150 - k * 40, W - 74, y - 150 - k * 40)
    number()

def p_mydraw(title="My Sketches", es="Mis dibujos"):
    new(); tag("MY IDEAS", TEAL); ctext(H - 110, title, "DVB", 30, NAVY); ctext(H - 134, es, "DV", 15, GRAY)
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(3); c.setDash(3, 8); c.setLineCap(1); c.roundRect(70, 80, W - 140, H - 260, 18, fill=0, stroke=1); c.setDash(); number()

def p_certificate():
    new()
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(8); c.rect(36, 36, W - 72, H - 72, fill=0, stroke=1)
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(2); c.rect(50, 50, W - 100, H - 100, fill=0, stroke=1)
    ctext(H - 140, "CERTIFICATE", "DVB", 38, TEAL); ctext(H - 176, "OF WORLD EXPLORER", "DVB", 26, NAVY); ctext(H - 206, "CERTIFICADO DE EXPLORADOR DEL MUNDO", "DVB", 17, PURPLE)
    ctext(H - 300, "This certificate is awarded to / Este certificado es para", "DV", 13, GRAY)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.line(130, H - 384, W - 130, H - 384)
    ctext(H - 376, NAME, "DVB", 58, TEAL)
    para(0, H - 440, "for competing, working hard, thinking big, traveling far and solving challenges in two languages.", "DV", 15, 410, center=True, lead=22, rgb=NAVY)
    para(0, H - 505, "por competir, esforzarse, pensar en grande, viajar lejos y resolver retos en dos idiomas.", "DV", 15, 410, center=True, lead=22, rgb=SPC)
    ctext(200, f"With love, {FROM}", "DVB", 17, NAVY); c.setStrokeColorRGB(*NAVY); c.line(190, 192, W - 190, 192); ctext(170, "Con cariño, Lita", "DVB", 15, PURPLE)
    simple_logo(W / 2, 80, 150)

def p_passport():
    new(); tag("TRAVEL", GOLD)
    ctext(H - 110, "Explorer Passport", "DVB", 26, NAVY); ctext(H - 136, "Pasaporte de explorador", "DVB", 18, PURPLE)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.rect(66, H - 380, 150, 176, fill=0, stroke=1)
    c.saveState(); p = c.beginPath(); p.rect(68, H - 378, 146, 172); c.clipPath(p, stroke=0, fill=0); c.drawImage(picture("retrato"), 68, H - 378, 146, 195); c.restoreState()
    for k, (es, v) in enumerate([("Name / Nombre", NAME), ("Favorite country / País favorito", ""), ("My dream trip / Mi viaje soñado", "")]):
        yy = H - 232 - k * 52
        text(240, yy, es, "DV", 10.5, GRAY); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.3); c.line(240, yy - 20, W - 66, yy - 20)
        if v: text(246, yy - 16, v, "DVB", 16, NAVY)
    ctext(H - 430, "STAMPS · SELLOS", "DVB", 12, GRAY)
    for k, s in enumerate(["St. Augustine", "France", "Spain", "Dominican Rep.", "Peru", "Japan", "Greece", "Brazil", "New York", "My next trip", "?", "?"]):
        x = 66 + (k % 4) * 128; yy = H - 525 - (k // 4) * 106
        c.setStrokeColorRGB(*TEAL); c.setLineWidth(2.5); c.setDash(5, 4); c.roundRect(x, yy, 116, 90, 10, fill=0, stroke=1); c.setDash()
        ctext(yy + 8, s, "DV", 10, NAVY, x=x + 58)
    number()

def notes():
    new(); tag("MY IDEAS", TEAL); ctext(H - 110, "Notes", "DVB", 30, NAVY); ctext(H - 136, "Notas", "DVB", 18, PURPLE)
    for k in range(14): c.setStrokeColorRGB(.75, .75, .75); c.setLineWidth(1.2); c.line(70, H - 190 - k * 38, W - 70, H - 190 - k * 38)
    number()

def back():
    new()
    c.setFillColorRGB(*NAVY); c.rect(0, 0, W, H, fill=1, stroke=0)
    ctext(H - 150, "The World Is Yours", "DVB", 28, (1, 1, 1)); ctext(H - 180, "El mundo es tuyo", "DV", 16, GOLD)
    para(0, H - 250, "A book made with love, just for you.", "DV", 15, 380, center=True, rgb=(1, 1, 1))
    para(0, H - 274, "Un libro hecho con amor, solo para ti.", "DV", 12, 380, center=True, rgb=(.8, .88, .95))
    c.setFillColorRGB(1, 1, 1); c.roundRect(W / 2 - 150, 150, 300, 110, 18, fill=1, stroke=0); simple_logo(W / 2, 170, 250)
    ctext(110, "RAMP Linguistic Society Publishing", "DV", 11, (1, 1, 1)); ctext(92, "info@ramplinguistic.com", "DV", 10, (.8, .88, .95))

# ------------------------------------------------------------------ answer keys
def key_page(n, items):
    new(); tag("ANSWERS", GRAY)
    ctext(H - 110, f"Answer Key · part {n}", "DVB", 24, NAVY); ctext(H - 130, f"Respuestas · parte {n}", "DV", 13, GRAY)
    y = H - 168
    for label, key in items:
        text(56, y, label, "DVB", 11, NAVY)
        for a in ANS[key]: y = para(190, y, "• " + a, "DV", 11, 370, lead=14)
        y -= 4
    return y
def draw_small_sudoku(y):
    cell = 22; x0 = (W - 9 * cell) / 2; ytop = y - 10
    for r in range(9):
        for k in range(9): ctext(ytop - r * cell - 16, str(SUD_S[r][k]), "DVB" if not SUD_P[r][k] else "DV", 11, CORAL if not SUD_P[r][k] else NAVY, x=x0 + k * cell + cell / 2)
    for i in range(10):
        c.setStrokeColorRGB(.4, .4, .4); c.setLineWidth(1.6 if i % 3 == 0 else .5)
        c.line(x0, ytop - i * cell, x0 + 9 * cell, ytop - i * cell); c.line(x0 + i * cell, ytop, x0 + i * cell, ytop - 9 * cell)
def keys():
    key_page(1, [("Sports Math", "sportsmath"), ("Sports Riddles", "riddles_sports"), ("Sports Word Search", "ws_sports"), ("Money Math", "finance"), ("Cryptogram", "crypto"), ("Number Patterns", "patterns")])
    number()
    y = key_page(2, [("Restaurant Match", "match"), ("Dinner Logic", "logic"), ("Word Ladders", "ladders"), ("Lateral Thinking", "lateral"), ("Secret Codes", "caesar")])
    number()
    y = key_page(3, [("Sopa de letras", "ws_es"), ("Adivinanzas", "riddles_es"), ("Who Says It?", "dos2"), ("Mission 1", "mission0"), ("Mission 2", "mission1"), ("Mission 3", "mission2"), ("Mission 4", "mission3"), ("Vault", "vault")])
    number()
    new(); tag("ANSWERS", GRAY); ctext(H - 110, "Answer Key · part 4", "DVB", 24, NAVY); ctext(H - 130, "Sudoku and Tee to Green (the maze path)", "DV", 13, GRAY)
    draw_small_sudoku(H - 150)
    cell = 17; draw_maze(MZ, (W - 16 * cell) / 2, 70, cell, MZ_PATH, lw=1.2); number()

# ------------------------------------------------------------------ pronunciation guide
def guide_rows():
    seen = set(); rows = []
    def add(es, en, es2=None):
        if es in seen: return
        seen.add(es); rd = pronounce.respell(es)
        if es2:
            rows.append((es, rd, en, "RD")); rows.append((es2, SPAIN.get(es2) or pronounce.respell(es2), en, "ES"))
        else: rows.append((es, rd, en, ""))
    for n in D:
        for wd in D[n][4]: add(*wd)
    for n in CH:
        for e, w in CH[n][4]: add(e, w)
    add("la mesa", "table"); add("la cuchara", "spoon")
    return rows
def guide():
    rows = guide_rows(); per = 24
    new()
    ctext(H - 70, "SAY IT OUT LOUD!", "DVB", 32, PURPLE); ctext(H - 96, "¡Dilo en voz alta!", "DV", 16, GRAY)
    ctext(H - 130, "Spanish vowels always sound the same", "DV", 12, GRAY)
    cols = [TEAL, CORAL, GOLD, NAVY, GREEN]
    for k, (L, snd, ex) in enumerate([("A", "ah", "mamá"), ("E", "eh", "peso"), ("I", "ee", "sí"), ("O", "oh", "sol"), ("U", "oo", "luna")]):
        x = 72 + k * 100; c.setFillColorRGB(*cols[k]); c.roundRect(x, H - 250, 88, 100, 14, stroke=0, fill=1)
        ctext(H - 205, L, "DVB", 52, (1, 1, 1), x=x + 44); ctext(H - 232, snd, "DVB", 15, (1, 1, 1), x=x + 44); ctext(H - 270, ex, "DV", 12, NAVY, x=x + 44)
    tips = [("LL", "like English “y”", "calle → KAH-yeh"), ("Ñ", "like “ny” in canyon", "niño → NEE-nyoh"), ("RR", "roll your tongue", "perro → PEH-rroh"),
            ("J / G+e,i", "like English “h”", "jugo → HOO-goh"), ("H", "silent", "helado → eh-LAH-doh"),
            ("Z / C+e,i", "Latin America / RD: like “s”. Spain: like “th”", "cena → SEH-nah (RD) / THEH-nah (ES)"), ("V", "same sound as “b”", "vaca → BAH-kah")]
    for k, (a, b, d) in enumerate(tips):
        yy = H - 325 - k * 50; c.setFillColorRGB(*cols[(k + 2) % 5]); c.roundRect(60, yy - 10, 90, 36, 8, stroke=0, fill=1)
        ctext(yy + 2, a, "DVB", 14, (1, 1, 1), x=105); text(168, yy + 10, b, "DVB", 13, NAVY); text(168, yy - 5, d, "DV", 10, GRAY)
    ctext(60, "CAPITALS show the stressed syllable. Respellings use Latin American / Dominican sounds.", "DV", 9.5, GRAY); number()
    for s in range(0, len(rows), per):
        new(); ctext(H - 62, "WORD GUIDE", "DVB", 26, PURPLE); ctext(H - 84, "RD = Dominican Republic · ES = Spain", "DV", 11, GRAY)
        for k, (es, rs, en, t) in enumerate(rows[s:s + per]):
            yy = H - 122 - k * 26
            if k % 2 == 0: c.setFillColorRGB(.96, .96, .96); c.rect(40, yy - 8, W - 80, 24, fill=1, stroke=0)
            if t: c.setFillColorRGB(*(PINK if t == "RD" else PURPLE)); c.roundRect(46, yy - 4, 24, 15, 7, fill=1, stroke=0); ctext(yy, t, "DVB", 8.5, (1, 1, 1), x=58)
            text(78, yy, es, "DVB", 12 if len(es) < 22 else 10, NAVY)
            text(242, yy, rs, "DV", 11, PINK if t != "ES" else PURPLE)
            text(466, yy, en, "DV", 11, GRAY)
        number()

# ------------------------------------------------------------------ assemble
cover(); welcome(); p_portrait(); p_quote(); picture_page("ostra")
chapter_opener(1)
for n in ("golf", "tenis", "pista", "danza", "baloncesto", "equipo"): picture_page(n)
p_sportsmath(); p_riddles_sports(); p_ws_sports()
chapter_opener(2)
for n in ("finanzas", "toro", "inversion"): picture_page(n)
p_finance(); p_crypto(); p_patterns()
chapter_opener(3)
for n in ("mesero", "mesa", "postre"): picture_page(n)
p_match(); p_logic()
chapter_opener(4)
for n in ("a_nino", "a_augustine", "augustine", "a_paris", "paris", "a_esqui"): picture_page(n)
p_ladders(); p_postcard()
chapter_opener(5)
for n in ("zona_colonial", "playa_rd", "machu", "tokio", "santorini", "cristo", "pasaporte", "nueva_york", "barcelona", "globo"): picture_page(n)
p_sudoku(); p_maze(); p_caesar(); p_lateral(); p_ws_es(); p_riddles_es(); p_dos1(); p_dos2()
chapter_opener(6); p_mission_brief()
for _k in range(4): p_mission(_k)
p_vault()
p_calm(); p_bucket(); p_mydraw()
p_certificate(); p_passport()
keys(); guide()
while (pg[0] + 2) % 4: p_mydraw()
notes(); back()
c.save()
print("pages", pg[0], "->", OUT)
