# Score Reflow

Make piano scores easier to read and print: larger staves, comfortable spacing, and portrait pages that fit your practice routine.

[中文说明](README.zh-CN.md) · [Printable example](examples/arabesque/reflow/arabesque-3bars.pdf) · [Skill instructions](skills/score-reflow/SKILL.md)

This is an AI-assistant skill with local Python helpers and a reproducible example. It inspects the score, chooses a suitable layout method, and checks the result. It is not a one-click converter for every PDF.

## Before and after

[![Original and reflowed Arabesque at the same physical Letter scale](examples/arabesque/comparison.png)](examples/arabesque/comparison.png)

Burgmüller's *l'Arabesque*, Op.100 No.2, in Bas Wassink's **Public Domain** edition from the [Mutopia Project](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=203).

| On US Letter paper | Original, fitted to page | Reflowed example |
| --- | --- | --- |
| Staff height | 5.29 mm | 7.50 mm — about 42% larger |
| Measures per system | 6–7 | 3 |
| Pages | 1 | 3, portrait |
| Systems per page | 5 | 4 / 4 / 3 |
| Written measures in total | 33 | 33 |

The comparison uses equal physical page scales. The original A4 score has 5.62 mm staves at native size. A *system* is a complete line of piano music containing both hands; staff height is the distance between the first and fifth staff lines.

[Original PDF](examples/arabesque/original.pdf) · [New PDF](examples/arabesque/reflow/arabesque-3bars.pdf) · [All pages](examples/arabesque/contact_sheet.png) · [Reproduction and checks](examples/arabesque/README.md)

**Three measures per line is a choice for this example, not a rule for all music.** Four measures, mixed line lengths and phrase-aware breaks are planned improvements. V0.1.0 ships a reviewed three-measure example; it does not yet provide a generic bars-per-line converter.

## How it works

| Available input | Method | What is preserved |
| --- | --- | --- |
| PDF only | Crop complete systems and place them at an equal scale on new pages | Original vector glyphs or image content; no transcription |
| Trusted notation source, with user authorization | Adjust page size, staff size and breaks; re-engrave with a notation engine | Musical definitions; glyphs and continuation symbols are regenerated |

Fewer systems per page create more vertical room. They do not automatically make a wide system fit at a larger size. Changing the number of measures per line usually needs notation source: image clustering alone cannot reliably reconstruct slurs, clefs, accidentals and repeat endings at new breaks.

The included example uses the second method, from the original LilyPond source. No OCR, OMR or generative image editing is used.

## Use the skill

Copy `skills/score-reflow/` into your assistant's skills directory, keeping the folder name `score-reflow`. For Codex's default personal directory, use `~/.codex/skills/score-reflow/`. Install the Python requirements into the environment used by your assistant:

```sh
python -m pip install -r requirements.txt
```

Attach your score and ask, for example:

> Use $score-reflow to make this PDF easier to practice from. Use Letter portrait, four systems per page, and preserve the original notation. Show me the before/after comparison.

Or, when you have trusted source:

> Use $score-reflow with this LilyPond source. You may re-engrave it without changing the music. Try three measures per system and a staff height around 7.5 mm.

The skill works in English or Chinese. The detailed agent references are currently in Chinese. The PDF helper requires PyMuPDF and Pillow; the example verifier also uses NumPy. Source reflow additionally requires a suitable notation engine.

## Run the example

The reviewed build uses **LilyPond 2.26.0** from the [official distribution](https://lilypond.org/download.html), not bundled here. Tested on Windows with Python 3.12. From the repository root:

```sh
python examples/arabesque/build_example.py --lilypond-bin /path/to/lilypond-2.26.0/bin
python examples/arabesque/verify_and_preview.py
```

Use the actual directory on your machine; on Windows, quote a path such as `"C:/Tools/lilypond-2.26.0/bin"`. Rebuilding replaces derived example files, leaving `original.pdf` and `original.ly` untouched. The script is specific to this score's 33 written 2/4 measures. Other platforms and notation formats are not yet validated.

For PDF-only work, `skills/score-reflow/scripts/layout_score.py` accepts a reviewed crop plan. See the [plan format and CLI](skills/score-reflow/references/helper-plan.md). It does not automatically identify safe crop edges.

## What was checked

- Original PDF and source hashes, sizes and modification times remained unchanged during the build.
- Musical definitions are identical across original, syntax-converted and reflowed source.
- Baseline and reflow MIDI files are byte-identical. MIDI alone does not prove visual markings are intact.
- The finished vector PDF has 33 written measures, 11 systems, three 612 × 792 pt pages and measured staff heights of 7.49–7.54 mm at 300 DPI.
- All pages were visually reviewed, including slurs, fingerings, clef changes and repeat endings. Actual minimum ink margin is 8.47 mm, including braces extending beyond the nominal 12 mm staff margin.

Validation records and source diffs are included verbatim in the [example](examples/arabesque/README.md), with their line endings preserved in Git. No physical test print has been performed. Print the new PDF on **US Letter, portrait, one page per sheet, Actual Size / 100%**.

## License and roadmap

Original code and documentation: [MIT](LICENSE). The example score and its derivatives retain the upstream Public Domain dedication, with [edition-specific attribution](examples/arabesque/LICENSE-SCORE.md). See [third-party notices](THIRD_PARTY_NOTICES.md); freely downloadable scores are not automatically reusable examples.

Current version: **0.1.0**. Next: configurable four-measure layouts, mixed three/four-measure lines, better phrase and page-turn choices, and more public examples. See [progress.md](progress.md).
