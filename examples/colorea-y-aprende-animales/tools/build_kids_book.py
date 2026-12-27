#!/usr/bin/env python3
"""Builds Book B (ages 6-8): "Colorea y aprende español: Animales — Edición para niños"
Output: kids-interior.pdf, kids-cover.pdf, kids-pages.json, kids-cover-specs.json
Run:  python3 -I tools/build_kids_book.py
Reuses the helpers of build_book.py (adult book) but with pictures-kids/.
Coloring pages are single-sided (blank back, so markers cannot bleed onto the next picture);
puzzle pages are printed on both sides."""
import sys, os, json, random, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_book as bb
from build_book import (W, H, ctext, fit, outline_text, thumb, draw_art, logo, plain, wordsearch, crossword,
                        number_crossword, draw_ws, scramble, footer, page_no, canvas, pdfmetrics, Image, ImageReader)

HERE = bb.HERE
bb.PIC = HERE + "/pictures-kids/"
NAVY = (.1, .15, .3); TEAL = (0, .5, .5); GREY = (.35, .35, .35)

# key: (article+word, English, Spanish sentence, English sentence, pronunciation)
K = {
 "vaca": ("la vaca", "cow", "La vaca está en la granja.", "The cow is on the farm.", "BAH-kah"),
 "cerdo": ("el cerdo", "pig", "El cerdo está en el barro.", "The pig is in the mud.", "SEHR-doh"),
 "oveja": ("la oveja", "sheep", "La oveja está en el campo.", "The sheep is in the field.", "oh-BEH-hah"),
 "gato": ("el gato", "cat", "El gato está sentado.", "The cat is sitting.", "GAH-toh"),
 "pato": ("el pato", "duck", "El pato nada en el estanque.", "The duck swims in the pond.", "PAH-toh"),
 "perro": ("el perro", "dog", "El perro está sentado.", "The dog is sitting.", "PEH-rroh"),
 "gallina": ("la gallina", "hen", "La gallina tiene tres pollitos.", "The hen has three chicks.", "gah-YEE-nah"),
 "caballo": ("el caballo", "horse", "El caballo corre.", "The horse is running.", "kah-BAH-yoh"),
 "burro": ("el burro", "donkey", "El burro come una zanahoria.", "The donkey eats a carrot.", "BOO-rroh"),
 "conejo": ("el conejo", "rabbit", "El conejo tiene orejas largas.", "The rabbit has long ears.", "koh-NEH-hoh"),
 "león": ("el león", "lion", "El león tiene una melena grande.", "The lion has a big mane.", "leh-OHN"),
 "tigre": ("el tigre", "tiger", "El tigre salta.", "The tiger jumps.", "TEE-greh"),
 "cebra": ("la cebra", "zebra", "La cebra tiene rayas.", "The zebra has stripes.", "SEH-brah"),
 "mono": ("el mono", "monkey", "El mono está en una rama.", "The monkey is on a branch.", "MOH-noh"),
 "loro": ("el loro", "parrot", "El loro tiene plumas de colores.", "The parrot has colorful feathers.", "LOH-roh"),
 "jirafa": ("la jirafa", "giraffe", "La jirafa tiene el cuello largo.", "The giraffe has a long neck.", "hee-RAH-fah"),
 "elefante": ("el elefante", "elephant", "El elefante tiene una trompa larga.", "The elephant has a long trunk.", "eh-leh-FAHN-teh"),
 "serpiente": ("la serpiente", "snake", "La serpiente no tiene patas.", "The snake has no legs.", "sehr-PYEHN-teh"),
 "cocodrilo": ("el cocodrilo", "crocodile", "El cocodrilo está junto al río.", "The crocodile is next to the river.", "koh-koh-DREE-loh"),
 "flamenco": ("el flamenco", "flamingo", "El flamenco está en el agua.", "The flamingo is in the water.", "flah-MEHN-koh"),
 "pez": ("el pez", "fish", "El pez nada en el agua.", "The fish swims in the water.", "PEHS"),
 "foca": ("la foca", "seal", "La foca juega con una pelota.", "The seal plays with a ball.", "FOH-kah"),
 "pulpo": ("el pulpo", "octopus", "El pulpo tiene ocho brazos.", "The octopus has eight arms.", "POOL-poh"),
 "rana": ("la rana", "frog", "La rana está sobre una hoja.", "The frog is on a leaf.", "RAH-nah"),
 "delfín": ("el delfín", "dolphin", "El delfín salta en el mar.", "The dolphin jumps in the sea.", "dehl-FEEN"),
 "ballena": ("la ballena", "whale", "La ballena nada en el mar.", "The whale swims in the sea.", "bah-YEH-nah"),
 "tiburón": ("el tiburón", "shark", "El tiburón nada en el mar.", "The shark swims in the sea.", "tee-boo-ROHN"),
 "tortuga": ("la tortuga", "turtle", "La tortuga tiene un caparazón.", "The turtle has a shell.", "tohr-TOO-gah"),
 "cangrejo": ("el cangrejo", "crab", "El cangrejo tiene dos pinzas.", "The crab has two claws.", "kahn-GREH-hoh"),
 "pingüino": ("el pingüino", "penguin", "El pingüino está en el hielo.", "The penguin is on the ice.", "peen-GWEE-noh"),
 "oso": ("el oso", "bear", "El oso come miel.", "The bear eats honey.", "OH-soh"),
 "zorro": ("el zorro", "fox", "El zorro tiene una cola grande.", "The fox has a big tail.", "SOH-rroh"),
 "ardilla": ("la ardilla", "squirrel", "La ardilla come una nuez.", "The squirrel eats a walnut.", "ahr-DEE-yah"),
 "búho": ("el búho", "owl", "El búho está en una rama.", "The owl is on a branch.", "BOO-oh"),
 "panda": ("el panda", "panda", "El panda come bambú.", "The panda eats bamboo.", "PAHN-dah"),
 "abeja": ("la abeja", "bee", "La abeja vuela.", "The bee flies.", "ah-BEH-hah"),
 "araña": ("la araña", "spider", "La araña está en su telaraña.", "The spider is on its web.", "ah-RAH-nyah"),
 "caracol": ("el caracol", "snail", "El caracol lleva su casa.", "The snail carries its house.", "kah-rah-KOHL"),
 "mariposa": ("la mariposa", "butterfly", "La mariposa vuela.", "The butterfly flies.", "mah-ree-POH-sah"),
 "ratón": ("el ratón", "mouse", "El ratón come queso.", "The mouse eats cheese.", "rah-TOHN"),
}
# chapters: (name, English, animals) -- first 6 = word search, 4..9 = matching, shortest 6 = trace, every 2nd = count, shortest 6 (4+ letters) = missing letter
CH = [
 ("La granja", "The farm", ["vaca", "cerdo", "oveja", "gato", "pato", "perro", "gallina", "caballo", "burro", "conejo"]),
 ("La selva y la sabana", "Jungle and savanna", ["león", "tigre", "cebra", "mono", "loro", "jirafa", "elefante", "serpiente", "cocodrilo", "flamenco"]),
 ("El mar y el agua", "Sea and water", ["pez", "foca", "pulpo", "rana", "delfín", "ballena", "tiburón", "tortuga", "cangrejo", "pingüino"]),
 ("El bosque y el jardín", "Forest and garden", ["oso", "zorro", "búho", "panda", "abeja", "araña", "ardilla", "caracol", "mariposa", "ratón"]),
]
CW_WORDS = [["caballo", "gallina", "burro", "conejo", "vaca", "pato", "gato"],
            ["elefante", "serpiente", "flamenco", "cocodrilo", "mono", "loro", "tigre"],
            ["tiburón", "tortuga", "cangrejo", "pingüino", "delfín", "foca", "rana"],
            ["ardilla", "caracol", "mariposa", "ratón", "oso", "panda", "abeja"]]
