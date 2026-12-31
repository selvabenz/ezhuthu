#!/usr/bin/env python
"""Checks on the built Ezhuthu fonts: coverage, shaping, metrics, naming, licence.

    python tests/test_fonts.py
"""
import glob
import io
import os
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build  # noqa: E402

NATIVE = "கஙசஞடணதநபமயரலவழளறன"
SAMPLE = open(os.path.join(ROOT, "proofs", "sample.txt"), encoding="utf-8").read()


def shape(font, order, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [order[i.codepoint] for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def positions(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def check_positions(font, order, family, style):
    """Tamil spacing, kerning and mark placement must be upstream's, widened by the family's stretch."""
    conf = build.FAMILIES[family]
    src, bold, _ = build.STYLES[style]
    k = conf["stretch_bold"] if bold else conf["stretch"]
    up = instancer.instantiateVariableFont(
        TTFont(os.path.join(build.UP, src)),
        {"wght": conf["bold"] if bold else build.REGULAR_WEIGHT, "wdth": conf["width"]})
    data = io.BytesIO()
    up.save(data)
    ref = hb.Font(hb.Face(data.getvalue()))
    cons, vowels = build.CONSONANTS, "அஆஇஈஉஊஎஏஐஒஓஔ"
    texts = [c + s for c in cons for s in build.SIGNS] + [a + b for a in cons for b in cons] + \
        [c + m for c in cons + vowels for m in "்ஂ"] + [a + s + b for a in "கடதபயரலவ" for s in "ாிீைெ" for b in cons]
    errs = []
    for text in texts:
        got, want = positions(font, text), positions(ref, text)
        if [g[0] for g in got] != [w[0] for w in want]:
            errs.append("%s shapes to different glyphs than upstream" % text)
            continue
        off = max(max(abs(g[1] - w[1] * k), abs(g[2] - w[2] * k), abs(g[3] - w[3])) for g, w in zip(got, want))
        if off > 1.5 + abs(build.TAMIL_TRACKING) + abs(build.TRACKING):
            errs.append("%s is positioned %.0f units away from upstream" % (text, off))
    if len(errs) > 5:
        errs = errs[:5] + ["... and %d more position errors" % (len(errs) - 5)]
    return errs


def check(path, ref):
    errs = []
    tt = TTFont(path)
    order, cmap = tt.getGlyphOrder(), tt.getBestCmap()
    with open(path, "rb") as f:
        data = f.read()
    font = hb.Font(hb.Face(data))

    def expect(cond, msg):
        if not cond:
            errs.append(msg)

    need = (list(range(0x20, 0x7F)) + [0x0B83] + [ord(c) for c in build.CONSONANTS + "அஆஇஈஉஊஎஏஐஒஓஔ"] +
            list(range(0x0BBE, 0x0BC3)) + [0x0BC6, 0x0BC7, 0x0BC8, 0x0BCA, 0x0BCB, 0x0BCC, 0x0BCD, 0x0BD7] +
            list(range(0x0BE6, 0x0BF3)) + [0x2018, 0x2019, 0x201C, 0x201D, 0x2013, 0x2014, 0x2026, 0x20B9, 0xA0])
    for cp in need:
        expect(cp in cmap, "missing U+%04X" % cp)

    for c in NATIVE:                      # every native consonant fuses with u and uu
        for v in "ுூ":
            names, _ = shape(font, order, c + v)
            expect(len(names) == 1, "%s%s is not one fused glyph: %s" % (c, v, names))
    for text, count in {"டி": 1, "டீ": 1, "க்ஷ": 1, "ஸ்ரீ": 1, "கொ": 3, "கோ": 3, "கௌ": 3, "கை": 2}.items():
        names, _ = shape(font, order, text)
        expect(len(names) == count, "%s -> %s" % (text, names))
    names, _ = shape(font, order, "கெ")
    expect(names[-1] == cmap[ord("க")], "vowel sign e is not placed before its consonant")
    total = {}
    for line in SAMPLE.splitlines():
        names, advs = shape(font, order, line)
        expect(".notdef" not in names, "missing glyphs in: %s" % line[:30])
        total[line] = sum(advs)

    with open(path, "rb") as f:
        lo, hi = build.text_extent(f.read(), tt)
    hhea, os2 = tt["hhea"], tt["OS/2"]
    expect((hhea.ascent, hhea.descent, hhea.lineGap) == (build.ASCENDER, build.DESCENDER, 0), "hhea line box")
    expect((os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (build.ASCENDER, build.DESCENDER, 0),
           "typo line box")
    expect(os2.fsSelection & 0x80, "USE_TYPO_METRICS not set")
    expect(lo >= hhea.descent and hi <= hhea.ascent, "Tamil ink %d..%d outside the line box" % (lo, hi))
    flo, fhi = build.full_extent(tt)
    expect(os2.usWinAscent >= fhi and os2.usWinDescent >= -flo, "Win box clips some glyph")

    name = tt["name"]
    style = name.getDebugName(2)
    family = name.getDebugName(1)
    expect(family in build.FAMILIES, "family name %r" % family)
    expect(os.path.basename(path).startswith(family.replace(" ", "") + "-"), "file name does not match family")
    expect(os.path.basename(path).split("-")[1].split(".")[0] == style.replace(" ", ""), "style name %r" % style)
    expect(bool(os2.fsSelection & 0x01) == ("Italic" in style), "italic bit")
    expect(bool(os2.fsSelection & 0x20) == ("Bold" in style), "bold bit")
    expect(os2.fsType == 0, "embedding must be unrestricted")
    everything = " ".join(str(r) for r in name.names if r.nameID != 0 and r.nameID != 10 and r.nameID != 5)
    expect("Noto" not in everything, "upstream name still used outside the credit lines")
    expect("Noto Project Authors" in name.getDebugName(0), "upstream copyright missing")
    expect("Open Font License" in (name.getDebugName(13) or ""), "licence text missing")
    expect("fvar" not in tt and "gvar" not in tt, "still a variable font")

    expect(tt["post"].italicAngle != 0 if "Italic" in style else tt["post"].italicAngle == 0, "italic angle")
    if "CFF " in tt:
        expect(tt["CFF "].cff.topDictIndex[0].ItalicAngle == tt["post"].italicAngle, "CFF italic angle")
    else:
        errs.extend(check_positions(font, order, family, style))

    key = (family, style)
    if key in ref:                      # OTF and TTF of one style must set text identically
        expect(ref[key] == total, "advances differ between formats")
    ref[key] = total
    return errs


def main():
    paths = sorted(glob.glob(os.path.join(ROOT, "fonts", "ttf", "*.ttf")) +
                   glob.glob(os.path.join(ROOT, "fonts", "otf", "*.otf")))
    if len(paths) != 16:
        print("expected 16 fonts, found %d" % len(paths))
        return 1
    version = "Version %s;" % build.VERSION
    for p in paths + glob.glob(os.path.join(ROOT, "fonts", "webfonts", "*.woff2")):
        if not TTFont(p)["name"].getDebugName(5).startswith(version):
            print("%s is not %s: run build.py" % (os.path.relpath(p, ROOT), version))
            return 1
    if len(glob.glob(os.path.join(ROOT, "fonts", "webfonts", "*.woff2"))) != 8:
        print("expected 8 web fonts")
        return 1
    bad, ref = 0, {}
    for p in paths:
        errs = check(p, ref)
        print("%-4s %s" % ("FAIL" if errs else "ok", os.path.relpath(p, ROOT)))
        for e in errs:
            print("       " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
