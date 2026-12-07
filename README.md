# Score Reflow

Make piano scores easier to read and print: larger staves, comfortable spacing, and portrait pages that fit your practice routine.

[中文说明](README.zh-CN.md) · [Printable example](examples/arabesque/reflow/arabesque-3bars.pdf) · [Skill instructions](skills/score-reflow/SKILL.md)

This is an AI-assistant skill with local Python helpers and reproducible examples. It inspects the score, chooses a suitable layout method, and checks the result. It is not a one-click converter for every PDF.

**New in v0.2.0:** optional local background cleanup for old scans, with an unchanged grayscale alternative, protected-ink checks, and a complete Liszt scan example. Cleanup changes background pixels; it does not transcribe notes or repair damaged notation. Both worked examples and their source/validation records are included below.

## Old scan: original, reflow, cleanup + reflow

[![Three versions at the same Letter page scale](examples/liebestraum-scan/comparison.png)](examples/liebestraum-scan/comparison.png)

Liszt's *Liebestraum No.3*, Kistner first edition [1850], Juilliard / IMSLP #13549, Public Domain. The untouched six-page scan becomes eight portrait pages: 4 / 4 / 4 / 4 / 4 / 4 / 4 / 2 systems. All 30 systems are retained. Measured staff height increases from about 5.13 mm at Letter fit to 7.47 mm, approximately 45% larger. Both reflow versions have identical geometry.

Background cleanup brightens paper while preserving pixels at or below the selected dark-ink threshold and their immediate neighbourhood. Faint marks still require visual review; dark speckles deliberately remain. Native crop coordinates and assignment masks are reviewed, not automatically inferred.

[Cleaned PDF](examples/liebestraum-scan/cleaned.pdf) · [Reflow without cleanup](examples/liebestraum-scan/reflow-only.pdf) · [Rebuild and acceptance](examples/liebestraum-scan/README.md) · [Source notice](examples/liebestraum-scan/LICENSE-SCORE.md)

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
| Old scan, cleanup requested | Conservatively normalize paper brightness, review details, then reflow reviewed crops | Image geometry and protected dark pixels; faint markings need additional review |
| Trusted notation source, with user authorization | Adjust page size, staff size and breaks; re-engrave with a notation engine | Musical definitions; glyphs and continuation symbols are regenerated |

Fewer systems per page create more vertical room. They do not automatically make a wide system fit at a larger size. Changing the number of measures per line usually needs notation source: image clustering alone cannot reliably reconstruct slurs, clefs, accidentals and repeat endings at new breaks.

The Arabesque example uses trusted-source reflow from the original LilyPond file. The Liszt scan example uses reviewed image crops with optional background cleanup. No OCR, OMR or generative image editing is used.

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

For an old scan:

> Use $score-reflow to lighten this old scan's gray paper background and make it easier to read on Letter portrait pages. Keep a version without cleanup and compare fine stems, dots, slurs and pedal markings.

The cleanup helper uses the existing Pillow/NumPy dependencies and runs locally. It accepts an image or a reviewed image-crop plan, never silently rasterizing a vector PDF. See [cleanup options and verification boundaries](skills/score-reflow/references/scan-cleanup.md).

```sh
python skills/score-reflow/scripts/clean_scan.py plan reviewed-plan.json new-cleanup
python skills/score-reflow/scripts/layout_score.py build new-cleanup/original-plan.json original-layout
python skills/score-reflow/scripts/layout_score.py build new-cleanup/cleaned-plan.json cleaned-layout
```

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

Current version: **0.2.0**. Next: more scan examples and faint-mark tests, optional deskew/dewarp evaluation, configurable four-measure layouts, mixed three/four-measure lines, and better page turns. See [progress.md](progress.md).