assert sorted(sum([c[2] for c in CH], [])) == sorted(K)

# the adult helpers read bb.A for article/English; give them our dict in the same shape
bb.A = {k: v[:4] for k, v in K.items()}
CHN = lambda ci: CH[ci][0]
ANS = []; page_seq = []

def blank(c): pass

# ---------- fixed pages ----------
def title_page(c):
    c.setFillColorRGB(.97, .95, .9); c.rect(0, 0, W, H, stroke=0, fill=1)
    ctext(c, "Colorea y aprende español", W / 2, 610, "DVS", 38, NAVY)
    ctext(c, "Animales", W / 2, 550, "DVS", 56, (0, .55, .55))
    ctext(c, "Edición para niños · Edades 6 a 8", W / 2, 508, "DVB", 18, NAVY)
    ctext(c, "Color and Learn Spanish: Animals · Kids' Edition, ages 6–8", W / 2, 485, "DV", 13, (.25, .25, .25))
    for i, k in enumerate(["elefante", "loro", "tortuga"]):
        draw_art(c, k, 70 + i * 165, 250, 150, 200, scale=1)
    ctext(c, "40 dibujos para colorear · sopas de letras · números · laberintos", W / 2, 205, "DV", 12, (.2, .2, .2))
    logo(c, W / 2, 55, 270)

def copyright_page(c):
    y = 640
    for line in ["Colorea y aprende español: Animales — Edición para niños", "Color and Learn Spanish: Animals — Kids' Edition", "",
                 "Published by RAMP Linguistic Society Publishing", "© 2026 RAMP Linguistic Society LLC. All rights reserved.",
                 "West Palm Beach, Florida, USA", "info@ramplinguistic.com", "",
                 "No part of this book may be reproduced without written permission, except for",
                 "personal use by the original purchaser (coloring and practice).", "",
                 "Illustrations created with the help of AI tools and edited by RAMP Linguistic Society.",
                 "Words, puzzles and layout by RAMP Linguistic Society.", "", "First edition, 2026."]:
        ctext(c, line, W / 2, y, "DVB" if y == 640 else "DV", 12); y -= 22

def wrap(t, font, size, maxw):
    out, cur = [], ""
    for wd in t.split():
        if pdfmetrics.stringWidth((cur + " " + wd).strip(), font, size) > maxw: out.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    return out + [cur]

