"""Shared tracing pages (numbers, letters, pre-writing lines, alphabet/number charts) for the family booklets.
Call init(...) once with the builder's canvas and helpers."""
import math
from reportlab.pdfbase import pdfmetrics
_g = {}
def init(c, end, ctext, W, H, NAVY, GRAY, COLS):
    _g.update(c=c, end=end, ctext=ctext, W=W, H=H, NAVY=NAVY, GRAY=GRAY, COLS=COLS)

def _dotted_text(x, y, s, size, rgb, dash, lw=3.4, font="DVB"):
    c = _g["c"]
    c.saveState()
    t = c.beginText(x, y); t.setFont(font, size); t.setTextRenderMode(1)
    c.setStrokeColorRGB(*rgb); c.setLineWidth(lw); c.setDash(1, dash); c.setLineCap(1)
    t.textOut(s); c.drawText(t)
    c.restoreState()

def numbers_page(nums, words, color_i=0):
    """nums: list of ints (1-3 per page); words: [(es, en)]"""
    c, W, ctext, NAVY, GRAY, COLS = (_g[k] for k in ("c", "W", "ctext", "NAVY", "GRAY", "COLS"))
    ctext(728, "SIGUE LOS NÚMEROS", "DVB", 30, COLS[color_i % len(COLS)]); ctext(702, "Trace the numbers", "DV", 18, GRAY)
    n = len(nums); slot = 640 / n
    for k, (num, (es, en)) in enumerate(zip(nums, words)):
        top = 680 - k * slot
        size = 150 if n <= 2 else 105
        base = top - size - 6
        s = str(num)
        sw = pdfmetrics.stringWidth(s, "DVB", size)
        gap = 40
        x = 60
        reps = 3 if sw * 3 + gap * 2 <= W - 120 else 2
        for i in range(reps):
            _dotted_text(x, base, s, size, (.2, .2, .2) if i == 0 else (.28, .28, .28), 5 if i == 0 else 8)
            x += sw + gap
        # circles to count / color
        r = 15 if num <= 5 else 12
        sp = r * 2 + 10
        cx0 = 60 + r
        cy = base - 38
        c.setLineWidth(3); c.setStrokeColorRGB(*COLS[(color_i + k) % len(COLS)])
        for i in range(num):
            c.circle(cx0 + i * sp, cy, r, stroke=1, fill=0)
        ctext(cy - 34, f"{es.upper()}  ·  {en}", "DVB", 16, NAVY, x=W / 2)
    _g["end"]()

def letters_page(letters, color_i=0, title="SIGUE LAS LETRAS", sub="Trace the letters"):
    c, W, ctext, NAVY, GRAY, COLS = (_g[k] for k in ("c", "W", "ctext", "NAVY", "GRAY", "COLS"))
    ctext(728, title, "DVB", 30, COLS[color_i % len(COLS)]); ctext(702, sub, "DV", 18, GRAY)
    n = len(letters); slot = 640 / n
    for k, L in enumerate(letters):
        base = 680 - k * slot - slot * 0.62
        size = 95 if n >= 4 else 104
        up, lo = L.upper(), L.lower()
        items = [up, lo, up, lo, up] if n <= 3 else [up, lo, up, lo]
        ws = [pdfmetrics.stringWidth(s, "DVB", size) for s in items]
        gap = 26
        x = (W - (sum(ws) + gap * (len(ws) - 1))) / 2
        for i, (s, w) in enumerate(zip(items, ws)):
            _dotted_text(x, base, s, size, (.2, .2, .2) if i < 2 else (.28, .28, .28), 5 if i < 2 else 8)
            x += w + gap
        c.setStrokeColorRGB(.6, .6, .6); c.setLineWidth(1.4); c.setDash(2, 3)
        c.line(40, base - 14, W - 40, base - 14); c.setDash()
    _g["end"]()

def lines_page(title="SIGUE EL CAMINO", sub="Follow the road"):
    c, W, ctext, NAVY, GRAY, COLS = (_g[k] for k in ("c", "W", "ctext", "NAVY", "GRAY", "COLS"))
    ctext(728, title, "DVB", 30, COLS[3]); ctext(702, sub, "DV", 18, GRAY)
    shapes = [lambda t: 0,
              lambda t: 24 * math.sin(t * 2 * math.pi * 2),
              lambda t: 26 * (1 - abs(((t * 6) % 2) - 1) * 2),
              lambda t: 30 * abs(math.sin(t * math.pi * 3)) - 15,
              lambda t: 22 * math.sin(t * 2 * math.pi * 4)]
    names = ["recta", "ondas", "zigzag", "saltos", "olas"]
    ys = [610, 480, 350, 220, 90]
    for i, (f, y) in enumerate(zip(shapes, ys)):
        x0, x1 = 90, W - 90
        pts = [(x0 + (x1 - x0) * t / 120, y + f(t / 120)) for t in range(121)]
        c.setStrokeColorRGB(*COLS[i % len(COLS)]); c.setLineWidth(5); c.setDash(1, 10); c.setLineCap(1)
        p = c.beginPath(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        c.drawPath(p, stroke=1, fill=0); c.setDash()
        c.setFillColorRGB(.2, .7, .3); c.circle(x0 - 22, y, 11, stroke=0, fill=1)
        c.setFillColorRGB(.98, .8, .1); c.circle(x1 + 22, y, 11, stroke=0, fill=1)
    _g["end"]()

def numbers_chart(upto=10):
    c, W, ctext, NAVY, GRAY, COLS = (_g[k] for k in ("c", "W", "ctext", "NAVY", "GRAY", "COLS"))
    ctext(728, "LOS NÚMEROS", "DVB", 34, COLS[4]); ctext(702, "Numbers — color each one", "DV", 18, GRAY)
    cols = 2 if upto <= 10 else 3
    rows = (upto + cols - 1) // cols
    cw, ch = 230, 100
    for i in range(upto):
        x = (W - cols * cw) / 2 + (i % cols) * cw + 10; y = 640 - (i // cols) * 125
        c.setStrokeColorRGB(*COLS[i % len(COLS)]); c.setLineWidth(4); c.roundRect(x, y - ch + 40, cw - 20, ch - 10, 14)
        _dotted_text(x + 22, y - ch + 58, str(i + 1), 64, (.55, .55, .55), 5)
    _g["end"]()

def alphabet_chart(letters="ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"):
    c, W, ctext, NAVY, GRAY, COLS = (_g[k] for k in ("c", "W", "ctext", "NAVY", "GRAY", "COLS"))
    ctext(728, "EL ABECEDARIO", "DVB", 34, COLS[5]); ctext(702, "The alphabet — color each letter", "DV", 18, GRAY)
    cols = 4; cw, ch = 130, 82
    for i, L in enumerate(letters):
        x = (W - cols * cw) / 2 + (i % cols) * cw + 6; y = 640 - (i // cols) * (ch + 6)
        c.setStrokeColorRGB(*COLS[i % len(COLS)]); c.setLineWidth(3); c.roundRect(x, y - ch + 8, cw - 12, ch - 8, 10)
        _dotted_text(x + 18, y - ch + 24, L + L.lower(), 40, (.5, .5, .5), 4)
    _g["end"]()
