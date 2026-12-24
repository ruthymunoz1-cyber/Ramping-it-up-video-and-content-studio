#!/usr/bin/env python3
"""Aiden's personalized bilingual adventure booklet (US Letter, 108 pages, double-sided).
One theme per page. Spanish first, English beneath."""
import os, random, sys
from collections import deque
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
PIC = HERE + "/aiden/pics/"
LOGO = HERE + "/../colorea-y-aprende-animales/branding/imprint-horizontal.png"
PHOTO = HERE + "/aiden/aiden-photo.png"
OUT = HERE + "/aiden/aiden-booklet.pdf"
NAME = "Aiden"
FROM = "Lita"
SHIP = "Explorador del Mar"   # nickname picked for his adventures (change if he wants his real ship name)

for n, f in (("DV", "DejaVuSans"), ("DVB", "DejaVuSans-Bold"), ("DVS", "DejaVuSerif-Bold")):
    pdfmetrics.registerFont(TTFont(n, f"/usr/share/fonts/truetype/dejavu/{f}.ttf"))
W, H = 612, 792
NAVY = (0.043, 0.165, 0.29); TEAL = (0, .77, .77); GOLD = (.96, .73, .13); CORAL = (1, .42, .35)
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

# ------------------------------------------------------------------ data
PICS = [  # (image, ES title, EN title, ES fact, EN fact, words[(es,en)], color)
 ("luna2", "La Luna", "The Moon", "La Luna está a unos 384 000 kilómetros de la Tierra.",
  "The Moon is about 384,000 km (238,900 miles) from Earth.",
  [("la Luna", "moon"), ("el cráter", "crater"), ("la bandera", "flag")], NAVY),
 ("astronauta", "El astronauta", "The astronaut", "En órbita, los astronautas flotan dentro de su nave.",
  "In orbit, astronauts float inside their spacecraft.",
  [("el astronauta", "astronaut"), ("la estrella", "star"), ("flotar", "to float")], NAVY),
 ("cohete2", "El cohete", "The rocket", "Un cohete necesita ir a unos 28 000 kilómetros por hora para orbitar la Tierra.",
  "A rocket must travel about 28,000 km/h (17,500 mph) to orbit Earth.",
  [("el cohete", "rocket"), ("las nubes", "clouds"), ("el despegue", "liftoff")], NAVY),
 ("saturno", "Saturno", "Saturn", "Los anillos de Saturno están hechos de hielo y roca.",
  "Saturn's rings are made of ice and rock.",
  [("el planeta", "planet"), ("el anillo", "ring"), ("el espacio", "space")], NAVY),
 ("brujula", "La brújula", "The compass", "Una brújula siempre señala hacia el norte.",
  "A compass always points north.",
  [("el norte", "north"), ("el sur", "south"), ("el este · el oeste", "east · west")], TEAL),
 ("crucero", "El crucero", "The cruise ship", "Un crucero es como una ciudad flotante: tiene piscinas, restaurantes y teatros.",
  "A cruise ship is like a floating city: it has pools, restaurants and theaters.",
  [("el barco", "ship"), ("el mar", "sea"), ("la cubierta", "deck")], TEAL),
 ("ancla", "El ancla", "The anchor", "El ancla mantiene el barco quieto en el mar.",
  "The anchor keeps the ship still in the sea.",
  [("el ancla", "anchor"), ("la cuerda", "rope"), ("el puerto", "port")], TEAL),
 ("eiffel", "La Torre Eiffel · Francia", "The Eiffel Tower · France", "La Torre Eiffel está en París y mide unos 330 metros de altura.",
  "The Eiffel Tower is in Paris and is about 330 meters (1,083 ft) tall.",
  [("la torre", "tower"), ("París", "Paris"), ("Francia", "France")], CORAL),
 ("machu", "Machu Picchu · Perú", "Machu Picchu · Peru", "Machu Picchu está en los Andes. Los incas lo construyeron hace casi 600 años.",
  "Machu Picchu is in the Andes. The Incas built it almost 600 years ago.",
  [("la montaña", "mountain"), ("la llama", "llama"), ("Perú", "Peru")], CORAL),
 ("piramides", "Las pirámides · Egipto", "The pyramids · Egypt", "Las pirámides de Guiza, en Egipto, tienen más de 4000 años.",
  "The pyramids of Giza, in Egypt, are more than 4,000 years old.",
  [("la pirámide", "pyramid"), ("el camello", "camel"), ("el desierto", "desert")], CORAL),
 ("taj", "El Taj Mahal · la India", "The Taj Mahal · India", "El Taj Mahal, en la India, está hecho de mármol blanco.",
  "The Taj Mahal, in India, is made of white marble.",
  [("el mármol", "marble"), ("la cúpula", "dome"), ("el estanque", "pond, pool")], CORAL),
 ("muralla", "La Gran Muralla · China", "The Great Wall · China", "La Gran Muralla china mide miles de kilómetros de largo.",
  "The Great Wall of China is thousands of kilometers long.",
  [("la muralla", "wall"), ("la colina", "hill"), ("el camino", "path")], CORAL),
 ("libertad", "La Estatua de la Libertad", "The Statue of Liberty", "La Estatua de la Libertad está en Nueva York. Fue un regalo de Francia.",
  "The Statue of Liberty is in New York. It was a gift from France.",
  [("la estatua", "statue"), ("la antorcha", "torch"), ("la isla", "island")], CORAL),
 ("fuji", "El monte Fuji · Japón", "Mount Fuji · Japan", "El monte Fuji es la montaña más alta de Japón.",
  "Mount Fuji is the highest mountain in Japan.",
  [("la montaña", "mountain"), ("el lago", "lake"), ("la flor", "flower")], CORAL),
 ("castillo", "El castillo de bloques", "The brick castle", "Los castillos tenían muros muy gruesos para defenderse.",
  "Castles had very thick walls to defend themselves.",
  [("el castillo", "castle"), ("el dragón", "dragon"), ("el bloque", "brick, block")], GOLD),
 ("nave", "La nave de bloques", "The brick spaceship", "Las naves espaciales usan motores muy potentes.",
  "Spaceships use very powerful engines.",
  [("la nave espacial", "spaceship"), ("el róver", "rover"), ("el motor", "engine")], GOLD),
 ("geoda2", "La geoda", "The geode", "Una geoda es una roca hueca con cristales por dentro.",
  "A geode is a hollow rock with crystals inside.",
  [("la roca", "rock"), ("el cristal", "crystal"), ("morado", "purple")], PURPLE),
 ("volcan2", "El volcán", "The volcano", "Cuando un volcán hace erupción, la roca derretida sale como lava.",
  "When a volcano erupts, melted rock comes out as lava.",
  [("el volcán", "volcano"), ("la lava", "lava"), ("la erupción", "eruption")], PURPLE),
 ("trex", "El T. rex", "The T. rex", "El tiranosaurio rex vivió hace entre 66 y 68 millones de años.",
  "Tyrannosaurus rex lived about 68 to 66 million years ago.",
  [("el dinosaurio", "dinosaur"), ("el diente", "tooth"), ("el fósil", "fossil")], PURPLE),
 ("luna", "La Luna de cerca", "The Moon up close", "En 1969, los primeros astronautas caminaron sobre la Luna.",
  "In 1969, the first astronauts walked on the Moon.",
  [("la huella", "footprint"), ("el módulo lunar", "lunar module"), ("la Tierra", "Earth")], NAVY),
 ("cohete", "El sistema solar", "The solar system", "El sistema solar tiene ocho planetas que giran alrededor del Sol.",
  "The solar system has eight planets that orbit the Sun.",
  [("el sistema solar", "solar system"), ("el planeta", "planet"), ("la órbita", "orbit")], NAVY),
 ("puerto", "El puerto del Caribe", "A Caribbean port", "El mar Caribe tiene muchas islas, desde muy pequeñas hasta muy grandes.",
  "The Caribbean Sea has many islands, from tiny ones to very large ones.",
  [("la playa", "beach"), ("el loro", "parrot"), ("la rana", "frog")], TEAL),
 ("mapa", "El mapa del mundo", "The world map", "El océano Pacífico es el océano más grande del mundo.",
  "The Pacific Ocean is the largest ocean in the world.",
  [("el mapa", "map"), ("el océano", "ocean"), ("el continente", "continent")], CORAL),
 ("coliseo", "El Coliseo · Italia", "The Colosseum · Italy", "El Coliseo de Roma, en Italia, se inauguró en el año 80 d. C.",
  "The Colosseum in Rome, Italy, opened in AD 80.",
  [("el coliseo", "colosseum"), ("el casco", "helmet"), ("el escudo", "shield")], CORAL),
 ("geoda", "La geoda por dentro", "Inside the geode", "Los cristales de una geoda pueden tardar miles de años en crecer.",
  "The crystals in a geode can take thousands of years to grow.",
  [("el mineral", "mineral"), ("brillante", "shiny"), ("la piedra", "stone")], PURPLE),
 ("cueva", "La cueva de cristales", "The crystal cave", "En México hay una cueva con cristales gigantes de hasta 11 metros.",
  "In Mexico there is a cave with giant crystals up to 11 meters (36 ft) long.",
  [("la cueva", "cave"), ("la linterna", "flashlight"), ("el explorador", "explorer")], PURPLE),
 ("volcan", "Dentro del volcán", "Inside the volcano", "Dentro de un volcán hay una cámara con roca derretida llamada magma.",
  "Inside a volcano there is a chamber of melted rock called magma.",
  [("el magma", "magma"), ("la capa", "layer"), ("la ceniza", "ash")], PURPLE),
 ("laboratorio", "El laboratorio", "The laboratory", "Los científicos hacen preguntas y prueban sus ideas con experimentos.",
  "Scientists ask questions and test their ideas with experiments.",
  [("el microscopio", "microscope"), ("el telescopio", "telescope"), ("el experimento", "experiment")], PURPLE),
 ("dinosaurio", "El museo de dinosaurios", "The dinosaur museum", "Los fósiles son restos de seres vivos que vivieron hace millones de años.",
  "Fossils are remains of living things from millions of years ago.",
  [("el fósil", "fossil"), ("el hueso", "bone"), ("el museo", "museum")], PURPLE),
 ("caballero", "El caballero", "The knight", "En la Edad Media, los caballeros usaban armadura de metal.",
  "In the Middle Ages, knights wore metal armor.",
  [("el caballero", "knight"), ("la armadura", "armor"), ("el puente levadizo", "drawbridge")], GOLD),
]
CHAPTERS = {
 1: ("ESPACIO", "SPACE", "La Luna, los planetas y los cohetes te esperan.", "The Moon, the planets and the rockets are waiting for you.",
     [("la Luna", "moon"), ("el planeta", "planet"), ("la estrella", "star"), ("el cohete", "rocket"), ("el astronauta", "astronaut"), ("el espacio", "space")], NAVY),
 2: ("EL MAR", "THE SEA", "Sube al barco y navega por el Caribe.", "Climb aboard and sail the Caribbean.",
     [("el barco", "ship"), ("el puerto", "port"), ("el ancla", "anchor"), ("la isla", "island"), ("la brújula", "compass"), ("el capitán", "captain")], TEAL),
 3: ("EL MUNDO", "THE WORLD", "Viaja a países y lugares famosos.", "Travel to famous countries and places.",
     [("el país", "country"), ("el mapa", "map"), ("la ciudad", "city"), ("el monumento", "monument"), ("el viaje", "trip"), ("el pasaporte", "passport")], CORAL),
 4: ("LA TIERRA", "THE EARTH", "Cristales, volcanes y dinosaurios: la ciencia es aventura.", "Crystals, volcanoes and dinosaurs: science is an adventure.",
     [("el volcán", "volcano"), ("el cristal", "crystal"), ("el fósil", "fossil"), ("la cueva", "cave"), ("el científico", "scientist"), ("el experimento", "experiment")], PURPLE),
 5: ("CONSTRUCTORES", "BUILDERS", "Castillos, caballeros y naves hechos con bloques.", "Castles, knights and ships made of bricks.",
     [("el castillo", "castle"), ("el caballero", "knight"), ("el dragón", "dragon"), ("el bloque", "brick"), ("la nave", "spaceship"), ("la torre", "tower")], GOLD),
}

