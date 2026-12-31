"""Latin letters, figures and punctuation for Ezhuthu.

These glyphs use the raw zone: coordinates are font units and every stroke is
placed by its centre line.  `K(m)` gives the handful of measurements that
depend on the weight.
"""
from engine import G, S, Dot, glyph, moved

CAP, XH, ASC, DESC, FIG = 650, 450, 700, -220, 640


class K:
    def __init__(self, m):
        self.m = m
        self.T, self.t = m.T, m.t
        self.hT, self.ht = m.T / 2, m.t / 2
        self.ts = m.t * 0.86                 # serif thickness
        self.sl = m.T / 2 + 52               # serif reach from the stem centre
        self.thin = m.t * 1.12               # light diagonal
        self.fat = m.T * 0.97                # heavy diagonal
        self.o = 8                           # overshoot of round letters

    # horizontal strokes: give the ink edge, get the centre line
    def top(self, y):
        return y - self.ht

    def bot(self, y):
        return y + self.ht

    def V(self, x, y0, y1, mono=None):
        return S([(x, y0), (x, y1)], mono=mono)

    def Hb(self, x0, x1, y):
        return S([(x0, y), (x1, y)])

    def foot(self, x, y=0, l=1.0, r=1.0):
        return S([(x - self.sl * l, y + self.ts / 2), (x + self.sl * r, y + self.ts / 2)], mono=self.ts)

    def head(self, x, y, l=1.0, r=1.0):
        return S([(x - self.sl * l, y - self.ts / 2), (x + self.sl * r, y - self.ts / 2)], mono=self.ts)

    def diag(self, p, q, heavy, caps="hh"):
        return S([p, q], caps, mono=self.fat if heavy else self.thin)


def reg(name, uni, lsb=30, rsb=30, **kw):
    def deco(fn):
        glyph(name, uni)(lambda m: G(fn(K(m)), lsb, rsb, zone="raw", **kw))
        return fn
    return deco


glyph("space", 0x20)(lambda m: G([], adv=250, zone="raw"))
glyph("uni200B", 0x200B)(lambda m: G([], adv=0, zone="raw"))
glyph("uni200C", 0x200C)(lambda m: G([], adv=0, zone="raw"))
glyph("uni200D", 0x200D)(lambda m: G([], adv=0, zone="raw"))


# ---------------------------------------------------------------------------
# capitals
# ---------------------------------------------------------------------------

@reg("A", 0x41, 15, 15)
def _A(k):
    return [k.diag((25, 0), (262, CAP), False), k.diag((262, CAP), (500, 0), True),
            S([(110, 215), (415, 215)]), k.foot(25, 0, 0.9, 0.9), k.foot(500, 0, 0.9, 0.9)]


def _bowl(k, x0, x1, ytop, ybot):
    yt, yb = k.top(ytop), k.bot(ybot)
    return S([(x0, yt), (x0 + (x1 - x0) * 0.55, yt, 0), (x1, (yt + yb) / 2, 270),
              (x0 + (x1 - x0) * 0.55, yb, 180), (x0, yb)])


@reg("B", 0x42, 22, 32)
def _B(k):
    return [k.V(0, 0, CAP), _bowl(k, 0, 370, CAP, 322), _bowl(k, 0, 405, 366, 0),
            k.head(0, CAP, 1, 0), k.foot(0, 0, 1, 0)]


def _arc_c(k, w, h, y0=0, open_top=0.78, open_bot=0.2):
    cx = w / 2
    return S([(w - 8, y0 + h * open_top, 112), (cx + 10, k.top(y0 + h) + k.o, 180), (0, y0 + h / 2, 270),
              (cx + 10, k.bot(y0) - k.o, 0), (w, y0 + h * open_bot, 58)])


@reg("C", 0x43, 36, 30)
def _C(k):
    return [_arc_c(k, 440, CAP), k.V(432, 440, 560, mono=k.ts)]


@reg("D", 0x44, 22, 36)
def _D(k):
    return [k.V(0, 0, CAP), _bowl(k, 0, 470, CAP, 0), k.head(0, CAP, 1, 0), k.foot(0, 0, 1, 0)]


@reg("E", 0x45, 22, 30)
def _E(k):
    return [k.V(0, 0, CAP), k.Hb(0, 370, k.top(CAP)), k.Hb(0, 300, 335), k.Hb(0, 390, k.bot(0)),
            k.head(0, CAP, 1, 0), k.foot(0, 0, 1, 0), k.V(370 - k.ts / 2, CAP - 120, CAP, mono=k.ts),
            k.V(390 - k.ts / 2, 0, 130, mono=k.ts)]


