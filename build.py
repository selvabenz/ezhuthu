#!/usr/bin/env python
"""Build Ezhuthu from Noto Serif Tamil.

    python build.py

Ezhuthu is a modified version of Noto Serif Tamil (SIL Open Font License 1.1).
This script takes the two upstream variable fonts in upstream/noto-serif-tamil,
cuts four static styles at the weight and width chosen below, removes overlaps,
sets line metrics that suit book pages, renames the family and writes TTF, OTF
and WOFF2 files.  All the print tuning is in the SETTINGS block.
"""
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import pathops
import uharfbuzz as hb
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(ROOT, "upstream", "noto-serif-tamil")

# ---------------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------------
VERSION = "1.000"
PROJECT_URL = "https://github.com/selvabenz/ezhuthu"
UPSTREAM = "Noto Serif Tamil 2.004"
REGULAR_WEIGHT = 430  # Noto Regular is 400; a little more ink holds up in offset print.

# Two families are built from the same sources.  "Ezhuthu" keeps Noto's letter
# proportions in a slightly narrow cut.  "Ezhuthu Wide" widens the Tamil letters part
# of the way towards the proportions of Vijaya, which also thickens the upright strokes.
#   width         Noto's width axis, 62.5-100
#   bold          weight of the bold styles on Noto's scale
#   stretch       horizontal scale of the Tamil glyphs in Regular and Italic
#   stretch_bold  the same for Bold and Bold Italic
FAMILIES = {
    "Ezhuthu": dict(tamil_name="எழுத்து", width=94, bold=700,
                    stretch=1.0, stretch_bold=1.0),
    "Ezhuthu Wide": dict(tamil_name="எழுத்து அகலம்", width=100, bold=665,
                         stretch=1.06, stretch_bold=1.04),
}
# set per family by use_family()
FAMILY = FAMILY_TA = None
WIDTH = BOLD_WEIGHT = TAMIL_STRETCH = TAMIL_STRETCH_BOLD = None

# Pen-like strokes.  Each style is cut from Noto at a light weight ("base") and then
# thickened as if drawn with a flat pen nib of the given length held at the given
# angle: upright strokes gain the most, strokes that run along the nib gain nothing,
# and curves swell and thin in between.  Letter spacing is taken from Noto at the
# style's own weight.  Set PEN = None for Noto's even strokes.
PEN = None
PEN_TRIAL = {       # the settings tried in 0.400; put this dict in PEN to switch them on
    "regular": dict(base=220, length=56.4, angle=20),
    "bold": dict(base=350, length=82.4, angle=10.5),
}
# Round endings (ball terminals) on Tamil strokes that curl before they end.
# radius is the ball's radius in units, 0 for none; stem is the upright stroke thickness.
BALL = {
    "regular": dict(radius=0, stem=100),   # 0.400 tried 70
    "bold": dict(radius=0, stem=158),      # 0.400 tried 100
}

TRACKING = 0          # units added to every letter's advance (1000 = 1 em)

TAMIL_TRACKING = 0          # units added to the right side of every Tamil letter
WORD_SPACE = None     # width of the space in units, or None to keep Noto's
ASCENDER, DESCENDER = 930, -480   # line box, the same in all four styles (Noto: 1069 / -492)

STYLES = {  # style name: (upstream file, bold, italic)
    "Regular": ("NotoSerifTamil[wdth,wght].ttf", False, False),
    "Italic": ("NotoSerifTamil-Italic[wdth,wght].ttf", False, True),
    "Bold": ("NotoSerifTamil[wdth,wght].ttf", True, False),
    "Bold Italic": ("NotoSerifTamil-Italic[wdth,wght].ttf", True, True),
}


def use_family(family):
    global FAMILY, FAMILY_TA, WIDTH, BOLD_WEIGHT, TAMIL_STRETCH, TAMIL_STRETCH_BOLD
    c = FAMILIES[family]
    FAMILY, FAMILY_TA = family, c["tamil_name"]
    WIDTH, BOLD_WEIGHT = c["width"], c["bold"]
    TAMIL_STRETCH, TAMIL_STRETCH_BOLD = c["stretch"], c["stretch_bold"]