PNUM = {p[0]: i + 1 for i, p in enumerate(PICS)}

WS_WORDS = ["LUNA", "MAPA", "BARCO", "ISLA", "ANCLA", "COHETE", "PLANETA", "CRISTAL"]
WS_EN = {"LUNA": "moon", "MAPA": "map", "BARCO": "ship", "ISLA": "island", "ANCLA": "anchor",
         "COHETE": "rocket", "PLANETA": "planet", "CRISTAL": "crystal"}
WSG, WSP = wordsearch(WS_WORDS, 11, 7)
PLANETS = ["Mercurio", "Venus", "la Tierra", "Marte", "Júpiter", "Saturno", "Urano", "Neptuno"]
PL_SHUF = [5, 2, 7, 0, 4, 6, 1, 3]            # indexes shown in this order
UNS = [("FRANCIA", "France"), ("PERÚ", "Peru"), ("EGIPTO", "Egypt"), ("CHINA", "China"), ("JAPÓN", "Japan"), ("INDIA", "India")]
UNS_SH = [scramble(w, i + 3) for i, (w, _) in enumerate(UNS)]
SUD_P, SUD_S = sudoku6(11)
MAZE_C, MAZE_R = 14, 17
MAZE, MAZE_PATH = make_maze(MAZE_C, MAZE_R, 5)
TRIVIA = [("La Luna es más grande que la Tierra.", "The Moon is bigger than Earth.", False),
          ("Un volcán puede expulsar lava.", "A volcano can shoot out lava.", True),
          ("Saturno tiene anillos.", "Saturn has rings.", True),
          ("Un crucero es un tipo de avión.", "A cruise ship is a type of airplane.", False),
          ("Machu Picchu está en Perú.", "Machu Picchu is in Peru.", True),
          ("Los cristales de una geoda están por fuera de la roca.", "The crystals of a geode are outside the rock.", False)]
MOON = [("A", "creciente"), ("B", "llena"), ("C", "menguante"), ("D", "nueva")]
MOON_NAMES = [("Luna nueva", "New moon", "D"), ("Cuarto creciente", "First quarter", "A"),
              ("Luna llena", "Full moon", "B"), ("Cuarto menguante", "Last quarter", "C")]
MATH = [("ocho + cinco", 13), ("veinte − nueve", 11), ("seis × tres", 18), ("doce ÷ cuatro", 3),
        ("quince − siete", 8), ("setenta − veintitrés", 47)]
