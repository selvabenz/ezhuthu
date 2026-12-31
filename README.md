# Ezhuthu · எழுத்து

A Tamil text typeface for setting books. Ezhuthu is a modified version of [Noto Serif Tamil](https://github.com/notofonts/tamil), cut and tuned for print: a slightly heavier regular weight, compact line spacing, and static fonts that work in every layout program.

It comes as two families, each with Regular, Italic, Bold and Bold Italic:

- **Ezhuthu** keeps Noto's letter proportions in a slightly narrow cut, which saves line length.
- **Ezhuthu Wide** has wider Tamil letters. The same text runs about 9% longer.

**Ezhuthu**

![Ezhuthu Regular](proofs/text-Regular.png)

**Ezhuthu Wide**

![Ezhuthu Wide Regular](proofs/text-Wide-Regular.png)

More samples are in [proofs/](proofs/): every style of both families set with the same text.

## Download

Get `Ezhuthu-1.000.zip` from the [latest release](https://github.com/selvabenz/ezhuthu/releases/latest). It holds both families in three formats, with the licence.

| Folder | Use |
|---|---|
| `fonts/otf` | InDesign, Affinity Publisher, XeLaTeX and other print work |
| `fonts/ttf` | Word, LibreOffice, general desktop use |
| `fonts/webfonts` | Web pages and e-books (WOFF2) |

## Installing

Pick one format, OTF or TTF, and install all four files of a family. Do not install both formats: they share the family name, and programs will mix them up.

- **Windows:** select the four files, right-click, *Install*.
- **macOS:** double-click each file and press *Install Font* in Font Book.
- **Linux:** copy the files to `~/.local/share/fonts` and run `fc-cache`.

With all four styles installed, the **B** and **I** buttons pick the real Bold and Italic. The families appear in font menus as *Ezhuthu* and *Ezhuthu Wide*.

In Microsoft Word, Tamil text takes its font from the *Complex scripts* box in the Font dialog (Ctrl+D), not from the font list in the ribbon.

### On a web page

```css
@font-face {
  font-family: "Ezhuthu";
  src: url("fonts/webfonts/Ezhuthu-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
}
@font-face {
  font-family: "Ezhuthu";
  src: url("fonts/webfonts/Ezhuthu-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
}
body { font-family: "Ezhuthu", serif; }
```

Add the two italic files in the same way with `font-style: italic`.

## What the fonts cover

The same as Noto Serif Tamil: all Tamil letters, vowel signs, numerals and symbols, the Grantha letters (ஜ ஶ ஷ ஸ ஹ, க்ஷ, ஸ்ரீ), basic and extended Latin, figures, punctuation and ₹. Each font has 506 glyphs.

## What was changed from Noto Serif Tamil

The letter drawings, the OpenType features and the kerning are Noto's. Text shapes to the same glyphs as in Noto.

| | Noto Serif Tamil | Ezhuthu | Ezhuthu Wide | Vijaya, for comparison |
|---|---|---|---|---|
| Width (Noto scale) | 100 | 94 | 100, Tamil stretched 6% | |
| Width of ப against its height | 1.27 | 1.22 | 1.36 | 1.48 |
| Thick-to-thin contrast | 1.8 | 1.8 | 1.9 | 2.0 |
| Regular weight (Noto scale) | 400 | 430 | 430 | |
| Bold weight (Noto scale) | 700 | 700 | 665, Tamil stretched 4% | |
| Line box (ascender / descender) | 1069 / −492 | 930 / −480 | 930 / −480 | |
| Formats | variable TTF | static TTF, OTF and WOFF2 | static TTF, OTF and WOFF2 | |

In Ezhuthu Wide only the Tamil letters are stretched, together with their spacing, kerning and mark positions. Latin letters and figures are not stretched. Nothing is taken from Vijaya, which is a Microsoft font; its curves are not reproduced.

The build script can also give the letters pen-like strokes and round stroke endings (`PEN` and `BALL` in the settings). They were tried in version 0.400 and are switched off; [proofs/trial-0.400-pen-strokes.png](proofs/trial-0.400-pen-strokes.png) shows the result.

## Known limitations

- **Not yet tried in a layout program or on paper.** The fonts pass their tests, pass the OpenType Sanitizer that browsers use, and render correctly with HarfBuzz and FreeType. Print a few pages at your book's size before committing to the weight and proportions.
- **In the italics, Latin letters stay upright.** Noto slants only the Tamil, figures and punctuation.
- **No hinting**, as in Noto's variable fonts. This does not affect print; small text on low-resolution Windows screens can look soft.
- **Accents on Latin capitals can rise above the line box.** They are not clipped, but can touch the line above in tightly set text.

## Building from source

The fonts in this repository are built by [build.py](build.py) from the two Noto variable fonts in [upstream/noto-serif-tamil](upstream/noto-serif-tamil). You need Python 3.10 or newer.

```sh
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt     # macOS/Linux: .venv/bin/pip
.venv/Scripts/python build.py                     # about 15 seconds
.venv/Scripts/python tests/test_fonts.py
```

Weight, each family's width and Tamil stretch, tracking, word space and the line box are in the `SETTINGS` block at the top of `build.py`. Change a number and rebuild.

The tests check all 16 desktop fonts for character coverage, Tamil shaping (fused forms, vowel-sign order), line metrics, naming and style linking, licence fields, and that spacing, kerning and mark placement match upstream. They also check that the OTF and TTF of each style set text to the same width.

To redraw a sample image:

```sh
.venv/Scripts/python tools/proof.py lines fonts/ttf/Ezhuthu-Regular.ttf proofs/text-Regular.png proofs/sample.txt 34 1500
```

### Repository layout

| Path | Contents |
|---|---|
| `fonts/` | The built fonts: `otf`, `ttf`, `webfonts` |
| `build.py` | The build script and all settings |
| `tests/test_fonts.py` | Checks on the built fonts |
| `tools/proof.py` | Draws the sample images |
| `proofs/` | Sample images and the sample text |
| `upstream/noto-serif-tamil/` | The unmodified Noto Serif Tamil fonts and their licence |
| `archive/original-draft-0.100/` | The first Ezhuthu, drawn from scratch. Not used by this build. |

## Licence

Ezhuthu is under the [SIL Open Font License 1.1](OFL.txt), as Noto Serif Tamil is. In short:

- You may use it in books you sell, embed it in PDFs, e-books and web pages, and share or modify the fonts.
- The fonts themselves cannot be sold on their own, and any modified version must stay under the same licence.
- Keep `OFL.txt` and the copyright lines with the fonts when you pass them on.

Changes from the upstream fonts are recorded in [FONTLOG.txt](FONTLOG.txt).

## Credits

Noto Serif Tamil is by The Noto Project Authors, designed by Indian Type Foundry, Tom Grace and the Monotype Design Team. Ezhuthu is not affiliated with or endorsed by them or by Google.
