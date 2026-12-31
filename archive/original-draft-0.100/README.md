# Ezhuthu · எழுத்து

An original Unicode Tamil text typeface for setting books, with matching Latin letters, figures and punctuation. Four styles: Regular, Italic, Bold and Bold Italic.

![Ezhuthu Regular](proofs/text-Regular.png)

> **Status: version 0.100, a first draft.** The fonts are complete, shape correctly and pass their tests, but the letterforms have not been reviewed by a Tamil type designer or tested in print. Print a few pages at your book's size and have a designer or experienced typesetter check them before using Ezhuthu for a published book. See [Known limitations](#known-limitations).

## The fonts

| Folder | Files | Use |
|---|---|---|
| `fonts/otf` | 4 OpenType (CFF) fonts | InDesign, Affinity Publisher, XeLaTeX and other print work |
| `fonts/ttf` | 4 TrueType fonts | Word, LibreOffice, general desktop use |
| `fonts/webfonts` | 4 WOFF2 fonts | Web pages and e-books |

Install all four files of one format so that the **B** and **I** buttons pick the real Bold and Italic. Install either the OTF set or the TTF set, not both, because they share the family name *Ezhuthu*.

In Microsoft Word, Tamil text takes its font from the *Complex scripts* box in the Font dialog (Ctrl+D), not from the font list in the ribbon.

## What it covers

- **Tamil:** the 12 vowels and ஃ, the 18 consonants, the Grantha letters ஜ ஶ ஷ ஸ ஹ, all vowel signs, puḷḷi and ௗ.
- **Fused forms:** every native consonant with ு and ூ (36 forms), டி and டீ, க்ஷ and ஸ்ரீ. ஶ்ரீ also produces ஸ்ரீ.
- **Latin:** A–Z, a–z, tabular figures 0–9 and common punctuation, including curly quotes, en and em dashes and the ellipsis.
- 191 glyphs per font.

OpenType features: `akhn` (க்ஷ, ஸ்ரீ), `psts` (fused forms), `abvm` (puḷḷi placement) and `kern` (Latin pairs).

Vertical metrics: 1000 units per em, ascender 880, descender −320, no line gap, identical in all tables. A line height of about 1.4 to 1.5 times the type size suits Tamil text.

## How it is made

No outline was traced or copied from another font. Each letter is written in Python as a few centre-line strokes ([sources/ezhuthu/tamil.py](sources/ezhuthu/tamil.py), [sources/ezhuthu/latin.py](sources/ezhuthu/latin.py)). The engine ([sources/ezhuthu/engine.py](sources/ezhuthu/engine.py)) turns each stroke into a ribbon that is full weight where it runs vertically and hairline where it runs horizontally, fits the edges with curves and merges the ribbons into clean outlines. The weight lives in the engine's style settings, so one set of strokes gives all four styles.

```
build.py                 builds every font
sources/ezhuthu/         engine, letter strokes, OpenType features
sources/Ezhuthu.fea      the generated feature file, for reference
fonts/                   built fonts
proofs/                  proof images and the sample text
tests/test_fonts.py      coverage, shaping, metrics and naming checks
tools/proof.py           renders proof images with HarfBuzz
```

## Building

Python 3.10 or newer.

```sh
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt     # macOS/Linux: .venv/bin/pip
.venv/Scripts/python build.py                     # all styles, about 7 seconds
.venv/Scripts/python build.py Regular --ttf       # one style, for design work
.venv/Scripts/python tests/test_fonts.py
.venv/Scripts/python tools/proof.py lines fonts/ttf/Ezhuthu-Regular.ttf proofs/text-Regular.png proofs/sample.txt 34 1500
```

To change a letter, edit its strokes in `tamil.py` and rebuild. Stem and hairline weights, widths and the italic angle are in the `STYLES` table in [build.py](build.py).

## Known limitations

- **Not yet reviewed.** The shapes follow standard Tamil letter structure, but proportions, joins and spacing are a first pass. ஐ, இ, ஜ and the small ள in ஊ and ஔ are the weakest letters.
- **The italic is a slanted roman** (10°), with stroke weights corrected for the slant. It has no separate italic letter shapes.
- **Vowel signs ி and ீ use one shape each** for all consonants except ட, so the join is better on some letters than others.
- **No Tamil numerals or symbols** (௦–௯, ௰ ௱ ௲, ௐ, ௳–௺), and no accented Latin letters, `#`, `$`, `@` or `₹`.
- **No hinting.** This does not affect print or high-resolution screens, but small sizes on older Windows screens will look soft.
- **Spacing is by side bearings only.** There is no kerning between Tamil letters.
- **No licence has been chosen.** The fonts carry a plain copyright line. Decide on a licence, for example the SIL Open Font License, before giving the fonts to anyone else.