RIDDLES = [("Tengo pirámides y un río muy largo llamado Nilo.", "I have pyramids and a very long river called the Nile.", "Egipto"),
           ("Mi capital es París y tengo una torre de hierro muy famosa.", "My capital is Paris and I have a famous iron tower.", "Francia"),
           ("Machu Picchu y los Andes están en mi territorio.", "Machu Picchu and the Andes are in my land.", "Perú"),
           ("Mi montaña más famosa es el Fuji y mi capital es Tokio.", "My most famous mountain is Fuji and my capital is Tokyo.", "Japón")]
MATCH = [("La Torre Eiffel", "Eiffel Tower", "C"), ("Machu Picchu", "", "A"), ("El Taj Mahal", "", "D"),
         ("La Gran Muralla", "Great Wall", "E"), ("La Estatua de la Libertad", "Statue of Liberty", "F"), ("El monte Fuji", "Mount Fuji", "B")]
MATCH_BANK = [("A", "Perú"), ("B", "Japón"), ("C", "Francia"), ("D", "la India"), ("E", "China"), ("F", "Estados Unidos")]
TEASERS = [("What has keys but can't open a door?", "a piano"), ("What gets wetter the more it dries?", "a towel"),
           ("I have cities but no houses, mountains but no trees, and water but no fish. What am I?", "a map"),
           ("What travels around the world but stays in one corner?", "a stamp")]
SHIPPARTS = [("A", "la proa", "bow (front)"), ("B", "la popa", "stern (back)"), ("C", "la cubierta", "deck"),
             ("D", "la chimenea", "funnel"), ("E", "el ancla", "anchor")]
SHIPANS = {"A": "la proa", "B": "la popa", "C": "la cubierta", "D": "la chimenea", "E": "el ancla"}

# ------------------------------------------------------------------ page builders
def cover():
    new()
    im = Image.open(PIC + "cover.jpg"); h = W * im.height / im.width
    c.drawImage(ImageReader(PIC + "cover.jpg"), 0, H - h, W, h)
    c.saveState()
    for i in range(60):
        c.setFillColorRGB(*NAVY); c.setFillAlpha(0.92 * (1 - i / 60) ** 1.4)
        c.rect(0, H - 8 - i * 4.5, W, 4.5, fill=1, stroke=0)
    c.restoreState()
    ctext(H - 62, "LAS AVENTURAS", "DVB", 40, (1, 1, 1))
    ctext(H - 128, f"DE {NAME.upper()}", "DVB", 70, GOLD)
    ctext(H - 160, f"{NAME}'s Adventures", "DV", 24, (1, 1, 1))
    c.saveState(); c.setFillColorRGB(*NAVY); c.setFillAlpha(.85); c.roundRect(110, 28, W - 220, 44, 22, fill=1, stroke=0); c.restoreState()
    ctext(55, "Colorea · Descubre · Resuelve", "DVB", 17, (1, 1, 1))
    ctext(36, "Color · Discover · Solve", "DV", 11, (1, 1, 1))

def welcome():
    new()
    ctext(H - 130, f"¡Hola, {NAME}!", "DVB", 44, NAVY)
    ctext(H - 168, f"Hello, {NAME}!", "DV", 22, GRAY)
    y = para(0, H - 250, f"Este libro es solo para ti. En cada página hay una sola cosa: colorear, descubrir o resolver. Toma tu tiempo: no hay prisa.",
             "DV", 17, 440, center=True, lead=26)
    y = para(0, y - 6, "This book is just for you. Every page has only one thing: coloring, discovering or solving. Take your time. There is no rush.",
             "DV", 13, 440, center=True, rgb=GRAY, lead=20)
    for i, (lab, en, rgb) in enumerate([("COLOREA", "color", TEAL), ("DESCUBRE", "discover", GOLD), ("RESUELVE", "solve", CORAL)]):
        x = 110 + i * 196
        c.setFillColorRGB(*rgb); c.circle(x, y - 70, 38, fill=1, stroke=0)
        ctext(y - 76, lab[0], "DVB", 34, (1, 1, 1), x=x)
        ctext(y - 130, lab, "DVB", 14, NAVY, x=x); ctext(y - 147, en, "DV", 11, GRAY, x=x)
    ctext(150, f"Con mucho cariño, {FROM}.", "DVB", 17, CORAL)
    ctext(128, "With lots of love, your grandmother.", "DV", 12, GRAY)

def picture_unit(i):
    name, es, en, fes, fen, words, rgb = PICS[i]
    new()
    c.drawImage(picture(name), 54, 62, 504, 672)
    ctext(H - 40, es, "DVB", 20, NAVY); ctext(H - 24, en, "DV", 10, GRAY) if False else None
    number()
    new()
    tag("DESCUBRE", rgb if rgb != GOLD else (.85, .6, 0))
    ctext(H - 120, es, "DVB", 28 if len(es) < 22 else 23, NAVY)
    ctext(H - 146, en, "DV", 15, GRAY)
    c.setFillColorRGB(*rgb); c.roundRect(66, H - 400, W - 132, 190, 18, fill=0, stroke=1); c.setStrokeColorRGB(*rgb); c.setLineWidth(3)
    c.roundRect(66, H - 400, W - 132, 190, 18, fill=0, stroke=1)
    ctext(H - 236, "DATO CURIOSO · FUN FACT", "DVB", 11, rgb if rgb != GOLD else (.85, .6, 0))
    y = para(0, H - 268, fes, "DVB", 17, 430, center=True, lead=24, rgb=NAVY)
    para(0, y - 6, fen, "DV", 12, 430, center=True, rgb=GRAY, lead=17)
    ctext(H - 450, "PALABRAS NUEVAS · NEW WORDS", "DVB", 12, GRAY)
    for k, (e, n) in enumerate(words):
        yy = H - 500 - k * 70
        c.setFillColorRGB(.96, .96, .96); c.roundRect(96, yy - 18, W - 192, 56, 14, fill=1, stroke=0)
        ctext(yy + 8, e, "DVB", 22, NAVY); ctext(yy - 10, n, "DV", 13, GRAY)
    number()

def act_page(fn):
    new(); fn(); number()

