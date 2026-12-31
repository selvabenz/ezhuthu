#!/usr/bin/env python
"""Checks on the built Ezhuthu fonts: coverage, shaping, metrics and naming.

    python tests/test_fonts.py
"""
import glob
import os
import sys

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = lambda cp: "uni%04X" % cp  # noqa: E731

TAMIL = ([0x0B83] + list(range(0x0B85, 0x0B8B)) + [0x0B8E, 0x0B8F, 0x0B90, 0x0B92, 0x0B93, 0x0B94,
         0x0B95, 0x0B99, 0x0B9A, 0x0B9C, 0x0B9E, 0x0B9F, 0x0BA3, 0x0BA4, 0x0BA8, 0x0BA9, 0x0BAA, 0x0BAE,
         0x0BAF, 0x0BB0, 0x0BB1, 0x0BB2, 0x0BB3, 0x0BB4, 0x0BB5, 0x0BB6, 0x0BB7, 0x0BB8, 0x0BB9,
         0x0BBE, 0x0BBF, 0x0BC0, 0x0BC1, 0x0BC2, 0x0BC6, 0x0BC7, 0x0BC8, 0x0BCA, 0x0BCB, 0x0BCC, 0x0BCD, 0x0BD7])
ASCII = [c for c in range(0x20, 0x7F) if chr(c) not in "#$@^`{}~"]
NATIVE = [0x0B95, 0x0B99, 0x0B9A, 0x0B9E, 0x0B9F, 0x0BA3, 0x0BA4, 0x0BA8, 0x0BAA, 0x0BAE, 0x0BAF, 0x0BB0,
          0x0BB2, 0x0BB5, 0x0BB4, 0x0BB3, 0x0BB1, 0x0BA9]
SAMPLE = open(os.path.join(ROOT, "proofs", "sample.txt"), encoding="utf-8").read()


def shape(font, order, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [order[i.codepoint] for i in buf.glyph_infos], buf.glyph_positions


def check(path):
    errs = []
    tt = TTFont(path)
    order = tt.getGlyphOrder()
    cmap = tt.getBestCmap()
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def expect(cond, msg):
        if not cond:
            errs.append(msg)

    for cp in TAMIL + ASCII + [0x2018, 0x2019, 0x201C, 0x201D, 0x2013, 0x2014, 0x2026, 0x00A0, 0x200C, 0x200D]:
        expect(cp in cmap, "missing U+%04X" % cp)

    # every native consonant fuses with u and uu
    for c in NATIVE:
        for v in (0x0BC1, 0x0BC2):
            names, _ = shape(font, order, chr(c) + chr(v))
            expect(names == ["%s_%s" % (U(c), U(v))], "%s%s -> %s" % (chr(c), chr(v), names))
    cases = {"டி": ["uni0B9F_uni0BBF"], "டீ": ["uni0B9F_uni0BC0"], "க்ஷ": ["uni0B95_uni0BCD_uni0BB7"],
             "ஸ்ரீ": ["uni0BB8_uni0BCD_uni0BB0_uni0BC0"], "ஶ்ரீ": ["uni0BB8_uni0BCD_uni0BB0_uni0BC0"],
             "கொ": [U(0x0BC6), U(0x0B95), U(0x0BBE)], "கோ": [U(0x0BC7), U(0x0B95), U(0x0BBE)],
             "கௌ": [U(0x0BC6), U(0x0B95), U(0x0BD7)], "கை": [U(0x0BC8), U(0x0B95)],
             "கி": [U(0x0B95), U(0x0BBF)], "ஜு": [U(0x0B9C), U(0x0BC1)]}
    for text, want in cases.items():
        names, _ = shape(font, order, text)
        expect(names == want, "%s -> %s" % (text, names))
    # pulli: no advance, lifted onto its base
    for base in "கணஙழஹ":
        names, pos = shape(font, order, base + "்")
        expect(names == [U(ord(base)), U(0x0BCD)], "%s் -> %s" % (base, names))
        expect(pos[1].x_advance == 0 and pos[1].x_offset < 0, "pulli not positioned on %s" % base)
    for line in SAMPLE.splitlines():
        names, _ = shape(font, order, line)
        expect(".notdef" not in names, "sample text has missing glyphs: %s" % line[:30])

    # ink stays inside the line box; figures share one width
    gs = tt.getGlyphSet()
    lo, hi = 0, 0
    for n in order:
        bp = BoundsPen(gs)
        gs[n].draw(bp)
        if bp.bounds:
            lo, hi = min(lo, bp.bounds[1]), max(hi, bp.bounds[3])
    hhea, os2 = tt["hhea"], tt["OS/2"]
    expect(hi <= hhea.ascent and lo >= hhea.descent, "ink %d..%d outside %d..%d" % (lo, hi, hhea.descent, hhea.ascent))
    expect((os2.sTypoAscender, os2.sTypoDescender, os2.usWinAscent, -os2.usWinDescent)
           == (hhea.ascent, hhea.descent, hhea.ascent, hhea.descent), "vertical metrics disagree")
    widths = {tt["hmtx"][n][0] for n in ("zero one two three four five six seven eight nine".split())}
    expect(len(widths) == 1, "figures are not tabular: %s" % widths)

    name = tt["name"]
    style = name.getDebugName(2)
    expect(name.getDebugName(1) == "Ezhuthu", "family name")
    expect(style.replace(" ", "") in os.path.basename(path), "style name %r" % style)
    expect(bool(os2.fsSelection & 0x01) == ("Italic" in style), "italic bit")
    expect(bool(os2.fsSelection & 0x20) == ("Bold" in style), "bold bit")
    expect(os2.fsType == 0, "embedding must be unrestricted")
    return errs


def main():
    paths = sorted(glob.glob(os.path.join(ROOT, "fonts", "ttf", "*.ttf")) +
                   glob.glob(os.path.join(ROOT, "fonts", "otf", "*.otf")))
    if len(paths) != 8:
        print("expected 8 fonts, found %d" % len(paths))
        return 1
    bad = 0
    for p in paths:
        errs = check(p)
        print("%-4s %s" % ("FAIL" if errs else "ok", os.path.relpath(p, ROOT)))
        for e in errs:
            print("       " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