CONSONANTS = "கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ"
SIGNS = ["", "்", "ா", "ி", "ீ", "ு", "ூ", "ெ", "ே", "ை", "ொ", "ோ", "ௌ"]
EXTRA = list("அஆஇஈஉஊஎஏஐஒஓஔஃ௦௧௨௩௪௫௬௭௮௯௰௱௲ௐ") + ["க்ஷ", "ஸ்ரீ", "க்ஷூ", "க்ஷே"] + \
    [chr(c) for c in range(0x21, 0x7F)] + list("‘’“”–—…₹")


def syllables():
    return [c + s for c in CONSONANTS for s in SIGNS] + EXTRA


def text_extent(font_bytes, tt):
    """Lowest and highest ink of Tamil and basic Latin text, measured after shaping."""
    face = hb.Font(hb.Face(font_bytes))
    gs, order = tt.getGlyphSet(), tt.getGlyphOrder()
    cache, lo, hi = {}, 0.0, 0.0
    for text in syllables():
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face, buf)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = order[info.codepoint]
            if name not in cache:
                bp = BoundsPen(gs)
                gs[name].draw(bp)
                cache[name] = bp.bounds
            if cache[name]:
                lo = min(lo, cache[name][1] + pos.y_offset)
                hi = max(hi, cache[name][3] + pos.y_offset)
    return lo, hi


def full_extent(tt):
    gs, lo, hi = tt.getGlyphSet(), 0.0, 0.0
    for name in tt.getGlyphOrder():
        bp = BoundsPen(gs)
        gs[name].draw(bp)
        if bp.bounds:
            lo, hi = min(lo, bp.bounds[1]), max(hi, bp.bounds[3])
    return lo, hi


def set_names(tt, style, bold, italic):
    name = tt["name"]
    ps = "%s-%s" % (FAMILY.replace(" ", ""), style.replace(" ", ""))
    upstream_copyright = name.getDebugName(0)
    for rec in list(name.names):       # drop Noto's naming, the trademark line and axis labels
        if rec.nameID in (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 16, 17, 21, 22, 25) or rec.nameID >= 256:
            name.removeNames(nameID=rec.nameID)
    widened = ""
    if TAMIL_STRETCH != 1 or TAMIL_STRETCH_BOLD != 1:
        widened = "Tamil letters widened by %d%% (%d%% in bold), " % (
            round((TAMIL_STRETCH - 1) * 100), round((TAMIL_STRETCH_BOLD - 1) * 100))
    values = {
        0: "%s. Modifications Copyright 2026 The Ezhuthu Project Authors." % upstream_copyright.rstrip("."),
        1: FAMILY, 2: style, 3: "%s;EZHU;%s" % (VERSION, ps), 4: "%s %s" % (FAMILY, style),
        5: "Version %s; based on %s" % (VERSION, UPSTREAM), 6: ps,
        8: "The Ezhuthu Project Authors",      # 9 and 12 keep Noto's designers and their address
        10: "%s (%s) is a modified version of Noto Serif Tamil, cut and tuned for setting books: "
            "weight %d/%d, width %s, %scompact line metrics."
            % (FAMILY, FAMILY_TA, REGULAR_WEIGHT, BOLD_WEIGHT, WIDTH, widened),
        11: PROJECT_URL,
    }
    for nid, text in values.items():
        name.setName(text, nid, 3, 1, 0x409)
    name.setName(FAMILY_TA, 1, 3, 1, 0x0449)
    os2 = tt["OS/2"]
    os2.usWeightClass = 700 if bold else 400
    os2.usWidthClass = 5
    os2.achVendID = "EZHU"
    os2.fsType = 0
    os2.fsSelection = (0x01 if italic else 0) | (0x20 if bold else 0) | (0 if (bold or italic) else 0x40) | 0x80
    tt["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    tt["head"].fontRevision = float(VERSION)
    return ps


def tamil_glyphs(tt):
    """Every glyph that Tamil text can produce: the Tamil block plus its fused forms and parts."""
    from fontTools import subset
    opts = subset.Options()
    opts.layout_features = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[cp for cp in tt.getBestCmap() if 0x0B80 <= cp <= 0x0BFF])
    sub._closure_glyphs(tt)
    return set(sub.glyphs_retained) - {".notdef"}