WSPIC = {"LUNA": "luna", "MAPA": "mapa", "ANCLA": "ancla", "COHETE": "cohete", "PLANETA": "saturno", "CRISTAL": "geoda"}
def p_wordsearch():
    y = header("RESUELVE", CORAL, "Sopa de letras", "Word search")
    y = instr(y, "Encuentra las 8 palabras. Van a la derecha, hacia abajo o en diagonal.", "Find the 8 words. They go right, down or diagonally.")
    cell = 32; x0 = (W - 11 * cell) / 2; y0 = y - 11 * cell - 10
    c.setFont("DVB", 18)
    for r in range(11):
        for k in range(11):
            ctext(y0 + (10 - r) * cell + 9, WSG[r][k], "DVB", 18, NAVY, x=x0 + k * cell + cell / 2)
    ty = y0 - 28
    for i, w in enumerate(WS_WORDS):
        x = 34 + (i % 4) * 142; yy = ty - (i // 4) * 44
        ctext(yy, w, "DVB", 12, NAVY, x=x + 86); ctext(yy - 13, WS_EN[w], "DV", 9, GRAY, x=x + 86)
        if w == "ISLA": icon_island(x + 28, yy - 2, 12)
        elif w == "BARCO": icon_boat(x + 28, yy - 2, 12)
        else: c.drawImage(picture(WSPIC[w]), x + 14, yy - 18, 30, 40)

def p_cipher():
    y = header("RESUELVE", CORAL, "Código secreto", "Secret code")
    y = instr(y, "Cada número es una letra. Descubre el mensaje.", "Each number is a letter. Decode the message.")
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for row in range(2):
        for k in range(13):
            ch = letters[row * 13 + k]; x = 62 + k * 37.5; yy = y - 20 - row * 52
            c.setFillColorRGB(.95, .95, .95); c.roundRect(x, yy - 10, 34, 42, 6, fill=1, stroke=0)
            ctext(yy + 14, ch, "DVB", 15, NAVY, x=x + 17); ctext(yy - 4, str(row * 13 + k + 1), "DV", 10, GRAY, x=x + 17)
    y -= 150
    for word in ["VIAJAR", "ES", "APRENDER"]:
        n = len(word); bw = 56; x = (W - n * bw) / 2
        for k, ch in enumerate(word):
            ctext(y + 30, str(letters.index(ch) + 1), "DVB", 20, NAVY, x=x + k * bw + bw / 2 - 4)
            c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.line(x + k * bw + 4, y, x + k * bw + bw - 12, y)
        y -= 90
    ctext(y + 20, "Pista / Hint: To travel is to learn.", "DV", 12, GRAY)

def p_sudoku():
    y = header("RESUELVE", CORAL, "Sudoku", "Sudoku")
    y = instr(y, "Usa los números del 1 al 6. Sin repetir en filas, columnas ni cajas.", "Use numbers 1 to 6. No repeats in rows, columns or boxes.")
    cell = 62; x0 = (W - 6 * cell) / 2; y0 = y - 6 * cell - 20
    for r in range(6):
        for k in range(6):
            if SUD_P[r][k]: ctext(y0 + (5 - r) * cell + 20, str(SUD_P[r][k]), "DVB", 28, NAVY, x=x0 + k * cell + cell / 2)
    c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1)
    for i in range(7):
        c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell); c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3.5)
    for i in range(0, 7, 2): c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell)
    for i in (0, 3, 6): c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)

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


def p_maze():
    y = header("RESUELVE", CORAL, "El laberinto", "The maze")
    y = instr(y, "Lleva el barco hasta la isla.", "Guide the ship to the island.")
    cell = 28; x0 = (W - MAZE_C * cell) / 2; y0 = y - MAZE_R * cell - 56
    draw_maze(MAZE, MAZE_C, MAZE_R, x0, y0, cell)
    top = y0 + MAZE_R * cell
    icon_boat(x0 + cell / 2, top + 26, 17)
    text(x0 + cell / 2 + 26, top + 22, "SALIDA · el barco", "DVB", 11, TEAL); text(x0 + cell / 2 + 26, top + 9, "START · the ship", "DV", 9, GRAY)
    ex = x0 + (MAZE_C - 1) * cell + cell / 2
    icon_island(ex, y0 - 24, 17)
    c.setFont("DVB", 11); c.setFillColorRGB(*GREEN); c.drawRightString(ex - 26, y0 - 22, "META · la isla")
    c.setFont("DV", 9); c.setFillColorRGB(*GRAY); c.drawRightString(ex - 26, y0 - 35, "FINISH · the island")
    c.setStrokeColorRGB(*TEAL); c.setLineWidth(2.2); c.line(x0 + cell / 2, top + 2, x0 + cell / 2, top - 8)

def p_scavenger():
    y = header("DESCUBRE", GOLD, "Búsqueda del tesoro", "Scavenger hunt")
    y = instr(y, "Marca lo que veas durante el viaje.", "Check what you spot during the trip.")
    items = [("una gaviota", "a seagull"), ("un ancla", "an anchor"), ("una isla", "an island"), ("un atardecer", "a sunset"),
             ("una bandera", "a flag"), ("un delfín", "a dolphin"), ("una palmera", "a palm tree"), ("una estrella", "a star")]
    for k, (es, en) in enumerate(items):
        yy = y - 36 - k * 66
        c.setStrokeColorRGB(*GOLD); c.setLineWidth(3); c.roundRect(96, yy - 12, 34, 34, 8, fill=0, stroke=1)
        text(150, yy + 4, es, "DVB", 20, NAVY); text(150, yy - 14, en, "DV", 11, GRAY)
        if es == "un ancla": c.drawImage(picture("ancla"), 440, yy - 22, 42, 56)
        else: SCAV_ICON[es](461, yy + 6, 20)

def p_unscramble():
    y = header("RESUELVE", CORAL, "Letras revueltas", "Scrambled letters")
    y = instr(y, "Ordena las letras para formar el país.", "Put the letters in order to make the country.")
    for i, ((w, en), s) in enumerate(zip(UNS, UNS_SH)):
        yy = y - 36 - i * 86
        ctext(yy, " ".join(s), "DVB", 30, NAVY); ctext(yy - 22, en, "DV", 12, GRAY)
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5); c.line(150, yy - 44, W - 150, yy - 44)
        c.drawImage(picture(UNSPIC[i]), W - 138, yy - 48, 48, 64)

UNSPIC = ["eiffel", "machu", "piramides", "muralla", "fuji", "taj"]
PLCOL = {"Mercurio": (.62, .6, .58), "Venus": (.95, .78, .35), "la Tierra": (.2, .5, .85), "Marte": (.85, .35, .2),
         "Júpiter": (.85, .65, .45), "Saturno": (.9, .8, .55), "Urano": (.55, .85, .9), "Neptuno": (.2, .3, .8)}
def draw_planet(cx, cy, r, name):
    col = PLCOL[name]
    c.saveState()
    if name == "Saturno":
        c.setStrokeColorRGB(.7, .55, .3); c.setLineWidth(3); c.ellipse(cx - r * 1.9, cy - r * .5, cx + r * 1.9, cy + r * .5, fill=0, stroke=1)
    c.setFillColorRGB(*col); c.setStrokeColorRGB(.15, .2, .35); c.setLineWidth(1.5); c.circle(cx, cy, r, fill=1, stroke=1)
    if name == "la Tierra":
        c.setFillColorRGB(.3, .7, .35); c.circle(cx - r * .3, cy + r * .25, r * .35, fill=1, stroke=0); c.circle(cx + r * .35, cy - r * .3, r * .28, fill=1, stroke=0)
    if name in ("Júpiter", "Saturno"):
        c.setStrokeColorRGB(.7, .45, .3); c.setLineWidth(2)
        for dy in (-.4, 0, .4): c.line(cx - r * .9, cy + dy * r, cx + r * .9, cy + dy * r)
    if name == "Marte":
        c.setFillColorRGB(.7, .25, .15); c.circle(cx + r * .2, cy + r * .2, r * .2, fill=1, stroke=0)
    if name == "Saturno":
        c.setStrokeColorRGB(.7, .55, .3); c.setLineWidth(3); c.arc(cx - r * 1.9, cy - r * .5, cx + r * 1.9, cy + r * .5, 180, 180)
    c.restoreState()

