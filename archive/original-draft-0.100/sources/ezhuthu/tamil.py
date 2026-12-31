"""Tamil letter skeletons for Ezhuthu.

Drawing grid: the letter body runs from y=0 (centre of a baseline stroke) to
y=600 (centre of a top-line stroke); x is in font units.  Directions are in
degrees, 0 = east, 90 = north.
"""
from engine import G, S, Dot, glyph, moved

H = 600


def U(cp):
    return "uni%04X" % cp


PULLI, AA, I, II, UU1, UU2 = 0x0BCD, 0x0BBE, 0x0BBF, 0x0BC0, 0x0BC1, 0x0BC2
LIGS = {}        # ligature glyph name -> list of component glyph names


# ---------------------------------------------------------------------------
# shared parts
# ---------------------------------------------------------------------------

def ring(m, x=0, y=0, r=80, ry=100):
    """Small loop: starts at its leftmost point going up, once round clockwise."""
    w = m.lw
    return [(x, y + ry, 90, w), (x + r, y + 2 * ry, 0, w), (x + 2 * r, y + ry, 270, w),
            (x + r, y, 180, w), (x, y + ry, 90, w)]


def ringc(m, cx, cy, r=70, ry=80, w=None):
    """A closed ring."""
    return S([(cx, cy + ry, 180), (cx - r, cy, 270), (cx, cy - ry, 0), (cx + r, cy, 90)],
             closed=True, w=w or m.lw)


def ell(m, cx, half=95):
    """Tall closed counter standing on the baseline (as in ன, ண)."""
    return S([(cx, H, 180), (cx - half, 300, 270), (cx, 0, 0), (cx + half, 300, 90)],
             closed=True, w=m.cw)


def leafk(xr, xl):
    """Knots of the under-stroke of து, நு, லு ...: from a right stem, left under
    the letter, ending in a flat leaf-shaped loop."""
    return [(xr, -75, "c"), (xl + 55, -75, 180), (xl - 5, -142, 270), (xl + 85, -208, 0),
            (xr - 215, -172, 18), (xr - 60, -86, 32)]


def wrapk(m, xr, xl, loop=False):
    """Knots of the sweep of கு, மு, ரு ...: down from the right side, round under
    the letter and up its left side.  With loop=True it ends in a small ring (மூ ...)."""
    x = xl - (225 if loop else 135)
    ks = [(xr, 40, 270), ((xr + x) / 2, -165, 180), (x, 120, 90), (x, 380, 90)]
    if loop:
        w = m.lw
        return ks + [(x, 465, 90, w), (x + 68, 540, 0, w), (x + 136, 465, 270, w), (x + 68, 390, 180, w),
                     (x, 465, 90, w)]
    return ks + [(x + 35, 585, 68, 0.85)]


def long_stem(x):
    return [S([(x, H), (x, -190)], "ee")]


def uutail(x):
    """Right stem of பூ, யூ, வூ, ஙூ."""
    return [S([(x, H), (x, -60)], "eb"),
            S([(x - 10, -40, 0), (x + 78, -112, 270), (x - 40, -218, 180), (x - 205, -168, 125, 0.8)], "br")]


def pi(x):
    """The ா-shaped extension of தூ, நூ, லூ ..."""
    return [S([(x, H), (x + 250, H, "c"), (x + 250, 0)], "Ee")]


# ---------------------------------------------------------------------------
# consonant bodies (each returns a list of strokes)
# ---------------------------------------------------------------------------

def ka_core(barx=590):
    return [S([(-15, H), (barx, H)]),
            S([(290, H), (290, 0)], "ee"),
            S([(290, 300, 180), (150, 300, 180), (20, 150, 270), (150, 0, 0), (290, 0, 0)])]


def ka(m):
    return ka_core() + [S([(290, 300, 0), (440, 300, 0), (565, 170, 270), (565, 0, 270)], "be")]


def nga_core(m):
    return [S([(0, 0), (0, H, "c"), (225, H, "c"), (225, 0, "c"), (520, 0)], "eb"),
            S([(225, 335, 0), (325, 285, -55), (342, 205, 270)], "br", w=0.85)]


def nga(m):
    return nga_core(m) + [S([(520, H), (520, 0)], "ee")]


def ca(m):
    return ka_core(520) + [S([(290, 300), (440, 300)])]


def nya_top(m, barx):
    return S(ring(m, 70) + [(70, 400, 90), (230, H, 0), (barx, H, 0)])


