# Arabesque — three bars per system

Worked example for `score-reflow`: Burgmüller, Op.100 No.2, using Bas Wassink's Public Domain edition from Mutopia. This trial uses the **original notation source**, in the source-reflow mode. It is not a pixel-preserving PDF crop experiment.

![Equal-scale comparison](comparison.png)

| Property | Upstream PDF | Reflowed score |
| --- | --- | --- |
| Pages | 1 A4 page | 3 Letter portrait pages |
| Systems | 5 | 11 (4 / 4 / 3 per page) |
| Printed measures per system | 6 / 7 / 6 / 7 / 7 | Exactly 3 throughout |
| Total printed measures | 33 | 33 |
| Staff height on Letter | 5.29 mm, whole-page fit | 7.50 mm geometrically; 7.49–7.54 mm measured at 300 DPI |

Staff height increases by approximately **41.8%** compared with the unchanged A4 original fitted to Letter. Native A4 staff height is 5.62 mm. Both comparison canvases use the same physical Letter scale.

## Open and print

- [Reflowed PDF](reflow/arabesque-3bars.pdf)
- [Original PDF](original.pdf)
- [All-page preview](contact_sheet.png)
- [300 DPI first page](preview_p1.png)
- [Source and rights](LICENSE-SCORE.md)

Print the new PDF on US Letter, portrait, one page per sheet, at Actual Size / 100%. No physical test print has been performed.

## How this differs from PDF cropping

The existing `Global`, `MD`, `MS` and dynamic-text definitions are retained verbatim. A silent, skip-only `NullVoice` controls breaks after every three printed 2/4 bars, with page breaks after bars 12 and 24. Staff size changes from 16 to 21.34. Page dimensions, spacing, page numbering and attribution font size are layout changes.

LilyPond re-engraves notation, including continuation slurs, changing clefs, courtesy accidentals and repeat endings at the new breaks. The original PDF's exact glyphs and pixels are therefore not preserved. This is not OCR/OMR or a newly entered transcription.

## Reproduce

Use the official **LilyPond 2.26.0** distribution, plus Python with PyMuPDF, numpy and Pillow for verification/previews. The trial uses a portable LilyPond archive; no system-wide installation is required. The binary is not included here.

```sh
python build_example.py --lilypond-bin /path/to/lilypond-2.26.0/bin
python verify_and_preview.py
```

These commands rebuild derived artifacts in `baseline/` and `reflow/`; they do not overwrite `original.pdf` or `original.ly`. The example is pinned to this source and its 33 printed bars, not a universal score parser.

Checks: original file fingerprints unchanged; musical definitions identical before/after format conversion and layout changes; baseline and reflow MIDI **byte-identical**; independent PDF checks of barline counts, page sizes, staff heights, page numbers and ink margins. Full-page visual review also checks slurs, fingerings, accidentals, clefs and alternate endings. MIDI alone does not prove those visual markings are intact.

See [source-validation.json](source-validation.json), [pdf-validation.json](pdf-validation.json), [compatibility.diff](compatibility.diff) and [layout-only.diff](layout-only.diff). Source syntax conversion changes the version declaration and markup link syntax, not the music definitions.

The reproduction was tested on Windows with Python 3.12 and LilyPond 2.26.0. Other platforms are not yet validated. Three bars per system is specific to this example, not a global default.

The score retains its upstream Public Domain dedication. Original project code and documentation are MIT licensed; see the repository LICENSE and THIRD_PARTY_NOTICES.md.
