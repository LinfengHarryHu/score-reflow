"""Conservative local background cleanup for reviewed scan images/crop plans.

No OCR, synthesis, despeckling, geometry changes, or automatic crop detection.
Dependencies: Pillow, NumPy. Outputs are new files; originals stay read-only.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def fingerprint(path):
    s = path.stat()
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": s.st_size, "mtime_ns": s.st_mtime_ns}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_image(path):
    with Image.open(path) as im:
        require(getattr(im, "n_frames", 1) == 1, "Use one image per page/system")
        require(im.mode in ("L", "RGB"), "Use L or RGB without alpha")
        require(im.getexif().get(274, 1) == 1, "Normalize/review EXIF orientation first")
        return im.convert("L")


def clean_image(image, *, strength=1.0, protect=180, tile=128, radius=1, valid=None):
    """Lift low-frequency paper tone, retaining protected dark pixels exactly.

    The 85th percentile of each tile estimates paper. Bilinear interpolation and
    a broad blur form a smooth field. Only brightness can increase. Deep ink and
    its radius-pixel neighbourhood are copied unchanged from the grayscale input.
    Faint ink is NOT guaranteed unchanged, and must be reviewed separately.
    """
    require(math.isfinite(strength) and 0 <= strength <= 1, "strength must be 0..1")
    require(isinstance(protect, int) and 0 <= protect <= 254, "protect must be 0..254")
    require(isinstance(tile, int) and 16 <= tile <= 2048, "tile must be 16..2048 pixels")
    require(isinstance(radius, int) and 0 <= radius <= 4, "radius must be 0..4 pixels")
    require(image.mode == "L", "clean_image requires grayscale")
    a = np.asarray(image)
    h, w = a.shape
    valid = np.ones(a.shape, dtype=bool) if valid is None else np.asarray(valid, dtype=bool)
    require(valid.shape == a.shape and bool(valid.any()), "Invalid/empty assignment mask")
    ny, nx = math.ceil(h / tile), math.ceil(w / tile)
    grid = np.full((ny, nx), np.nan, np.float32)
    for y in range(ny):
        for x in range(nx):
            block = a[y*tile:min((y+1)*tile, h), x*tile:min((x+1)*tile, w)]
            selected = valid[y*tile:min((y+1)*tile, h), x*tile:min((x+1)*tile, w)]
            if selected.any():
                grid[y, x] = np.percentile(block[selected], 85)
    # White padding outside a reviewed irregular crop is not scanned paper.
    # Extend the nearest sampled paper estimate over empty tiles before smoothing.
    known = np.argwhere(np.isfinite(grid))
    for y, x in np.argwhere(~np.isfinite(grid)):
        nearest = known[np.argmin(((known - (y, x))**2).sum(axis=1))]
        grid[y, x] = grid[tuple(nearest)]
    # L conversion only quantizes the low-frequency estimate, never source ink.
    bg = Image.fromarray(np.rint(grid).astype(np.uint8)).resize((w, h), Image.Resampling.BILINEAR)
    bg = bg.filter(ImageFilter.GaussianBlur(max(1, tile / 2)))
    field = np.asarray(bg).astype(np.float32)
    normalized = np.minimum(255, a.astype(np.float32) * 255 / np.maximum(field, 1))
    candidate = np.rint(a + strength * (normalized - a)).astype(np.uint8)
    protected = Image.fromarray((a <= protect).astype(np.uint8) * 255)
    if radius:
        protected = protected.filter(ImageFilter.MaxFilter(2 * radius + 1))
    mask = np.asarray(protected) > 0
    candidate[mask] = a[mask]
    candidate[~valid] = a[~valid]
    # Geometry and dark-pixel invariants are algorithmic checks, not OMR proof.
    require(np.array_equal(candidate[mask], a[mask]), "Protected pixels changed")
    require(bool((candidate >= a).all()), "Unexpected darkening")
    delta = candidate.astype(np.int16) - a.astype(np.int16)
    report = {"size_px": [w, h], "strength": strength, "protect_gray_max": protect,
              "protection_radius_px": radius, "background_tile_px": tile,
              "background_percentile": 85, "protected_pixels": int(mask.sum()),
              "assignment_mask_used": not bool(valid.all()),
              "protected_pixels_changed": int(np.count_nonzero(delta[mask])),
              "changed_pixels": int(np.count_nonzero(delta)),
              "max_brightness_lift": int(delta.max()), "geometry_changed": False,
              "mean_gray_before": float(a.mean()), "mean_gray_after": float(candidate.mean()),
              "dark_mask_identical": bool(np.array_equal(a <= protect, candidate <= protect)),
              "notice": "Dark-pixel invariance is NOT proof that faint musical marks are intact."}
    return Image.fromarray(candidate), Image.fromarray(np.asarray(protected)), report


def review_panel(before, after, path):
    a, b = np.asarray(before), np.asarray(after)
    delta = b.astype(np.int16) - a.astype(np.int16)
    heat = np.full((*a.shape, 3), 255, np.uint8)
    changed = delta > 0
    heat[changed, 0] = 220
    heat[changed, 1] = np.maximum(0, 220 - delta[changed]*4)
    heat[changed, 2] = 180
    tiles = [before.convert("RGB"), after.convert("RGB"), Image.fromarray(heat)]
    for im in tiles:
        im.thumbnail((600, 850))
    height = max(im.height for im in tiles) + 40
    panel = Image.new("RGB", (1830, height), "#eeeeee")
    draw = ImageDraw.Draw(panel)
    for i, (label, im) in enumerate(zip(["Original grayscale", "Background cleanup", "Changed pixels (not errors)"], tiles)):
        draw.text((i*610+8, 8), label, fill="black")
        panel.paste(im, (i*610+8, 30))
    panel.save(path)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def relative(path, base):
    try:
        return Path(os.path.relpath(path, base)).as_posix()
    except ValueError:  # Windows paths on different volumes
        return str(path)


def clean_plan(plan_path, outdir, **params):
    params = {"strength": 1.0, "protect": 180, "tile": 128, "radius": 1, **params}
    plan_path, outdir = Path(plan_path).resolve(), Path(outdir).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    require(plan.get("version") == 1, "Expected layout plan version 1")
    rows = plan.get("systems", [])
    require(rows and all(r.get("kind") == "image" for r in rows),
            "Cleanup requires reviewed native image crops; vector/PDF plans are not rasterized")
    require([r["id"] for r in rows] == list(range(1, len(rows)+1)), "Use consecutive system IDs")
    require(plan.get("expected_system_count") == len(rows), "Count does not match plan")
    require(not outdir.exists(), "Choose a new cleanup output directory")
    source = (plan_path.parent / plan["source_pdf"]).resolve()
    inputs = [(plan_path.parent / r["image_path"]).resolve() for r in rows]
    masks = [(plan_path.parent / r["cleanup_mask_path"]).resolve() if r.get("cleanup_mask_path") else None for r in rows]
    before = {p: fingerprint(p) for p in set([source, plan_path] + inputs + [p for p in masks if p])}
    # Validate formats and parameters before creating any outputs.
    for path, mask_path in zip(inputs, masks):
        img = read_image(path)
        if mask_path:
            with Image.open(mask_path) as mask_image:
                require(mask_image.mode in ("1", "L") and mask_image.size == img.size, "Assignment mask must match image")
                values = np.asarray(mask_image.convert("L"))
                require(bool(np.isin(values, [0, 255]).all()) and bool(values.any()), "Assignment mask must be binary/nonempty")
    clean_image(Image.new("L", (16, 16), 255), **params)
    outdir.mkdir(parents=True)
    for folder in ["original", "cleaned", "protected", "review", "assignment"]:
        (outdir / folder).mkdir()
    original_plan = json.loads(json.dumps(plan))
    cleaned_plan = json.loads(json.dumps(plan))
    for p in [original_plan, cleaned_plan]:
        p["source_pdf"] = relative(source, outdir)
    records = []
    for row, src, mask_path, orig_row, clean_row in zip(rows, inputs, masks, original_plan["systems"], cleaned_plan["systems"]):
        name = f"system_{row['id']:03}.png"
        im = read_image(src)
        valid = None
        if mask_path:
            with Image.open(mask_path) as m:
                valid = np.asarray(m.convert("L")) > 0
            Image.fromarray(valid).save(outdir / "assignment" / name)
            orig_row["cleanup_mask_path"] = clean_row["cleanup_mask_path"] = f"assignment/{name}"
        result, mask, stats = clean_image(im, valid=valid, **params)
        im.save(outdir / "original" / name)
        result.save(outdir / "cleaned" / name)
        mask.save(outdir / "protected" / name)
        review_panel(im, result, outdir / "review" / name)
        orig_row["image_path"] = f"original/{name}"
        clean_row["image_path"] = f"cleaned/{name}"
        records.append({"system_id": row["id"], "source_page": row["source_page"],
                        "source_system": row["source_system"], "input": relative(src, outdir),
                        "input_fingerprint": before[src], **stats})
    original_plan["processing"] = {"mode": "original_grayscale", "cleanup_applied": False}
    cleaned_plan["processing"] = {"mode": "conservative_background_cleanup", "cleanup_applied": True,
                                   "parameters": params, "report": "cleanup-report.json"}
    require(all(fingerprint(p) == fp for p, fp in before.items()), "An input changed during cleanup")
    write_json(outdir / "original-plan.json", original_plan)
    write_json(outdir / "cleaned-plan.json", cleaned_plan)
    report = {"algorithm": "paper-normalization-v1", "systems": records, "inputs_unchanged": True,
              "source_fingerprint": before[source], "parameters": params,
              "still_required": ["Review faint marks and retained noise at native resolution",
                                 "Review crop boundaries; cleanup never proves crops correct",
                                 "Build both plans, measure final staves and compare all pages"]}
    write_json(outdir / "cleanup-report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["image", "plan"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--strength", type=float, default=1.0)
    parser.add_argument("--protect", type=int, default=180)
    parser.add_argument("--tile", type=int, default=128)
    parser.add_argument("--radius", type=int, default=1)
    args = parser.parse_args()
    params = {k: getattr(args, k) for k in ["strength", "protect", "tile", "radius"]}
    if args.kind == "plan":
        clean_plan(args.source, args.output_directory, **params)
    else:
        src, out = args.source.resolve(), args.output_directory.resolve()
        require(not out.exists(), "Choose a new output directory")
        fp = fingerprint(src)
        original = read_image(src)
        cleaned, mask, report = clean_image(original, **params)
        out.mkdir(parents=True)
        original.save(out / "original.png")
        cleaned.save(out / "cleaned.png")
        mask.save(out / "protected.png")
        review_panel(original, cleaned, out / "comparison.png")
        require(fingerprint(src) == fp, "Source changed")
        report.update({"input_fingerprint": fp, "input_unchanged": True})
        write_json(out / "cleanup-report.json", report)
    print(json.dumps({"output": str(args.output_directory.resolve())}, ensure_ascii=True))


if __name__ == "__main__":
    main()