@reg("F", 0x46, 22, 26)
def _F(k):
    return [k.V(0, 0, CAP), k.Hb(0, 370, k.top(CAP)), k.Hb(0, 300, 335), k.head(0, CAP, 1, 0), k.foot(0),
            k.V(370 - k.ts / 2, CAP - 120, CAP, mono=k.ts)]


@reg("G", 0x47, 36, 28)
def _G(k):
    return [S([(432, CAP * 0.78, 112), (230, k.top(CAP) + k.o, 180), (0, CAP / 2, 270), (235, k.bot(0) - k.o, 0),
               (440, 140, 80), (440, 290, 90)]),
            k.V(432, 440, 560, mono=k.ts), k.head(440, 290 + k.ts, 0.95, 0.8)]


@reg("H", 0x48, 22, 22)
def _H(k):
    return [k.V(0, 0, CAP), k.V(470, 0, CAP), k.Hb(0, 470, 335), k.head(0, CAP), k.head(470, CAP),
            k.foot(0), k.foot(470)]


@reg("I", 0x49, 22, 22)
def _I(k):
    return [k.V(0, 0, CAP), k.head(0, CAP), k.foot(0)]


@reg("J", 0x4A, 20, 22)
def _J(k):
    return [S([(210, CAP), (210, 150, 270), (110, k.bot(0) - k.o, 180), (10, 95, 112)], "bb"), k.head(210, CAP)]


@reg("K", 0x4B, 22, 16)
def _K(k):
    return [k.V(0, 0, CAP), k.diag((10, 285), (410, CAP), False), k.diag((150, 395), (440, 0), True),
            k.head(0, CAP), k.foot(0), k.head(410, CAP, 0.8, 0.8), k.foot(440, 0, 0.8, 0.8)]


@reg("L", 0x4C, 22, 26)
def _L(k):
    return [k.V(0, 0, CAP), k.Hb(0, 380, k.bot(0)), k.head(0, CAP), k.foot(0, 0, 1, 0),
            k.V(380 - k.ts / 2, 0, 135, mono=k.ts)]


@reg("M", 0x4D, 20, 22)
def _M(k):
    return [k.V(0, 0, CAP, mono=k.thin), k.V(610, 0, CAP), k.diag((0, CAP), (305, 60), True),
            k.diag((305, 60), (610, CAP), False), k.foot(0), k.foot(610), k.head(0, CAP, 1, 0),
            k.head(610, CAP, 0, 1)]


@reg("N", 0x4E, 20, 20)
def _N(k):
    return [k.V(0, 0, CAP, mono=k.thin), k.V(480, 0, CAP, mono=k.thin), k.diag((0, CAP), (480, 0), True),
            k.foot(0), k.head(0, CAP, 1, 0), k.head(480, CAP)]


def _oval(k, w, h, y0=0, wm=1.0):
    return S([(w / 2, k.top(y0 + h) + k.o, 180), (0, y0 + h / 2, 270), (w / 2, k.bot(y0) - k.o, 0),
              (w, y0 + h / 2, 90)], closed=True, w=wm)


@reg("O", 0x4F, 36, 36)
def _O(k):
    return [_oval(k, 500, CAP)]


@reg("P", 0x50, 22, 30)
def _P(k):
    return [k.V(0, 0, CAP), _bowl(k, 0, 380, CAP, 290), k.head(0, CAP, 1, 0), k.foot(0)]


@reg("Q", 0x51, 36, 36)
def _Q(k):
    return [_oval(k, 500, CAP), S([(290, 60), (480, -150)], "bb", mono=k.fat * 0.85)]


@reg("R", 0x52, 22, 12)
def _R(k):
    return [k.V(0, 0, CAP), _bowl(k, 0, 380, CAP, 300), k.diag((190, 320), (430, 0), True),
            k.head(0, CAP, 1, 0), k.foot(0), k.foot(430, 0, 0.5, 0.9)]


def _ess(k, w, h, y0=0):
    f = h / CAP
    return S([(w - 25, y0 + h * 0.79, 115), (w / 2, k.top(y0 + h) + k.o, 180), (22, y0 + h * 0.745, 270),
              (w / 2, y0 + h * 0.525, -20, 1.45), (w - 8, y0 + h * 0.26, 270), (w / 2, k.bot(y0) - k.o, 180),
              (8, y0 + h * 0.21, 115)], w=1.0 if f > 0.9 else 0.96)