def nya(m):
    return [nya_top(m, 640),
            S([(500, H), (500, 250)], "eb"),
            S([(500, 340, 0), (680, 180, 270), (420, -135, 180), (60, -40, 132), (-55, 300, 90),
               (5, 630, 68, 0.8)], "br")]


def tta(m):
    return [S([(0, H), (0, 0, "c"), (480, 0)], "eb")]


def nna_core(m):
    return [S(ring(m) + [(0, 400, 90), (125, H, 0), (255, 430, 270), (255, 300, 270)], w=m.cw),
            ell(m, 350), ell(m, 540)]


def nna(m):
    return nna_core(m) + [S([(540, H), (830, H, "c"), (830, 0)], "be")]


def ta_bowl(endx):
    return [(290, H), (290, 170, 270), (160, 10, 180), (25, 150, 90), (150, 300, 0), (290, 300, 0),
            (endx, 300, 0)]


def ta(m):
    return [S([(-15, H), (520, H)]),
            S(ta_bowl(450) + [(572, 170, 270), (430, -95, 180), (70, -95, 180), (-5, -142, 240, 0.8)], "er")]


def na(m):
    return [S([(0, 0), (0, H, "c"), (245, H, "c"), (245, 255)], "eb"),
            S([(245, 340, 0), (510, 180, 270), (380, -95, 180), (60, -95, 180), (-15, -142, 240, 0.8)], "br")]


def pa_core(m):
    return [S([(0, H), (0, 0, "c"), (450, 0)], "eb")]


def pa(m):
    return [S([(0, H), (0, 0, "c"), (450, 0, "c"), (450, H)], "ee")]


def ma(m):
    return [S([(0, H), (0, 0, "c"), (400, 0, 0), (510, 110, 90), (510, 470, 90), (390, H, 180),
               (270, 470, 270), (270, 0, 270)], "eb")]


def ya_core(m):
    return [S([(0, H), (0, 95, 270), (95, 0, 0), (190, 95, 90), (190, H, 90)], "ee"),
            S([(110, 0), (540, 0)])]


def ya(m):
    return ya_core(m) + [S([(540, H), (540, 0)], "ee")]


def ra(m):
    return [S([(0, 0), (0, H, "c"), (250, H, "c"), (250, 0)], "ee"),
            S([(250, 75), (95, -165)], w=0.8)]


def la_core(m, top):
    return S(ring(m) + [(0, 400, 90), (125, H, 0), (250, 400, 270), (250, 160, 270), (370, 0, 0),
                        (490, 160, 90)] + top, "br")


def la(m):
    return [la_core(m, [(490, 440, 90), (415, 598, 172), (335, 548, 222, 0.8)])]


def va_core(m, endx=540):
    return [S(ring(m) + [(0, 400, 90), (130, H, 0), (265, 400, 270), (265, 110, 270), (365, 0, 0),
                         (endx, 0, 0)])]


def va(m):
    return va_core(m) + [S([(540, H), (540, 0)], "ee")]


ZHA_LOOP = [(0, H), (0, 0, "c"), (300, 0, 0), (410, 120, 90), (410, 470, 90), (305, H, 180),
            (200, 470, 270)]


def zha(m):
    return [S([(-70, H), (80, H)]),
            S(ZHA_LOOP + [(200, 130, 270), (150, -80, 238), (195, -212, 0), (370, -150, 35, 0.8)], "er")]


def lla(m):
    return [S(ring(m) + [(0, 400, 90), (160, H, 0), (580, H, "c"), (580, 0)], "be"),
            S([(330, H), (330, 0)], "be")]


def rra(m):
    return [S([(0, 0), (0, H, "c"), (280, H, 0), (500, 380, 270), (500, 170, 270), (360, -95, 180),
               (60, -95, 180), (-15, -142, 240, 0.8)], "er"),
            S([(185, H), (185, 0)], "be")]


def nnna_core(m):
    return [S(ring(m) + [(0, 400, 90), (125, H, 0), (255, 430, 270), (255, 300, 270)], w=m.cw),
            ell(m, 350)]


def nnna(m):
    return nnna_core(m) + [S([(350, H), (640, H, "c"), (640, 0)], "be")]


# Grantha

def spiral(m, x, y, r=72, ry=80):
    """Loop that opens a letter at the top (உ, அ, ஐ, ஜ)."""
    w = m.lw
    return [(x, y, 90, w), (x + r, y + ry, 0, w), (x + 2 * r, y, 270, w), (x + r, y - ry, 180, w),
            (x, y, 90, w)]