def _scale_x(obj, k, seen):
    """Scale every horizontal value inside a GPOS subtable."""
    if id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, (list, tuple)):
        for o in obj:
            _scale_x(o, k, seen)
    elif hasattr(obj, "__dict__"):
        for name, v in list(vars(obj).items()):
            if name in ("XCoordinate", "XAdvance", "XPlacement") and isinstance(v, int):
                setattr(obj, name, round(v * k))
            elif isinstance(v, (list, tuple)) or hasattr(v, "__dict__"):
                _scale_x(v, k, seen)


def _scale_gpos(st, tamil, k, seen):
    """Scale the positioning data that belongs to Tamil glyphs in one GPOS subtable.

    Noto keeps Tamil and Latin glyphs in the same subtables (the pulli shares its mark
    lookups with the Latin accents), so the data is picked glyph by glyph."""
    def pick(coverage, records):
        for g, rec in zip(coverage.glyphs, records):
            if g in tamil:
                _scale_x(rec, k, seen)

    kind = type(st).__name__
    if kind == "SinglePos":
        if st.Format == 1:
            if all(g in tamil for g in st.Coverage.glyphs):
                _scale_x(st.Value, k, seen)
        else:
            pick(st.Coverage, st.Value)
    elif kind == "PairPos" and st.Format == 1:
        for g, pairs in zip(st.Coverage.glyphs, st.PairSet):
            for rec in pairs.PairValueRecord:      # a pair is Tamil if either letter is
                if g in tamil or rec.SecondGlyph in tamil:
                    _scale_x(rec, k, seen)
    elif kind == "PairPos":
        def all_tamil(glyphs):
            return bool(glyphs) and all(g in tamil for g in glyphs)
        first = [all_tamil([g for g in st.Coverage.glyphs if st.ClassDef1.classDefs.get(g, 0) == c])
                 for c in range(st.Class1Count)]
        second = [c > 0 and all_tamil([g for g, v in st.ClassDef2.classDefs.items() if v == c])
                  for c in range(st.Class2Count)]
        for c1, row in enumerate(st.Class1Record):
            for c2, rec in enumerate(row.Class2Record):
                if first[c1] or second[c2]:
                    _scale_x(rec, k, seen)
    elif kind == "CursivePos":
        pick(st.Coverage, st.EntryExitRecord)
    elif kind == "MarkBasePos":
        pick(st.MarkCoverage, st.MarkArray.MarkRecord)
        pick(st.BaseCoverage, st.BaseArray.BaseRecord)
    elif kind == "MarkLigPos":
        pick(st.MarkCoverage, st.MarkArray.MarkRecord)
        pick(st.LigatureCoverage, st.LigatureArray.LigatureAttach)
    elif kind == "MarkMarkPos":
        pick(st.Mark1Coverage, st.Mark1Array.MarkRecord)
        pick(st.Mark2Coverage, st.Mark2Array.Mark2Record)


class _Segments(BasePen):
    """Collect a glyph as contours of (start, control or None, end) segments."""

    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([])
        self.start = p

    def _lineTo(self, p):
        p0 = self._getCurrentPoint()
        if p0 != p:
            self.contours[-1].append((p0, None, p))

    def _qCurveToOne(self, c, p):
        self.contours[-1].append((self._getCurrentPoint(), c, p))

    def _closePath(self):
        p0 = self._getCurrentPoint()
        if p0 != self.start:
            self.contours[-1].append((p0, None, self.start))