def p_planets():
    y = header("RESUELVE", CORAL, "Los planetas", "The planets")
    y = instr(y, "El Sol está en el centro. Numera los planetas del 1 (más cerca) al 8 (más lejos).",
              "The Sun is in the center. Number the planets 1 (closest) to 8 (farthest).")
    for k, idx in enumerate(PL_SHUF):
        yy = y - 34 - k * 62
        c.setFillColorRGB(.96, .96, .96); c.roundRect(120, yy - 14, W - 240, 46, 12, fill=1, stroke=0)
        ctext(yy + 4, PLANETS[idx], "DVB", 22, NAVY, x=W / 2 + 20)
        draw_planet(W - 190, yy + 9, 15, PLANETS[idx])
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.roundRect(136, yy - 8, 34, 34, 6, fill=0, stroke=1)

def draw_moon(cx, cy, r, phase):
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3)
    c.setFillColorRGB(1, 1, 1); c.circle(cx, cy, r, fill=1, stroke=0)
    c.setFillColorRGB(*NAVY)
    if phase == "nueva": c.circle(cx, cy, r, fill=1, stroke=0)
    elif phase == "creciente": c.wedge(cx - r, cy - r, cx + r, cy + r, 90, 180, fill=1, stroke=0)
    elif phase == "menguante": c.wedge(cx - r, cy - r, cx + r, cy + r, -90, 180, fill=1, stroke=0)
    c.setStrokeColorRGB(*NAVY); c.circle(cx, cy, r, fill=0, stroke=1)

def p_moon():
    y = header("RESUELVE", CORAL, "Fases de la Luna", "Moon phases")
    y = instr(y, "Escribe la letra de cada fase junto a su nombre.", "Write each phase's letter next to its name.")
    for k, (L, ph) in enumerate(MOON):
        cx = 150 + (k % 2) * 310; cy = y - 70 - (k // 2) * 150
        draw_moon(cx, cy, 52, ph); ctext(cy - 76, L, "DVB", 22, CORAL, x=cx)
    yy = y - 330
    for k, (es, en, ans) in enumerate(MOON_NAMES):
        yk = yy - k * 62
        text(100, yk, es, "DVB", 19, NAVY); text(100, yk - 17, en, "DV", 11, GRAY)
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.roundRect(430, yk - 12, 40, 40, 6, fill=0, stroke=1)

def p_trivia():
    y = header("RESUELVE", CORAL, "¿Verdadero o falso?", "True or false?")
    y = instr(y, "Marca V (verdadero) o F (falso).", "Mark V (verdadero/true) or F (falso/false).")
    for k, (es, en, ans) in enumerate(TRIVIA):
        yy = y - 40 - k * 88
        para(70, yy, es, "DVB", 14, 350, lead=18, rgb=NAVY); text(70, yy - 38 if len(wrap(es, "DVB", 14, 350)) > 1 else yy - 20, en, "DV", 10.5, GRAY)
        for j, L in enumerate("VF"):
            cx = 470 + j * 56
            c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.circle(cx, yy - 8, 19, fill=0, stroke=1)
            ctext(yy - 14, L, "DVB", 16, CORAL, x=cx)

RIDPIC = ["piramides", "eiffel", "machu", "fuji"]
def p_riddles():
    y = header("RESUELVE", CORAL, "¿Qué país soy?", "Which country am I?")
    y = instr(y, "Lee la pista y escribe el país.", "Read the clue and write the country.")
    c.setFillColorRGB(.95, .95, .95); c.roundRect(66, y - 40, W - 132, 34, 17, fill=1, stroke=0)
    ctext(y - 28, "   ·   ".join(r[2] for r in RIDDLES), "DVB", 15, TEAL)
    y -= 60
    for k, (es, en, ans) in enumerate(RIDDLES):
        yy = y - 16 - k * 126
        y1 = para(70, yy, f"{k + 1}. {es}", "DVB", 14, 340, lead=19, rgb=NAVY)
        y1 = para(88, y1 - 2, en, "DV", 11, 320, lead=14, rgb=GRAY)
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5); c.line(100, y1 - 24, 400, y1 - 24)
        c.setStrokeColorRGB(*TEAL); c.setLineWidth(2); c.roundRect(446, yy - 90, 86, 108, 8, fill=0, stroke=1)
        c.drawImage(picture(RIDPIC[k]), 448, yy - 88, 82, 104)

def p_shipparts():
    y = header("RESUELVE", CORAL, "Partes del barco", "Parts of the ship")
    y = instr(y, "Escribe cada palabra junto a su letra.", "Write each word next to its letter.")
    # simple ship
    by = y - 150
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.setFillColorRGB(1, 1, 1)
    p = c.beginPath(); p.moveTo(120, by + 40); p.lineTo(492, by + 40); p.lineTo(440, by); p.lineTo(165, by); p.close(); c.drawPath(p, fill=1, stroke=1)
    c.rect(160, by + 40, 290, 36, fill=1, stroke=1); c.rect(190, by + 76, 220, 32, fill=1, stroke=1)
    c.rect(300, by + 108, 36, 40, fill=1, stroke=1)
    for xx in range(180, 440, 36): c.circle(xx, by + 58, 6, fill=0, stroke=1)
    c.circle(470, by + 22, 6, fill=0, stroke=1)
    c.setStrokeColorRGB(.3, .5, .8); c.setLineWidth(2)
    for xx in range(70, 560, 40): c.line(xx, by - 14, xx + 20, by - 14)
    for L, (px, py) in {"A": (500, by + 40), "B": (112, by + 40), "C": (240, by + 100), "D": (318, by + 160), "E": (470, by + 22)}.items():
        c.setFillColorRGB(*CORAL); c.circle(px, py + 6, 13, fill=1, stroke=0); ctext(py, L, "DVB", 15, (1, 1, 1), x=px)
    yy = by - 70
    for k, (L, es, en) in enumerate(SHIPPARTS):
        x = 80 + (k % 2) * 240; yk = yy - (k // 2) * 58
        ctext(yk, L, "DVB", 20, CORAL, x=x); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5); c.line(x + 18, yk - 4, x + 200, yk - 4)
    ctext(yy - 190, "Palabras: " + " · ".join(s[1] for s in SHIPPARTS), "DVB", 13, NAVY)
    ctext(yy - 208, "Words: " + " · ".join(s[2] for s in SHIPPARTS), "DV", 10.5, GRAY)

def p_journal():
    y = header("DESCUBRE", GOLD, "Mi diario del crucero", "My cruise journal")
    fields = [("Mi barco", "My ship", SHIP), ("Puerto de salida", "Departure port", ""), ("Fecha", "Date", ""),
              ("Mi primer puerto", "My first port", ""), ("Mi comida favorita", "My favorite food", "")]
    for k, (es, en, v) in enumerate(fields):
        yy = y - 40 - k * 82
        text(80, yy, es + ":", "DVB", 17, NAVY); text(80, yy - 16, en, "DV", 11, GRAY)
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5); c.line(80, yy - 36, W - 80, yy - 36)
        if v: text(90, yy - 30, v, "DV", 15, NAVY)

