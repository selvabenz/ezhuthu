#!/usr/bin/env python
"""Build the Ezhuthu fonts.

    python build.py                 # all four styles: TTF, OTF and WOFF2
    python build.py Regular --ttf   # one style, TTF only (quick, for design work)
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "sources", "ezhuthu"))

from fontTools.fontBuilder import FontBuilder  # noqa: E402
from fontTools.pens.cu2quPen import Cu2QuPen  # noqa: E402
from fontTools.pens.roundingPen import RoundingPen  # noqa: E402
from fontTools.pens.t2CharStringPen import T2CharStringPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from fontTools.pens.boundsPen import BoundsPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

import engine  # noqa: E402
import features  # noqa: E402
import tamil  # noqa: E402,F401
try:
    import latin  # noqa: E402,F401
except ImportError:
    latin = None

FAMILY = "Ezhuthu"
FAMILY_TA = "எழுத்து"
VERSION = "0.100"
ASCENDER, DESCENDER = 880, -320

STYLES = {
    "Regular": engine.Style("Regular", T=78, t=44, lw=0.84, cw=0.92, weight=400),
    "Italic": engine.Style("Italic", T=76, t=44, sx=0.97, slant=10, lw=0.84, cw=0.92, weight=400, italic=True),
    "Bold": engine.Style("Bold", T=114, t=60, sx=1.05, sb=0.88, lw=0.72, cw=0.78, weight=700),
    "BoldItalic": engine.Style("Bold Italic", T=111, t=60, sx=1.02, sb=0.88, slant=10, lw=0.72, cw=0.78,
                               weight=700, italic=True),
}


def compile_glyphs(st):
    out = {}
    for name in engine.ORDER:
        fn, uni, cat = engine.REG[name]
        try:
            path, adv, anchors = engine.build(fn(st), st)
        except Exception as e:  # make the failing glyph obvious
            raise RuntimeError("glyph %s (%s): %s" % (name, st.name, e)) from e
        out[name] = (path, adv, anchors, uni, cat)
    return out


def notdef_tt():
    pen = TTGlyphPen(None)
    for box in ((60, 0, 440, 660), (110, 50, 390, 610)):
        x0, y0, x1, y1 = box
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if box[0] == 110:
            pts.reverse()
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.glyph()


def notdef_cff():
    pen = T2CharStringPen(500, None)
    for box in ((60, 0, 440, 660), (110, 50, 390, 610)):
        x0, y0, x1, y1 = box
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if box[0] == 110:
            pts.reverse()
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.getCharString()


def make_font(key, fmt):
    st = STYLES[key]
    glyphs = compile_glyphs(st)
    order = [".notdef"] + [n for n in ("space",) if n in glyphs] + [n for n in glyphs if n != "space"]
    cmap = {uni: n for n, (_, _, _, uni, _) in glyphs.items() if uni is not None}
    for extra, src in ((0x00A0, "space"), (0x2011, "hyphen"), (0x00AD, "hyphen")):
        if src in glyphs and extra not in cmap:
            cmap[extra] = src
    ttf = fmt == "ttf"
    fb = FontBuilder(1000, isTTF=ttf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    adv = {".notdef": 500}
    lsb = {".notdef": 60}
    if ttf:
        tt = {".notdef": notdef_tt()}
        for n, (path, a, _, _, _) in glyphs.items():
            pen = TTGlyphPen(None)
            path.draw(Cu2QuPen(RoundingPen(pen), 0.8, reverse_direction=True))
            tt[n] = pen.glyph()
            adv[n] = a
        fb.setupGlyf(tt)
        glyf = fb.font["glyf"]
        for n in tt:
            lsb[n] = getattr(glyf[n], "xMin", 0) if glyf[n].numberOfContours else 0
    else:
        cs = {".notdef": notdef_cff()}
        for n, (path, a, _, _, _) in glyphs.items():
            pen = T2CharStringPen(a, None)
            path.draw(RoundingPen(pen))
            cs[n] = pen.getCharString()
            bp = BoundsPen(None)
            path.draw(bp)
            lsb[n] = round(bp.bounds[0]) if bp.bounds else 0
            adv[n] = a
        ps = "%s-%s" % (FAMILY, st.name.replace(" ", ""))
        fb.setupCFF(ps, {"FullName": "%s %s" % (FAMILY, st.name), "FamilyName": FAMILY,
                         "Weight": "Bold" if st.weight > 500 else "Regular"}, cs,
                    {"BlueValues": [-12, 0, 450, 462, 580, 592, 650, 662], "StdHW": round(st.t),
                     "StdVW": round(st.T)})
    fb.setupHorizontalMetrics({n: (adv[n], lsb[n]) for n in order})
    fb.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER, lineGap=0)

    bold, italic = st.weight > 500, st.italic
    ribbi = {(False, False): "Regular", (False, True): "Italic", (True, False): "Bold",
             (True, True): "Bold Italic"}[(bold, italic)]
    ps = "%s-%s" % (FAMILY, ribbi.replace(" ", ""))
    fb.setupNameTable({
        "copyright": "Copyright 2026 The Ezhuthu Project Authors",
        "familyName": FAMILY, "styleName": ribbi,
        "uniqueFontIdentifier": "%s;EZHU;%s" % (VERSION, ps),
        "fullName": "%s %s" % (FAMILY, ribbi), "psName": ps,
        "version": "Version %s" % VERSION,
        "designer": "The Ezhuthu Project Authors",
        "description": "Ezhuthu (%s) is an original Tamil text typeface for book setting." % FAMILY_TA,
        "sampleText": "எழுத்து அறிவித்தவன் இறைவன் ஆகும்.",
    })
    fb.font["name"].setName(FAMILY_TA, 1, 3, 1, 0x0449)
    sel = (0x01 if italic else 0) | (0x20 if bold else 0) | (0 if (bold or italic) else 0x40) | 0x80
    fb.setupOS2(sTypoAscender=ASCENDER, sTypoDescender=DESCENDER, sTypoLineGap=0,
                usWinAscent=ASCENDER, usWinDescent=-DESCENDER, usWeightClass=st.weight, usWidthClass=5,
                fsType=0, fsSelection=sel, achVendID="EZHU", sxHeight=450, sCapHeight=650,
                ySubscriptXSize=650, ySubscriptYSize=600, ySubscriptYOffset=75,
                ySuperscriptXSize=650, ySuperscriptYSize=600, ySuperscriptYOffset=350,
                yStrikeoutSize=round(st.t), yStrikeoutPosition=250, version=4,
                ulUnicodeRange1=(1 << 0) | (1 << 1) | (1 << 20), ulCodePageRange1=1)
    fb.setupPost(italicAngle=-st.slant, underlinePosition=-150, underlineThickness=round(st.t),
                 keepGlyphNames=True)
    fb.font["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    fb.font["head"].fontRevision = float(VERSION)
    fb.font["hhea"].caretSlopeRise, fb.font["hhea"].caretSlopeRun = (1000, round(1000 * st.k)) if italic else (1, 0)
    if ttf:
        fb.setupDummyDSIG() if False else None
        gasp = __import__("fontTools.ttLib", fromlist=["newTable"]).newTable("gasp")
        gasp.gaspRange = {65535: 0x000F}
        fb.font["gasp"] = gasp
    cats = {n: g[4] for n, g in glyphs.items()}
    anchors = {n: g[2] for n, g in glyphs.items()}
    kerning = latin.kerning(st) if latin else ()
    fea = features.build_fea(order, cats, anchors, kerning)
    if key == "Regular" and ttf:
        with open(os.path.join(ROOT, "sources", "Ezhuthu.fea"), "w", encoding="utf-8", newline="\n") as f:
            f.write(fea)
    fb.addOpenTypeFeatures(fea)
    out = os.path.join(ROOT, "fonts", fmt, "%s.%s" % (ps, fmt))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fb.save(out)
    if ttf:
        w = TTFont(out)
        w.flavor = "woff2"
        wd = os.path.join(ROOT, "fonts", "webfonts")
        os.makedirs(wd, exist_ok=True)
        w.save(os.path.join(wd, ps + ".woff2"))
    return out


def _job(a):
    return make_font(*a)


def main():
    args = sys.argv[1:]
    fmts = ["ttf"] if "--ttf" in args else ["ttf", "otf"]
    keys = [a for a in args if a in STYLES] or list(STYLES)
    jobs = [(k, f) for k in keys for f in fmts]
    t0 = time.time()
    if len(jobs) == 1:
        results = [make_font(*jobs[0])]
    else:
        with ProcessPoolExecutor(max_workers=min(4, len(jobs))) as ex:
            results = list(ex.map(_job, jobs))
    for r in results:
        print("built %-44s %6.1f kB" % (os.path.relpath(r, ROOT), os.path.getsize(r) / 1024))
    print("%.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