def _segments(tt, g):
    pen = _Segments(tt.getGlyphSet())
    tt["glyf"][g].draw(pen, tt["glyf"])
    return [c for c in pen.contours if c]


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _nib_path(contours, v):
    """The outline swept when a flat nib v is dragged along the shape (its Minkowski sum
    with a line segment).  Each piece of outline moves by +v/2 or -v/2, whichever side its
    outward normal faces; skia then removes the loops this leaves in concave places."""
    path = pathops.Path()
    pen = path.getPen()
    h = (v[0] / 2, v[1] / 2)
    for segs in contours:
        pieces = []
        for p0, c, p1 in segs:
            if c is None:
                pieces.append((p0, None, p1))
                continue
            a = _cross((c[0] - p0[0], c[1] - p0[1]), v)
            b = _cross((p1[0] - c[0], p1[1] - c[1]), v)
            if a * b < 0:               # the curve passes the nib's direction: split it there
                t = a / (a - b)
                q0, q1 = _lerp(p0, c, t), _lerp(c, p1, t)
                m = _lerp(q0, q1, t)
                pieces += [(p0, q0, m), (m, q1, p1)]
            else:
                pieces.append((p0, c, p1))
        first = True
        for p0, c, p1 in pieces:
            side = _cross((p1[0] - p0[0], p1[1] - p0[1]), v)
            if c is not None and abs(side) < 1e-9:
                side = _cross((c[0] - p0[0], c[1] - p0[1]), v)
            o = h if side > 0 else (-h[0], -h[1])
            a, e = (p0[0] + o[0], p0[1] + o[1]), (p1[0] + o[0], p1[1] + o[1])
            if first:
                pen.moveTo(a)
                first = False
            else:
                pen.lineTo(a)
            if c is None:
                pen.lineTo(e)
            else:
                pen.qCurveTo((c[0] + o[0], c[1] + o[1]), e)
        if not first:
            pen.closePath()
    path.simplify(fix_winding=True, keep_starting_points=False)
    return path


def _put(tt, g, path, dx=0, dy=0):
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(TransformPen(pen, (1, 0, 0, 1, dx, dy)), 0.4))
    new = pen.glyph()
    new.recalcBounds(tt["glyf"])
    tt["glyf"][g] = new
    tt["hmtx"][g] = (tt["hmtx"][g][0], getattr(new, "xMin", 0))


def pen_strokes(tt, target, length, angle):
    """Thicken every glyph with a flat nib and take the advances of the target weight."""
    v = (length * math.cos(math.radians(angle)), length * math.sin(math.radians(angle)))
    glyf, hmtx, thmtx = tt["glyf"], tt["hmtx"], target["hmtx"]
    simple = [g for g in tt.getGlyphOrder() if not glyf[g].isComposite() and glyf[g].numberOfContours > 0]
    grow = [thmtx[g][0] - hmtx[g][0] for g in simple if hmtx[g][0]]
    dx, dy = round(sum(grow) / len(grow) / 2), round(v[1] / 2)   # keeps letters centred and on the baseline
    for g in simple:
        _put(tt, g, _nib_path(_segments(tt, g), v), dx, dy)
    for g in tt.getGlyphOrder():
        if hmtx[g][0]:
            hmtx[g] = (thmtx[g][0], hmtx[g][1])
        if glyf[g].isComposite():
            glyf[g].recalcBounds(glyf)
            hmtx[g] = (hmtx[g][0], glyf[g].xMin)


def _flatten(segs, step=5.0):
    pts = []
    for p0, c, p1 in segs:
        if c is None:
            n = max(1, int(math.dist(p0, p1) / step))
            pts += [_lerp(p0, p1, i / n) for i in range(n)]
        else:
            n = max(2, int((math.dist(p0, c) + math.dist(c, p1)) / step))
            for i in range(n):
                t = i / n
                pts.append(_lerp(_lerp(p0, c, t), _lerp(c, p1, t), t))
    return pts