@reg("S", 0x53, 34, 34)
def _S(k):
    return [_ess(k, 370, CAP)]


@reg("T", 0x54, 22, 22)
def _T(k):
    return [k.V(250, 0, CAP), k.Hb(0, 500, k.top(CAP)), k.foot(250), k.V(k.ts / 2, CAP - 125, CAP, mono=k.ts),
            k.V(500 - k.ts / 2, CAP - 125, CAP, mono=k.ts)]


@reg("U", 0x55, 22, 22)
def _U(k):
    return [S([(0, CAP), (0, 210, 270), (230, k.bot(0) - k.o, 0), (460, 210, 90), (460, CAP)]),
            k.head(0, CAP), k.head(460, CAP)]


@reg("V", 0x56, 12, 12)
def _V(k):
    return [k.diag((20, CAP), (255, 0), True), k.diag((255, 0), (490, CAP), False), k.head(20, CAP, 0.9, 0.9),
            k.head(490, CAP, 0.9, 0.9)]


@reg("W", 0x57, 12, 12)
def _W(k):
    return [k.diag((20, CAP), (195, 0), True), k.diag((195, 0), (370, CAP), False),
            k.diag((370, CAP), (545, 0), True), k.diag((545, 0), (720, CAP), False),
            k.head(20, CAP, 0.9, 0.9), k.head(720, CAP, 0.9, 0.9)]


@reg("X", 0x58, 14, 14)
def _X(k):
    return [k.diag((25, CAP), (465, 0), True), k.diag((25, 0), (465, CAP), False), k.head(25, CAP, 0.85, 0.85),
            k.head(465, CAP, 0.85, 0.85), k.foot(25, 0, 0.85, 0.85), k.foot(465, 0, 0.85, 0.85)]


@reg("Y", 0x59, 12, 12)
def _Y(k):
    return [k.diag((20, CAP), (245, 290), True, "hb"), k.diag((470, CAP), (245, 290), False, "hb"),
            k.V(245, 0, 300), k.foot(245), k.head(20, CAP, 0.9, 0.9), k.head(470, CAP, 0.9, 0.9)]


@reg("Z", 0x5A, 30, 30)
def _Z(k):
    return [k.Hb(10, 420, k.top(CAP)), k.Hb(0, 440, k.bot(0)), S([(405, k.top(CAP)), (35, k.bot(0))], "hh", mono=k.fat),
            k.V(10 + k.ts / 2, CAP - 120, CAP, mono=k.ts), k.V(440 - k.ts / 2, 0, 130, mono=k.ts)]


# ---------------------------------------------------------------------------
# lower case
# ---------------------------------------------------------------------------

def _hs(k, x, y):
    """Head serif of a lower-case stem: a short flag to the left."""
    return S([(x - k.sl, y - k.ts / 2), (x, y - k.ts / 2)], mono=k.ts)


def _arch(k, x0, x1, y=XH):
    return S([(x0, y - 150, 68), ((x0 + x1) / 2 + 12, k.top(y) + k.o - 2, 0), (x1, y - 150, 270), (x1, 0)])


def _lbowl(k, x, w, right=True):
    """Bowl of b, d, p, q joined to a stem at x."""
    s = 1 if right else -1
    return S([(x, 325, 90 - 28 * s), (x + s * w * 0.52, k.top(XH) + k.o, 90 - 90 * s), (x + s * w, 225, 270),
              (x + s * w * 0.52, k.bot(0) - k.o, 90 + 90 * s), (x, 120, 90 + 30 * s)])


@reg("a", 0x61, 34, 14)
def _a(k):
    return [S([(60, 355, 62), (195, k.top(XH) + k.o, 0), (335, 315, 270), (335, 0)]),
            S([(335, 255, 172), (175, 245, 188), (30, 122, 270), (160, k.bot(0) - k.o, 0), (335, 95, 58)]),
            S([(335, k.ts / 2), (335 + k.sl, k.ts / 2)], mono=k.ts)]


@reg("b", 0x62, 14, 34)
def _b(k):
    return [k.V(0, 0, ASC), _lbowl(k, 0, 370), _hs(k, 0, ASC)]


