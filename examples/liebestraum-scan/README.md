# Liszt old-scan cleanup and reflow example

This example uses an untouched six-page extract of the Kistner [1850] first edition of Liszt's *Liebestraum No.3*. It tests v0.2 background cleanup on a genuine historical scan. It is an engraved printed score scan, not a handwritten autograph. See [source and reuse notice](LICENSE-SCORE.md).

![Original scan, reflow only, cleanup and reflow at equal Letter scale](comparison.png)

| Item | Original, fitted to Letter | Reflow only | Cleanup + reflow |
|---|---|---|---|
| Pages | 6 | 8 | 8 |
| Systems | 30 | 30 | 30 |
| Systems per page | 5 each | 4 / 4 / 4 / 4 / 4 / 4 / 4 / 2 | same |
| Median measured staff height | 5.13 mm | 7.47 mm | 7.47 mm |
| Staff range at 300 DPI | about 5.06–5.22 mm | about 7.40–7.60 mm | about 7.40–7.60 mm |
| Page size | about 900.48 × 1155.84 pt | 612 × 792 pt | 612 × 792 pt |
| Background treatment | untouched | grayscale only | conservative paper normalization |

[Original](original.pdf) · [Reflow only](reflow-only.pdf) · [Cleaned reflow](cleaned.pdf) · [All cleaned pages](contact-cleaned.png) · [Measured acceptance](acceptance.json)

In the reviewed run, 8,571,773 protected pixels changed by exactly zero gray levels. The same 33.2 million sampled light-paper pixels had mean gray values 228.69 before and 252.73 after (255 is white). This quantifies background brightening, not musical recognition. See the [Chinese acceptance report](report.zh-CN.md).

## Rebuild

From the repository root, using Python 3.12 with the repository requirements installed:

```sh
python examples/liebestraum-scan/build_example.py path/to/new-output
python examples/liebestraum-scan/verify_example.py path/to/new-output
python -m unittest discover -s tests -v
```

The output directory must not exist at build time. The verifier regenerates previews/measurements inside that output, leaving source files unchanged. Verification sets visual review to `pending`; inspect all pages and detail images before recording a human review. On Windows, quote paths containing spaces.

The example is pinned to the original PDF's SHA-256 and native dimensions (3752 × 4816 pixels per page). `reviewed-crops.json` and `masks/` record the manually checked extraction. These coordinates are specific to this edition and do not detect arbitrary scores. No OCR/OMR or notation engine is used.

## What changes

The layout removes exterior decorative borders and redistributes intact piano systems, including reviewed irregular boundaries where adjacent systems interleave. All original printed page numbers and plate marks remain; new headers and page numbers identify the output. Body margins are 10 / 14 / 10 / 12 mm; inter-system image-box gap is 10.5 mm. The largest page fits without reducing the requested scale.

The cleanup estimates the slowly varying paper tone, then lifts brightness outside protected ink. Original grayscale values at or below 180/255, plus a one-pixel neighbourhood, are copied unchanged. The actual scan-region masks exclude added white crop padding from paper estimation. No image is stretched, resized, sharpened, binarized, despeckled, dewarped or reconstructed during cleanup. The two layouts have equal dimensions and scale, around 303.45 effective DPI; 300 DPI previews do not require upsampling.

Deep ink and paper speckles can both be protected. Light marks above the threshold may change, so dark-mask equality is not a complete musical-equivalence proof. The original alternative is always retained. This example is not a claim that every damaged scan can be safely cleaned.

## Verification

The verifier checks input hashes/size/mtime, source-to-crop pixels inside the reviewed assignment mask, PDF-embedded image equality, 30 image placements in order, exact Letter size, equal scaling, margins and gaps. It measures 60 staves in each final 300 DPI PDF rendering. Dark-pixel and protected-neighbour invariants are verified independently against the original crop.

Paper-brightness statistics use the same source-selected light pixels in both versions, not a newly selected bright subset in the result. This is a sampling estimate, not semantic background segmentation. Review artifacts show source-scale pedal signs, low stems, fingerings, high accents, cadenza and ending details.

Actual-size printing and physical iPad testing have not been performed. Use Letter, portrait, one page per sheet, Actual Size / 100%. The public acceptance record excludes user-specific local paths; a fresh build keeps detailed input paths within its local output reports.
