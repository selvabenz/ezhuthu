"""OpenType layout for Ezhuthu, generated as feature-file text."""
from collections import defaultdict

import tamil as tm

U = tm.U


def build_fea(order, cats, anchors, kerning=()):
    """order: glyph names; cats: name -> category; anchors: name -> {anchor: (x, y)}."""
    have = set(order)
    marks = [n for n in order if cats.get(n) == "mark"]
    bases = [n for n in order if cats.get(n) != "mark" and n != ".notdef"]
    out = ["languagesystem DFLT dflt;", "languagesystem tml2 dflt;", "languagesystem taml dflt;",
           "languagesystem latn dflt;", ""]
    out += ["@BASES = [%s];" % " ".join(bases), "@MARKS = [%s];" % " ".join(marks), ""]

    akhn, psts = [], []
    for name, parts in tm.LIGS.items():
        if name not in have:
            continue
        (akhn if U(tm.PULLI) in parts else psts).append("  sub %s by %s;" % (" ".join(parts), name))
    # ஶ்ரீ is written with the same ligature as ஸ்ரீ
    akhn.append("  sub %s %s %s %s by %s;" % (U(0x0BB6), U(tm.PULLI), U(0x0BB0), U(tm.II), tm.SHRI))
    out += ["feature akhn {"] + akhn + ["} akhn;", ""]
    out += ["feature psts {"] + psts + ["} psts;", ""]

    # pulli above every base
    groups = defaultdict(list)
    for n in bases:
        if "top" in anchors.get(n, {}):
            groups[anchors[n]["top"]].append(n)
    mx, my = anchors[U(tm.PULLI)]["_top"]
    out.append("markClass %s <anchor %d %d> @TOP;" % (U(tm.PULLI), mx, my))
    out.append("feature abvm {")
    for (x, y), names in sorted(groups.items()):
        out.append("  pos base [%s] <anchor %d %d> mark @TOP;" % (" ".join(names), x, y))
    out += ["} abvm;", ""]

    if kerning:
        out.append("feature kern {")
        for a, b, v in kerning:
            a = [g for g in a if g in have]
            b = [g for g in b if g in have]
            if a and b:
                out.append("  pos [%s] [%s] %d;" % (" ".join(a), " ".join(b), v))
        out += ["} kern;", ""]

    out += ["table GDEF {", "  GlyphClassDef @BASES, , @MARKS, ;", "} GDEF;", ""]
    return "\n".join(out)