def parents_page(c):
    ctext(c, "Para madres, padres y docentes", W / 2, 715, "DVS", 26, NAVY)
    ctext(c, "A note for parents and teachers", W / 2, 690, "DV", 14, GREY)
    paras = [
     "Este libro está diseñado para ayudar a los niños a empezar a conocer palabras en español de forma divertida. Cada dibujo tiene una palabra y una oración muy corta, con su significado en inglés.",
     "This book is designed to help children start getting to know Spanish words in a fun way. Each picture has one word and one very short sentence, with the English meaning.",
     "Cómo ayudar: lean la palabra y la oración en voz alta juntos, dejen que los niños coloreen y repitan la palabra mientras colorean. No hace falta hablar español; la guía de pronunciación al final del libro les ayuda a decir cada palabra.",
     "How to help: read the word and sentence aloud together, let your child color, and repeat the word while coloring. You do not need to speak Spanish: the pronunciation guide at the end of the book shows how to say each word.",
     "Las letras y los sonidos del español son parecidos a los del inglés, con algunas diferencias (por ejemplo, la j suena como la h de «hat» en inglés y la rr se pronuncia vibrando la lengua). La guía lo explica.",
     "Spanish letters and sounds are similar to English, with a few differences (for example, j sounds like the h in 'hat', and rr is rolled). The guide explains it.",
     "Juegos: al final de cada capítulo hay una sopa de letras, unir dibujos con palabras, dibujar, trazar y escribir palabras, contar animales (con los números en español), letras que faltan y un laberinto. En la sopa de letras y en las letras que faltan no usamos acentos; la Ñ sí se usa. Las respuestas están al final.",
     "Games: at the end of each chapter there is a word search, picture-to-word matching, drawing, word tracing, counting with Spanish number words, missing letters and a maze. We leave out accents in the word search and missing-letter games; Ñ is used. The answers are at the end.",
     "Los niños aprenden a su propio ritmo. ¡Lo importante es divertirse y celebrar cada palabra nueva!", "Children learn at their own pace. What matters is having fun and celebrating each new word!"]
    y = 645
    for i, t in enumerate(paras):
        font, col = ("DV", (0, 0, 0)) if i % 2 == 0 or i >= 4 else ("DV", GREY)
        if i < 4 and i % 2 == 1: col = GREY
        c.setFont("DV", 12.5); c.setFillColorRGB(*col)
        for ln in wrap(t, "DV", 12.5, 470):
            c.drawString(70, y, ln); y -= 17
        y -= 9
    c.setFillColorRGB(0, 0, 0)

def howto_page(c):
    ctext(c, "¿Cómo usamos este libro?", W / 2, 725, "DVS", 30, NAVY)
    ctext(c, "How do we use this book?", W / 2, 700, "DV", 14, GREY)
    steps = [("1. Colorea", "Colorea el dibujo con crayones o lápices de colores.", "Color the picture with crayons or colored pencils."),
             ("2. Dilo", "Di la palabra y la oración en voz alta.", "Say the word and the sentence out loud."),
             ("3. Juega", "Haz los juegos al final de cada capítulo.", "Do the puzzles at the end of each chapter."),
             ("4. Revisa", "¿No sabes cómo se dice? Mira la guía al final.", "Not sure how to say it? Check the guide at the end.")]
    y = 640
    for t, es, en in steps:
        c.setFont("DVB", 22); c.setFillColorRGB(0, .5, .5); c.drawString(70, y, t)
        c.setFont("DV", 14); c.setFillColorRGB(0, 0, 0); c.drawString(90, y - 26, es)
        c.setFont("DV", 12); c.setFillColorRGB(.35, .35, .35); c.drawString(90, y - 46, en); y -= 92
    c.setFillColorRGB(.93, .96, .96); c.roundRect(60, 120, 492, 118, 10, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 13); c.drawString(78, 212, "Un consejo · A tip")
    c.setFont("DV", 11.5)
    tip = ("Los dibujos están impresos en una sola cara, con la página de atrás en blanco. Si usas marcadores, "
           "pon una hoja detrás del dibujo por si la tinta traspasa el papel. Con crayones y lápices no hace falta.")
    tip2 = "Coloring pages are printed on one side only. If you use markers, place a sheet of paper behind the page in case ink shows through."
    yy = 192
    for ln in wrap(tip, "DV", 11.5, 456): c.drawString(78, yy, ln); yy -= 15.5
    c.setFillColorRGB(.35, .35, .35); yy -= 3
    for ln in wrap(tip2, "DV", 11.5, 456): c.drawString(78, yy, ln); yy -= 15.5

def color_page(ci, n, k):
    def f(c):
        art, en, ses, sen, _ = K[k]
        outline_text(c, art, W / 2, 738, 52)
        ctext(c, en, W / 2, 712, "DV", 13, (.4, .4, .4))
        draw_art(c, k, 87, 108, 438, 584)
        ctext(c, ses, W / 2, 80, "DVB", fit(ses, "DVB", 19, 540))
        ctext(c, sen, W / 2, 56, "DV", 13, GREY)
        c.setFont("DV", 11); c.setFillColorRGB(.5, .5, .5); c.drawString(36, 20, f"{CHN(ci)} · {n}/10")
        c.drawCentredString(W / 2, 20, str(page_no[0])); c.setFillColorRGB(0, 0, 0)
    return f

