"""Ezhuthu ribbon engine.

Every glyph is written as a few centre-line strokes.  The engine turns each
stroke into a ribbon whose thickness depends on the direction of travel:
full weight when the stroke runs vertically, hairline weight when it runs
horizontally (vertical stress, like a broad pen held flat).  The ribbon edges
are sampled exactly and then fitted with cubic curves by least squares, and
all ribbons of a glyph are merged into clean, non-overlapping outlines.

Nothing in this file reads outline data from any other font.
"""
from __future__ import annotations

import cmath
import math

import numpy as np
import pathops
from fontTools.pens.transformPen import TransformPen

TH = 580.0      # height of the Tamil letter body, in font units
GRID = 600.0    # the same height on the Tamil drawing grid
SHEAR_Y = 250.0  # italics lean around this height
FIGURE_WIDTH = 540
TAMX = 1.1       # Tamil letters are drawn on a narrow grid and widened here


class Style:
    def __init__(self, name, T, t, sx=1.0, sb=1.0, slant=0.0, lw=0.92, cw=0.94,
                 weight=400, italic=False):
        self.name, self.T, self.t = name, float(T), float(t)
        self.sx, self.sb, self.slant = sx, sb, slant
        self.lw, self.cw = lw, cw          # thinning for small loops / crowded letters
        self.weight, self.italic = weight, italic
        self.k = math.tan(math.radians(slant))

    def thick(self, ang, mono=None):
        """Ribbon thickness for a stroke travelling at angle ang (radians)."""
        c, s = math.cos(ang), math.sin(ang)
        w = mono if mono is not None else self.t + (self.T - self.t) * abs(s) ** 1.35
        # the outline is sheared afterwards; pre-compensate so weights stay true
        return w * math.hypot(c + self.k * s, s)

    # Tamil grid -> font units
    def ty(self, y):
        return self.t / 2 + y * (TH - self.t) / GRID


# ---------------------------------------------------------------------------
# centre-line spline
# ---------------------------------------------------------------------------

def _unit(v):
    a = abs(v)
    return v / a if a > 1e-9 else 1 + 0j


def _rho(theta, phi):
    st, ct, sp, cp = math.sin(theta), math.cos(theta), math.sin(phi), math.cos(phi)
    num = 2 + math.sqrt(2) * (st - sp / 16) * (sp - st / 16) * (ct - cp)
    den = 3 * (1 + 0.5 * (math.sqrt(5) - 1) * ct + 0.5 * (3 - math.sqrt(5)) * cp)
    return min(max(num / den, 0.12), 1.6)


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def spline(pts, dirs, closed=False):
    """pts: complex knots; dirs: unit complex tangent or None.  Returns cubics."""
    n = len(pts)
    tan = list(dirs)
    idx = range(n)

    def nb(i, step):
        j = i + step
        if closed:
            return j % n
        return j if 0 <= j < n else None

    for i in idx:                       # interior knots: tangent of the circle through 3 knots
        if tan[i] is None:
            a, b = nb(i, -1), nb(i, 1)
            if a is not None and b is not None:
                d0, d1 = pts[i] - pts[a], pts[b] - pts[i]
                if abs(d0) > 1e-9 and abs(d1) > 1e-9:
                    tan[i] = _unit(d0 / abs(d0) ** 2 + d1 / abs(d1) ** 2)
    for i in idx:                       # end knots: mirror the neighbour's tangent
        if tan[i] is None:
            j = nb(i, 1) if nb(i, 1) is not None else nb(i, -1)
            c = _unit(pts[j] - pts[i]) if j > i else _unit(pts[i] - pts[j])
            tj = tan[j]
            if tj is None:
                tan[i] = c
            else:
                dot = c.real * tj.real + c.imag * tj.imag
                tan[i] = _unit(2 * dot * c - tj)
    segs = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        ch = pts[j] - pts[i]
        d, ang = abs(ch), cmath.phase(ch)
        th = _wrap(cmath.phase(tan[i]) - ang)
        ph = _wrap(ang - cmath.phase(tan[j]))
        c1 = pts[i] + _rho(th, ph) * d * tan[i]
        c2 = pts[j] - _rho(ph, th) * d * tan[j]
        segs.append((pts[i], c1, c2, pts[j]))
    return segs