def _stroke_ends(pts, stem):
    """Find free stroke ends that curl: (end midpoint, outward direction, width, inner side)."""
    n = len(pts)
    if n < 12:
        return []
    ang = [math.atan2(pts[(i + 1) % n][1] - pts[i][1], pts[(i + 1) % n][0] - pts[i][0]) for i in range(n)]
    seg = [math.dist(pts[i], pts[(i + 1) % n]) for i in range(n)]
    turn = [(ang[i] - ang[i - 1] + math.pi) % (2 * math.pi) - math.pi for i in range(n)]   # at point i
    found = []
    for i in range(n):                 # ink is on the right, so a stroke end turns clockwise by about 180
        total, arc, j = 0.0, 0.0, i
        while arc < 1.9 * stem and j - i < n - 2:
            j += 1
            arc += seg[(j - 1) % n]
            total += turn[j % n]
            if total > math.radians(25):
                break
            if total <= -math.radians(150):
                found.append((arc, i, j))
                break
    ends, used = [], set()
    for arc, i, j in sorted(found):
        span = set(k % n for k in range(i, j + 1))
        if span & used:
            continue
        used |= span
        a, b = pts[i], pts[j % n]
        w = math.dist(a, b)
        if not 12 <= w <= 1.25 * stem:
            continue

        def side(start, direction):    # turning along one side of the stroke, walking away from the end
            tot, dist, k = 0.0, 0.0, start
            while dist < 2.0 * stem:
                t = turn[k % n]
                if abs(t) > math.radians(35):
                    break
                tot += t
                k += direction
                dist += seg[(k if direction > 0 else k) % n]
            return tot, dist
        t1, d1 = side(i, -1)
        t2, d2 = side(j, +1)
        curl = (t1 - t2) / 2           # turning of the stroke as it runs to its end
        if abs(curl) < math.radians(42) or t1 * t2 > 0 or min(abs(t1), abs(t2)) < math.radians(12):
            continue
        k = max(2, int(0.2 * stem / 5))
        pa, pb = pts[(i - k) % n], pts[(j + k) % n]
        da = (a[0] - pa[0], a[1] - pa[1])
        db = (b[0] - pb[0], b[1] - pb[1])
        la, lb = math.hypot(*da) or 1, math.hypot(*db) or 1
        d = (da[0] / la + db[0] / lb, da[1] / la + db[1] / lb)
        ld = math.hypot(*d) or 1
        d = (d[0] / ld, d[1] / ld)
        inner = (d[1], -d[0]) if curl < 0 else (-d[1], d[0])
        ends.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), d, w, inner, span))
    return ends


def round_endings(tt, radius, stem):
    """Put a ball on the Tamil stroke ends that curl (see BALL)."""
    if not radius:
        return 0
    glyf, count = tt["glyf"], 0
    for g in sorted(tamil_glyphs(tt)):
        if glyf[g].isComposite() or glyf[g].numberOfContours <= 0:
            continue
        contours = [_flatten(c) for c in _segments(tt, g)]
        areas = [sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) for p in contours]
        if max(areas, key=abs) > 0:     # make the outer contours clockwise, ink on the right
            contours = [p[::-1] for p in contours]
        balls = []
        for ci, pts in enumerate(contours):
            for mid, d, w, inner, span in _stroke_ends(pts, stem):
                r = max(radius, 0.72 * w)
                for _ in range(2):
                    cx = mid[0] - d[0] * 0.2 * r + inner[0] * max(0.0, r - w / 2) * 0.9
                    cy = mid[1] - d[1] * 0.2 * r + inner[1] * max(0.0, r - w / 2) * 0.9
                    near = set(k % len(pts) for k in range(min(span) - int(3.2 * r / 5), max(span) + int(3.2 * r / 5)))
                    if max(span) - min(span) > len(pts) / 2:      # the end wraps round the contour start
                        near = set(range(len(pts)))
                    gap = min([math.dist((cx, cy), p) for cj, other in enumerate(contours)
                               for k, p in enumerate(other) if cj != ci or k not in near] or [1e9])
                    if gap >= r + 14:
                        break
                    r = gap - 14
                if r >= max(0.62 * w, 0.6 * radius):
                    balls.append((cx, cy, r))
        if not balls:
            continue
        path = pathops.Path()
        glyf[g].draw(path.getPen(), glyf)
        for cx, cy, r in balls:
            ball, k = pathops.Path(), 0.5523 * r
            bp = ball.getPen()
            bp.moveTo((cx + r, cy))
            bp.curveTo((cx + r, cy - k), (cx + k, cy - r), (cx, cy - r))
            bp.curveTo((cx - k, cy - r), (cx - r, cy - k), (cx - r, cy))
            bp.curveTo((cx - r, cy + k), (cx - k, cy + r), (cx, cy + r))
            bp.curveTo((cx + k, cy + r), (cx + r, cy + k), (cx + r, cy))
            bp.closePath()
            path = pathops.op(path, ball, pathops.PathOp.UNION, fix_winding=True)
        _put(tt, g, path)
        count += len(balls)
    return count