# ---------- puzzles ----------
def al(k):
    w = K[k][0]
    return 'al ' + w[3:] if w.startswith('el ') else 'a ' + w

def head(c, title, sub, ci):
    ctext(c, f"{title} · {CHN(ci)}", W / 2, 745, "DVS", fit(f"{title} · {CHN(ci)}", "DVS", 24, 540), NAVY)
    bb.subline(c, sub, 722)

def ws_page(ci):
    ks = CH[ci][2][:6]; n = 8
    g, place = wordsearch([plain(k) for k in ks], n, ["R", "D"], ci + 21)
    ANS.append(("ws", ci, g, place))
    def f(c):
        head(c, "Sopa de letras", "Busca las palabras →  ↓   Find the words. They go across or down.", ci)
        cell = 52; x0 = (W - cell * n) / 2
        draw_ws(c, g, place, x0, 695, cell, font=30)
        y = 695 - cell * n - 40
        for i, k in enumerate(ks):
            col, row = i % 3, i // 3; x = 55 + col * 180; yy = y - row * 82
            thumb(c, k, x, yy - 60, 64)
            c.setFont("DVB", 14); c.setFillColorRGB(0, 0, 0); c.drawString(x + 56, yy - 24, plain(k))
            c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(x + 56, yy - 40, K[k][1])
        footer(c, CHN(ci))
    return f

def cw_page(ci):
    words = None
    for take in (7, 6, 5):
        try:
            ws_ = CW_WORDS[ci][:take]
            grid, placed = crossword([plain(k) for k in ws_], ci + 31); words = {plain(k): k for k in ws_}; break
        except Exception:
            continue
    assert words, "crossword failed"
    ordered, starts = number_crossword(grid, placed)
    ANS.append(("cw", ci, grid, ordered, starts))
    rows = max(p[0] for p in grid) + 1; cols = max(p[1] for p in grid) + 1
    def f(c):
        head(c, "Crucigrama", "Mira el dibujo y escribe la palabra en español.   Look at the picture; write the Spanish word.", ci)
        cell = min(36, 520 / max(rows, cols)); x0 = (W - cols * cell) / 2; ytop = 705
        for (r, cc), ch in grid.items():
            x = x0 + cc * cell; y = ytop - (r + 1) * cell
            c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(1.2); c.rect(x, y, cell, cell, stroke=1, fill=0)
            if (r, cc) in starts: c.setFont("DVB", 11); c.setFillColorRGB(0, 0, 0); c.drawString(x + 2, y + cell - 10, str(starts[(r, cc)]))
        ytop2 = ytop - rows * cell - 26
        per = (len(ordered) + 1) // 2; rowh = min(100, (ytop2 - 40) / per)
        for i, (num, w, r, cc, horiz) in enumerate(ordered):
            col, row = i // per, i % per; x = 50 + col * 280; y = ytop2 - row * rowh
            c.setFont("DVB", 15); c.setFillColorRGB(0, 0, 0); c.drawString(x, y - 18, f"{num}{'→' if horiz else '↓'}")
            th = min(rowh - 8, 84); thumb(c, words[w], x + 44, y - th, th)
            c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(x + 44 + th * .75 + 10, y - 30, f"{len(w)} letras")
        footer(c, CHN(ci))
    return f

def match_page(ci):
    ks = CH[ci][2][4:10]; rnd = random.Random(ci + 50)
    words = ks[:]; rnd.shuffle(words)
    ANS.append(("txt", ci, "Une con una línea · Matching", [f"dibujo {i + 1} → {chr(65 + words.index(k))} ({K[k][0].split()[1]})" for i, k in enumerate(ks)]))
    def f(c):
        head(c, "Une con una línea", "Une cada dibujo con su palabra.   Draw a line from each picture to its word.", ci)
        for i, k in enumerate(ks):
            y = 700 - i * 104
            thumb(c, k, 70, y - 90, 90); c.setFillColorRGB(0, 0, 0)
            c.setFont("DVB", 14); c.drawString(50, y - 14, str(i + 1))
            c.setLineWidth(1.5); c.circle(190, y - 45, 11, stroke=1, fill=0)
        for i, k in enumerate(words):
            y = 700 - i * 104
            c.setLineWidth(1.5); c.circle(330, y - 45, 11, stroke=1, fill=0)
            c.setFont("DVB", 22); c.setFillColorRGB(0, 0, 0); c.drawString(380, y - 52, K[k][0].split()[1])
            c.setFont("DVB", 14); c.setFillColorRGB(0, .5, .5); c.drawString(350, y - 50, chr(65 + i))
        footer(c, CHN(ci))
    return f

NUM = [("1", "uno", "OO-noh"), ("2", "dos", "DOHS"), ("3", "tres", "TREHS"), ("4", "cuatro", "KWAH-troh"), ("5", "cinco", "SEEN-koh"),
       ("6", "seis", "SAYSS"), ("7", "siete", "SYEH-teh"), ("8", "ocho", "OH-choh"), ("9", "nueve", "NWEH-veh"), ("10", "diez", "DYEHS")]
COUNTS = [[2, 4, 1, 5, 3], [3, 6, 2, 7, 4], [5, 8, 3, 6, 9], [7, 10, 4, 8, 9]]