def _pt(s, t):
    u = 1 - t
    return u ** 3 * s[0] + 3 * u * u * t * s[1] + 3 * u * t * t * s[2] + t ** 3 * s[3]


def _tan(s, t):
    u = 1 - t
    v = 3 * u * u * (s[1] - s[0]) + 6 * u * t * (s[2] - s[1]) + 3 * t * t * (s[3] - s[2])
    if abs(v) < 1e-7:
        v = s[3] - s[0]
    return _unit(v)


# ---------------------------------------------------------------------------
# curve fitting
# ---------------------------------------------------------------------------

def _fit(P, T0, T1):
    """Least-squares cubic through sample points P with end tangents T0, T1."""
    p0, p3 = P[0], P[-1]
    chord = abs(p3 - p0)
    d = np.concatenate([[0], np.cumsum(np.abs(np.diff(P)))])
    if d[-1] < 1e-6:
        return (p0, p0, p3, p3)
    u = d / d[-1]
    b0, b1, b2, b3 = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
    A1, A2 = T0 * b1, -T1 * b2
    R = P - (p0 * (b0 + b1) + p3 * (b2 + b3))

    def dot(x, y):
        return float(np.sum(x.real * y.real + x.imag * y.imag))

    c11, c12, c22 = dot(A1, A1), dot(A1, A2), dot(A2, A2)
    det = c11 * c22 - c12 * c12
    a = b = d[-1] / 3
    if abs(det) > 1e-9:
        x1, x2 = dot(A1, R), dot(A2, R)
        aa, bb = (x1 * c22 - x2 * c12) / det, (c11 * x2 - c12 * x1) / det
        lo, hi = 0.02 * chord, 1.5 * d[-1]
        if lo < aa < hi and lo < bb < hi:
            a, b = aa, bb
    return (p0, p0 + a * T0, p3 - b * T1, p3)


# ---------------------------------------------------------------------------
# glyph description
# ---------------------------------------------------------------------------

class S:
    """A stroke.  Knots are (x, y[, direction_deg | 'c' | None[, width]]).

    'c' marks a sharp corner.  caps: one letter for each end -
    b butt, e extended by half a hairline, E extended by half a stem,
    r round, h horizontal cut, v vertical cut.
    """

    def __init__(self, knots, caps="bb", closed=False, w=1.0, mono=None):
        self.knots = [tuple(k) for k in knots]
        self.caps, self.closed, self.w, self.mono = caps, closed, w, mono

    def tr(self, dx=0, dy=0, sx=1.0, sy=1.0):
        ks = []
        for k in self.knots:
            d = k[2] if len(k) > 2 else None
            if isinstance(d, (int, float)) and (sx, sy) != (1.0, 1.0):
                r = math.radians(d)
                d = math.degrees(math.atan2(math.sin(r) * sy, math.cos(r) * sx))
            ks.append((k[0] * sx + dx, k[1] * sy + dy, d) + tuple(k[3:]))
        return S(ks, self.caps, self.closed, self.w, self.mono)


class Dot:
    def __init__(self, x, y, r=42, ry=None, bold=1.0):
        self.x, self.y, self.r, self.ry, self.bold = x, y, r, ry or r, bold

    def tr(self, dx=0, dy=0, sx=1.0, sy=1.0):
        return Dot(self.x * sx + dx, self.y * sy + dy, self.r, self.ry, self.bold)


class G:
    def __init__(self, strokes, lsb=50, rsb=50, zone="ta", mark=False, xref=None,
                 anchors=None, adv=None):
        self.strokes = list(strokes)
        self.lsb, self.rsb, self.zone, self.mark = lsb, rsb, zone, mark
        self.xref, self.anchors, self.adv = xref, anchors or {}, adv


def moved(strokes, dx=0, dy=0, sx=1.0, sy=1.0):
    return [s.tr(dx, dy, sx, sy) for s in strokes]


# ---------------------------------------------------------------------------
# ribbon construction
# ---------------------------------------------------------------------------