def ja(m):
    return [S(spiral(m, 150, 452, 70, 76) + [(150, 490, 90), (305, H, 0), (465, 470, 270), (320, 335, 200),
                                             (90, 240, 228), (25, 115, 270), (150, 10, 0), (330, 115, 48),
                                             (480, 205, 0), (590, 110, 270), (485, 15, 180), (390, 95, 90, 0.85)],
              "br", w=m.cw)]


def sha(m):
    return [S([(0, H), (0, 110, 270), (110, 0, 0), (220, 110, 90), (220, 330, 90)], "eb"),
            S([(355, H, 180), (220, 300, 270), (355, 0, 0), (490, 300, 90)], closed=True)]


def ssa(m):
    return [S(ring(m) + [(0, 400, 90), (130, H, 0), (265, 400, 270), (265, 110, 270), (365, 0, 0),
                         (640, 0, "c"), (640, H)], "be"),
            S([(455, 340), (455, -150)], "be"),
            S([(640, 575), (455, 330)], w=0.7)]


def sa(m):
    return [S(ring(m) + [(0, 400, 90), (125, H, 0), (250, 400, 270), (250, 160, 270), (350, 0, 0),
                         (450, 160, 90), (450, 300, 90)]),
            S([(560, H, 180), (450, 300, 270), (560, 0, 0), (670, 300, 90)], closed=True),
            S([(620, 580, 30), (680, 640, 55, 0.8)], "br", w=0.8)]


def ha(m):
    return [S(ring(m) + [(0, 400, 90), (125, H, 0), (250, 400, 270), (250, 160, 270), (345, 0, 0),
                         (440, 160, 90), (440, H, "c"), (660, H, 0), (880, 380, 270), (880, 170, 270),
                         (740, -95, 180), (60, -95, 180), (-15, -142, 240, 0.8)], "br"),
            S([(610, H), (610, 0)], "be")]


CONS = [  # (code point, body function, left bearing, right bearing)
    (0x0B95, ka, 50, 50), (0x0B99, nga, 55, 55), (0x0B9A, ca, 50, 50), (0x0B9E, nya, 45, 45),
    (0x0B9F, tta, 55, 40), (0x0BA3, nna, 45, 55), (0x0BA4, ta, 50, 45), (0x0BA8, na, 55, 45),
    (0x0BAA, pa, 55, 55), (0x0BAE, ma, 55, 45), (0x0BAF, ya, 55, 55), (0x0BB0, ra, 55, 55),
    (0x0BB2, la, 45, 45), (0x0BB5, va, 45, 55), (0x0BB4, zha, 45, 45), (0x0BB3, lla, 45, 55),
    (0x0BB1, rra, 55, 45), (0x0BA9, nnna, 45, 55),
    (0x0B9C, ja, 45, 45), (0x0BB6, sha, 55, 45), (0x0BB7, ssa, 45, 55), (0x0BB8, sa, 45, 40),
    (0x0BB9, ha, 45, 45),
]
BODY = {cp: fn for cp, fn, _, _ in CONS}


def _reg(name, uni, fn, lsb=50, rsb=50, cat="base", **kw):
    glyph(name, uni, cat)(lambda m, fn=fn, lsb=lsb, rsb=rsb, kw=kw: G(fn(m), lsb, rsb, **kw))


for _cp, _fn, _l, _r in CONS:
    _reg(U(_cp), _cp, _fn, _l, _r)


# ---------------------------------------------------------------------------
# vowels
# ---------------------------------------------------------------------------

def a_body(m):
    return [S(spiral(m, 170, 432) + [(170, 470, 90), (295, H, 0), (432, 430, 270), (335, 95, 222),
                                     (185, 0, 180), (20, 112, 90), (135, 225, 0), (660, 225, 0)])]


def v_a(m):
    return a_body(m) + [S([(660, H), (660, -80)], "ee")]


def v_aa(m):
    return a_body(m) + [S([(660, H), (660, -70)], "eb"),
                        S([(650, -50, 0), (740, -122, 270), (620, -226, 180), (455, -176, 125, 0.8)], "br")]