def trace_page(ci):
    ks = sorted(CH[ci][2], key=lambda k: (len(plain(k)), k))[:6]
    def f(c):
        head(c, "Traza y escribe", "Traza la palabra y luego escríbela tú.   Trace the word, then write it yourself.", ci)
        for i, k in enumerate(ks):
            y = 705 - i * 108; w = K[k][0].split()[1]
            thumb(c, k, 48, y - 90, 90)
            c.setFont("DVB", 44); c.setFillColorRGB(.55, .55, .55); c.drawString(150, y - 40, w)
            c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(1.2); c.line(150, y - 82, 560, y - 82)
            c.setStrokeColorRGB(.75, .75, .75); c.setLineWidth(.6); c.setDash(3, 3); c.line(150, y - 62, 560, y - 62); c.setDash()
        footer(c, CHN(ci))
    return f

def count_page(ci):
    ks = CH[ci][2]; cnt = COUNTS[ci]; items = [(('caballo' if ks[i * 2] == 'gallina' else ks[i * 2]), n) for i, n in enumerate(cnt)]
    ANS.append(("txt", ci, "Cuenta · Count", [f"{i + 1}. {K[k][0]}: {n} ({NUM[n - 1][1]})" for i, (k, n) in enumerate(items)]))
    def f(c):
        head(c, "Cuenta", "Cuenta los animales y escribe el número.   Count the animals and write the number.", ci)
        for i, (d, w, pr) in enumerate(NUM):
            x = 56 + (i % 5) * 100; y = 700 - (i // 5) * 62
            c.setFillColorRGB(.93, .96, .96); c.roundRect(x - 6, y - 52, 92, 56, 8, stroke=0, fill=1)
            c.setFillColorRGB(0, .5, .5); c.setFont("DVB", 24); c.drawString(x, y - 26, d)
            c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 14); c.drawString(x + 36 if len(d) == 1 else x + 48, y - 22, w)
            c.setFont("DV", 11); c.setFillColorRGB(.35, .35, .35); c.drawString(x, y - 44, pr)
        for i, (k, n) in enumerate(items):
            y = 548 - i * 92
            for j in range(n): thumb(c, k, 50 + j * 52, y - 62, 62)
            c.setFont("DVB", 15); c.setFillColorRGB(0, 0, 0); c.drawString(50, y - 78, "Hay")
            c.setLineWidth(1.2); c.line(92, y - 80, 150, y - 80)
            c.setFont("DV", 11); c.setFillColorRGB(.35, .35, .35); c.drawString(160, y - 78, "How many?")
        footer(c, CHN(ci))
    return f

def letters_page(ci):
    ks = [k for k in sorted(CH[ci][2], key=lambda k: (len(plain(k)), k)) if len(plain(k)) >= 4][:6]
    rnd = random.Random(ci + 60); mis = []
    for k in ks:
        w = plain(k); opts = [i for i in range(1, len(w)) if w[i] != "Ñ"]; mis.append((k, w, rnd.choice(opts)))
    ANS.append(("txt", ci, "Letras que faltan · Missing letters (sin acentos · no accents)", [f"{i + 1}. {w}" for i, (k, w, ix) in enumerate(mis)]))
    def f(c):
        head(c, "Letras que faltan", "Escribe la letra que falta.   Write the missing letter.", ci)
        for i, (k, w, ix) in enumerate(mis):
            x = 50 + (i % 2) * 280; y = 700 - (i // 2) * 215
            thumb(c, k, x, y - 160, 160)
            shown = " ".join("_" if j == ix else ch for j, ch in enumerate(w))
            c.setFillColorRGB(0, 0, 0); c.setFont("DVB", fit(shown, "DVB", 30, 140)); c.drawString(x + 125, y - 85, shown)
        footer(c, CHN(ci))
    return f

def make_maze(cols, rows, seed):
    rnd = random.Random(seed)
    walls = {(r, c): {"N", "S", "E", "W"} for r in range(rows) for c in range(cols)}
    stack = [(0, 0)]; seen = {(0, 0)}
    D = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}; OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
    while stack:
        r, c = stack[-1]; opts = [(d, (r + D[d][0], c + D[d][1])) for d in D if (r + D[d][0], c + D[d][1]) in walls and (r + D[d][0], c + D[d][1]) not in seen]
        if not opts: stack.pop(); continue
        d, nx = rnd.choice(opts); walls[(r, c)].discard(d); walls[nx].discard(OPP[d]); seen.add(nx); stack.append(nx)
    # solution (BFS)
    prev = {(0, 0): None}; q = [(0, 0)]
    for cur in q:
        for d in D:
            if d in walls[cur]: continue
            nx = (cur[0] + D[d][0], cur[1] + D[d][1])
            if nx in walls and nx not in prev: prev[nx] = cur; q.append(nx)
    path = []; cur = (rows - 1, cols - 1)
    while cur: path.append(cur); cur = prev[cur]
    return walls, path[::-1]

