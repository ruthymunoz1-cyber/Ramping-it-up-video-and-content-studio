"""Pronunciation guide for the family gift booklets (Latin American Spanish, English-friendly respelling)."""
import re
V = "aeiouáéíóúü"; STRONG = "aeoáéíóú"
UNITS = {"pr", "pl", "br", "bl", "fr", "fl", "gr", "gl", "cr", "cl", "tr", "dr", "ch", "ll", "rr"}
OVERRIDE = {"y": "ee", "a": "ah", "o": "oh", "e": "eh", "u": "oo"}

def syllables(w):
    # tokens: vowels (with diphthong joining) and consonants
    toks = []; i = 0
    while i < len(w):
        ch = w[i]
        if ch in V:
            j = i
            while j + 1 < len(w) and w[j + 1] in V:
                a, b = w[j], w[j + 1]
                weak = lambda x: x in "iuü"
                if weak(a) and weak(b) and a != b: j += 1; continue          # ui, iu
                if weak(a) and b in STRONG and b not in "áéíóú" or weak(a) and b in "áéó": j += 1; continue
                if a in "aeoáéó" and weak(b): j += 1; continue               # ai, au, ...
                break
            toks.append(("V", w[i:j + 1])); i = j + 1
        else:
            if w[i:i + 2] in UNITS: toks.append(("C", w[i:i + 2])); i += 2
            elif w[i:i + 2] in ("qu", "gu") and i + 2 < len(w) and w[i + 2] in "eiéí": toks.append(("C", w[i:i + 2])); i += 2
            else: toks.append(("C", ch)); i += 1
    syl = []; cur = []
    k = 0
    # group: onset consonants + vowel + coda
    nuclei = [n for n, t in enumerate(toks) if t[0] == "V"]
    if not nuclei: return [w]
    bounds = [0]
    for a, b in zip(nuclei, nuclei[1:]):
        cons = list(range(a + 1, b))
        if not cons: bounds.append(b)
        elif len(cons) == 1: bounds.append(cons[0])
        elif len(cons) == 2: bounds.append(cons[1])
        else: bounds.append(cons[-2] if toks[cons[-2]][1] + toks[cons[-1]][1] in UNITS or toks[cons[-1]][1] in "lr" else cons[-1])
    bounds.append(len(toks))
    return ["".join(t[1] for t in toks[bounds[n]:bounds[n + 1]]) for n in range(len(bounds) - 1)]

def stress_index(sy):
    for n, s in enumerate(sy):
        if any(ch in "áéíóú" for ch in s): return n
    if len(sy) == 1: return 0
    last = sy[-1]
    return len(sy) - 2 if last[-1] in "aeiouns" and not (len(last) > 1 and last[-1] == "s" and last[-2] not in V and False) else len(sy) - 1

VOW = {"a": "ah", "á": "ah", "e": "eh", "é": "eh", "i": "ee", "í": "ee", "o": "oh", "ó": "oh", "u": "oo", "ú": "oo", "ü": "w"}
DIPH = {"ai": "y", "ay": "y", "ei": "ay", "ey": "ay", "oi": "oy", "oy": "oy", "au": "ow", "eu": "eh-oo",
        "ia": "yah", "ie": "yeh", "io": "yoh", "iu": "yoo", "ua": "wah", "ue": "weh", "uo": "woh", "ui": "wee"}

