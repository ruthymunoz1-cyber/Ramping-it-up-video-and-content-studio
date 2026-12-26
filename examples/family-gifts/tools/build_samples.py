#!/usr/bin/env python3
"""Four SAMPLE personalized books (fictional families only), same format as the family-gift books.
Spanish edition: neutral Latin American Spanish. English edition: English target, Spanish support.
Run from tools/:  python3 build_samples.py   (no -I: imports sample_lib)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sample_lib as L
from sample_lib import *
from reportlab.pdfbase import pdfmetrics

OUTDIR = L.HERE + "/samples/"

CUR = {"t": "es"}
def bi(en, es): return (es, en) if CUR["t"] == "es" else (en, es)
PAIRS = [("title1","title2"),("tag1","tag2"),("hello1","hello2"),("wel1","wel2"),("with1","with2"),("ws_en","ws_es"),("ws_ie","ws_is"),("q_en","q_es"),("q_ie","q_is"),
         ("mz_en","mz_es"),("mz_ie","mz_is"),("dr_en","dr_es"),("gl_en","gl_es"),("gl_ie","gl_is"),("cert_en","cert_es"),("cert_t1","cert_t2"),("mt_ie","mt_is"),("hu_ie","hu_is"),("note_en","note_es")]
def target_first(S):
    S = dict(S)
    if S["id"] == "carmen": CUR["t"] = "en"; return S
    CUR["t"] = "es"
    for a, b in PAIRS:
        if a in S and b in S: S[a], S[b] = S[b], S[a]
    S["pics"] = [(es, en, fes, fen, w) for (en, es, fen, fes, w) in S["pics"]]
    S["qs"] = [(esq, a, q) for (q, a, esq) in S["qs"]]
    return S

def fit(s, font, size, width):
    while pdfmetrics.stringWidth(s, font, size) > width and size > 12: size -= 1
    return size

def word_box(x, w, tg, sup):
    L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(x, 34, w, 52, 10, fill=1, stroke=0)
    cx = x + w / 2
    ctext(64, tg, "DVB", 12.5 if len(tg) < 19 else 11, NAVY, x=cx); ctext(46, sup, "DV", 11, GRAY, x=cx)

def wm():
    c = L.c
    c.saveState(); c.setFillColorRGB(.5, .5, .5); c.setFillAlpha(.13)
    c.translate(W / 2, H / 2); c.rotate(52); c.setFont("DVB", 90)
    c.drawCentredString(0, 20, bi("SAMPLE", "MUESTRA")[0]); c.setFont("DVB", 52); c.drawCentredString(0, -40, bi("SAMPLE", "MUESTRA")[1])
    c.restoreState()

def end():
    wm(); number()

def cover(S):
    new()
    sc = W / 768; hh = 1024 * sc
    L.c.drawImage(L.ImageReader(L.PIC + S["id"] + "_cover.jpg"), 0, H - hh + (hh - H) / 2, W, hh)
    L.c.saveState(); L.c.setFillColorRGB(*NAVY); L.c.setFillAlpha(.82); L.c.roundRect(30, H - 250, W - 60, 214, 22, fill=1, stroke=0); L.c.restoreState()
    for k, (s, rgb) in enumerate([(S["title1"], (1, 1, 1)), (S["title2"], GOLD)]):
        sz = fit(s, "DVB", 30, W - 100); ctext(H - 92 - k * 40, s, "DVB", sz, rgb)
    ctext(H - 190, S["name"].upper(), "DVB", 64, (1, 1, 1))
    L.c.saveState(); L.c.setFillColorRGB(*NAVY); L.c.setFillAlpha(.85); L.c.roundRect(60, 28, W - 120, 56, 28, fill=1, stroke=0); L.c.restoreState()
    ctext(63, S["tag1"], "DVB", 15, (1, 1, 1)); ctext(42, S["tag2"], "DVB", 15, (1, 1, 1))
    wm()

def welcome(S):
    new()
    ctext(H - 100, S["hello1"], "DVB", 40, NAVY); ctext(H - 142, S["hello2"], "DVB", 40, PURPLE)
    L.c.drawImage(L.ImageReader(L.PIC + S["id"] + "_portrait.jpg"), W / 2 - 100, H - 420, 200, 267)
    y = para(0, H - 445, S["wel1"], "DV", 14, 450, center=True, lead=20)
    y = para(0, y - 4, S["wel2"], "DV", 14, 450, center=True, rgb=SPC, lead=20)
    ctext(150, S["with1"], "DVB", 18, PINK); ctext(126, S["with2"], "DVB", 18, PURPLE)
    end()

def pic(S, k, name=None):
    en, es, fen, fes, words = S["pics"][k]
    new()
    ctext(H - 42, en, "DVB", 22 if len(en) < 28 else 18, NAVY); ctext(H - 64, es, "DVB", 16 if len(es) < 28 else 14, PURPLE)
    L.c.drawImage(L.ImageReader(L.PIC + S["pic_files"][k] + ".jpg"), 101, 158, 410, 547)
    para(0, 142, fen, "DV", 11, 480, center=True, lead=13, rgb=NAVY)
    para(0, 112, fes, "DV", 11, 480, center=True, lead=13, rgb=SPC)
    for j, wd in enumerate(words): word_box(50 + j * 175, 166, *wd)
    end()

def wsearch(S):
    new(); y = header(S["ws_tag"], S["rgb"], S["ws_en"], S["ws_es"], 26)
    y = instr(y, S["ws_ie"], S["ws_is"])
    g, pos = wordsearch(S["ws_words"], 13, S["seed"], "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    cell = 30; draw_grid(g, (W - 13 * cell) / 2, y - 6, cell, 15)
    yy = y - 6 - 13 * cell - 22
    for k, (w, g2) in enumerate(S["ws_list"]):
        text(50 + (k % 4) * 132, yy - (k // 4) * 30, w, "DVB", 11, NAVY); text(50 + (k % 4) * 132, yy - (k // 4) * 30 - 13, g2, "DV", 11, GRAY)
    end()

def qpage(tg, rgb, en, es, ien, ies, qs, key):
    new(); y = header(tg, rgb, en, es, 28)
    y = instr(y, ien, ies)
    for k, item in enumerate(qs):
        q, a, esq = item
        y -= 14
        L.c.setFillColorRGB(*rgb); L.c.circle(78, y + 4, 12, fill=1, stroke=0); ctext(y, str(k + 1), "DVB", 13, (1, 1, 1), x=78)
        y = para(102, y, q, "DV", 12.5, 450, lead=17.5, rgb=NAVY)
        y = para(102, y - 3, esq, "DV", 11.5, 450, lead=15.5, rgb=SPC)
        text(102, y - 8, "Respuesta / Answer:" if CUR["t"] == "es" else "Answer / Respuesta:", "DVB", 11, GRAY); line_ans(230, y - 10, 200); y -= 34
    L.ANS[key] = [i[1] for i in qs]

def quiz(S):
    qpage(S["q_tag"], S["rgb"], S["q_en"], S["q_es"], S["q_ie"], S["q_is"], S["qs"], S["id"])
    end()

def maze(S):
    new(); y = header("BRAIN GAME · MAZE", TEAL, S["mz_en"], S["mz_es"], 28)
    y = instr(y, S["mz_ie"], S["mz_is"])
    walls, path = make_maze(13, 15, S["seed"]); cell = 30; x0 = (W - 13 * cell) / 2; y0 = 62
    draw_maze(walls, x0, y0, cell)
    ctext(y0 + 15 * cell + 6, bi("START · SALIDA", "SALIDA · START")[0] if False else ("SALIDA · START" if CUR["t"] == "es" else "START · SALIDA"), "DVB", 11, GREEN, x=x0 + 1.5 * cell); ctext(y0 - 16, ("META · FINISH" if CUR["t"] == "es" else "FINISH · META"), "DVB", 11, CORAL, x=x0 + 11.5 * cell)
    end()

def sudoku(S):
    puz, sol = sudoku9(S["seed"])
    new(); y = header("JUEGO MENTAL · NÚMEROS", TEAL, "Sudoku", "Sudoku", 30)
    y = instr(y, "Cada fila, columna y cuadro de 3×3 lleva del 1 al 9, sin repetir.", "Every row, column and 3×3 box holds 1 to 9 exactly once.")
    cell = 46; x0 = (W - 9 * cell) / 2; ytop = y - 10
    for r in range(9):
        for k in range(9):
            if puz[r][k]: ctext(ytop - r * cell - cell * .68, str(puz[r][k]), "DVB", 20, NAVY, x=x0 + k * cell + cell / 2)
    for i in range(10):
        L.c.setStrokeColorRGB(.2, .2, .2); L.c.setLineWidth(3 if i % 3 == 0 else .8)
        L.c.line(x0, ytop - i * cell, x0 + 9 * cell, ytop - i * cell); L.c.line(x0 + i * cell, ytop, x0 + i * cell, ytop - 9 * cell)
    end()

def draw_page(S):
    new(); tag(S["dr_tag"], TEAL); ctext(H - 110, S["dr_en"], "DVB", 28, NAVY); ctext(H - 138, S["dr_es"], "DVB", 18, PURPLE)
    L.c.setStrokeColorRGB(*TEAL); L.c.setLineWidth(3); L.c.setDash(3, 8); L.c.setLineCap(1); L.c.roundRect(70, 80, W - 140, H - 260, 18, fill=0, stroke=1); L.c.setDash()
    end()

def goal_page(S):
    new(); tag(S["gl_tag"], TEAL); ctext(H - 110, S["gl_en"], "DVB", 28, NAVY); ctext(H - 138, S["gl_es"], "DVB", 18, PURPLE)
    y = para(0, H - 180, S["gl_ie"], "DV", 13, 440, center=True, lead=19, rgb=NAVY)
    y = para(0, y - 2, S["gl_is"], "DV", 13, 440, center=True, lead=19, rgb=SPC)
    for k in range(8): L.c.setStrokeColorRGB(.7, .7, .7); L.c.setLineWidth(1); L.c.line(80, y - 40 - k * 48, W - 80, y - 40 - k * 48)
    end()

def calm(S):
    new(); tag("UNA PAUSA · TAKE FIVE", TEAL)
    ctext(H - 110, "Una pequeña pausa", "DVB", 30, NAVY); ctext(H - 136, "A Little Break", "DVB", 18, PURPLE)
    para(0, H - 178, "Traza el cuadrado con el dedo. Inhala 4, sostén 4, exhala 4, sostén 4. Repítelo varias veces y luego toma un lápiz y colorea.", "DV", 13, 440, center=True, lead=19, rgb=NAVY)
    para(0, H - 250, "Trace the square with your finger. Breathe in for 4, hold for 4, breathe out for 4, hold for 4. Do it a few times, then pick up a pencil and color.", "DV", 12, 440, center=True, lead=16, rgb=SPC)
    x0, y0, s = 171, 170, 270
    L.c.setStrokeColorRGB(*TEAL); L.c.setLineWidth(5); L.c.roundRect(x0, y0, s, s, 18, fill=0, stroke=1)
    for t, (lab, es, px, py) in enumerate([("INHALA", "breathe in", x0 + s / 2, y0 + s + 14), ("SOSTÉN", "hold", x0 + s + 14, y0 + s / 2), ("EXHALA", "breathe out", x0 + s / 2, y0 - 22), ("SOSTÉN", "hold", x0 - 14, y0 + s / 2)]):
        if t in (1, 3):
            L.c.saveState(); L.c.translate(px, py); L.c.rotate(-90 if t == 1 else 90); ctext(0, f"{lab} · {es}", "DVB", 11, TEAL, x=0); L.c.restoreState()
        else: ctext(py, f"{lab} · {es}", "DVB", 11, TEAL, x=px)
    ctext(y0 + s / 2 - 25, "4", "DVB", 80, (.72, .92, .92)); end()

def cert(S):
    new()
    L.c.setStrokeColorRGB(*GOLD); L.c.setLineWidth(8); L.c.rect(36, 36, W - 72, H - 72, fill=0, stroke=1)
    L.c.setStrokeColorRGB(*TEAL); L.c.setLineWidth(2); L.c.rect(50, 50, W - 100, H - 100, fill=0, stroke=1)
    ctext(H - 140, "CERTIFICADO" if CUR["t"] == "es" else "CERTIFICATE", "DVB", 38, TEAL); ctext(H - 176, S["cert_en"], "DVB", fit(S["cert_en"], "DVB", 24, W - 140), NAVY); ctext(H - 206, S["cert_es"], "DVB", fit(S["cert_es"], "DVB", 17, W - 140), PURPLE)
    ctext(H - 300, "Este certificado es para / This certificate is awarded to" if CUR["t"] == "es" else "This certificate is awarded to / Este certificado es para", "DV", 13, GRAY)
    L.c.setStrokeColorRGB(*NAVY); L.c.setLineWidth(2); L.c.line(130, H - 384, W - 130, H - 384)
    ctext(H - 376, S["name"], "DVB", 58, TEAL)
    para(0, H - 440, S["cert_t1"], "DV", 15, 410, center=True, lead=22, rgb=NAVY)
    para(0, H - 505, S["cert_t2"], "DV", 15, 410, center=True, lead=22, rgb=SPC)
    ctext(200, S["with1"], "DVB", 17, NAVY); L.c.setStrokeColorRGB(*NAVY); L.c.line(190, 192, W - 190, 192); ctext(170, S["with2"], "DVB", 15, PURPLE)
    simple_logo(W / 2, 80, 150); end()

def last(S):
    new(); tag(("RESPUESTAS · ANSWERS" if CUR["t"] == "es" else "ANSWERS · RESPUESTAS"), GRAY)
    ctext(H - 100, S["ans_title"], "DVB", 18, NAVY)
    ans = L.ANS[S["id"]]
    y = H - 135
    for k, a in enumerate(ans):
        y = para(66, y, f"{k + 1}. {a}", "DV", 12, 480, lead=17, rgb=NAVY)
    if S.get("_ans_match"): y = para(66, y - 2, "Match It: " + S["_ans_match"], "DV", 11, 480, lead=15, rgb=NAVY)
    if S.get("_ans_cipher"): y = para(66, y - 2, "Secret message: " + S["_ans_cipher"], "DV", 11, 480, lead=15, rgb=NAVY)
    y = para(66, y - 4, S["note_en"], "DV", 11, 480, lead=15, rgb=GRAY)
    y = para(66, y - 2, S["note_es"], "DV", 11, 480, lead=15, rgb=GRAY)
    yy = min(y - 30, 380)
    L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(40, 60, W - 80, yy - 50, 16, fill=1, stroke=0)
    a1, a2 = bi("Want a book like this for someone you love?", "¿Quieres un libro como este para alguien que amas?")
    b1, b2 = bi("This is a SAMPLE with a fictional family. Your book is made around the person you choose: their name, their interests and their level.", "Esta es una MUESTRA con una familia ficticia. Tu libro se crea alrededor de la persona que elijas: su nombre, sus intereses y su nivel.")
    ctext(yy - 22, a1, "DVB", 17, NAVY); ctext(yy - 44, a2, "DVB", 15, PURPLE)
    t = yy - 72
    t = para(70, t, b1, "DV", 11, 470, lead=15, rgb=NAVY)
    t = para(70, t - 2, b2, "DV", 11, 470, lead=15, rgb=SPC)
    ctext(t - 22, "info@ramplinguistic.com  ·  (561) 408-5694", "DVB", 13, NAVY)
    ctext(t - 42, "RAMP Linguistic Society Publishing", "DVB", 12, PURPLE)
    end()

import pronounce, random as _r
VCOL = [TEAL, CORAL, GOLD, NAVY, GREEN]
def pron_page(S):
    new(); tag(("DILO EN VOZ ALTA · SAY IT OUT LOUD" if CUR["t"] == "es" else "SAY IT OUT LOUD · DILO EN VOZ ALTA"), S["rgb"])
    if S["id"] == "carmen":
        ctext(H - 110, "Say It Out Loud", "DVB", 30, NAVY); ctext(H - 136, "Dilo en voz alta", "DVB", 18, PURPLE)
        y = para(0, H - 172, "English spelling can surprise you. Say each word slowly. CAPITALS show the strong syllable.", "DV", 13, 450, center=True, lead=19, rgb=NAVY)
        y = para(0, y - 2, "La ortografía del inglés puede sorprenderte. Di cada palabra despacio. Las MAYÚSCULAS marcan la sílaba fuerte.", "DV", 13, 450, center=True, lead=19, rgb=SPC)
        rows = [("garden", "GAR-den", "el jardín"), ("tomato", "tuh-MEY-toh", "el tomate"), ("flower", "FLAU-er", "la flor"), ("kitchen", "KI-chen", "la cocina"),
                ("basket", "BAS-ket", "la canasta"), ("fresh", "fresh (como “sh” en “shhh”)", "fresco")]
        for k, (a, b, d) in enumerate(rows):
            yy = y - 36 - k * 52; L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(60, yy - 14, W - 120, 44, 10, fill=1, stroke=0)
            text(76, yy + 6, a, "DVB", 16, NAVY); text(220, yy + 6, b, "DVB", 13, VCOL[k % 5] if k % 5 != 2 else NAVY); text(76, yy - 8, d, "DV", 11, GRAY)
        end(); return
    ctext(H - 110, "Dilo en voz alta", "DVB", 30, NAVY); ctext(H - 136, "Say It Out Loud", "DVB", 18, PURPLE)
    y = para(0, H - 168, "Las vocales del español siempre suenan igual. Las MAYÚSCULAS marcan la sílaba fuerte.", "DV", 13, 450, center=True, lead=19, rgb=NAVY)
    y = para(0, y - 2, "Spanish vowels always sound the same. CAPITALS show the strong syllable.", "DV", 13, 450, center=True, lead=19, rgb=SPC)
    for k, (Lt, snd, ex) in enumerate([("A", "ah", "mamá"), ("E", "eh", "peso"), ("I", "ee", "sí"), ("O", "oh", "sol"), ("U", "oo", "luna")]):
        x = 60 + k * 100; L.c.setFillColorRGB(*VCOL[k]); L.c.roundRect(x, y - 110, 88, 96, 14, stroke=0, fill=1)
        ctext(y - 62, Lt, "DVB", 48, (1, 1, 1), x=x + 44); ctext(y - 86, snd, "DVB", 14, (1, 1, 1), x=x + 44); ctext(y - 128, ex, "DV", 12, NAVY, x=x + 44)
    y0 = y - 170
    for k, (es, en) in enumerate(S["pics_words"]):
        yy = y0 - k * 44; L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(60, yy - 10, W - 120, 36, 10, fill=1, stroke=0)
        text(76, yy + 6, es, "DVB", 14, NAVY); text(250, yy + 6, pronounce.respell(es), "DV", 13, PINK); text(430, yy + 6, en, "DV", 11, GRAY)
    ctext(46, "El libro completo trae una guía para cada palabra en español.", "DV", 11, GRAY)
    end()

def match_page(S):
    new(); y = header(*(("UNE · MATCH", S["rgb"], "Une las parejas", "Match It", 28) if CUR["t"] == "es" else ("MATCH · UNE", S["rgb"], "Match It", "Une las parejas", 28)))
    y = instr(y, S["mt_ie"], S["mt_is"])
    pairs = S["match"]; rnd = _r.Random(S["seed"]); right = [p[1] for p in pairs]; rnd.shuffle(right)
    for k, (a, _) in enumerate(pairs):
        yy = y - 50 - k * 74
        L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(60, yy - 14, 210, 46, 10, fill=1, stroke=0); L.c.roundRect(W - 270, yy - 14, 210, 46, 10, fill=1, stroke=0)
        ctext(yy + 4, a, "DVB", 15, NAVY, x=165); ctext(yy + 4, right[k], "DV", 14, SPC, x=W - 165)
        for cx in (282, W - 282): L.c.setFillColorRGB(*S["rgb"]); L.c.circle(cx, yy + 9, 6, fill=1, stroke=0)
    S["_ans_match"] = ", ".join(f"{a} = {b}" for a, b in pairs)
    end()

def count_page(S):
    new(); y = header("CUENTA · COUNT", S["rgb"], "Cuenta y escribe", "Count and Write", 28)
    y = instr(y, "Cuenta los balones. Escribe el número y dilo en español.", "Count the balls. Write the number, then say it in Spanish.")
    names = ["uno", "dos", "tres", "cuatro", "cinco"]
    for k in range(5):
        yy = y - 60 - k * 96
        L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(54, yy - 24, W - 108, 84, 14, fill=1, stroke=0)
        for j in range(k + 1):
            cx = 90 + j * 44; L.c.setStrokeColorRGB(*NAVY); L.c.setLineWidth(2); L.c.setFillColorRGB(1, 1, 1); L.c.circle(cx, yy + 18, 17, fill=1, stroke=1)
            L.c.setFillColorRGB(*NAVY); L.c.circle(cx, yy + 18, 6, fill=1, stroke=0)
        L.c.setStrokeColorRGB(.6, .6, .6); L.c.setLineWidth(1.5); L.c.roundRect(W - 190, yy - 6, 50, 50, 8, fill=0, stroke=1)
        text(W - 125, yy + 8, "= ?", "DVB", 18, NAVY); text(W - 125, yy - 12, names[k], "DV", 11, GRAY)
    end()

def colors_page(S):
    new(); y = header("COLORES · COLORS", S["rgb"], "Mezcla los colores", "Mix the Colors", 28)
    y = instr(y, "Pinta los círculos. ¿Qué color forman dos colores?", "Paint the circles. What color do two colors make?")
    mixes = [((.2, .45, .9), (.98, .85, .1), (.2, .7, .3), "azul + amarillo = verde", "blue + yellow = green"),
             ((.9, .2, .2), (.98, .85, .1), (1, .55, .1), "rojo + amarillo = naranja", "red + yellow = orange"),
             ((.9, .2, .2), (.2, .45, .9), (.55, .3, .75), "rojo + azul = morado", "red + blue = purple"),
             ((.9, .2, .2), (1, 1, 1), (1, .7, .78), "rojo + blanco = rosado", "red + white = pink")]
    for k, (a, b, m, es, en) in enumerate(mixes):
        yy = y - 80 - k * 128
        for cx, col in ((120, a), (230, b), (440, m)):
            L.c.setFillColorRGB(*col); L.c.setStrokeColorRGB(*NAVY); L.c.setLineWidth(2); L.c.circle(cx, yy + 20, 36, fill=1, stroke=1)
        ctext(yy + 12, "+", "DVB", 34, NAVY, x=175); ctext(yy + 12, "=", "DVB", 34, NAVY, x=335)
        ctext(yy - 36, es, "DVB", 13, NAVY, x=W / 2); ctext(yy - 52, en, "DV", 11, GRAY, x=W / 2)
    end()

def cipher_page(S):
    msg = "EL DINERO CRECE CON EL TIEMPO"
    new(); y = header("CÓDIGO · CODE", S["rgb"], "Mensaje secreto", "Secret Message", 28)
    y = instr(y, "Cada letra avanzó 3 pasos (la A pasó a ser D). Retrocede 3 para leerla.", "Each letter moved 3 steps forward (A became D). Shift back 3 to read it.")
    enc = caesar(msg, 3)
    ctext(y - 50, enc, "DVB", 20, NAVY)
    ctext(y - 90, "Alphabet / Alfabeto", "DVB", 12, GRAY)
    al = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for k, ch in enumerate(al):
        x = 56 + (k % 13) * 38; yy = y - 125 - (k // 13) * 40
        L.c.setStrokeColorRGB(.7, .7, .7); L.c.rect(x, yy - 8, 36, 32, fill=0, stroke=1); ctext(yy + 2, ch, "DVB", 14, NAVY, x=x + 18)
    for k in range(3):
        L.c.setStrokeColorRGB(.6, .6, .6); L.c.setLineWidth(1.4); L.c.line(70, y - 250 - k * 50, W - 70, y - 250 - k * 50)
    para(70, y - 400, "Ahora escribe tu propio mensaje secreto en español y dáselo a un amigo.", "DV", 12, 470, lead=17, rgb=NAVY)
    para(70, y - 440, "Now write your own secret message in Spanish and give it to a friend.", "DV", 12, 470, lead=17, rgb=SPC)
    S["_ans_cipher"] = msg + " (el dinero crece con el tiempo)"
    end()

def postcard_page(S):
    new(); tag("WRITE · ESCRIBE", S["rgb"]); ctext(H - 110, "A Postcard in English", "DVB", 28, NAVY); ctext(H - 138, "Una postal en inglés", "DVB", 18, PURPLE)
    y = para(0, H - 172, "Write to someone you love. Use the starters if you like.", "DV", 13, 440, center=True, lead=19, rgb=NAVY)
    y = para(0, y - 2, "Escríbele a alguien que quieras. Usa las frases de apoyo si quieres.", "DV", 13, 440, center=True, lead=19, rgb=SPC)
    L.c.setStrokeColorRGB(*PURPLE); L.c.setLineWidth(3); L.c.roundRect(60, 120, W - 120, 380, 16, fill=0, stroke=1)
    L.c.setLineWidth(1.2); L.c.line(W / 2 + 40, 140, W / 2 + 40, 480)
    text(80, 470, "Dear ______,", "DVB", 14, NAVY)
    for k, t in enumerate(["Today I am in my garden.", "The tomatoes are ______.", "I am learning English because ______."]):
        text(80, 430 - k * 60, t, "DV", 12, GRAY); L.c.setStrokeColorRGB(.7, .7, .7); L.c.setLineWidth(1); L.c.line(80, 412 - k * 60, W / 2 + 20, 412 - k * 60)
    text(80, 200, "With love, ______", "DVB", 14, NAVY)
    text(W / 2 + 60, 470, "Stamp / Sello", "DV", 11, GRAY); L.c.setDash(3, 4); L.c.rect(W - 150, 420, 70, 55, fill=0, stroke=1); L.c.setDash()
    for k in range(3): L.c.setStrokeColorRGB(.7, .7, .7); L.c.line(W / 2 + 60, 380 - k * 40, W - 80, 380 - k * 40)
    end()

def hunt_page(S):
    new(); y = header(*(("BÚSQUEDA · TREASURE HUNT", S["rgb"], "Búsqueda del tesoro", "Treasure Hunt", 28) if CUR["t"] == "es" else ("TREASURE HUNT · BÚSQUEDA", S["rgb"], "Treasure Hunt", "Búsqueda del tesoro", 28)))
    y = instr(y, S["hu_ie"], S["hu_is"])
    for k, (a, b) in enumerate(S["hunt"]):
        yy = y - 56 - k * 80
        L.c.setFillColorRGB(.96, .96, .96); L.c.roundRect(60, yy - 22, W - 120, 62, 12, fill=1, stroke=0)
        L.c.setStrokeColorRGB(*S["rgb"]); L.c.setLineWidth(2.5); L.c.roundRect(76, yy - 4, 28, 28, 5, fill=0, stroke=1)
        text(124, yy + 14, a, "DVB", 16, NAVY); text(124, yy - 6, b, "DV", 12, GRAY)
    end()

def build(S):
    S = target_first(S)
    L.ANS.clear()
    L.start(OUTDIR + S["id"] + "-sample.pdf", S["doc_title"])
    cover(S); welcome(S); pic(S, 0); wsearch(S); pic(S, 1); quiz(S); pic(S, 2)
    pron_page(S); match_page(S); S["special"](S); hunt_page(S)
    S["p8"](S); S["p9"](S); S["p10"](S); cert(S); last(S)
    L.c.save(); print(S["id"], "pages", L.pg[0])

# ------------------------------------------------------------------ the four samples
def PIC3(a, b, c3, ids): return ids
MATEO = dict(
    id="mateo", name="Mateo", rgb=GREEN, seed=7, doc_title="Mateo - sample / muestra",
    title1="MATEO'S BOOK OF ADVENTURES", title2="EL LIBRO DE AVENTURAS DE MATEO",
    tag1="Color · Play · Learn Spanish", tag2="Colorea · Juega · Aprende español",
    hello1="Hello, Mateo!", hello2="¡Hola, Mateo!",
    wel1="This book is just for you. Color the soccer stars and the dinosaurs, play the games and learn new Spanish words.",
    wel2="Este libro es solo para ti. Colorea a las estrellas del fútbol y a los dinosaurios, juega y aprende palabras nuevas en español.",
    with1="With love, Grandma", with2="Con cariño, Abuela",
    pic_files=["mateo_c1", "mateo_c2", "mateo_c3"],
    pics=[("Goal!", "¡Gol!", "Mateo kicks the ball. He loves soccer!", "Mateo patea el balón. ¡Le encanta el fútbol!", [("el balón", "ball"), ("el gol", "goal"), ("el equipo", "team")]),
          ("Friendly dinosaurs", "Dinosaurios amigables", "A big T. rex and a triceratops live in the jungle.", "Un T. rex enorme y un triceratops viven en la selva.", [("el dinosaurio", "dinosaur"), ("la selva", "jungle"), ("el volcán", "volcano")]),
          ("At the museum", "En el museo", "Mateo looks at the skeleton of a giant dinosaur.", "Mateo mira el esqueleto de un dinosaurio gigante.", [("el esqueleto", "skeleton"), ("el museo", "museum"), ("la lupa", "magnifying glass")])],
    ws_tag="WORD SEARCH · SOPA DE LETRAS", ws_en="Soccer and Dinosaurs", ws_es="Fútbol y dinosaurios",
    ws_ie="Find the 12 Spanish words. They go across, down or diagonally.", ws_is="Encuentra las 12 palabras en español. Van en horizontal, vertical o diagonal. (No necesitas acentos.)",
    ws_words=["GOL", "BALON", "CANCHA", "EQUIPO", "ARCO", "PATEAR", "CORRER", "DINOSAURIO", "HUESO", "COLA", "DIENTE", "FOSIL"],
    ws_list=[("gol", "goal"), ("balón", "ball"), ("cancha", "field"), ("equipo", "team"), ("arco", "goalpost"), ("patear", "to kick"), ("correr", "to run"), ("dinosaurio", "dinosaur"), ("hueso", "bone"), ("cola", "tail"), ("diente", "tooth"), ("fósil", "fossil")],
    q_tag="BRAIN GAME · MATH", q_en="Goals and Dinosaurs", q_es="Goles y dinosaurios",
    q_ie="Count carefully. Write the number on the line.", q_is="Cuenta con cuidado. Escribe el número en la línea.",
    qs=[("A T. rex has 2 legs. How many legs do 3 T. rex have?", "6", "Un T. rex tiene 2 patas. ¿Cuántas patas tienen 3 T. rex?"),
        ("You score 4 goals on Monday and 3 goals on Tuesday. How many goals in all?", "7", "Anotas 4 goles el lunes y 3 el martes. ¿Cuántos goles son en total?"),
        ("There are 10 dinosaur bones. A dog takes 4. How many are left?", "6", "Hay 10 huesos de dinosaurio. Un perro se lleva 4. ¿Cuántos quedan?"),
        ("Count by twos: 2, 4, 6, __, 10", "8", "Cuenta de dos en dos: 2, 4, 6, __, 10")],
    mz_en="Dribble to the Goal", mz_es="Dribla hasta el gol", mz_ie="Find the path from START to FINISH without crossing a wall.", mz_is="Encuentra el camino de la salida a la meta sin cruzar ninguna pared.",
    dr_tag="MY IDEAS · MIS IDEAS", dr_en="Draw Your Dinosaur", dr_es="Dibuja tu dinosaurio",
    cert_en="OF SOCCER STAR AND EXPLORER", cert_es="DE ESTRELLA DEL FÚTBOL Y EXPLORADOR",
    cert_t1="for coloring, playing, counting and learning new Spanish words.", cert_t2="por colorear, jugar, contar y aprender palabras nuevas en español.")
MATEO.update(ans_title="Para el adulto / For the grown-up", note_en="Word search and maze: every word and the path can be found. Full books include complete answer keys.", note_es="Sopa de letras y laberinto: se pueden encontrar todas las palabras y el camino. Los libros completos incluyen todas las respuestas.")
MATEO.update(pics_words=[("el balón", "ball"), ("el gol", "goal"), ("el equipo", "team"), ("el dinosaurio", "dinosaur"), ("el museo", "museum"), ("la lupa", "magnifying glass")],
    mt_ie="Draw a line from each Spanish word to its English word.", mt_is="Une con una línea cada palabra en español con su palabra en inglés.",
    match=[("el balón", "ball"), ("el gol", "goal"), ("el equipo", "team"), ("el hueso", "bone"), ("la cola", "tail")],
    hu_ie="Find these things at home. Check the box and say the word out loud.", hu_is="Busca estas cosas en casa. Marca la casilla y di la palabra en voz alta.",
    hunt=[("un balón", "a ball"), ("un dinosaurio de juguete", "a toy dinosaur"), ("una camiseta roja", "a red shirt"), ("un zapato", "a shoe"), ("un libro", "a book"), ("una taza", "a cup")], special=count_page)
MATEO["p8"] = maze; MATEO["p9"] = draw_page; MATEO["p10"] = calm

SOFIA = dict(
    id="sofia", name="Sofía", rgb=PINK, seed=11, doc_title="Sofia - sample / muestra",
    title1="SOFÍA'S ART AND HORSE BOOK", title2="EL LIBRO DE ARTE Y CABALLOS DE SOFÍA",
    tag1="Color · Create · Learn Spanish", tag2="Colorea · Crea · Aprende español",
    hello1="Hello, Sofía!", hello2="¡Hola, Sofía!",
    wel1="This book is just for you. Color horses and paintings, solve the puzzles and collect new Spanish words.",
    wel2="Este libro es solo para ti. Colorea caballos y pinturas, resuelve los acertijos y reúne palabras nuevas en español.",
    with1="With love, Grandma", with2="Con cariño, Abuela",
    pic_files=["sofia_c1", "sofia_c2", "sofia_c3"],
    pics=[("A horse in the meadow", "Un caballo en el prado", "The horse gallops across the wildflowers.", "El caballo galopa entre las flores silvestres.", [("el caballo", "horse"), ("el prado", "meadow"), ("la montaña", "mountain")]),
          ("The art room", "El salón de arte", "Sofía paints a landscape at her easel.", "Sofía pinta un paisaje en su caballete.", [("el pincel", "paintbrush"), ("el lienzo", "canvas"), ("la pintura", "paint")]),
          ("A horse with patterns", "Un caballo con diseños", "Color each swirl and flower a different shade.", "Colorea cada espiral y cada flor de un tono distinto.", [("la crin", "mane"), ("la flor", "flower"), ("el diseño", "design")])],
    ws_tag="WORD SEARCH · SOPA DE LETRAS", ws_en="Art and Horses", ws_es="Arte y caballos",
    ws_ie="Find the 12 Spanish words. They go across, down or diagonally.", ws_is="Encuentra las 12 palabras en español. Van en horizontal, vertical o diagonal. (No necesitas acentos.)",
    ws_words=["CABALLO", "PINTURA", "PINCEL", "COLORES", "LIENZO", "GALOPE", "PRADO", "ARTISTA", "CRIN", "ESTABLO", "PAISAJE", "ROJO"],
    ws_list=[("caballo", "horse"), ("pintura", "paint"), ("pincel", "paintbrush"), ("colores", "colors"), ("lienzo", "canvas"), ("galope", "gallop"), ("prado", "meadow"), ("artista", "artist"), ("crin", "mane"), ("establo", "stable"), ("paisaje", "landscape"), ("rojo", "red")],
    q_tag="BRAIN GAME · RIDDLES", q_en="Art and Horse Riddles", q_es="Acertijos de arte y caballos",
    q_ie="Think it through. Write your answer on the line.", q_is="Piénsalo bien. Escribe tu respuesta en la línea.",
    qs=[("I have bristles but I am not an animal. You dip me in paint. What am I?", "A paintbrush (un pincel)", "Tengo cerdas pero no soy un animal. Me mojas en pintura. ¿Qué soy?"),
        ("Mix blue and yellow. What color do you get?", "Green (verde)", "Mezcla azul y amarillo. ¿Qué color obtienes?"),
        ("A horse has 4 legs. In a stable there are 6 horses. How many legs in all?", "24", "Un caballo tiene 4 patas. En un establo hay 6 caballos. ¿Cuántas patas hay en total?"),
        ("Which is the fastest: a walk, a trot or a gallop?", "A gallop (el galope)", "¿Cuál es el más rápido: el paso, el trote o el galope?")],
    mz_en="Gallop to the Stable", mz_es="Galopa hasta el establo", mz_ie="Help the horse find the path from START to FINISH without crossing a wall.", mz_is="Ayuda al caballo a encontrar el camino de la salida a la meta sin cruzar ninguna pared.",
    dr_tag="MY IDEAS · MIS IDEAS", dr_en="Draw Your Dream Horse", dr_es="Dibuja tu caballo soñado",
    cert_en="OF ARTIST AND HORSE LOVER", cert_es="DE ARTISTA Y AMANTE DE LOS CABALLOS",
    cert_t1="for coloring, creating, solving puzzles and learning new Spanish words.", cert_t2="por colorear, crear, resolver acertijos y aprender palabras nuevas en español.")
SOFIA.update(ans_title="Para el adulto / For the grown-up", note_en="Word search and maze: every word and the path can be found. Full books include complete answer keys.", note_es="Sopa de letras y laberinto: se pueden encontrar todas las palabras y el camino. Los libros completos incluyen todas las respuestas.")
SOFIA.update(pics_words=[("el caballo", "horse"), ("el prado", "meadow"), ("el pincel", "paintbrush"), ("el lienzo", "canvas"), ("la crin", "mane"), ("el diseño", "design")],
    mt_ie="Draw a line from each Spanish word to its English word.", mt_is="Une con una línea cada palabra en español con su palabra en inglés.",
    match=[("el caballo", "horse"), ("el pincel", "paintbrush"), ("el lienzo", "canvas"), ("la crin", "mane"), ("el prado", "meadow")],
    hu_ie="Find these things at home. Check the box and say the word out loud.", hu_is="Busca estas cosas en casa. Marca la casilla y di la palabra en voz alta.",
    hunt=[("un pincel", "a paintbrush"), ("algo rojo", "something red"), ("una flor", "a flower"), ("un lápiz", "a pencil"), ("una foto de un caballo", "a photo of a horse"), ("un papel blanco", "a white paper")], special=colors_page)
SOFIA["p8"] = maze; SOFIA["p9"] = draw_page; SOFIA["p10"] = calm

DANIEL = dict(
    id="daniel", name="Daniel", rgb=BLUE, seed=5, doc_title="Daniel - sample / muestra",
    title1="DANIEL'S MONEY AND MIND BOOK", title2="EL LIBRO DE DINERO Y MENTE DE DANIEL",
    tag1="Color · Think · Build · Spanish", tag2="Colorea · Piensa · Construye · Español",
    hello1="Hello, Daniel!", hello2="¡Hola, Daniel!",
    wel1="This book is just for you. Solve the number puzzles, color the money and math art pages, and read the Spanish words that go with them.",
    wel2="Este libro es solo para ti. Resuelve los acertijos de números, colorea las páginas de arte de dinero y matemáticas, y lee las palabras en español que los acompañan.",
    with1="With love, Grandpa", with2="Con cariño, Abuelo",
    pic_files=["daniel_c1", "daniel_c2", "daniel_c3"],
    pics=[("Bull and bear", "Toro y oso", "In the stock market, a bull means prices go up and a bear means they go down.", "En la bolsa de valores, el toro significa que los precios suben y el oso, que bajan.", [("la bolsa", "stock market"), ("subir", "to go up"), ("bajar", "to go down")]),
          ("A smart desk", "Un escritorio inteligente", "Small savings grow over time.", "Los pequeños ahorros crecen con el tiempo.", [("el ahorro", "savings"), ("la calculadora", "calculator"), ("la alcancía", "piggy bank")]),
          ("The golden spiral", "La espiral dorada", "The Fibonacci numbers 1, 1, 2, 3, 5, 8 build this spiral.", "Los números de Fibonacci 1, 1, 2, 3, 5, 8 forman esta espiral.", [("el número", "number"), ("la espiral", "spiral"), ("el patrón", "pattern")])],
    ws_tag="WORD SEARCH · SOPA DE LETRAS", ws_en="Money Words", ws_es="Palabras del dinero",
    ws_ie="Find the 12 Spanish words. They go across, down or diagonally.", ws_is="Encuentra las 12 palabras en español. Van en horizontal, vertical o diagonal. (No necesitas acentos.)",
    ws_words=["AHORRO", "INTERES", "DINERO", "PRECIO", "GANAR", "GASTAR", "BANCO", "DEUDA", "INVERTIR", "MONEDA", "SUELDO", "MERCADO"],
    ws_list=[("ahorro", "savings"), ("interés", "interest"), ("dinero", "money"), ("precio", "price"), ("ganar", "to earn"), ("gastar", "to spend"), ("banco", "bank"), ("deuda", "debt"), ("invertir", "to invest"), ("moneda", "coin"), ("sueldo", "salary"), ("mercado", "market")],
    q_tag="BRAIN GAME · MATH AND MONEY", q_en="Math and Money", q_es="Matemáticas y dinero",
    q_ie="Show your work in the margins. Write the final answer on the line.", q_is="Muestra tu procedimiento en los márgenes. Escribe la respuesta final en la línea.",
    qs=[("You save $25 each week. How many weeks until you reach $600?", "24 weeks (24 semanas)", "Ahorras $25 cada semana. ¿Cuántas semanas necesitas para llegar a $600?"),
        ("A jacket costs $80 and is 25% off. What is the sale price?", "$60", "Una chaqueta cuesta $80 y tiene 25 % de descuento. ¿Cuál es el precio con descuento?"),
        ("You invest $1000 at 10% interest per year, added each year. How much do you have after 2 years?", "$1210", "Inviertes $1000 con un interés del 10 % anual, que se suma cada año. ¿Cuánto tienes después de 2 años?"),
        ("What number comes next: 1, 1, 2, 3, 5, 8, __ ?", "13", "¿Qué número sigue: 1, 1, 2, 3, 5, 8, __ ?")],
    dr_tag="MY GOALS · MIS METAS", dr_en="My Money Goal", dr_es="Mi meta de dinero",
    gl_tag="MY GOALS · MIS METAS", gl_en="My Money Goal", gl_es="Mi meta de dinero",
    gl_ie="What do you want to save for? How much, and by when? Write your plan.", gl_is="¿Para qué quieres ahorrar? ¿Cuánto y para cuándo? Escribe tu plan.",
    cert_en="OF MATH AND MONEY CHAMPION", cert_es="DE CAMPEÓN DE MATEMÁTICAS Y DINERO",
    cert_t1="for solving hard puzzles, thinking big and learning Spanish along the way.", cert_t2="por resolver acertijos difíciles, pensar en grande y aprender español en el camino.")
DANIEL.update(ans_title="Respuestas / Answer key", note_en="Word search and sudoku: the sudoku solution and word positions are in the full book's answer key.", note_es="Sopa de letras y sudoku: la solución del sudoku y la posición de las palabras están en las respuestas del libro completo.")
DANIEL.update(pics_words=[("el ahorro", "savings"), ("la bolsa", "stock market"), ("el patrón", "pattern"), ("el número", "number"), ("la calculadora", "calculator"), ("la espiral", "spiral")],
    mt_ie="Draw a line from each Spanish word to its English word.", mt_is="Une con una línea cada palabra en español con su palabra en inglés.",
    match=[("el ahorro", "savings"), ("el precio", "price"), ("la deuda", "debt"), ("el banco", "bank"), ("el sueldo", "salary")],
    hu_ie="Find these things at home. Check the box and say the word out loud.", hu_is="Busca estas cosas en casa. Marca la casilla y di la palabra en voz alta.",
    hunt=[("una moneda", "a coin"), ("un billete", "a bill"), ("una calculadora", "a calculator"), ("un recibo", "a receipt"), ("un reloj", "a clock"), ("una tarjeta", "a card")], special=cipher_page)
DANIEL["p8"] = sudoku; DANIEL["p9"] = goal_page; DANIEL["p10"] = calm

def mand_page(S, idx): pic(S, idx)
CARMEN = dict(
    id="carmen", name="Carmen", rgb=PURPLE, seed=3, doc_title="Carmen - sample / muestra",
    title1="CARMEN'S GARDEN AND KITCHEN BOOK", title2="EL LIBRO DE JARDÍN Y COCINA DE CARMEN",
    tag1="Color · Relax · Learn English", tag2="Colorea · Relájate · Aprende inglés",
    hello1="Hello, Carmen!", hello2="¡Hola, Carmen!",
    wel1="This book is for you. Color when you need a break, learn a little English every day, and enjoy a quiet moment.",
    wel2="Este libro es para ti. Colorea cuando necesites una pausa, aprende un poco de inglés cada día y disfruta de un momento de calma.",
    with1="With love, your daughter Valeria", with2="Con cariño, tu hija Valeria",
    pic_files=["carmen_garden", "carmen_market", "carmen_kitchen", "carmen_mandala", "carmen_nook", "carmen_zen"],
    pics=[("The garden", "El jardín", "Carmen waters the flowers every morning.", "Carmen riega las flores todas las mañanas.", [("flowers", "las flores"), ("garden", "el jardín"), ("watering can", "la regadera")]),
          ("At the market", "En el mercado", "A mother and her daughter choose fresh tomatoes together.", "Una madre y su hija escogen tomates frescos juntas.", [("tomatoes", "los tomates"), ("basket", "la canasta"), ("fresh", "fresco, fresca")]),
          ("The kitchen", "La cocina", "The soup is cooking. What smells so good?", "La sopa se cocina a fuego lento. ¿Qué huele tan rico?", [("pot", "la olla"), ("spoon", "la cuchara"), ("herbs", "las hierbas")]),
          ("A little break: garden medallion", "Una pausa: medallón del jardín", "Breathe in, breathe out, and color one petal at a time.", "Inhala, exhala y colorea un pétalo a la vez.", [("breathe", "respirar"), ("petal", "el pétalo"), ("calm", "la calma")]),
          ("A quiet corner", "Un rincón tranquilo", "Rain on the window and tea on the table.", "Lluvia en la ventana y un té sobre la mesa.", [("window", "la ventana"), ("blanket", "la manta"), ("cup", "la taza")]),
          ("Pattern garden", "Jardín de patrones", "Color each section with a color you love.", "Colorea cada sección con un color que te guste.", [("leaf", "la hoja"), ("pattern", "el patrón"), ("petal", "el pétalo")])],
    ws_tag="WORD SEARCH · SOPA DE LETRAS", ws_en="Garden and Kitchen Words", ws_es="Palabras del jardín y la cocina",
    ws_ie="Find the 12 English words. They go across, down or diagonally.", ws_is="Encuentra las 12 palabras en inglés. Van en horizontal, vertical o diagonal.",
    ws_words=["GARDEN", "TOMATO", "FLOWER", "KITCHEN", "BASKET", "MARKET", "HERBS", "SOUP", "BREAD", "WATER", "SUNNY", "FRESH"],
    ws_list=[("garden", "jardín"), ("tomato", "tomate"), ("flower", "flor"), ("kitchen", "cocina"), ("basket", "canasta"), ("market", "mercado"), ("herbs", "hierbas"), ("soup", "sopa"), ("bread", "pan"), ("water", "agua"), ("sunny", "soleado"), ("fresh", "fresco")],
    q_tag="ENGLISH · AT THE MARKET", q_en="At the Market", q_es="En el mercado",
    q_ie="Practice real-life English. Write your answer on the line.", q_is="Practica inglés de la vida real. Escribe tu respuesta en la línea.",
    qs=[("Tomatoes cost $2 a pound. How much do 3 pounds cost?", "$6", "Los tomates cuestan $2 la libra. ¿Cuánto cuestan 3 libras?"),
        ("Complete the polite phrase: \"Could I have two tomatoes, ______?\"", "please (por favor)", "Completa la frase cortés: «Could I have two tomatoes, ______?»"),
        ("How do you ask the price? a) How much is this? b) How many is this? c) How old is this?", "a) How much is this?", "¿Cómo preguntas el precio? a) How much is this? b) How many is this? c) How old is this?"),
        ("Unscramble the letters: O T M A T O", "TOMATO", "Ordena las letras: O T M A T O")],
    cert_en="OF GARDEN AND KITCHEN ENGLISH", cert_es="DE INGLÉS DEL JARDÍN Y LA COCINA",
    cert_t1="for coloring, relaxing and learning a little English every day.", cert_t2="por colorear, relajarte y aprender un poco de inglés cada día.")
def c_p8(S): pic(S, 3)
def c_p9(S): pic(S, 4)
def c_p10(S): pic(S, 5)
CARMEN.update(ans_title="Answer key / Respuestas", note_en="Word search: the word positions are in the full book's answer key.", note_es="Sopa de letras: la posición de las palabras está en las respuestas del libro completo.")
CARMEN.update(pics_words=[], mt_ie="Draw a line from each English word to its Spanish word.", mt_is="Une con una línea cada palabra en inglés con su palabra en español.",
    match=[("garden", "el jardín"), ("tomato", "el tomate"), ("basket", "la canasta"), ("window", "la ventana"), ("spoon", "la cuchara")],
    hu_ie="Find these things at home. Check the box and say the word in English.", hu_is="Busca estas cosas en casa. Marca la casilla y di la palabra en inglés.",
    hunt=[("a tomato", "un tomate"), ("a spoon", "una cuchara"), ("a plant", "una planta"), ("a cup", "una taza"), ("a window", "una ventana"), ("a book", "un libro")], special=postcard_page)
CARMEN["p8"] = c_p8; CARMEN["p9"] = c_p9; CARMEN["p10"] = c_p10

if __name__ == "__main__":
    for S in (MATEO, SOFIA, DANIEL, CARMEN): build(S)