MZ_C, MZ_R = 10, 11
def draw_maze(c, walls, x0, ytop, cell, path=None, lw=2.2):
    if path:
        c.setStrokeColorRGB(0, .6, .6); c.setLineWidth(max(2, cell * .3))
        pts = [(x0 + cc * cell + cell / 2, ytop - r * cell - cell / 2) for r, cc in path]
        for a, b in zip(pts, pts[1:]): c.line(a[0], a[1], b[0], b[1])
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(lw)
    for (r, cc), ws_ in walls.items():
        x = x0 + cc * cell; y = ytop - r * cell
        if "N" in ws_ and not (r == 0 and cc == 0): c.line(x, y, x + cell, y)
        if "W" in ws_: c.line(x, y, x, y - cell)
        if "S" in ws_ and not (r == MZ_R - 1 and cc == MZ_C - 1): c.line(x, y - cell, x + cell, y - cell)
        if "E" in ws_: c.line(x + cell, y, x + cell, y - cell)

def maze_page(ci):
    ks = CH[ci][2]; a, b = ks[0], ks[9]
    walls, path = make_maze(MZ_C, MZ_R, ci + 70); ANS.append(("mz", ci, walls, path))
    def f(c):
        head(c, "Laberinto", f"Ayuda {al(a)} a encontrar {al(b)}.   Help the {K[a][1]} find the {K[b][1]}.", ci)
        cell = 44; x0 = (W - cell * MZ_C) / 2; ytop = 690
        draw_maze(c, walls, x0, ytop, cell)
        ctext(c, "↓ empieza aquí", x0 + 40, 695, "DVB", 11, TEAL)
        thumb(c, a, 60, 60, 120); thumb(c, b, W - 60 - 90, 60, 120)
        c.setFont("DVB", 13); c.setFillColorRGB(0, 0, 0)
        c.drawString(60, 44, K[a][0]); c.drawRightString(W - 60, 44, K[b][0])
        footer(c, CHN(ci))
    return f

def draw_page(ci):
    def f(c):
        head(c, "Dibuja y escribe", "Dibuja tu animal favorito y escribe su nombre.   Draw your favorite animal and write its name.", ci)
        c.setLineWidth(2); c.setStrokeColorRGB(.2, .3, .5); c.roundRect(60, 190, 492, 500, 14, stroke=1, fill=0)
        c.setFont("DV", 14); c.setFillColorRGB(0, 0, 0); c.drawString(60, 150, "Mi animal favorito es:")
        c.setLineWidth(1); c.setStrokeColorRGB(0, 0, 0); c.line(230, 148, 552, 148)
        c.setFont("DV", 12); c.setFillColorRGB(.35, .35, .35); c.drawString(60, 110, "My favorite animal is: ______________")
        footer(c, CHN(ci))
    return f

# ---------- back matter ----------
def guide_pages():
    ks = sorted(K, key=lambda k: plain(k)); res = []
    for p in range(2):
        part = ks[p * 20:(p + 1) * 20]
        def f(c, part=part, p=p):
            ctext(c, "Guía de pronunciación", W / 2, 735, "DVS", 28, NAVY)
            ctext(c, f"Pronunciation guide · {p + 1}/2", W / 2, 712, "DV", 13, GREY)
            y = 676
            for i, k in enumerate(part):
                col, row = i % 2, i // 2; x = 50 + col * 280; yy = y - row * 40
                c.setFont("DVB", 15); c.setFillColorRGB(0, 0, 0); c.drawString(x, yy, K[k][0].split()[1])
                c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawString(x, yy - 14, K[k][1])
                c.setFont("DVB", 12); c.setFillColorRGB(0, .45, .45); c.drawString(x + 105, yy, f"[{K[k][4]}]")
            if p == 0:
                c.setFillColorRGB(.4, .4, .4)
            else:
                c.setFillColorRGB(0, 0, 0); c.setFont("DVB", 11); c.drawString(50, 235, "Cómo leer la guía · How to read the guide")
                notes = ["Las letras en MAYÚSCULAS son la sílaba que se dice más fuerte.", "CAPITAL letters = the stressed syllable.",
                         "ah = a en \"father\" · eh = e en \"bed\" · ee = i en \"see\" · oh = o en \"go\" · oo = u en \"moon\".",
                         "h en esta guía = la j española: como la h de «hat» (ah-BEH-hah = abeja).", "h here = the Spanish j.",
                         "rr = la r vibrante: toca el paladar con la punta de la lengua varias veces (como un motor).", "rr = rolled r.",
                         "En español la h escrita no se pronuncia, y la ll suena parecida a la y.", "The written h is silent; ll sounds like y.",
                         "Es una guía aproximada: ¡escucha, repite y practica con alguien que hable español!", "It is an approximate guide: listen, repeat and practice with someone who speaks Spanish."]
                yy = 222
                for t in notes:
                    c.setFont("DV", 11); c.setFillColorRGB(.15, .15, .15)
                    for ln in wrap(t, "DV", 11, 505): c.drawString(50, yy, ln); yy -= 13
                    yy -= 2
            c.setFillColorRGB(0, 0, 0); c.setFont("DV", 11); c.drawCentredString(W / 2, 20, str(page_no[0]))
        res.append(f)
    return res