def _ribbon(pen, pts, dirs, ws, caps, exts, closed, st, mono):
    segs = spline(pts, dirs, closed)
    if closed:
        ws = ws + [ws[0]]

    def half(seg, t, w0, w1):
        return st.thick(cmath.phase(_tan(seg, t)), mono) * (w0 + (w1 - w0) * t) / 2

    def off(seg, t, side, w0, w1):
        return _pt(seg, t) + side * 1j * _tan(seg, t) * half(seg, t, w0, w1)

    sides = {1: [], -1: []}
    for i, seg in enumerate(segs):
        w0, w1 = ws[i], ws[i + 1]
        tn = [_tan(seg, k / 12) for k in range(13)]
        turn = sum(abs(_wrap(cmath.phase(tn[k + 1] / tn[k]))) for k in range(12))
        straight = turn < 1e-3
        n = 1 if straight else int(min(6, max(2, math.ceil(turn / math.radians(38)))))
        for side in (1, -1):
            for j in range(n):
                ta, tb = j / n, (j + 1) / n
                if straight:
                    sides[side].append(("L", off(seg, ta, side, w0, w1), off(seg, tb, side, w0, w1)))
                    continue
                ts = np.linspace(ta, tb, 11)
                P = np.array([off(seg, t, side, w0, w1) for t in ts])
                e = 1e-3
                T0 = _unit(off(seg, ta + e, side, w0, w1) - P[0])
                T1 = _unit(P[-1] - off(seg, tb - e, side, w0, w1))
                sides[side].append(("C",) + _fit(P, T0, T1))

    def fwd(pieces):
        for p in pieces:
            if p[0] == "L":
                pen.lineTo(_xy(p[2]))
            else:
                pen.curveTo(_xy(p[2]), _xy(p[3]), _xy(p[4]))

    def rev(pieces):
        for p in reversed(pieces):
            if p[0] == "L":
                pen.lineTo(_xy(p[1]))
            else:
                pen.curveTo(_xy(p[3]), _xy(p[2]), _xy(p[1]))

    L, R = sides[1], sides[-1]
    if closed:
        pen.moveTo(_xy(L[0][1]))
        fwd(L)
        pen.closePath()
        pen.moveTo(_xy(R[-1][-1]))
        rev(R)
        pen.closePath()
        return

    def cap(seg, t, w, style, ext, sign, a, b):
        """Draw from edge point a to edge point b around the stroke end."""
        P, T = _pt(seg, t), _tan(seg, t) * sign
        h = st.thick(cmath.phase(T), mono) * w / 2
        if style in "eE" or ext:
            x = ext + (st.t / 2 if style == "e" else st.T / 2 if style == "E" else 0)
            pen.lineTo(_xy(a + T * x))
            pen.lineTo(_xy(b + T * x))
            pen.lineTo(_xy(b))
        elif style == "r":
            k = 0.5523
            tip = P + T * h
            pen.curveTo(_xy(a + T * h * k), _xy(tip + (a - P) * k), _xy(tip))
            pen.curveTo(_xy(tip + (b - P) * k), _xy(b + T * h * k), _xy(b))
        elif style in "hv":
            def cut(q):
                if style == "h":
                    return q + T * ((P.imag - q.imag) / T.imag) if abs(T.imag) > 1e-6 else q
                return q + T * ((P.real - q.real) / T.real) if abs(T.real) > 1e-6 else q
            pen.lineTo(_xy(cut(a)))
            pen.lineTo(_xy(cut(b)))
            pen.lineTo(_xy(b))
        else:
            pen.lineTo(_xy(b))

    pen.moveTo(_xy(L[0][1]))
    fwd(L)
    cap(segs[-1], 1, ws[-1], caps[1], exts[1], 1, L[-1][-1], R[-1][-1])
    rev(R)
    cap(segs[0], 0, ws[0], caps[0], exts[0], -1, R[0][1], L[0][1])
    pen.closePath()


def _xy(z):
    return (z.real, z.imag)