def v_i(m):
    w = m.lw
    return [S([(600, 190, 90), (600, 430, 90), (350, 655, 180), (90, 430, 270), (142, 268, -50),
               (450, 122, -38), (540, 56, 270), (470, 0, 180), (125, 0, 180), (50, 62, 90),
               (132, 152, 45), (350, 335, 45), (409, 390, 45, w), (430, 440, 90, w), (360, 510, 180, w),
               (290, 440, 270, w), (360, 370, 0, w), (409, 390, 45, w)], w=m.cw)]


def v_ii(m):
    return [S([(0, 0), (0, H, "c"), (360, H, "c"), (360, 110)], "eb"), Dot(180, 290, 58), Dot(535, 290, 58)]


def u_body(m, endx=600):
    return [S(spiral(m, 90, 440) + [(90, 472, 90), (215, H, 0), (352, 430, 270), (262, 175, 205),
                                    (72, 115, 180), (12, 57, 270), (72, 0, 0), (endx, 0, 0)])]


def small_lla(m, dx):
    out = moved(lla(m), dx=dx, sx=0.72, sy=0.8)
    for st in out:
        st.w *= 0.92 * m.cw
    return out


def v_u(m):
    return u_body(m)


def v_uu(m):
    return u_body(m, 850) + small_lla(m, 425)


def v_e(m):
    return [S(ring(m) + [(0, 400, 90), (160, H, 0), (480, H, "c"), (480, 0)], "be")]


def v_ee(m):
    return v_e(m) + [S([(480, 75), (325, -165)], w=0.8)]


def v_ai(m):
    return [S(spiral(m, 130, 452, 70, 74) + [(130, 488, 90), (285, H, 0), (440, 478, 270), (320, 338, 195),
                                             (130, 300, 192), (20, 160, 270), (150, 12, 0), (290, 150, "c"),
                                             (425, 12, 0), (565, 150, 90), (565, 255, 90, 0.9)], "br", w=m.cw)]


def o_body(m, loop=False):
    out = [S(ring(m, 0, 70) + [(0, 420, 90), (215, H, 0), (440, 400, 270), (440, 230, 270), (335, 25, 218),
                               (134, -158, 262) if loop else (150, -95, 232),
                               (200, -228, 0), (385, -160, 35, 0.8)], "br"),
           S([(350, 45), (305, 190, 96), (305, 430, 90)])]
    if loop:
        out.append(ringc(m, 200, -158, 66, 70))
    return out


def v_o(m):
    return o_body(m)


def v_oo(m):
    return o_body(m, True)


def v_au(m):
    return o_body(m) + small_lla(m, 590)


def aytham(m):
    return [ringc(m, 250, 455, 84, 92, 1.0), ringc(m, 88, 142, 84, 92, 1.0), ringc(m, 412, 142, 84, 92, 1.0)]


for _cp, _fn, _l, _r in [(0x0B85, v_a, 45, 55), (0x0B86, v_aa, 45, 45), (0x0B87, v_i, 45, 50),
                         (0x0B88, v_ii, 55, 50), (0x0B89, v_u, 45, 40), (0x0B8A, v_uu, 45, 55),
                         (0x0B8E, v_e, 45, 55), (0x0B8F, v_ee, 45, 55), (0x0B90, v_ai, 45, 45),
                         (0x0B92, v_o, 45, 45), (0x0B93, v_oo, 45, 45), (0x0B94, v_au, 45, 55),
                         (0x0B83, aytham, 50, 50)]:
    _reg(U(_cp), _cp, _fn, _l, _r)


# ---------------------------------------------------------------------------
# vowel signs
# ---------------------------------------------------------------------------

def s_aa(m):
    return [S([(0, 0), (0, H, "c"), (270, H, "c"), (270, 0)], "ee")]


def s_i(m):
    return [S([(-175, H), (-40, H, 0), (52, 690, 70), (128, 778, 0), (208, 680, 270), (208, 0, 270)], "be")]


def s_ii(m):
    w = m.lw
    return [S([(-300, H), (-170, H, 0), (-45, 690, 62), (38, 800, 90, w), (-28, 868, 180, w), (-94, 800, 270, w),
               (-28, 732, 0, w), (38, 800, 90, w)])]


def s_u(m):
    return [S([(0, H), (0, 430, 270), (95, 330, 0), (190, 430, 90), (190, H)], "ee")]


def s_uu(m):
    return [S([(0, H), (0, 430, 270), (95, 330, 0), (190, 430, 90), (190, 640, 90), (85, 760, 180),
               (-30, 650, 270, 0.85)], "er")]


def s_e(m):
    return [S(ring(m) + [(0, 420, 90), (142, 640, 0), (285, 420, 270), (285, 0, 270)], "be")]


