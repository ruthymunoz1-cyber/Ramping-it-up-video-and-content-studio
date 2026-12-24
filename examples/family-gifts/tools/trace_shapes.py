import math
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
    c.saveState(); _fit(c, 306, 350, .9, 30); _style(c)
    c.circle(306, 490, 95)                                   # big round head
    _closed(c, (232, 560), [(150, 590, 128, 470, 168, 392), (205, 400, 232, 450, 236, 505)])      # left floppy ear
    _closed(c, (380, 560), [(462, 590, 484, 470, 444, 392), (407, 400, 380, 450, 376, 505)])      # right floppy ear
    c.circle(268, 510, 13); c.circle(344, 510, 13)           # big eyes
    c.circle(271, 514, 4); c.circle(347, 514, 4)             # sparkles
    c.ellipse(282, 462, 330, 494)                            # nose
    _curve(c, (262, 448), (275, 405), (337, 405), (350, 448))   # big smile
    _closed(c, (292, 425), [(292, 390, 320, 390, 320, 425)])    # tongue
    for sx in (1, -1):                                                              # one side, then its mirror image
        X = lambda x: 306 + sx * (x - 306)
        p = c.beginPath(); p.moveTo(X(254), 412); p.curveTo(X(215), 350, X(150), 260, X(160), 190); c.drawPath(p, stroke=1, fill=0)   # body + round haunch
        p = c.beginPath(); p.moveTo(X(160), 190); p.curveTo(X(165), 150, X(190), 140, X(205), 150); c.drawPath(p, stroke=1, fill=0)
        c.line(X(276), 330, X(276), 165)                                            # front leg
        c.ellipse(min(X(248), X(300)), 116, max(X(248), X(300)), 170)               # front paw
        c.line(X(262), 126, X(262), 146); c.line(X(276), 126, X(276), 146); c.line(X(290), 126, X(290), 146)   # toes
        c.ellipse(min(X(140), X(214)), 112, max(X(140), X(214)), 152)               # hind paw
    _curve(c, (432, 250), (500, 255), (520, 330), (470, 360))                       # tail, attached to the side of the body
    c.restoreState()

def flower(c):
    c.saveState(); _fit(c, 306, 400, .92, 0); _style(c)
    cx, cy = 306, 470
    for k in range(6):                                      # six round petals
        a = math.radians(90 + k * 60)
        c.circle(cx + 104 * math.cos(a), cy + 104 * math.sin(a), 50)
    c.circle(cx, cy, 46)                                    # center
    c.circle(cx - 18, cy + 8, 5); c.circle(cx + 18, cy + 8, 5)   # eyes
    _curve(c, (cx - 22, cy - 14), (cx - 10, cy - 30), (cx + 10, cy - 30), (cx + 22, cy - 14))   # smile
    c.line(cx, 318, cx, 120)                                # stem
    _closed(c, (cx, 230), [(cx + 40, 280, cx + 120, 290, cx + 135, 270), (cx + 120, 215, cx + 50, 200, cx, 230)])    # right leaf
    _closed(c, (cx, 190), [(cx - 40, 235, cx - 120, 245, cx - 135, 225), (cx - 120, 170, cx - 50, 155, cx, 190)])    # left leaf
    c.restoreState()

def dog(c):
    c.saveState(); _fit(c, 300, 340, .8, 10); _style(c)
    c.ellipse(130, 280, 390, 410)                                   # body
    c.line(374, 452, 334, 402); c.line(452, 442, 394, 372)          # neck, joining the head to the body
    c.saveState(); c.translate(12, 40)                              # head sits up on the neck
    c.circle(400, 450, 58)                                          # head
    c.ellipse(432, 396, 522, 450)                                   # snout
    c.circle(514, 427, 9)                                           # nose
    c.circle(415, 468, 7)                                           # eye
    _curve(c, (452, 403), (467, 391), (492, 391), (507, 403))       # smile
    _closed(c, (376, 500), [(310, 498, 292, 392, 346, 362), (396, 392, 416, 462, 376, 500)])   # big flappy ear
    c.restoreState()
    for x, y0 in ((160, 302), (215, 286), (300, 286), (352, 299)):
        c.line(x, y0, x, 190); c.line(x + 32, y0, x + 32, 190)      # legs (two lines each)
        c.ellipse(x - 8, 160, x + 40, 194)                          # paws
    _curve(c, (134, 372), (92, 396), (72, 445), (98, 492))          # tail, attached to the back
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