@reg("c", 0x63, 34, 26)
def _c(k):
    return [_arc_c(k, 350, XH, 0, 0.74, 0.22)]


@reg("d", 0x64, 34, 14)
def _d(k):
    return [k.V(370, 0, ASC), _lbowl(k, 370, 370, False), _hs(k, 370, ASC),
            S([(370, k.ts / 2), (370 + k.sl, k.ts / 2)], mono=k.ts)]


@reg("e", 0x65, 34, 30)
def _e(k):
    return [S([(20, 240), (365, 240)]),
            S([(366, 240, 92), (195, k.top(XH) + k.o, 180), (0, 225, 270), (200, k.bot(0) - k.o, 0), (368, 100, 55)])]


@reg("f", 0x66, 16, 0)
def _f(k):
    return [S([(110, 0), (110, 545, 90), (215, k.top(ASC) + 4, 0), (305, 630, -62)], "br"),
            S([(10, k.top(XH)), (250, k.top(XH))]), k.foot(110)]


@reg("g", 0x67, 34, 18)
def _g(k):
    return [_oval(k, 345, XH), S([(360, XH), (360, -70, 270), (205, k.bot(DESC) - 4, 180), (45, -120, 118)]),
            S([(360, k.top(XH)), (360 + k.sl * 0.75, k.top(XH))], mono=k.ts)]


@reg("h", 0x68, 14, 14)
def _h(k):
    return [k.V(0, 0, ASC), _arch(k, 0, 350), _hs(k, 0, ASC), k.foot(0), k.foot(350)]


@reg("i", 0x69, 14, 14)
def _i(k):
    return [k.V(0, 0, XH), _hs(k, 0, XH), k.foot(0), Dot(-4, 632, 50)]


@reg("j", 0x6A, -30, 22)
def _j(k):
    return [S([(110, XH), (110, -90, 270), (20, k.bot(DESC) + 6, 180), (-60, -150, 125)]), _hs(k, 110, XH),
            Dot(106, 632, 50)]


@reg("k", 0x6B, 14, 8)
def _k(k):
    return [k.V(0, 0, ASC), k.diag((10, 185), (300, XH), False), k.diag((115, 268), (340, 0), True),
            _hs(k, 0, ASC), k.foot(0), k.head(300, XH, 0.75, 0.75), k.foot(340, 0, 0.75, 0.75)]


@reg("l", 0x6C, 14, 14)
def _l(k):
    return [k.V(0, 0, ASC), _hs(k, 0, ASC), k.foot(0)]


@reg("m", 0x6D, 14, 14)
def _m(k):
    return [k.V(0, 0, XH), _arch(k, 0, 320), _arch(k, 320, 640), _hs(k, 0, XH), k.foot(0), k.foot(320), k.foot(640)]


@reg("n", 0x6E, 14, 14)
def _n(k):
    return [k.V(0, 0, XH), _arch(k, 0, 350), _hs(k, 0, XH), k.foot(0), k.foot(350)]


@reg("o", 0x6F, 34, 34)
def _o(k):
    return [_oval(k, 385, XH)]


@reg("p", 0x70, 14, 34)
def _p(k):
    return [k.V(0, DESC, XH), _lbowl(k, 0, 370), _hs(k, 0, XH), k.foot(0, DESC)]


@reg("q", 0x71, 34, 14)
def _q(k):
    return [k.V(370, DESC, XH), _lbowl(k, 370, 370, False), k.foot(370, DESC),
            S([(370, k.top(XH)), (370 + k.sl * 0.7, k.top(XH))], mono=k.ts)]


@reg("r", 0x72, 14, 10)
def _r(k):
    return [k.V(0, 0, XH), S([(0, 300, 66), (150, k.top(XH) + 3, 5), (262, 385, -58, 1.5)], "br"),
            _hs(k, 0, XH), k.foot(0)]


@reg("s", 0x73, 32, 32)
def _s(k):
    return [_ess(k, 285, XH)]


@reg("t", 0x74, 12, 8)
def _t(k):
    return [S([(110, 590), (110, 110, 270), (200, k.bot(0) - 4, 0), (295, 78, 52)]),
            S([(0, k.top(XH)), (260, k.top(XH))])]


@reg("u", 0x75, 14, 14)
def _u(k):
    return [S([(0, XH), (0, 150, 270), (150, k.bot(0) - k.o, 0), (345, 165, 66)]), k.V(345, 0, XH),
            _hs(k, 0, XH), _hs(k, 345, XH), S([(345, k.ts / 2), (345 + k.sl, k.ts / 2)], mono=k.ts)]


