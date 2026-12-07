# Score Reflow

Make piano scores easier to read and print: larger staves, comfortable spacing, and portrait pages that fit your practice routine.

[中文说明](README.zh-CN.md) · [Try the cleaned Liszt PDF](examples/liebestraum-scan/cleaned.pdf) · [Try the reflowed Arabesque PDF](examples/arabesque/reflow/arabesque-3bars.pdf) · [Install](#use-the-skill)

This is an AI-assistant skill with local Python helpers and reproducible examples. It inspects the score, chooses a suitable layout method, and checks the result. It is not a one-click converter for every PDF.

**New in v0.2.0:** optional local background cleanup for old scans, with an unchanged grayscale alternative, protected-ink checks, and a complete Liszt scan example. Cleanup changes background pixels; it does not transcribe notes or repair damaged notation. Both worked examples and their source/validation records are included below.

## Start with a real result

| What makes the score hard to read? | Example | Result at the same Letter page scale |
| --- | --- | --- |
| Small notation, crowded lines | [Burgmüller: Arabesque](examples/arabesque/README.md), reflowed from trusted notation source | Staff height 5.29 → 7.50 mm; 1 → 3 pages |
| Gray paper in an old scan, small notation | [Liszt: Liebestraum No.3](examples/liebestraum-scan/README.md), reviewed image crops with optional cleanup | Staff height 5.13 → 7.47 mm; 6 → 8 pages |

Download a finished PDF to try the result; no installation is needed to view it. To work on your own score, install the skill below and provide the PDF to your assistant. The helpers run locally; your assistant's own file-handling settings still apply.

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

**Three measures per line is a choice for this example, not a rule for all music.** Four measures, mixed line lengths and phrase-aware breaks are planned improvements. V0.2.0 includes a reviewed three-measure example; it does not provide a generic bars-per-line converter.

## How it works

| Available input | Method | What is preserved |
| --- | --- | --- |
| PDF only | Crop complete systems and place them at an equal scale on new pages | Original vector glyphs or image content; no transcription |
| Old scan, cleanup requested | Conservatively normalize paper brightness, review details, then reflow reviewed crops | Image geometry and protected dark pixels; faint markings need additional review |
| Trusted notation source, with user authorization | Adjust page size, staff size and breaks; re-engrave with a notation engine | Musical definitions; glyphs and continuation symbols are regenerated |

Fewer systems per page create more vertical room. They do not automatically make a wide system fit at a larger size. Changing the number of measures per line usually needs notation source: image clustering alone cannot reliably reconstruct slurs, clefs, accidentals and repeat endings at new breaks.

The Arabesque example uses trusted-source reflow from the original LilyPond file. The Liszt scan example uses reviewed image crops with optional background cleanup. No OCR, OMR or generative image editing is used.

## Use the skill

Tested with **Windows and Python 3.12**. Clone this repository, then install the small Python dependency set in the environment used by your assistant:

```sh
git clone https://github.com/LinfengHarryHu/score-reflow.git
cd score-reflow
python -m pip install -r requirements.txt
```

Copy the whole [`skills/score-reflow/`](skills/score-reflow/) folder into your assistant's skills directory, keeping the folder name `score-reflow`. For Codex's default personal directory, use `~/.codex/skills/score-reflow/` (`C:\Users\<you>\.codex\skills\score-reflow\` on Windows). The destination should contain `SKILL.md`, `scripts/` and `references/` directly. If updating an existing installation, back it up first.

**No notation engine is needed for PDF cropping or scan cleanup.** LilyPond is an additional dependency only for the trusted-source Arabesque rebuild. This is an assistant skill plus command-line helpers, not a standalone desktop or iPad app.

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

## Reproduce the examples

### Old-scan cleanup: Python only

Choose a new output directory that does not already exist:

```sh
python examples/liebestraum-scan/build_example.py output/liebestraum-v02
python examples/liebestraum-scan/verify_example.py output/liebestraum-v02
python -m unittest discover -s tests -v
```

This rebuilds both grayscale and cleaned reflows from the six-page source and reviewed masks. A fresh verification run leaves visual review marked as pending: inspect the rendered pages and details before accepting the result. See the [complete scan example](examples/liebestraum-scan/README.md).

### Trusted-source reflow: Python + LilyPond

The reviewed build uses **LilyPond 2.26.0** from the [official distribution](https://lilypond.org/download.html), not bundled here. Tested on Windows with Python 3.12. From the repository root:

```sh
python examples/arabesque/build_example.py --lilypond-bin /path/to/lilypond-2.26.0/bin
python examples/arabesque/verify_and_preview.py
```

Use the actual directory on your machine; on Windows, quote a path such as `"C:/Tools/lilypond-2.26.0/bin"`. Rebuilding replaces derived example files, leaving `original.pdf` and `original.ly` untouched. The script is specific to this score's 33 written 2/4 measures. Other platforms and notation formats are not yet validated.

For PDF-only work, `skills/score-reflow/scripts/layout_score.py` accepts a reviewed crop plan. See the [plan format and CLI](skills/score-reflow/references/helper-plan.md). It does not automatically identify safe crop edges.

## What was checked

| Check | Arabesque source reflow | Liebestraum scan cleanup + reflow |
| --- | --- | --- |
| Content accounting | 33 written measures; 11 new systems | All 30 original systems, in order |
| Final pages | 3 Letter portrait pages | 8 Letter portrait pages, each mode |
| Staff height, measured from 300 DPI renders | 7.49–7.54 mm | 7.40–7.60 mm; median 7.47 mm |
| Preservation evidence | Music definitions and baseline/reflow MIDI equality | Reviewed crop mapping, embedded-image equality and 8,571,773 protected pixels unchanged |
| Additional review | Every page, including markings at new breaks | Every page plus fine stems, dots, pedal signs and faint-mark details |

These checks have different meanings. MIDI equality does not prove that every printed marking survived; protected-pixel equality does not prove that every faint mark is intact. Both workflows require visual review.

Further Arabesque checks:

- Original PDF and source hashes, sizes and modification times remained unchanged during the build.
- Musical definitions are identical across original, syntax-converted and reflowed source.
- Baseline and reflow MIDI files are byte-identical. MIDI alone does not prove visual markings are intact.
- The finished vector PDF has 33 written measures, 11 systems, three 612 × 792 pt pages and measured staff heights of 7.49–7.54 mm at 300 DPI.
- All pages were visually reviewed, including slurs, fingerings, clef changes and repeat endings. Actual minimum ink margin is 8.47 mm, including braces extending beyond the nominal 12 mm staff margin.

Validation records and source diffs are included verbatim in the [Arabesque example](examples/arabesque/README.md), with their line endings preserved in Git. The scan's measurements are in its [acceptance record](examples/liebestraum-scan/acceptance.json).

## Print and read

Print the finished examples on **US Letter, portrait, one page per sheet, Actual Size / 100%**. Selecting “fit to page” can reduce the measured staff size again. For a different paper size or tablet layout, ask the assistant to make and verify a separate version.

The PDFs can be opened in a PDF reader on an iPad, but physical-print and on-device iPad tests are still outstanding. A page displayed on a smaller screen will not have the same millimetre dimensions as a printed Letter sheet. More readable notation also means more pages and more page turns.

## License and roadmap

Original code and documentation: [MIT](LICENSE). The examples use specifically identified Public Domain editions: [Mutopia / Bas Wassink's Arabesque](examples/arabesque/LICENSE-SCORE.md) and [Kistner [1850] / Juilliard's Liebestraum scan](examples/liebestraum-scan/LICENSE-SCORE.md). Their scores and derived score images are not relicensed as MIT. See [third-party notices](THIRD_PARTY_NOTICES.md); freely downloadable scores are not automatically reusable examples.

Current version: **0.2.0**. Next: more scan examples and faint-mark tests, optional deskew/dewarp evaluation, configurable four-measure layouts, mixed three/four-measure lines, and better page turns. See [progress.md](progress.md).