def reshape_tamil(tt, k):
    """Widen the Tamil glyphs and tighten their spacing (see SETTINGS)."""
    tamil = tamil_glyphs(tt)
    glyf, hmtx = tt["glyf"], tt["hmtx"]
    marks = {g for g, c in tt["GDEF"].table.GlyphClassDef.classDefs.items() if c == 3}
    if k != 1.0:
        for g in tamil:
            gl = glyf[g]
            if gl.isComposite():
                for comp in gl.components:
                    comp.x = round(comp.x * k)
            elif gl.numberOfContours > 0:
                gl.coordinates.scale((k, 1))
                gl.coordinates.toInt()
        for g in tamil:
            glyf[g].recalcBounds(glyf)
            hmtx[g] = (round(hmtx[g][0] * k), getattr(glyf[g], "xMin", 0) if glyf[g].numberOfContours else 0)
        seen = set()
        for lookup in tt["GPOS"].table.LookupList.Lookup:
            for st in lookup.SubTable:
                _scale_gpos(getattr(st, "ExtSubTable", st), tamil, k, seen)
    if TAMIL_TRACKING:
        for g in tamil:
            adv, lsb = hmtx[g]
            if adv and g not in marks:
                hmtx[g] = (adv + TAMIL_TRACKING, lsb)


def retune_spacing(tt):
    hmtx = tt["hmtx"]
    marks = set()
    if "GDEF" in tt and tt["GDEF"].table.GlyphClassDef:
        marks = {g for g, c in tt["GDEF"].table.GlyphClassDef.classDefs.items() if c == 3}
    if TRACKING:                       # added after each letter, as layout programs do
        for g in tt.getGlyphOrder():
            adv, lsb = hmtx[g]
            if adv and g not in marks:
                hmtx[g] = (adv + TRACKING, lsb)
    if WORD_SPACE:
        for cp in (0x20, 0xA0):
            g = tt.getBestCmap().get(cp)
            if g:
                hmtx[g] = (WORD_SPACE, 0)


def set_line_metrics(tt, path_bytes):
    lo, hi = text_extent(path_bytes, tt)
    flo, fhi = full_extent(tt)
    asc, desc = ASCENDER, DESCENDER
    if hi > asc or lo < desc:
        raise SystemExit("Tamil text reaches %d..%d, outside the line box %d..%d" % (lo, hi, desc, asc))
    os2, hhea = tt["OS/2"], tt["hhea"]
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, desc, 0
    hhea.ascent, hhea.descent, hhea.lineGap = asc, desc, 0
    # the Win values only set the clipping box; they must hold every glyph
    os2.usWinAscent, os2.usWinDescent = max(asc, math.ceil(fhi)), max(-desc, math.ceil(-flo))
    return math.floor(lo), math.ceil(hi)


