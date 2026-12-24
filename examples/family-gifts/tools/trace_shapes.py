"""Dotted outlines for little ones to trace on the 'draw a ...' pages."""
DOT = (.2, .2, .28)

def _style(c, lw=7):
    c.setStrokeColorRGB(*DOT); c.setLineWidth(lw); c.setDash(1, 11); c.setLineCap(1); c.setLineJoin(1)

def _fit(c, cx, cy, k, dy=0):
    c.translate(0, dy); c.translate(cx, cy); c.scale(k, k); c.translate(-cx, -cy)

def _poly(c, pts, close=True):
    p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    c.drawPath(p, stroke=1, fill=0)

def _curve(c, a, b1, b2, d):
    p = c.beginPath(); p.moveTo(*a); p.curveTo(*b1, *b2, *d); c.drawPath(p, stroke=1, fill=0)

def _wheel(c, x, y, r):
    c.circle(x, y, r, stroke=1, fill=0); c.circle(x, y, r * .35, stroke=1, fill=0)

def train(c):
    c.saveState(); _fit(c, 306, 420, .85); _style(c)
    c.line(95, 245, 517, 245)
    c.roundRect(110, 295, 190, 100, 22)            # boiler
    c.rect(300, 295, 95, 175)                        # cab
    c.rect(322, 395, 50, 45)                         # window
    c.rect(288, 470, 119, 20)                        # roof
    c.rect(140, 395, 36, 60); c.rect(128, 455, 60, 15)   # chimney
    c.circle(235, 410, 22)                           # dome
    for x in (165, 245, 340): _wheel(c, x, 275, 30)
    c.rect(415, 295, 100, 75)                        # coal car
    for x in (445, 490): _wheel(c, x, 280, 20)
    c.line(395, 330, 415, 330)
    for x, y, r in ((150, 520, 20), (125, 565, 28), (165, 605, 34)): c.circle(x, y, r)   # smoke
    c.restoreState()

def car(c):
    c.saveState(); _fit(c, 306, 420, .85); _style(c)
    c.line(95, 255, 517, 255)
    c.roundRect(110, 320, 400, 75, 24)               # body
    _poly(c, [(185, 395), (235, 480), (395, 480), (445, 395)], close=False)   # cabin
    c.rect(245, 405, 60, 58); c.rect(318, 405, 60, 58)   # windows
    for x in (205, 415): _wheel(c, x, 315, 46)
    c.circle(497, 360, 11)                           # headlight
    c.circle(470, 585, 36)                           # sun
    for ang in range(0, 360, 45):
        import math; a = math.radians(ang); c.line(470 + 48 * math.cos(a), 585 + 48 * math.sin(a), 470 + 62 * math.cos(a), 585 + 62 * math.sin(a))
    c.restoreState()

def _closed(c, a, segs):
    p = c.beginPath(); p.moveTo(*a)
    for s in segs: p.curveTo(*s)
    p.close(); c.drawPath(p, stroke=1, fill=0)

def puppy(c):
    c.saveState(); _fit(c, 306, 345, .9, 36); _style(c)
    c.circle(306, 500, 80)                                   # head
    _closed(c, (236, 548), [(165, 560, 150, 440, 200, 410), (238, 420, 252, 470, 248, 505)])      # left ear
    _closed(c, (376, 548), [(447, 560, 462, 440, 412, 410), (374, 420, 360, 470, 364, 505)])      # right ear
    c.circle(278, 520, 9); c.circle(334, 520, 9)             # eyes
    c.ellipse(268, 450, 344, 502)                            # muzzle
    c.ellipse(292, 482, 320, 500)                            # nose
    c.line(306, 482, 306, 468); _curve(c, (306, 468), (300, 458), (288, 458), (282, 466)); _curve(c, (306, 468), (312, 458), (324, 458), (330, 466))   # mouth
    _curve(c, (246, 432), (280, 410), (332, 410), (366, 432)); c.circle(306, 402, 10)   # collar + tag
    c.ellipse(228, 178, 384, 432)                            # body
    c.roundRect(260, 150, 36, 200, 18); c.roundRect(316, 150, 36, 200, 18)   # front legs
    for x0 in (246, 308):
        c.ellipse(x0, 124, x0 + 58, 170); c.line(x0 + 19, 136, x0 + 19, 152); c.line(x0 + 39, 136, x0 + 39, 152)   # front paws + toes
    c.ellipse(168, 128, 232, 168); c.ellipse(380, 128, 444, 168)             # hind paws (sitting)
    _curve(c, (386, 240), (440, 250), (462, 300), (446, 350))                # tail
    c.restoreState()

def princess(c):
    c.saveState(); _fit(c, 306, 422, .82); _style(c)
    _poly(c, [(252, 605), (248, 645), (278, 624), (306, 654), (334, 624), (364, 645), (360, 605)])   # crown
    c.circle(306, 535, 70)                           # hair
    c.circle(306, 535, 46)                           # face
    c.circle(289, 543, 6); c.circle(323, 543, 6)
    _curve(c, (287, 520), (297, 508), (315, 508), (325, 520))      # smile
    _poly(c, [(274, 462), (338, 462), (470, 200), (142, 200)])     # dress
    c.line(268, 405, 344, 405)                       # belt
    c.line(274, 458, 205, 405); c.line(338, 458, 407, 405)         # arms
    c.circle(196, 397, 14); c.circle(416, 397, 14)   # hands
    for x in (200, 306, 410): c.circle(x, 290, 12)   # dots on dress
    c.restoreState()