def answer_pages():
    res = []
    for ci in range(4):
        def f(c, ci=ci):
            ctext(c, f"Respuestas · {CHN(ci)}", W / 2, 750, "DVS", 22, NAVY)
            a_ws = [a for a in ANS if a[0] == "ws" and a[1] == ci][0]; g, place = a_ws[2], a_ws[3]; n = len(g); cell = 18
            ctext(c, "Sopa de letras · Word search", 150, 722, "DVB", 11, TEAL); draw_ws(c, g, place, 150 - cell * n / 2, 712, cell, hilite=True, font=11)
            m = [a for a in ANS if a[0] == "mz" and a[1] == ci][0]; mc = 17
            ctext(c, "Laberinto · Maze", 440, 722, "DVB", 11, TEAL)
            draw_maze(c, m[2], 440 - mc * MZ_C / 2, 712, mc, path=m[3], lw=1)
            y = 500
            for a in [a for a in ANS if a[0] == "txt" and a[1] == ci]:
                ctext(c, a[2], W / 2, y, "DVB", 12, TEAL); y -= 20
                c.setFont("DV", 11); c.setFillColorRGB(0, 0, 0)
                for i, ln in enumerate(a[3]):
                    c.drawString(70 + (i % 2) * 260, y - (i // 2) * 17, ln)
                y -= ((len(a[3]) + 1) // 2) * 17 + 22
            c.setFont("DV", 11); c.setFillColorRGB(.4, .4, .4); c.drawCentredString(W / 2, 20, str(page_no[0]))
        res.append(f)
    return res

def diploma_page(c):
    c.setLineWidth(4); c.setStrokeColorRGB(.1, .15, .3); c.rect(40, 40, W - 80, H - 80, stroke=1, fill=0)
    c.setLineWidth(1.5); c.setStrokeColorRGB(0, .55, .55); c.rect(52, 52, W - 104, H - 104, stroke=1, fill=0)
    ctext(c, "¡Felicidades!", W / 2, 610, "DVS", 48, NAVY)
    ctext(c, "Congratulations!", W / 2, 575, "DV", 16, GREY)
    ctext(c, "Este diploma es para", W / 2, 505, "DV", 16)
    c.setLineWidth(1); c.setStrokeColorRGB(0, 0, 0); c.line(130, 450, W - 130, 450)
    ctext(c, "por colorear 40 animales y practicar palabras nuevas en español.", W / 2, 400, "DV", 13)
    ctext(c, "for coloring 40 animals and practicing new Spanish words.", W / 2, 380, "DV", 11, GREY)
    c.line(110, 250, 270, 250); c.line(W - 270, 250, W - 110, 250)
    ctext(c, "Fecha · Date", 190, 234, "DV", 11, GREY); ctext(c, "Firma · Signature", W - 190, 234, "DV", 11, GREY)
    logo(c, W / 2, 90, 220)

def thanks_page(c):
    ctext(c, "¡Gracias!", W / 2, 640, "DVS", 40, NAVY)
    ctext(c, "Gracias por elegir este libro.", W / 2, 610, "DV", 14, (.15, .15, .15)); ctext(c, "Thank you for choosing this book.", W / 2, 590, "DV", 12, (.4, .4, .4))
    y = 520
    for l in ["¿Ideas para el próximo libro? Escríbenos:", "Ideas for the next book? Email us:", "info@ramplinguistic.com", "", "RAMP Linguistic Society"]:
        ctext(c, l, W / 2, y, "DVB" if "@" in l or l.startswith("RAMP") else "DV", fit(l, "DV", 12, 540)); y -= 24

# ---------- assemble ----------
def build():
    seq = [title_page, copyright_page, parents_page, howto_page]
    for ci in range(4):
        for n, k in enumerate(CH[ci][2], 1): seq += [color_page(ci, n, k), blank]
        seq += [ws_page(ci), match_page(ci), trace_page(ci), count_page(ci), letters_page(ci), maze_page(ci), draw_page(ci)]
    seq += guide_pages(); seq += answer_pages(); seq += [diploma_page, thanks_page]
    assert len(seq) % 2 == 0, len(seq)
    first_color = 5
    return seq

def main():
    seq = build()
    c = canvas.Canvas(HERE + "/kids-interior.pdf", pagesize=(W, H))
    c.setTitle("Colorea y aprende español: Animales — Edición para niños"); c.setAuthor("RAMP Linguistic Society")
    for i, fn in enumerate(seq):
        page_no[0] = i + 1; fn(c); c.showPage()
    c.save()
    json.dump({"pages": len(seq)}, open(HERE + "/kids-pages.json", "w"))
    print("kids interior pages:", len(seq))
    build_cover(len(seq))

def build_cover(n_pages, ppp=0.002252):
    spine = n_pages * ppp * 72; bleed = 9
    tw = 2 * 612 + spine + 2 * bleed; th = 792 + 2 * bleed
    c = canvas.Canvas(HERE + "/kids-cover.pdf", pagesize=(tw, th)); c.setTitle("Cover: Colorea y aprende español: Animales (niños)")
    navy = (.04, .08, .18); gold = (.86, .72, .34); cream = (.96, .93, .86)
    backX = bleed; spineX = backX + 612; frontX = spineX + spine
    c.setFillColorRGB(*navy); c.rect(0, 0, spineX + spine, th, stroke=0, fill=1)
    im = Image.open(HERE + "/pictures-kids/cover.jpg").convert("RGB"); buf = io.BytesIO(); im.save(buf, "JPEG", quality=92); buf.seek(0)
    fw = 612 + bleed; fh = fw / 0.75
    c.drawImage(ImageReader(buf), frontX, (th - fh) / 2, fw, fh)
    cx = frontX + 306
    # title on the sky area, with a soft navy plate for legibility
    c.setFillColorRGB(*navy); c.setStrokeColorRGB(*gold); c.setLineWidth(1.5)
    c.roundRect(frontX + 40, 552, 532, 228, 14, stroke=1, fill=1)
    bb.ctext(c, "COLOREA Y APRENDE", cx, 740, "DVS", 32, gold)
    bb.ctext(c, "ESPAÑOL", cx, 672, "DVS", 52, cream)
    c.setStrokeColorRGB(*gold); c.setLineWidth(1); c.line(cx - 150, 656, cx + 150, 656)
    bb.ctext(c, "A N I M A L E S", cx, 632, "DVB", 22, gold)
    bb.ctext(c, "Edición para niños · Edades 6 a 8", cx, 600, "DVB", 15, cream)
    bb.ctext(c, "Color and Learn Spanish: Animals · Kids' Edition", cx, 581, "DV", 11.5, cream)
    bb.ctext(c, "40 dibujos para colorear · juegos · guía de pronunciación", cx, 564, "DV", 11, gold)
    # marker-safe seal (pictures on one side, blank back)
    sx, sy = frontX + 612 - 80, 96
    c.setFillColorRGB(*gold); c.circle(sx, sy, 62, stroke=0, fill=1)
    c.setStrokeColorRGB(*navy); c.setLineWidth(1.6); c.circle(sx, sy, 56, stroke=1, fill=0)
    bb.ctext(c, "Página de atrás", sx, sy + 12, "DVB", 11, navy)
    bb.ctext(c, "en blanco", sx, sy - 3, "DVB", 11, navy)
    bb.ctext(c, "Back page blank", sx, sy - 24, "DV", 11, navy)
    if n_pages > 79:
        c.saveState(); c.translate(spineX + spine / 2 - 4, th - 40); c.rotate(-90)
        c.setFillColorRGB(*gold); c.setFont("DVB", min(11, spine * .62)); c.drawString(0, 0, "Colorea y aprende español: Animales (niños)")
        c.restoreState()
    bx = backX + 306
    bb.ctext(c, "Colorea. Aprende. Juega.", bx, 690, "DVS", 28, gold)
    bb.ctext(c, "Color. Learn. Play.", bx, 668, "DV", 13, cream)
    items = [("40 dibujos de animales para colorear", "40 animal pictures to color"),
             ("Una palabra y una oración corta en cada página, con inglés", "One word and one short sentence on every page, with English"),
             ("Sopas de letras, contar, trazar, unir y laberintos", "Word searches, counting, tracing, matching and mazes"),
             ("Guía de pronunciación al final del libro", "Pronunciation guide at the end"),
             ("Dibujos en una sola cara; la página de atrás queda en blanco", "Pictures on one side; the back stays blank for markers")]
    y = 620
    for es, en in items:
        c.setFillColorRGB(*gold); c.circle(backX + 60, y + 4, 3.5, stroke=0, fill=1)
        c.setFillColorRGB(*cream); c.setFont("DVB", fit(es, "DVB", 13, 460)); c.drawString(backX + 74, y, es)
        c.setFont("DV", fit(en, "DV", 11, 460)); c.setFillColorRGB(.7, .75, .85); c.drawString(backX + 74, y - 15, en); y -= 48
    bb.ctext(c, "Diseñado para ayudar a los niños a empezar a conocer el español, a su ritmo.", bx, 372, "DV", 11, cream)
    bb.ctext(c, "Designed to help children start getting to know Spanish, at their own pace.", bx, 355, "DV", 11, (.7, .75, .85))
    for i, k in enumerate(["elefante", "mariposa", "gato", "ballena", "loro"]):
        c.setFillColorRGB(*gold); c.rect(backX + 50 + i * 106 - 2, 198, 96 * .75 + 4, 100, stroke=0, fill=1)
        draw_art(c, k, backX + 50 + i * 106, 200, 96 * .75, 96, scale=1)
    c.setFillColorRGB(*cream); c.roundRect(backX + 40, 36, 300, 78, 8, stroke=0, fill=1)
    logo(c, backX + 40 + 150, 36 + (78 - 280 * 914 / 3200) / 2, 280)
    c.setFillColor((1, 1, 1)); c.rect(backX + 612 - 36 - 144, 36, 144, 86, stroke=0, fill=1)
    c.save()
    json.dump({"pages": n_pages, "spine_in": round(spine / 72, 4), "cover_in": [round(tw / 72, 4), round(th / 72, 4)],
               "cover_px_300dpi": [round(tw / 72 * 300), round(th / 72 * 300)]}, open(HERE + "/kids-cover-specs.json", "w"))
    print("kids cover:", round(tw / 72, 3), "x", round(th / 72, 3), "in; spine", round(spine / 72, 4), "in")

if __name__ == "__main__":
    main()