def s_ee(m):
    return s_e(m) + [ringc(m, 82, 425, 80, 92)]


def s_ai(m):
    return nnna_core(m) + [S([(350, H, 0), (565, 420, 270), (565, 0, 270)], "be", w=m.cw)]


_reg(U(AA), AA, s_aa, 55, 55)
_reg(U(I), I, s_i, 0, 50, xref=-10)
_reg(U(II), II, s_ii, 0, 30, xref=-10)
_reg(U(UU1), UU1, s_u, 15, 45)
_reg(U(UU2), UU2, s_uu, 0, 45, xref=-20)
_reg(U(0x0BC6), 0x0BC6, s_e, 45, 55)
_reg(U(0x0BC7), 0x0BC7, s_ee, 45, 55)
_reg(U(0x0BC8), 0x0BC8, s_ai, 45, 50)
_reg(U(0x0BD7), 0x0BD7, lla, 45, 55)
# two-part signs: the shaper normally splits these; the glyphs are a fallback
_reg(U(0x0BCA), 0x0BCA, lambda m: s_e(m) + moved(s_aa(m), dx=480), 45, 55)
_reg(U(0x0BCB), 0x0BCB, lambda m: s_ee(m) + moved(s_aa(m), dx=480), 45, 55)
_reg(U(0x0BCC), 0x0BCC, lambda m: s_e(m) + moved(lla(m), dx=470), 45, 55)

glyph(U(PULLI), PULLI, "mark")(lambda m: G([Dot(0, 765, 47)], mark=True, anchors={"_top": (0, 600)}))


# ---------------------------------------------------------------------------
# consonant + u / uu, and other fused forms
# ---------------------------------------------------------------------------

def u_ka(m, loop=False):
    return ka_core() + [S([(290, 300, 0), (440, 300, 0), (565, 170, 270)] + wrapk(m, 565, 0, loop), "br")]


def u_nga(m):
    return nga_core(m) + long_stem(520)


def u_ca(m):
    return ka_core(560) + [S([(290, 300), (545, 300, "c"), (545, 0)], "be")]


def u_nya(m):
    return [S(ring(m, 70) + [(70, 400, 90), (230, H, 0), (650, H, "c")] + leafk(650, 60)),
            S([(480, H), (480, 300, 270), (528, 215, -40, 0.85)], "er")]


def u_tta(m):
    return [S([(170, H), (170, 0, "c"), (330, 0, 0), (445, 150, 90), (445, 420, 90), (200, 692, 180),
               (-45, 420, 270), (-45, 150, 270), (185, -112, 0), (405, -62, 32, 0.8)], "er")]


def u_nna(m):
    return nna_core(m) + [S([(540, H), (830, H, "c")] + leafk(830, 0))]


def u_ta(m):
    return [S([(-15, H), (470, H)]), S(ta_bowl(575)), S([(575, H)] + leafk(575, 0), "eb")]


def u_na(m):
    return [S([(0, 0), (0, H, "c"), (245, H, "c"), (245, 390, 270), (335, 295, 0), (535, 295, 0)], "eb"),
            S([(535, H)] + leafk(535, 0), "eb")]


def u_pa(m):
    return pa_core(m) + long_stem(450)


def u_ma(m, loop=False):
    return [S([(0, H), (0, 0, "c"), (270, 0)], "eb"),
            S([(270, 0), (270, 470, 90), (390, H, 0), (510, 470, 270)] + wrapk(m, 510, 0, loop), "br")]


def u_ya(m):
    return ya_core(m) + long_stem(540)


def u_ra(m, loop=False):
    return [S([(0, 0), (0, H, "c"), (250, H, "c")] + wrapk(m, 250, 0, loop), "er")]


def u_la(m):
    return [la_core(m, [(490, 330, 90)]), S([(490, H)] + leafk(490, 0), "eb")]


def u_va(m):
    return va_core(m) + long_stem(540)


def u_zha(m, loop=False):
    return [S([(0, H), (85, H)], "Eb"),
            S(ZHA_LOOP + [(200, 130, 270)] + wrapk(m, 200, 0, loop), "er")]


def u_lla(m, loop=False):
    return [S(ring(m) + [(0, 400, 90), (160, H, 0), (580, H, "c")] + wrapk(m, 580, 0, loop), "br"),
            S([(330, H), (330, 0)], "be")]