@reg("v", 0x76, 10, 10)
def _v(k):
    return [k.diag((15, XH), (205, 0), True), k.diag((205, 0), (395, XH), False), k.head(15, XH, 0.8, 0.8),
            k.head(395, XH, 0.8, 0.8)]


@reg("w", 0x77, 10, 10)
def _w(k):
    return [k.diag((15, XH), (165, 0), True), k.diag((165, 0), (310, XH), False), k.diag((310, XH), (455, 0), True),
            k.diag((455, 0), (600, XH), False), k.head(15, XH, 0.8, 0.8), k.head(600, XH, 0.8, 0.8)]


@reg("x", 0x78, 12, 12)
def _x(k):
    return [k.diag((20, XH), (360, 0), True), k.diag((20, 0), (360, XH), False), k.head(20, XH, 0.75, 0.75),
            k.head(360, XH, 0.75, 0.75), k.foot(20, 0, 0.75, 0.75), k.foot(360, 0, 0.75, 0.75)]


@reg("y", 0x79, 10, 10)
def _y(k):
    return [k.diag((15, XH), (210, 0), True, "hb"), S([(400, XH), (212, 0), (140, -150, 240), (40, k.bot(DESC) + 14, 195)],
                                                      "hr", mono=k.thin),
            k.head(15, XH, 0.8, 0.8), k.head(400, XH, 0.8, 0.8)]


@reg("z", 0x7A, 28, 28)
def _z(k):
    return [k.Hb(10, 330, k.top(XH)), k.Hb(0, 345, k.bot(0)), S([(315, k.top(XH)), (30, k.bot(0))], "hh", mono=k.fat),
            k.V(10 + k.ts / 2, XH - 95, XH, mono=k.ts), k.V(345 - k.ts / 2, 0, 100, mono=k.ts)]


# ---------------------------------------------------------------------------
# figures (all 540 wide)
# ---------------------------------------------------------------------------

def fig(name, uni):
    def deco(fn):
        def make(m):
            g = G(fn(K(m)), 0, 0, zone="raw")
            g.figure = True
            return g
        glyph(name, uni)(make)
        return fn
    return deco


@fig("zero", 0x30)
def _0(k):
    return [_oval(k, 400, FIG)]


@fig("one", 0x31)
def _1(k):
    return [k.V(240, 0, FIG), S([(240, FIG - k.ht), (95, 520)], "bb", mono=k.thin), k.foot(240, 0, 1.4, 1.4)]


@fig("two", 0x32)
def _2(k):
    return [S([(35, 470, 78), (200, k.top(FIG) + k.o, 0), (375, 465, 270), (285, 285, 232), (20, k.bot(0), "c"),
               (410, k.bot(0))]), k.V(410 - k.ts / 2, 0, 120, mono=k.ts)]


@fig("three", 0x33)
def _3(k):
    return [S([(40, 540, 62), (195, k.top(FIG) + k.o, 0), (360, 490, 270), (215, 350, 180)]),
            S([(160, 350), (215, 350, 0), (400, 180, 270), (205, k.bot(0) - k.o, 180), (15, 115, 118)])]


@fig("four", 0x34)
def _4(k):
    return [k.V(320, 0, FIG), S([(320, FIG), (15, 185)], "hb", mono=k.thin), S([(0, 185), (440, 185)]),
            k.foot(320, 0, 1.0, 1.0)]


@fig("five", 0x35)
def _5(k):
    return [k.Hb(75, 385, k.top(FIG)), k.V(75 + k.thin / 2, 350, FIG, mono=k.thin),
            S([(78, 345, 48), (215, 415, 0), (400, 215, 270), (205, k.bot(0) - k.o, 180), (15, 110, 122)])]


def _six(k):
    return [S([(375, 585, 152), (110, 420, 238), (10, 215, 270), (205, k.bot(0) - k.o, 0), (400, 210, 90),
               (210, 412, 180), (22, 250, 262)])]


@fig("six", 0x36)
def _6(k):
    return _six(k)


@fig("seven", 0x37)
def _7(k):
    return [k.Hb(10, 410, k.top(FIG)), S([(395, k.top(FIG)), (150, 0)], "bh", mono=k.fat * 0.9),
            k.V(10 + k.ts / 2, FIG - 120, FIG, mono=k.ts)]