def to_otf(ttf_path, otf_path, ps):
    tt = TTFont(ttf_path)
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    cs = {}
    for g in order:
        pen = T2CharStringPen(tt["hmtx"][g][0], gs)
        gs[g].draw(Qu2CuPen(pen, 0.5, all_cubic=True))
        cs[g] = pen.getCharString()
    for tag in ("glyf", "loca", "prep", "gasp", "cvt ", "fpgm", "vhea", "vmtx"):
        if tag in tt:
            del tt[tag]
    fb = FontBuilder(font=tt)
    fb.isTTF = False
    tt.sfntVersion = "OTTO"
    full = tt["name"].getDebugName(4)
    fb.setupCFF(ps, {"FullName": full, "FamilyName": FAMILY,
                     "Weight": "Bold" if tt["OS/2"].usWeightClass > 500 else "Regular",
                     "ItalicAngle": tt["post"].italicAngle,
                     # CFF measures to the middle of the underline, post to its top
                     "UnderlinePosition": tt["post"].underlinePosition - tt["post"].underlineThickness // 2,
                     "UnderlineThickness": tt["post"].underlineThickness,
                     "Notice": tt["name"].getDebugName(0)}, cs, {})
    maxp = newTable("maxp")
    maxp.tableVersion = 0x00005000
    maxp.numGlyphs = len(order)
    tt["maxp"] = maxp
    tt["post"].formatType = 3.0
    tt.save(otf_path)


def make(job):
    family, style = job
    use_family(family)
    src, bold, italic = STYLES[style]
    weight = BOLD_WEIGHT if bold else REGULAR_WEIGHT
    vf = TTFont(os.path.join(UP, src))
    kind = "bold" if bold else "regular"
    if PEN:
        target = instancer.instantiateVariableFont(vf, {"wght": weight, "wdth": WIDTH})
        vf = TTFont(os.path.join(UP, src))
        tt = instancer.instantiateVariableFont(vf, {"wght": PEN[kind]["base"], "wdth": WIDTH},
                                               overlap=instancer.OverlapMode.REMOVE)
        pen_strokes(tt, target, PEN[kind]["length"], PEN[kind]["angle"])
    else:
        tt = instancer.instantiateVariableFont(vf, {"wght": weight, "wdth": WIDTH},
                                               overlap=instancer.OverlapMode.REMOVE)
    round_endings(tt, BALL[kind]["radius"], BALL[kind]["stem"])
    for tag in ("STAT", "avar", "MVAR"):
        if tag in tt:
            del tt[tag]
    ps = set_names(tt, style, bold, italic)
    reshape_tamil(tt, TAMIL_STRETCH_BOLD if bold else TAMIL_STRETCH)
    retune_spacing(tt)
    out = {}
    for sub in ("ttf", "otf", "webfonts"):
        os.makedirs(os.path.join(ROOT, "fonts", sub), exist_ok=True)
    ttf = os.path.join(ROOT, "fonts", "ttf", ps + ".ttf")
    tt.save(ttf)
    with open(ttf, "rb") as f:
        data = f.read()
    tt = TTFont(ttf)
    asc, desc = set_line_metrics(tt, data)   # returns (lowest, highest) ink
    tt.save(ttf)
    otf = os.path.join(ROOT, "fonts", "otf", ps + ".otf")
    to_otf(ttf, otf, ps)
    w = TTFont(ttf)
    w.flavor = "woff2"
    woff = os.path.join(ROOT, "fonts", "webfonts", ps + ".woff2")
    w.save(woff)
    return "%s %s" % (family, style), asc, desc, [ttf, otf, woff]  # asc, desc here are the measured ink limits


def main():
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(make, [(f, st) for f in FAMILIES for st in STYLES]))
    for style, asc, desc, paths in results:
        print("%-26s Tamil text ink %d..%d inside line box %d..%d" % (style, asc, desc, DESCENDER, ASCENDER))
        for p in paths:
            print("   %-40s %6.1f kB" % (os.path.relpath(p, ROOT), os.path.getsize(p) / 1024))
    print("%.1f s" % (time.time() - t0))


if __name__ == "__main__":
    sys.exit(main())