def u_rra(m):
    return [S([(0, 0), (0, H, "c"), (280, H, 0), (500, 380, 270)] + leafk(500, 0), "eb"),
            S([(185, H), (185, 0)], "be")]


def u_nnna(m):
    return nnna_core(m) + [S([(350, H), (640, H, "c")] + leafk(640, 0))]


U_FORMS = {0x0B95: u_ka, 0x0B99: u_nga, 0x0B9A: u_ca, 0x0B9E: u_nya, 0x0B9F: u_tta, 0x0BA3: u_nna,
           0x0BA4: u_ta, 0x0BA8: u_na, 0x0BAA: u_pa, 0x0BAE: u_ma, 0x0BAF: u_ya, 0x0BB0: u_ra,
           0x0BB2: u_la, 0x0BB5: u_va, 0x0BB4: u_zha, 0x0BB3: u_lla, 0x0BB1: u_rra, 0x0BA9: u_nnna}

UU_FORMS = {
    0x0B95: lambda m: ka(m) + [S([(565, 0), (865, 0)]), ringc(m, 700, 95, 78, 95)],
    0x0B99: lambda m: nga_core(m) + uutail(520),
    0x0B9A: lambda m: ka_core(560) + [S([(290, 300, 0), (440, 300, 0), (550, 190, 270)] + wrapk(m, 550, 0), "br"),
                                      S([(548, -30, -15), (650, -78, -38, 0.8)], "br", w=0.85)],
    0x0B9E: lambda m: u_nya(m) + pi(650),
    0x0B9F: lambda m: u_tta(m) + [ringc(m, 425, 590, 56, 60)],
    0x0BA3: lambda m: u_nna(m) + pi(830),
    0x0BA4: lambda m: u_ta(m) + pi(575),
    0x0BA8: lambda m: u_na(m) + pi(535),
    0x0BAA: lambda m: pa_core(m) + uutail(450),
    0x0BAE: lambda m: u_ma(m, True),
    0x0BAF: lambda m: ya_core(m) + uutail(540),
    0x0BB0: lambda m: u_ra(m, True),
    0x0BB2: lambda m: u_la(m) + pi(490),
    0x0BB5: lambda m: va_core(m) + uutail(540),
    0x0BB4: lambda m: u_zha(m, True),
    0x0BB3: lambda m: u_lla(m, True),
    0x0BB1: lambda m: u_rra(m) + pi(500),
    0x0BA9: lambda m: u_nnna(m) + pi(640),
}


def _lig(parts, fn, lsb=50, rsb=50, **kw):
    name = "_".join(U(c) for c in parts)
    LIGS[name] = [U(c) for c in parts]
    _reg(name, None, fn, lsb, rsb, cat="ligature", **kw)
    return name


for _cp, _fn in U_FORMS.items():
    _lig((_cp, UU1), _fn, 45, 50)
for _cp, _fn in UU_FORMS.items():
    _lig((_cp, UU2), _fn, 45, 50)


def tti(m):
    return [S([(0, H), (0, 0, "c"), (455, 0)], "eb"),
            S([(455, -150), (455, 630, 90), (372, 772, 180), (290, 690, 270), (290, 585, 270)], "eb")]


def ttii(m):
    w = m.lw
    return [S([(0, H), (0, 0, "c"), (455, 0)], "eb"),
            S([(455, -150), (455, 640, 90), (455, 740, 90, w), (388, 808, 180, w), (321, 740, 270, w),
               (388, 672, 0, w), (455, 740, 90, w)], "eb")]


_lig((0x0B9F, I), tti, 55, 50)
_lig((0x0B9F, II), ttii, 55, 50)


def kssa(m):
    return ka(m) + moved(ssa(m), dx=700)


def shri(m):
    w = m.lw
    return [S([(0, H), (0, 0, "c"), (230, 0, "c"), (230, H, "c"), (470, H, 0), (685, 380, 270), (685, 170, 270),
               (545, -95, 180), (60, -95, 180), (-15, -142, 240, 0.8)], "er"),
            S([(395, H), (395, 0)], "be"),
            S([(470, H, 0), (592, 672, 55), (655, 792, 90, w), (599, 850, 180, w), (543, 792, 270, w),
               (599, 734, 0, w), (655, 792, 90, w)])]


KSSA = _lig((0x0B95, PULLI, 0x0BB7), kssa, 50, 55)
SHRI = _lig((0x0BB8, PULLI, 0x0BB0, II), shri, 55, 45)