@fig("eight", 0x38)
def _8(k):
    return [S([(205, k.top(FIG) + k.o, 180), (45, 490, 270), (205, 345, 0), (365, 490, 90)], closed=True, w=0.94),
            S([(205, 345, 180), (10, 172, 270), (205, k.bot(0) - k.o, 0), (400, 172, 90)], closed=True)]


@fig("nine", 0x39)
def _9(k):
    return moved(_six(k), dx=410, dy=FIG, sx=-1, sy=-1)


# ---------------------------------------------------------------------------
# punctuation
# ---------------------------------------------------------------------------

def _comma(x=0, y=0):
    return [Dot(x, y + 52, 52), S([(x + 34, y + 60, 270), (x + 22, y - 40, 250), (x - 38, y - 120, 215, 0.45)], "br",
                                  mono=38)]


@reg("period", 0x2E, 45, 45)
def _period(k):
    return [Dot(0, 52, 54)]


@reg("comma", 0x2C, 40, 45)
def _commag(k):
    return _comma()


@reg("colon", 0x3A, 50, 50)
def _colon(k):
    return [Dot(0, 52, 54), Dot(0, 380, 54)]


@reg("semicolon", 0x3B, 45, 50)
def _semi(k):
    return _comma() + [Dot(0, 380, 54)]


@reg("exclam", 0x21, 55, 55)
def _exclam(k):
    return [Dot(0, 52, 54), S([(0, CAP, 270, 1.15), (0, 185, 270, 0.5)], "bb", mono=k.T)]


@reg("question", 0x3F, 34, 34)
def _question(k):
    return [Dot(150, 52, 54), S([(0, 520, 75), (150, k.top(CAP + 10) + 4, 0), (305, 500, 270), (215, 345, 215),
                                 (150, 185, 270)], "bb")]


@reg("quotesingle", 0x27, 45, 45)
def _qs(k):
    return [S([(0, CAP + 30, 270, 1.1), (0, CAP - 170, 270, 0.55)], mono=k.T * 0.8)]


@reg("quotedbl", 0x22, 45, 45)
def _qd(k):
    return [S([(0, CAP + 30, 270, 1.1), (0, CAP - 170, 270, 0.55)], mono=k.T * 0.8),
            S([(140, CAP + 30, 270, 1.1), (140, CAP - 170, 270, 0.55)], mono=k.T * 0.8)]


def _turned(x, y):
    """An opening quote: a comma turned upside down."""
    return moved(_comma(), dx=x, dy=y, sx=-1, sy=-1)


@reg("quoteright", 0x2019, 35, 35)
def _qr(k):
    return _comma(0, 595)


@reg("quoteleft", 0x2018, 35, 35)
def _ql(k):
    return _turned(0, 610)


@reg("quotedblright", 0x201D, 35, 35)
def _qdr(k):
    return _comma(0, 595) + _comma(160, 595)


@reg("quotedblleft", 0x201C, 35, 35)
def _qdl(k):
    return _turned(0, 610) + _turned(160, 610)


@reg("parenleft", 0x28, 45, 25)
def _pl(k):
    return [S([(150, 760, 228), (0, 270, 270), (150, -220, -48)], "bb", w=0.92)]


@reg("parenright", 0x29, 25, 45)
def _pr(k):
    return [S([(0, 760, -48), (150, 270, 270), (0, -220, 228)], "bb", w=0.92)]


@reg("bracketleft", 0x5B, 60, 25)
def _bl(k):
    return [S([(150, k.top(750)), (0, k.top(750), "c"), (0, k.bot(-200), "c"), (150, k.bot(-200))], mono=k.thin)]


@reg("bracketright", 0x5D, 25, 60)
def _br(k):
    return [S([(0, k.top(750)), (150, k.top(750), "c"), (150, k.bot(-200), "c"), (0, k.bot(-200))], mono=k.thin)]


@reg("hyphen", 0x2D, 40, 40)
def _hyphen(k):
    return [S([(0, 235), (230, 235)], mono=k.t * 1.25)]


@reg("endash", 0x2013, 0, 0)
def _endash(k):
    return [S([(0, 235), (500, 235)], mono=k.t * 1.1)]


@reg("emdash", 0x2014, 0, 0)
def _emdash(k):
    return [S([(0, 235), (1000, 235)], mono=k.t * 1.1)]