def _stroke(pen, s: S, st: Style, xf):
    # split at corners
    runs, cur = [], []
    for k in s.knots:
        cur.append(k)
        if len(k) > 2 and k[2] == "c" and len(cur) > 1:
            runs.append(cur)
            cur = [k]
    runs.append(cur)
    if s.closed:
        runs = [s.knots]
    out = []
    for run in runs:
        pts, dirs, ws = [], [], []
        for k in run:
            X, Y, jx, jy = xf(k[0], k[1])
            pts.append(complex(X, Y))
            d = k[2] if len(k) > 2 else None
            if isinstance(d, (int, float)):
                r = math.radians(d)
                dirs.append(_unit(complex(math.cos(r) * jx, math.sin(r) * jy)))
            else:
                dirs.append(None)
            ws.append((k[3] if len(k) > 3 else 1.0) * s.w)
        out.append((pts, dirs, ws))
    for i, (pts, dirs, ws) in enumerate(out):
        caps, exts = [s.caps[0], s.caps[1]], [0.0, 0.0]
        if not s.closed:
            if i > 0:                       # starts at a corner
                pp = out[i - 1][0]
                if _sharp(pp[-1] - pp[-2], pts[1] - pts[0]):
                    caps[0] = "r"           # a cusp: round it, do not mitre
                else:
                    caps[0] = "x"
                    exts[0] = st.thick(cmath.phase(pp[-1] - pp[-2]), s.mono) * ws[0] / 2
            if i < len(out) - 1:            # ends at a corner
                nn = out[i + 1][0]
                if _sharp(pts[-1] - pts[-2], nn[1] - nn[0]):
                    caps[1] = "r"
                else:
                    caps[1] = "x"
                    exts[1] = st.thick(cmath.phase(nn[1] - nn[0]), s.mono) * ws[-1] / 2
        _ribbon(pen, pts, dirs, ws, caps, exts, s.closed, st, s.mono)


def _sharp(a, b):
    """True when direction b doubles back on direction a."""
    a, b = _unit(a), _unit(b)
    return a.real * b.real + a.imag * b.imag < -0.3


def _dot(pen, d: Dot, st: Style, xf):
    X, Y, _, _ = xf(d.x, d.y)
    f = (st.T / 78.0) ** 0.55 if d.bold else 1.0
    rx, ry = d.r * f, d.ry * f
    k = 0.5523
    c = complex(X, Y)
    px = [complex(rx, 0), complex(0, ry), complex(-rx, 0), complex(0, -ry)]
    pen.moveTo(_xy(c + px[0]))
    for i in range(4):
        p, q = px[i], px[(i + 1) % 4]
        pen.curveTo(_xy(c + p + k * q), _xy(c + q + k * p), _xy(c + q))
    pen.closePath()


def build(g: G, st: Style):
    """Return (pathops.Path, advance, anchors) for glyph g in style st."""
    tamil = g.zone == "ta"

    def xf(x, y):
        if tamil:
            return x * st.sx * TAMX, st.ty(y), st.sx * TAMX, (TH - st.t) / GRID
        return x * st.sx, y, st.sx, 1.0

    path = pathops.Path()
    pen = path.getPen()
    for s in g.strokes:
        if isinstance(s, Dot):
            _dot(pen, s, st, xf)
        else:
            _stroke(pen, s, st, xf)
    if g.strokes:
        path.simplify(fix_winding=True, keep_starting_points=False)
    lsb, rsb = g.lsb * st.sb, g.rsb * st.sb
    if g.mark:
        dx, adv = 0.0, 0
    elif not g.strokes:
        dx, adv = 0.0, g.adv
    elif getattr(g, "figure", False):       # tabular figures: fixed width, ink centred
        x0, _, x1, _ = path.bounds
        adv = FIGURE_WIDTH + round((st.T - 78) * 0.7)
        dx = (adv - (x1 - x0)) / 2 - x0
    else:
        x0, _, x1, _ = path.bounds
        left = xf(g.xref, 0)[0] if g.xref is not None else x0
        dx = lsb - left
        adv = g.adv if g.adv is not None else round(lsb + (x1 - left) + rsb)
    k = st.k
    out = pathops.Path()
    path.draw(TransformPen(out.getPen(), (1, 0, k, 1, dx - SHEAR_Y * k, 0)))
    anchors = {}
    for name, (ax, ay) in g.anchors.items():
        X, Y, _, _ = xf(ax, ay)
        anchors[name] = (round(X + dx + (Y - SHEAR_Y) * k), round(Y))
    if not g.mark and g.strokes and "top" not in anchors:
        x0, _, x1, _ = path.bounds
        anchors["top"] = (round((x0 + x1) / 2 + dx + (TH - SHEAR_Y) * k), round(TH))
    return out, adv, anchors


REG = {}     # glyph name -> (function, unicode or None, category)
ORDER = []


def glyph(name, uni=None, cat="base"):
    def deco(fn):
        REG[name] = (fn, uni, cat)
        ORDER.append(name)
        return fn
    return deco