def p_bricks():
    y = header("COLOREA", TEAL, "Diseña con bloques", "Design with bricks")
    y = instr(y, "Rellena los círculos con colores para construir tu nave o castillo.", "Color in the studs to build your own spaceship or castle.")
    BC = {"R": (.9, .2, .2), "W": (.95, .95, .95), "B": (.2, .45, .85), "Y": (.98, .8, .1), "G": (.6, .6, .65)}
    ROCKET = ["...R...", "..RWR..", "..RWR..", ".RRBRR.", ".RRRRR.", "RR.Y.RR", "...Y..."]
    CASTLE = ["G.G.G.G.G", "GGGGGGGGG", "GGGBBBGGG", "GGBBBBBGG", "GGBBYBBGG", "GGBBYBBGG", "GGGGGGGGG"]
    for ox, pat, es, en in ((130, ROCKET, "Ejemplo: la nave", "Example: spaceship"), (340, CASTLE, "Ejemplo: el castillo", "Example: castle")):
        for r, row in enumerate(pat):
            for q, ch in enumerate(row):
                if ch != ".":
                    c.setFillColorRGB(*BC[ch]); c.setStrokeColorRGB(.3, .3, .3); c.setLineWidth(.8); c.circle(ox + q * 14, y - 14 - r * 14, 5.5, fill=1, stroke=1)
        text(ox - 4, y - 14 - 7 * 14 - 8, es, "DVB", 10, NAVY); text(ox - 4, y - 14 - 7 * 14 - 20, en, "DV", 9, GRAY)
    y -= 14 + 7 * 14 + 28
    cols, rows, d = 14, 10, 34; x0 = (W - cols * d) / 2; y0 = y - rows * d - 6
    c.setStrokeColorRGB(.55, .55, .55); c.setLineWidth(1.4)
    for r in range(rows):
        for k in range(cols): c.circle(x0 + k * d + d / 2, y0 + r * d + d / 2, 12, fill=0, stroke=1)
    ctext(y0 - 18, "Mi creación se llama: ______________________", "DV", 13, NAVY)

NUMVAL = {"veintitrés": 23, "veinte": 20, "setenta": 70, "quince": 15, "cuatro": 4, "cinco": 5, "ocho": 8, "nueve": 9, "seis": 6, "tres": 3, "doce": 12, "siete": 7}
def p_math():
    y = header("RESUELVE", CORAL, "Matemáticas en español", "Math in Spanish")
    nums = "0 cero · 1 uno · 2 dos · 3 tres · 4 cuatro · 5 cinco · 6 seis · 7 siete · 8 ocho · 9 nueve · 10 diez · 12 doce · 15 quince · 20 veinte · 23 veintitrés · 70 setenta".split(" · ")
    para(0, y, "  ·  ".join(nums[:8]), "DV", 10.5, 520, center=True, rgb=GRAY)
    para(0, y - 16, "  ·  ".join(nums[8:]), "DV", 10.5, 520, center=True, rgb=GRAY)
    para(0, y - 32, "más = +   ·   menos = −   ·   por = ×   ·   entre = ÷", "DVB", 10.5, 520, center=True, rgb=TEAL)
    y -= 62
    for k, (q, a) in enumerate(MATH):
        yy = y - 30 - k * 88
        text(96, yy, f"{k + 1}.  {q}  =", "DVB", 21, NAVY)
        dq = q
        for wd, nv in NUMVAL.items(): dq = dq.replace(wd, str(nv))
        text(124, yy - 24, dq + "  =  ?", "DV", 12, GRAY)
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.line(400, yy - 4, 500, yy - 4)

def p_postcard():
    y = header("DESCUBRE", GOLD, "Mi postal", "My postcard")
    y = instr(y, "Dibuja el lugar que más te guste y escribe un mensaje.", "Draw the place you like most and write a message.")
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.roundRect(66, y - 330, W - 132, 320, 14, fill=0, stroke=1)
    ctext(y - 372, "¡Saludos desde ____________________!", "DVB", 17, NAVY); ctext(y - 390, "Greetings from ______________", "DV", 11, GRAY)
    for k in range(4):
        c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1.2); c.line(80, y - 430 - k * 40, W - 80, y - 430 - k * 40)

MATPIC = ["eiffel", "machu", "taj", "muralla", "libertad", "fuji"]
def p_match():
    y = header("RESUELVE", CORAL, "¿En qué país está?", "Which country is it in?")
    y = instr(y, "Escribe la letra del país.", "Write the letter of the country.")
    for k, (es, en, ans) in enumerate(MATCH):
        yy = y - 34 - k * 60
        text(70, yy, es, "DVB", 16, NAVY)
        c.drawImage(picture(MATPIC[k]), 320, yy - 22, 44, 58)
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.roundRect(400, yy - 10, 40, 36, 6, fill=0, stroke=1)
    yy = y - 34 - 6 * 60 - 10
    c.setFillColorRGB(.95, .95, .95); c.roundRect(66, yy - 84, W - 132, 110, 14, fill=1, stroke=0)
    for k, (L, nm) in enumerate(MATCH_BANK):
        x = 100 + (k % 3) * 160; yk = yy - (k // 3) * 46
        text(x, yk, f"{L}. {nm}", "DVB", 14, NAVY)

def p_teasers():
    y = header("RESUELVE", CORAL, "Acertijos · Brain Teasers", "Resuelve en inglés · Solve in English")
    for k, (q, a) in enumerate(TEASERS):
        yy = y - 30 - k * 140
        y1 = para(70, yy, f"{k + 1}. {q}", "DVB", 15, 470, lead=20, rgb=NAVY)
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5); c.line(120, y1 - 22, W - 120, y1 - 22)

def p_vocab():
    y = header("DESCUBRE", GOLD, "Mis palabras nuevas", "My new words")
    text(90, y, "Español", "DVB", 14, NAVY); text(330, y, "English", "DVB", 14, GRAY)
    for k in range(12):
        yy = y - 40 - k * 50
        c.setStrokeColorRGB(.7, .7, .7); c.setLineWidth(1.2); c.line(80, yy, 290, yy); c.line(320, yy, 530, yy)

def p_key1():
    tag("RESPUESTAS", GRAY)
    ctext(H - 110, "Respuestas · parte 1", "DVB", 24, NAVY); ctext(H - 130, "Answer key · part 1", "DV", 13, GRAY)
    y = H - 168
    def line(label, s):
        nonlocal y
        text(60, y, label, "DVB", 11, NAVY); y2 = para(190, y, s, "DV", 11, 360, lead=14); y = y2 - 8
    line("Sopa de letras", "; ".join(f"{w} ({x + 1},{yy + 1} → {['derecha', 'abajo', 'diagonal ↘'][[(1,0),(0,1),(1,1)].index((dx, dy))]})" for w, (x, yy, dx, dy) in WSP.items()) + "  [columna, fila]")
    line("Código secreto", "VIAJAR ES APRENDER")
    line("Letras revueltas", ", ".join(w for w, _ in UNS))
    line("Los planetas", ", ".join(f"{i + 1} {p}" for i, p in enumerate(PLANETS)))
    line("Fases de la Luna", "; ".join(f"{es} = {ans}" for es, en, ans in MOON_NAMES))
    line("Verdadero o falso", ", ".join(f"{i + 1} {'V' if a else 'F'}" for i, (_, _, a) in enumerate(TRIVIA)))
    ctext(y - 14, "Sudoku", "DVB", 12, NAVY)
    cell = 30; x0 = (W - 6 * cell) / 2; y0 = y - 24 - 6 * cell
    for r in range(6):
        for k in range(6):
            ctext(y0 + (5 - r) * cell + 9, str(SUD_S[r][k]), "DVB" if not SUD_P[r][k] else "DV", 14, CORAL if not SUD_P[r][k] else NAVY, x=x0 + k * cell + cell / 2)
    c.setStrokeColorRGB(.5, .5, .5); c.setLineWidth(1)
    for i in range(7):
        c.line(x0, y0 + i * cell, x0 + 6 * cell, y0 + i * cell); c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 6 * cell)