@reg("underscore", 0x5F, 0, 0)
def _underscore(k):
    return [S([(0, -100), (500, -100)], mono=k.t)]


@reg("slash", 0x2F, 20, 20)
def _slash(k):
    return [S([(0, -120), (300, 760)], "hh", mono=k.thin * 1.1)]


@reg("backslash", 0x5C, 20, 20)
def _backslash(k):
    return [S([(0, 760), (300, -120)], "hh", mono=k.thin * 1.1)]


@reg("bar", 0x7C, 90, 90)
def _bar(k):
    return [S([(0, -200), (0, 760)], mono=k.thin * 1.1)]


@reg("asterisk", 0x2A, 40, 40)
def _asterisk(k):
    import math
    c = (150, 520)
    return [S([c, (c[0] + 150 * math.cos(math.radians(a)), c[1] + 150 * math.sin(math.radians(a)))], "br",
              mono=k.thin * 1.05) for a in (90, 162, 234, 306, 18)]


@reg("plus", 0x2B, 50, 50)
def _plus(k):
    return [S([(0, 250), (400, 250)], mono=k.t * 1.15), S([(200, 50), (200, 450)], mono=k.t * 1.15)]


@reg("equal", 0x3D, 50, 50)
def _equal(k):
    return [S([(0, 330), (400, 330)], mono=k.t * 1.15), S([(0, 170), (400, 170)], mono=k.t * 1.15)]


@reg("less", 0x3C, 50, 50)
def _less(k):
    return [S([(380, 450), (0, 250, "c"), (380, 50)], mono=k.t * 1.15)]


@reg("greater", 0x3E, 50, 50)
def _greater(k):
    return [S([(0, 450), (380, 250, "c"), (0, 50)], mono=k.t * 1.15)]


@reg("percent", 0x25, 36, 36)
def _percent(k):
    return [S([(100, k.top(FIG) + 4, 180), (0, 485, 270), (100, 340, 0), (200, 485, 90)], closed=True, w=0.72),
            S([(470, 300, 180), (370, 150, 270), (470, k.bot(0) - 4, 0), (570, 150, 90)], closed=True, w=0.72),
            S([(100, 0), (470, FIG)], "hh", mono=k.thin)]


@reg("ampersand", 0x26, 34, 14)
def _amp(k):
    return [S([(520, 0, 135), (330, 215, 128), (150, 440, 110), (140, 560, 90), (235, k.top(CAP) + k.o, 0),
               (325, 545, 270), (240, 400, 215), (50, 255, 250), (25, 160, 270), (190, k.bot(0) - k.o, 0),
               (400, 140, 55), (490, 335, 70)], "bb", w=0.95)]


@reg("ellipsis", 0x2026, 60, 60)
def _ellipsis(k):
    return [Dot(0, 52, 54), Dot(300, 52, 54), Dot(600, 52, 54)]


@reg("bullet", 0x2022, 70, 70)
def _bullet(k):
    return [Dot(0, 270, 95, bold=0)]


@reg("periodcentered", 0x00B7, 60, 60)
def _pc(k):
    return [Dot(0, 250, 54)]


@reg("uni0964", 0x0964, 70, 70)
def _danda(k):
    return [S([(0, 0), (0, 600)], mono=k.thin * 1.2)]


@reg("uni25CC", 0x25CC, 50, 50)
def _dotted(k):
    import math
    return [Dot(250 + 225 * math.cos(math.radians(a)), 290 + 225 * math.sin(math.radians(a)), 26, bold=0)
            for a in range(0, 360, 30)]


def kerning(m):
    rnd = ["o", "c", "e", "d", "q", "g", "a"]
    return [
        (["T"], rnd + ["s", "r", "n", "m", "u", "y", "w", "v", "x", "z", "p"], -62),
        (["T", "V", "W", "Y", "F", "P"], ["period", "comma"], -80),
        (["V", "W", "Y"], rnd + ["s"], -48),
        (["V", "W", "Y"], ["A"], -62),
        (["A"], ["T", "V", "W", "Y"], -62),
        (["A"], ["v", "w", "y"], -28),
        (["L"], ["T", "V", "W", "Y"], -72),
        (["F", "P"], ["A"], -50),
        (["r"], ["period", "comma"], -55),
        (["v", "w", "y"], ["period", "comma"], -48),
        (["f"], ["f", "i", "l", "t"], 10),
    ]