def respell_syl(s, first, last_of_word):
    out = ""; i = 0; s = s.lower()
    while i < len(s):
        two = s[i:i + 2]; ch = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else "#"
        if two in ("qu", "gu") and nxt == "u" and i + 2 < len(s) and s[i + 2] in "eiéí":
            out += "k" if ch == "q" else "g"; i += 2; continue
        if two == "ch": out += "ch"; i += 2; continue
        if two == "ll": out += "y"; i += 2; continue
        if two == "rr": out += "rr"; i += 2; continue
        if ch == "ñ": out += "ny"
        elif ch == "h": pass
        elif ch == "j": out += "h"
        elif ch == "g": out += "h" if nxt in "eiéí" else "g"
        elif ch == "c": out += "s" if nxt in "eiéí" else "k"
        elif ch == "z": out += "s"
        elif ch == "v": out += "b"
        elif ch == "x": out += "ks"
        elif ch == "y" and (nxt == "#" or nxt not in V): out += "ee"
        elif ch == "y": out += "y"
        elif ch == "r": out += "rr" if (i == 0 and first) else "r"
        elif ch in VOW or ch == "ü":
            # vowel group
            j = i
            while j < len(s) and s[j] in V: j += 1
            grp = s[i:j]
            key = re.sub("[áéíóúü]", lambda m: {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u"}[m.group()], grp)
            if grp == "y": out += "ee"
            elif len(key) == 1: out += VOW[grp]
            elif key in DIPH and not any(c in "íú" for c in grp): out += DIPH[key]
            else: out += "-".join(VOW[c] for c in grp)
            i = j; continue
        else: out += ch
        i += 1
    return out

SPECIAL = {"seis": "sayss"}

def respell(phrase):
    words = []
    for w in re.findall(r"[a-záéíóúüñ]+", phrase.lower()):
        if w in SPECIAL: words.append(SPECIAL[w]); continue
        sy = syllables(w); st = stress_index(sy)
        parts = []
        for n, s in enumerate(sy):
            r = respell_syl(s, n == 0, n == len(sy) - 1)
            parts.append(r.upper() if n == st and len(sy) > 1 else r)
        words.append("-".join(parts))
    return " ".join(words)

def guide_pages(c, begin, finish, ctext, text, W, H, NAVY, GRAY, COLS, pairs, per_page=25, row=25, parent=False):
    """pairs: [(spanish, english)] -> sounds page + word pages. Returns number of pages drawn."""
    n = 0
    def text(x, y, st, f, sz, rgb=None):
        c.setFont(f, sz); c.setFillColorRGB(*(rgb or NAVY)); c.drawString(x, y, st)
    begin()
    if parent:
        ctext(H - 62, "NOTA PARA MAMÁ Y PAPÁ", "DVB", 30, COLS[0]); ctext(H - 86, "A note for parents: how to say the words", "DV", 15, GRAY)
        ctext(H - 108, "Los pequeños aprenden escuchando. Lean las palabras en voz alta, despacio, y repítanlas juntos.", "DV", 11, NAVY)
        ctext(H - 123, "Little ones learn by listening. Read the words aloud slowly and say them together.", "DV", 11, GRAY)
        ctext(H - 145, "Las vocales siempre suenan igual · Vowels always sound the same", "DV", 11, GRAY)
    else:
        ctext(H - 70, "¿CÓMO SE DICE?", "DVB", 34, COLS[0]); ctext(H - 96, "How to say it!", "DV", 16, GRAY)
        ctext(H - 130, "Las vocales siempre suenan igual · Vowels always sound the same", "DV", 12, GRAY)
    vows = [("A", "ah", "mamá"), ("E", "eh", "peso"), ("I", "ee", "sí"), ("O", "oh", "sol"), ("U", "oo", "luna")]
    for k, (L, snd, ex) in enumerate(vows):
        x = 72 + k * 100
        c.setFillColorRGB(*COLS[k % len(COLS)]); c.roundRect(x, H - 250, 88, 100, 14, stroke=0, fill=1)
        ctext(H - 205, L, "DVB", 52, (1, 1, 1), x=x + 44); ctext(H - 232, snd, "DVB", 15, (1, 1, 1), x=x + 44)
        ctext(H - 270, ex, "DV", 12, NAVY, x=x + 44)
    tips = [("LL", "suena como la \"y\" en yo", "sounds like English \"y\"  (calle → KAH-yeh)"),
            ("Ñ", "suena \"ny\"", "like \"ny\" in canyon  (niño → NEE-nyoh)"),
            ("RR", "la erre vibra", "roll your tongue  (perro → PEH-rroh)"),
            ("J / G+e,i", "suena \"h\"", "like English \"h\"  (jugo → HOO-goh)"),
            ("H", "es muda", "silent  (helado → eh-LAH-doh)"),
            ("Z / C+e,i", "suena \"s\"", "like English \"s\"  (cena → SEH-nah)"),
            ("QU", "suena \"k\"", "like \"k\"  (queso → KEH-soh)"),
            ("V", "suena igual que la \"b\"", "same sound as \"b\"  (vaca → BAH-kah)")]
    for k, (a, b, d) in enumerate(tips):
        yy = H - 325 - k * 46
        c.setFillColorRGB(*COLS[(k + 2) % len(COLS)]); c.roundRect(60, yy - 10, 80, 34, 8, stroke=0, fill=1)
        ctext(yy + 1, a, "DVB", 15, (1, 1, 1), x=100)
        text(158, yy + 10, b, "DVB", 13, NAVY); text(158, yy - 4, d, "DV", 10.5, GRAY)
    ctext(60, "Las mayúsculas muestran la sílaba fuerte · CAPITALS show the stressed syllable", "DV", 11, GRAY)
    finish(); n += 1
    for start in range(0, len(pairs), per_page):
        chunk = pairs[start:start + per_page]
        begin()
        if parent: ctext(H - 70, "PARA DECIR JUNTOS", "DVB", 32, COLS[1]); ctext(H - 96, "For parents: say it together, slowly, and let your little one repeat", "DV", 13, GRAY)
        else: ctext(H - 70, "¡DILO EN VOZ ALTA!", "DVB", 32, COLS[1]); ctext(H - 96, "Say it out loud!", "DV", 16, GRAY)
        for k, (es, en) in enumerate(chunk):
            yy = H - 150 - k * row
            c.setFillColorRGB(*COLS[k % len(COLS)]); c.circle(66, yy + 4, 5, stroke=0, fill=1)
            text(82, yy, es, "DVB", 14, NAVY); rs = respell(es); text(290, yy, rs, "DVB", 12 if len(rs) < 26 else 10.5, COLS[k % len(COLS)])
            text(515, yy, en, "DV", 9.5, GRAY)
        finish(); n += 1
    return n

if __name__ == "__main__":
    for w in ["gatito", "perrito", "mariposa", "corazón", "conejito", "helado", "pastor alemán", "muñeca", "castillo", "bailarina",
              "uno", "cuatro", "siete", "nueve", "diez", "volteo", "bomberos", "camión", "guagua escolar", "patrulla",
              "semáforo", "estación", "granjero", "policía", "campeón", "tractor", "agua", "queso", "guitarra", "pingüino",
              "geoda", "luna", "cohete", "estrella", "astronauta", "península", "Francia", "Egipto", "castillo", "ciudad", "joya"]:
        print(f"{w:18} {respell(w)}")