def p_key2():
    tag("RESPUESTAS", GRAY)
    ctext(H - 110, "Respuestas · parte 2", "DVB", 24, NAVY); ctext(H - 130, "Answer key · part 2", "DV", 13, GRAY)
    y = H - 168
    def line(label, s):
        nonlocal y
        text(60, y, label, "DVB", 11, NAVY); y2 = para(190, y, s, "DV", 11, 360, lead=14); y = y2 - 8
    line("¿Qué país soy?", ", ".join(f"{i + 1} {a}" for i, (_, _, a) in enumerate(RIDDLES)))
    line("¿En qué país está?", ", ".join(f"{m[0].replace('La ', '').replace('El ', '')} = {m[2]}" for m in MATCH))
    line("Partes del barco", ", ".join(f"{L} = {w}" for L, w in SHIPANS.items()))
    line("Matemáticas", ", ".join(f"{i + 1} = {a}" for i, (_, a) in enumerate(MATH)))
    line("Brain teasers", ", ".join(f"{i + 1} {a}" for i, (_, a) in enumerate(TEASERS)))
    ctext(y - 14, "El laberinto", "DVB", 12, NAVY)
    cell = 16; x0 = (W - MAZE_C * cell) / 2; y0 = y - 24 - MAZE_R * cell
    draw_maze(MAZE, MAZE_C, MAZE_R, x0, y0, cell, MAZE_PATH, lw=1.3)

def p_certificate():
    c.setStrokeColorRGB(*GOLD); c.setLineWidth(8); c.rect(36, 36, W - 72, H - 72, fill=0, stroke=1)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.rect(50, 50, W - 100, H - 100, fill=0, stroke=1)
    ctext(H - 140, "CERTIFICADO", "DVB", 38, NAVY); ctext(H - 176, "DE EXPLORADOR", "DVB", 30, GOLD)
    ctext(H - 204, "Explorer Certificate", "DV", 16, GRAY)
    ctext(H - 300, "Este certificado es para / Awarded to", "DV", 14, GRAY)
    ctext(H - 370, NAME, "DVB", 64, CORAL)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(2); c.line(150, H - 384, W - 150, H - 384)
    para(0, H - 440, "por colorear, descubrir y resolver retos en un viaje por el espacio, el mar y el mundo.", "DV", 16, 400, center=True, lead=24, rgb=NAVY)
    para(0, H - 500, "for coloring, discovering and solving challenges on a journey through space, sea and world.", "DV", 12, 400, center=True, lead=18, rgb=GRAY)
    ctext(200, f"Con mucho cariño, {FROM}", "DVB", 17, NAVY)
    c.setStrokeColorRGB(*NAVY); c.line(190, 192, W - 190, 192)
    ctext(172, "With lots of love, your grandmother", "DV", 11, GRAY)
    simple_logo(W / 2, 80, 150)

