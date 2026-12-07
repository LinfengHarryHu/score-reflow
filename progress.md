# Development progress

## 0.2.0 — 2026-12-06

Implemented: optional conservative scan-background cleanup using the existing Pillow/NumPy dependencies; image and reviewed-plan CLI; unchanged grayscale and cleaned alternatives; parameter reports, fingerprints, protected-ink masks and difference previews. Layout reports and PDF metadata distinguish cleanup from original-excerpt output.

Added the complete Kistner [1850] *Liebestraum No.3* scan example, with edition-specific provenance, reviewed crop masks, portable build/verification scripts, two reflow PDFs, equal-page-scale comparison and detail checks. Six source pages / 30 systems become eight Letter portrait pages, with 60 measured staves around 7.47 mm. Strong-ink pixels and their protected neighbours remain unchanged; faint marks still require visual review.

Acceptance includes full-score PDF checks and targeted tests for detached dots, thin stems, slurs, faint strokes, uneven paper, white crop padding, identity mode, input preservation and invalid/vector-plan rejection. Actual paper and iPad tests remain outstanding. No claim of automatic music transcription, general crop detection, despeckling or dewarping.

Version 0.2.0 includes the complete source, installable skill directory, both public examples and recorded acceptance results. Publication uses the existing public repository; no cloud processing is required to run cleanup.

Release documentation now provides direct downloads for both examples, a complete clone/install path, separate Python-only and LilyPond reproduction instructions, side-by-side acceptance summaries, and explicit print/tablet limitations. English and Chinese READMEs distinguish local helper processing from the hosting assistant's file-handling settings and separate MIT code licensing from score provenance.

## 0.1.0 — 2026-12-06

Implemented: reusable Score Reflow skill; complete-system PDF crop helper; separate source-reflow workflow; public-domain Arabesque example; English and Chinese README; equal-scale before/after preview; source attribution, hashes, music-definition and MIDI checks; independent PDF geometry verification.

Published at [LinfengHarryHu/score-reflow](https://github.com/LinfengHarryHu/score-reflow). The public repository contains the 34 reviewed files; uploaded file contents were checked against the local publication package. Source diffs and validation JSON retain their original line endings to avoid Git-only changes after checkout.

Reviewed example: 33 written measures preserved; three measures per system; 4 / 4 / 3 systems on three Letter portrait pages; approximately 7.50 mm staff height. Original sources stay unchanged. Full visual review is recorded in the example documentation. Physical printing is not yet tested.

The example rebuild is pinned to LilyPond 2.26.0 and tested on Windows with Python 3.12. It is deliberately score-specific. PDF crop coordinates require review. General scan transcription and automatic PDF bar reflow are outside this release.

## Next

- Test more historical scans, particularly faint pencil marks and heavy shadows; retain both output modes.
- Evaluate deskew/dewarp as separate optional steps with geometry-aware validation.
- Improve crop review for sparse stems and interleaved system edges; do not equate projection counts with complete content.

- Add a tested four-measure option before exposing a general bars-per-system parameter.
- Allow mixed three/four-measure systems based on musical density and available width.
- Consider phrase boundaries, repeat endings and convenient page turns.
- Add openly reusable examples with pickups, meter changes and more complex cross-staff notation.
- Validate Linux/macOS reproduction and document engine packaging differences.
- Collect physical-print feedback and test more page sizes.

Future features must preserve musical content and maintain a reviewable before/after record. They are not claims about current capabilities.
