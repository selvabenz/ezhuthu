#!/usr/bin/env python
"""Render proof images from the built fonts with HarfBuzz shaping.

    python tools/proof.py grid  FONT OUT.png "text with spaces"  [size] [cols]
    python tools/proof.py lines FONT OUT.png TEXTFILE            [size] [width]
"""
import sys

import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw

SS = 3


class Face:
    def __init__(self, path):
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.cache = {}

    def contours(self, gid):
        if gid in self.cache:
            return self.cache[gid]
        pen = DecomposingRecordingPen(self.gs)
        self.gs[self.order[gid]].draw(pen)
        cs = []
        for op, a in pen.value:
            if op == "moveTo":
                cs.append([a[0]])
            elif op == "lineTo":
                cs[-1].append(a[0])
            elif op == "qCurveTo":
                pts, p0 = list(a), cs[-1][-1]
                for i in range(len(pts) - 1):
                    c = pts[i]
                    e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                    for k in range(1, 17):
                        t = k / 16
                        u = 1 - t
                        cs[-1].append((u * u * p0[0] + 2 * u * t * c[0] + t * t * e[0],
                                       u * u * p0[1] + 2 * u * t * c[1] + t * t * e[1]))
                    p0 = e
            elif op == "curveTo":
                p0 = cs[-1][-1]
                b, c, d = a
                for k in range(1, 11):
                    t = k / 10
                    u = 1 - t
                    cs[-1].append(tuple(u ** 3 * p0[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i]
                                        for i in (0, 1)))
        self.cache[gid] = cs
        return cs

    def shape(self, text, feats=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, feats or {})
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def draw(self, canvas, text, x, y, size, feats=None):
        """canvas is a supersampled 'L' image; x, y in canvas pixels. Returns end x."""
        k = size * SS / self.upm
        for info, pos in self.shape(text, feats):
            cs = [c for c in self.contours(info.codepoint) if len(c) > 2]
            if cs:
                xs = [p[0] for c in cs for p in c]
                ys = [p[1] for c in cs for p in c]
                ox, oy = x + (min(xs) + pos.x_offset) * k - 2, y - (max(ys) + pos.y_offset) * k - 2
                w, h = int((max(xs) - min(xs)) * k) + 5, int((max(ys) - min(ys)) * k) + 5
                tile = Image.new("1", (w, h), 0)
                for c in cs:
                    m = Image.new("1", (w, h), 0)
                    ImageDraw.Draw(m).polygon([(x + (p[0] + pos.x_offset) * k - ox, y - (p[1] + pos.y_offset) * k - oy)
                                               for p in c], fill=1)
                    tile = ImageChops.logical_xor(tile, m)
                canvas.paste(0, (int(ox), int(oy)), tile)
            x += pos.x_advance * k
        return x

    def width(self, text, size):
        return sum(p.x_advance for _, p in self.shape(text)) * size / self.upm


def grid(font, out, items, size=110, cols=8, cw=None, ch=None, guides=(0, 580)):
    f = Face(font)
    cw = cw or int(size * 2.1)
    ch = ch or int(size * 1.75)
    rows = -(-len(items) // cols)
    im = Image.new("L", (cols * cw * SS, rows * ch * SS), 255)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(items):
        x = (i % cols) * cw * SS + 18 * SS
        y = (i // cols) * ch * SS + int(ch * SS * 0.66)
        for gy in guides:
            yy = y - gy * size * SS / f.upm
            d.line([(x - 12 * SS, yy), (x + cw * SS - 30 * SS, yy)], fill=205)
        f.draw(im, t, x, y, size)
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(out)


def lines(font, out, texts, size=30, width=1500, leading=1.5):
    f = Face(font)
    rows = []
    for para in texts:
        words, cur = para.split(" "), ""
        for w in words:
            trial = (cur + " " + w).strip()
            if f.width(trial, size) > width - 60 and cur:
                rows.append(cur)
                cur = w
            else:
                cur = trial
        rows.append(cur)
    lh = int(size * leading)
    im = Image.new("L", (width * SS, (len(rows) * lh + 40) * SS), 255)
    for i, r in enumerate(rows):
        f.draw(im, r, 30 * SS, (30 + i * lh + size) * SS, size)
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(out)


if __name__ == "__main__":
    mode, font, out, arg = sys.argv[1:5]
    rest = [int(a) for a in sys.argv[5:]]
    if mode == "grid":
        grid(font, out, arg.split(), *rest)
    else:
        lines(font, out, [l for l in open(arg, encoding="utf-8").read().split("\n") if l.strip()], *rest)