def p_passport():
    tag("EXPLORA", TEAL)
    ctext(H - 110, "Pasaporte de explorador", "DVB", 26, NAVY); ctext(H - 132, "Explorer passport", "DV", 14, GRAY)
    c.setStrokeColorRGB(*NAVY); c.setLineWidth(3); c.rect(66, H - 380, 150, 176, fill=0, stroke=1)
    c.drawImage(picture("a_pasaporte"), 68 + (146 - 129) / 2, H - 378, 129, 172)
    for k, (es, en, v) in enumerate([("Nombre", "Name", NAME), ("País favorito", "Favorite country", ""), ("Mi sueño", "My dream", "")]):
        yy = H - 232 - k * 52
        text(240, yy, es + " / " + en, "DV", 10.5, GRAY); c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.3); c.line(240, yy - 20, W - 66, yy - 20)
        if v: text(246, yy - 16, v, "DVB", 16, NAVY)
    ctext(H - 430, "SELLOS · STAMPS", "DVB", 12, GRAY)
    stamps = ["Francia", "Perú", "Egipto", "la India", "China", "Estados Unidos", "Japón", "Italia", "Mi isla"]
    for k, s in enumerate(stamps):
        x = 66 + (k % 4) * 128; yy = H - 540 - (k // 4) * 120
        c.setStrokeColorRGB(*CORAL); c.setLineWidth(2.5); c.setDash(5, 4); c.roundRect(x, yy, 116, 100, 10, fill=0, stroke=1); c.setDash()
        ctext(yy + 8, s, "DV", 10.5, NAVY, x=x + 58)

def notes():
    tag("MIS IDEAS", TEAL)
    ctext(H - 110, "Mis notas", "DVB", 30, NAVY); ctext(H - 134, "My notes", "DV", 15, GRAY)
    for k in range(14):
        c.setStrokeColorRGB(.75, .75, .75); c.setLineWidth(1.2); c.line(70, H - 190 - k * 38, W - 70, H - 190 - k * 38)

def back():
    c.setFillColorRGB(*NAVY); c.rect(0, 0, W, H, fill=1, stroke=0)
    ctext(H - 150, f"Las aventuras de {NAME}", "DVB", 26, (1, 1, 1))
    ctext(H - 178, f"{NAME}'s Adventures", "DV", 16, GOLD)
    para(0, H - 250, "Un libro hecho con amor, solo para ti.", "DV", 15, 380, center=True, rgb=(1, 1, 1))
    para(0, H - 274, "A book made with love, just for you.", "DV", 12, 380, center=True, rgb=(.8, .85, .9))
    c.setFillColorRGB(1, 1, 1); c.roundRect(W / 2 - 150, 150, 300, 110, 18, fill=1, stroke=0)
    simple_logo(W / 2, 170, 250)
    ctext(110, "RAMP Linguistic Society Publishing", "DV", 11, (1, 1, 1))
    ctext(92, "info@ramplinguistic.com", "DV", 10, (.8, .85, .9))

def chapter_opener(n):
    es, en, ies, ien, words, rgb = CHAPTERS[n]
    new()
    c.setFillColorRGB(*rgb); c.rect(0, H - 330, W, 330, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1); c.circle(W / 2, H - 110, 52, fill=1, stroke=0)
    ctext(H - 128, str(n), "DVB", 52, rgb)
    ctext(H - 232, es, "DVB", 40 if len(es) < 10 else 32, (1, 1, 1)); ctext(H - 262, en, "DV", 20, (1, 1, 1))
    para(0, H - 400, ies, "DVB", 19, 420, center=True, rgb=NAVY, lead=27)
    para(0, H - 470, ien, "DV", 14, 420, center=True, rgb=GRAY, lead=20)
    ctext(H - 600, "CAPÍTULO " + str(n) + " · CHAPTER " + str(n), "DVB", 13, rgb if rgb != GOLD else (.85, .6, 0))
    number()
    new()
    tag("DESCUBRE", rgb if rgb != GOLD else (.85, .6, 0))
    ctext(H - 120, "Palabras clave", "DVB", 30, NAVY); ctext(H - 146, "Key words · " + en.title(), "DV", 15, GRAY)
    for k, (e, w) in enumerate(words):
        x = 78 + (k % 2) * 245; yy = H - 230 - (k // 2) * 120
        c.setFillColorRGB(.96, .96, .96); c.roundRect(x, yy - 24, 228, 86, 14, fill=1, stroke=0)
        ctext(yy + 18, e, "DVB", 19, NAVY, x=x + 114); ctext(yy - 6, w, "DV", 13, GRAY, x=x + 114)
    number()

# ---- "Tu aventura": cartoon Aiden in the traveling adventures (picture + story page)
ADV = {
 "a_aventurero": ("Aiden, el explorador", "Aiden the explorer",
   "Este eres tú, Aiden: un explorador con mochila, brújula y un mundo entero por descubrir. ¡Vamos a viajar por el espacio, por el mar y por la Tierra!",
   "This is you, Aiden: an explorer with a backpack, a compass and a whole world to discover. Let's travel through space, across the sea and around the Earth!",
   "Escribe tres lugares que quieres visitar.", "Write three places you want to visit.", "lines", TEAL),
 "a_luna": ("El astronauta Aiden", "Astronaut Aiden",
   "Aiden camina sobre la Luna. Planta una bandera y ve la Tierra a lo lejos. En la Luna hay cráteres, polvo y mucho silencio.",
   "Aiden walks on the Moon. He plants a flag and sees the Earth far away. On the Moon there are craters, dust and lots of silence.",
   "Diseña tu propia bandera lunar.", "Design your own moon flag.", "box", NAVY),
 "a_capitan": ("El capitán Aiden", "Captain Aiden",
   f"Aiden es el capitán del barco «{SHIP}». Con su catalejo busca islas, delfines y puertos nuevos.",
   f"Aiden is the captain of the ship \"{SHIP}\". With his telescope he looks for islands, dolphins and new ports.",
   "¿Qué ves en el horizonte? Dibújalo.", "What do you see on the horizon? Draw it.", "box", TEAL),
 "a_paris": ("Aiden en París", "Aiden in Paris",
   "Aiden viaja a Francia. Con su mapa y su cámara visita la Torre Eiffel, una de las torres más famosas del mundo.",
   "Aiden travels to France. With his map and his camera he visits the Eiffel Tower, one of the most famous towers in the world.",
   "Dibuja la foto que tomarías en París.", "Draw the photo you would take in Paris.", "box", CORAL),
 "a_cueva": ("Aiden y la geoda", "Aiden and the geode",
   "Aiden explora una cueva con su casco y su linterna. Encuentra una geoda: por fuera parece una roca, pero por dentro brillan los cristales.",
   "Aiden explores a cave with his helmet and flashlight. He finds a geode: outside it looks like a rock, but inside the crystals sparkle.",
   "Dibuja los cristales de tu geoda.", "Draw the crystals inside your geode.", "box", PURPLE),
 "a_castillo": ("Aiden, el constructor", "Aiden the builder",
   "Aiden construye un castillo enorme con bloques de plástico. Hay un caballero, un dragón y una torre muy alta.",
   "Aiden builds a huge castle out of plastic bricks. There is a knight, a dragon and a very tall tower.",
   "Dibuja otra torre para el castillo.", "Draw another tower for the castle.", "box", GREEN),
}

def adv_unit(name):
    es, en, fes, fen, pes, pen, kind, rgb = ADV[name]
    new()
    c.drawImage(picture(name), 54, 62, 504, 672)
    ctext(H - 40, es, "DVB", 20, NAVY)
    number()
    new()
    tag("TU AVENTURA", rgb)
    ctext(H - 120, es, "DVB", 28 if len(es) < 22 else 23, NAVY)
    ctext(H - 146, en, "DV", 15, GRAY)
    y = para(0, H - 205, fes, "DV", 16, 440, center=True, lead=24, rgb=NAVY)
    y = para(0, y - 8, fen, "DV", 12, 440, center=True, rgb=GRAY, lead=17)
    ctext(y - 34, pes, "DVB", 17, rgb if rgb != GOLD else (.85, .6, 0)); ctext(y - 54, pen, "DV", 12, GRAY)
    top = y - 80
    c.setStrokeColorRGB(*rgb); c.setLineWidth(3)
    if kind == "box":
        c.setDash(3, 8); c.setLineCap(1); c.roundRect(80, 80, W - 160, top - 80, 18, fill=0, stroke=1); c.setDash()
    else:
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.5)
        for k in range(3):
            yy = top - 50 - k * 70
            text(80, yy + 6, f"{k + 1}.", "DVB", 18, NAVY); c.line(110, yy, W - 80, yy)
    number()

# ------------------------------------------------------------------ assemble
cover(); welcome()
SEQ = [("N", "a_aventurero"), ("O", 1), ("N", "a_luna"), ("P", "luna2"), ("P", "luna"), ("A", p_moon, p_planets), ("P", "astronauta"), ("P", "cohete"), ("P", "cohete2"), ("A", p_cipher, p_trivia), ("P", "saturno"),
       ("O", 2), ("N", "a_capitan"), ("P", "crucero"), ("P", "puerto"), ("A", p_shipparts, p_journal), ("P", "ancla"), ("P", "brujula"), ("A", p_scavenger, p_maze),
       ("O", 3), ("N", "a_paris"), ("P", "mapa"), ("P", "eiffel"), ("P", "machu"), ("A", p_riddles, p_match), ("P", "piramides"), ("P", "taj"), ("P", "muralla"), ("A", p_wordsearch, p_postcard),
       ("P", "libertad"), ("P", "fuji"), ("P", "coliseo"), ("A", p_sudoku, p_unscramble),
       ("O", 4), ("N", "a_cueva"), ("P", "geoda2"), ("P", "geoda"), ("P", "cueva"), ("A", p_teasers, p_vocab), ("P", "volcan2"), ("P", "volcan"), ("P", "laboratorio"), ("P", "trex"), ("P", "dinosaurio"),
       ("O", 5), ("N", "a_castillo"), ("P", "castillo"), ("P", "caballero"), ("P", "nave"), ("A", p_bricks, p_math),
       ("A", p_key1, p_key2), ("G",), ("A", p_certificate, p_passport)]
for u in SEQ:
    if u[0] == "P": picture_unit(PNUM[u[1]] - 1)
    elif u[0] == "N": adv_unit(u[1])
    elif u[0] == "O": chapter_opener(u[1])
    elif u[0] == "G":
        import pronounce
        seen = []; 
        for p in PICS:
            for es, en in p[5]:
                if es not in [x[0] for x in seen]: seen.append((es, en))
        pronounce.guide_pages(c, new, number, ctext, None, W, H, NAVY, GRAY, [TEAL, CORAL, GOLD, NAVY, GREEN, PURPLE], seen)
        while (pg[0] + 4) % 4:
            new(); tag("MIS IDEAS", TEAL); ctext(H - 110, "Mis dibujos", "DVB", 30, NAVY); ctext(H - 134, "My drawings", "DV", 15, GRAY)
            c.setStrokeColorRGB(*TEAL); c.setLineWidth(3); c.setDash(3, 8); c.setLineCap(1); c.roundRect(70, 80, W - 140, H - 260, 18, fill=0, stroke=1); c.setDash(); number()
    else:
        act_page(u[1]); act_page(u[2])
new(); notes(); number()
new(); back()
c.save()
print("pages", pg[0], "->", OUT)
if pg[0] % 4: sys.exit("page count not multiple of 4")
