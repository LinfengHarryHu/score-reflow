"""Lay out reviewed score crops. No OMR, automatic cropping, or printing.

Dependencies: PyMuPDF and Pillow. See references/helper-plan.md.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

MM = 72 / 25.4


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(path):
    stat = path.stat()
    return {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def resolve(base, value):
    path = Path(value).expanduser()
    return (path if path.is_absolute() else base / path).resolve()


def rectangle(value, label):
    require(len(value) == 4 and all(math.isfinite(float(x)) for x in value),
            f"Invalid {label} coordinates")
    rect = fitz.Rect(value)
    require(not rect.is_empty and not rect.is_infinite, f"Empty {label}")
    return rect


def inspect_pdf(source_path, output_path):
    require(source_path != output_path, "Output must not overwrite source")
    require(not output_path.exists(), "Inspection output already exists")
    before = fingerprint(source_path)
    doc = fitz.open(source_path)
    pages = []
    for index, page in enumerate(doc, 1):
        drawings = page.get_drawings()
        candidates = set()
        for drawing in drawings:
            for item in drawing["items"]:
                if (item[0] == "l" and abs(item[1].y - item[2].y) < .02
                        and abs(item[1].x - item[2].x) > page.rect.width * .3):
                    candidates.add(round(item[1].y, 3))
        images = [{key: info[key] for key in
                   ["bbox", "width", "height", "colorspace", "xref"]}
                  for info in page.get_image_info(xrefs=True)]
        pages.append({"page": index, "rect_pt": list(page.rect),
                      "rotation": page.rotation, "drawings": len(drawings),
                      "placed_images": images,
                      "image_resource_count": len(page.get_images()),
                      "has_text": bool(page.get_text().strip()),
                      "long_horizontal_y_candidates_pt": sorted(candidates)})
    require(before == fingerprint(source_path), "Source changed during inspection")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps({"source": str(source_path),
                           "fingerprint": before, "pages": pages,
                           "notice": "Line candidates are NOT verified staves or systems."},
                          ensure_ascii=False, indent=2), encoding="utf-8")


def build(plan_path, outdir):
    plan = read_json(plan_path)
    base = plan_path.parent
    require(plan.get("version") == 1, "Expected plan version 1")
    source_path = resolve(base, plan["source_pdf"])
    before = fingerprint(source_path)
    doc = fitz.open(source_path)
    paper = plan.get("paper", "Letter")
    require(paper in ["Letter", "A4"], "Supported portrait papers: Letter, A4")
    width, height = (612., 792.) if paper == "Letter" else (595.2756, 841.8898)
    margins = plan.get("margins_mm", [8, 14, 8, 17])
    require(len(margins) == 4 and all(float(x) >= 0 for x in margins),
            "Margins must be [left, top, right, bottom], in mm")
    left, top, right, bottom = [float(x) * MM for x in margins]
    available_width, available_height = width - left - right, height - top - bottom
    require(available_width > 0 and available_height > 0, "Margins consume page")
    use_footer = bool(plan.get("page_numbers", True))
    require(not use_footer or bottom >= 8 * MM, "Page numbers need >=8mm bottom margin")
    n = plan.get("systems_per_page", 4)
    require(isinstance(n, int) and n > 0, "systems_per_page must be positive integer")
    target = float(plan["target_staff_mm"])
    require(math.isfinite(target) and target > 0, "Invalid target_staff_mm")
    gap = float(plan.get("gap_mm", 16)) * MM
    require(math.isfinite(gap) and gap >= 0, "Invalid gap_mm")
    rows = plan["systems"]
    require(len(rows) > 0 and len(rows) == plan["expected_system_count"],
            "Declared source count differs from plan length")
    require([r["id"] for r in rows] == list(range(1, len(rows) + 1)),
            "IDs must be consecutive 1..N in source order")
    source_order = [(r["source_page"], r["source_system"]) for r in rows]
    require(source_order == sorted(set(source_order)), "Repeated or unordered source systems")
    for page_number in set(x[0] for x in source_order):
        indices = [x[1] for x in source_order if x[0] == page_number]
        require(indices == list(range(1, len(indices) + 1)), "Gap in source system numbering")
    prepared, assets = [], {}
    for row in rows:
        source_index = row["source_page"] - 1
        require(0 <= source_index < len(doc), "Invalid source page")
        reference_height = float(row["staff_height_native"])
        require(math.isfinite(reference_height) and reference_height > 0,
                "staff_height_native must be positive")
        scale = target * MM / reference_height
        kind = row.get("kind", "pdf")
        if kind == "pdf":
            source_page = doc[source_index]
            require(source_page.rotation == 0, "Normalize and verify rotated pages first")
            clip = rectangle(row["clip_pt"], "source clip")
            require(source_page.rect.contains(clip), "Clip outside source page")
            w, h = clip.width * scale, clip.height * scale
            prepared.append({"row": row, "kind": kind, "clip": clip,
                             "w": w, "h": h, "scale": scale})
        elif kind == "image":
            image_path = resolve(base, row["image_path"])
            assets[str(image_path)] = fingerprint(image_path)
            with Image.open(image_path) as image:
                # Crop preparation owns grayscale conversion; do not change pixel data here.
                require(image.mode in ["L", "RGB"], "Use reviewed grayscale/RGB crops without alpha")
                w, h = image.width * scale, image.height * scale
                stream = io.BytesIO()
                image.save(stream, format="PNG")
                image_bytes = stream.getvalue()
            prepared.append({"row": row, "kind": kind, "image_bytes": image_bytes,
                             "w": w, "h": h, "scale": scale,
                             "effective_dpi": 72 / scale})
        else:
            raise ValueError(f"Unknown kind: {kind}")
        require(w <= available_width + .001,
                f"System {row['id']} needs {w/MM:.2f}mm width; available {available_width/MM:.2f}mm. "
                f"Largest staff height with this crop: {target*available_width/w:.3f}mm")
    groups = [prepared[i:i+n] for i in range(0, len(prepared), n)]
    for pn, group in enumerate(groups, 1):
        required = sum(x["h"] for x in group) + gap * (len(group) - 1)
        require(required <= available_height + .001,
                f"Page {pn} needs {required/MM:.2f}mm height; available {available_height/MM:.2f}mm. "
                "Review scale/gap/count; helper will not silently shrink or change requested count.")

    # Validate before creating output. Never overwrite source, plan, or prior deliverables.
    outdir.mkdir(parents=True, exist_ok=True)
    output_names = ["score.pdf", "preview_p1.png", "contact_sheet.png", "verification.json"]
    output_names += [f"page_{i:02}.png" for i in range(1, len(groups)+1)]
    for name in output_names:
        p = (outdir / name).resolve()
        require(p not in [source_path, plan_path] and str(p) not in assets, "Output overlaps input")
        require(not p.exists(), f"Output exists: {p}; choose a fresh output directory")
    output = fitz.open()
    placements = []
    for pn, group in enumerate(groups, 1):
        page = output.new_page(width=width, height=height)
        y = top
        for item in group:
            x = left + (available_width - item["w"]) / 2
            rect = fitz.Rect(x, y, x + item["w"], y + item["h"])
            row = item["row"]
            if item["kind"] == "pdf":
                page.show_pdf_page(rect, doc, row["source_page"] - 1,
                                   clip=item["clip"], keep_proportion=True)
            else:
                page.insert_image(rect, stream=item["image_bytes"], keep_proportion=True)
            placements.append({"system_id": row["id"], "page": pn,
                               "source_page": row["source_page"],
                               "source_system": row["source_system"],
                               "rect_pt": list(rect), "kind": item["kind"],
                               "scale_pt_per_native_unit": item["scale"],
                               "nominal_staff_mm": target,
                               "effective_dpi": item.get("effective_dpi")})
            y += item["h"] + gap
        if use_footer:
            remaining = page.insert_textbox(
                fitz.Rect(width/2-40, height-22, width/2+40, height-5),
                f"{pn} / {len(groups)}", fontname="helv", fontsize=8,
                color=(.35, .35, .35), align=1)
            require(remaining >= 0, "Page number did not fit; refusing silent omission")
    for decoration in plan.get("decorations", []):
        pn = decoration["page"]
        require(1 <= pn <= len(output), "Invalid decoration output page")
        rect = rectangle(decoration["rect_pt"], "decoration")
        require(output[pn-1].rect.contains(rect), "Decoration outside page")
        require(all(not rect.intersects(fitz.Rect(p["rect_pt"])) for p in placements
                    if p["page"] == pn), "Decoration overlaps music")
        if use_footer:
            require(not rect.intersects(fitz.Rect(width/2-40, height-22, width/2+40, height-5)),
                    "Decoration overlaps page number")
        source_index = decoration["source_page"] - 1
        require(0 <= source_index < len(doc), "Invalid decoration source page")
        clip = rectangle(decoration["clip_pt"], "decoration source clip")
        require(doc[source_index].rotation == 0 and doc[source_index].rect.contains(clip),
                "Decoration needs unrotated source and in-page clip")
        output[pn-1].show_pdf_page(rect, doc, source_index, clip=clip, keep_proportion=True)
    processing = plan.get("processing", {"mode": "original_excerpts", "cleanup_applied": False})
    subject = ("Background-cleaned scan excerpts; review against original; print actual size 100%"
               if processing.get("cleanup_applied") else "Original score excerpts; print actual size 100%")
    output.set_metadata({"title": plan.get("title", "Piano score print layout"), "subject": subject})
    output.save(outdir / "score.pdf", garbage=4, deflate=True)
    output.close()
    final = fitz.open(outdir / "score.pdf")
    thumbs = []
    for index, page in enumerate(final, 1):
        require(abs(page.rect.width-width)<.001 and abs(page.rect.height-height)<.001,
                "Unexpected page size")
        if use_footer:
            footer_text = page.get_text(clip=fitz.Rect(width/2-40, height-22,
                                                      width/2+40, height-5))
            require(f"{index} / {len(final)}" in footer_text,
                    "Saved PDF is missing its page number")
        pix = page.get_pixmap(dpi=300, colorspace=fitz.csGRAY, alpha=False)
        pix.save(outdir / f"page_{index:02}.png")
        if index == 1:
            pix.save(outdir / "preview_p1.png")
        thumb = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
        thumb.thumbnail((360, 500))
        thumbs.append(thumb)
    sheet = Image.new("RGB", (3*380, math.ceil(len(thumbs)/3)*535), "#e4e4e4")
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        x, y = (index % 3)*380+10, (index//3)*535
        draw.text((x, y+5), f"{index+1} / {len(thumbs)}", fill="black")
        sheet.paste(thumb, (x, y+25))
    sheet.save(outdir / "contact_sheet.png")
    require(before == fingerprint(source_path), "Source PDF changed")
    require(all(fp == fingerprint(Path(path)) for path, fp in assets.items()), "Crop asset changed")
    result = {"source": str(source_path), "source_fingerprint": before,
              "source_unchanged": True, "plan_system_count": len(rows),
              "placed_system_count": len(placements), "page_count": len(final),
              "systems_per_page": [len(group) for group in groups],
              "page_pt": [width, height], "preview_dpi": 300,
              "gap_mm": gap/MM, "placements": placements, "image_inputs": assets,
              "processing": processing,
              "still_required": ["Visual review of every page and crop edges",
                                 "Independent source/output system count",
                                 "Measured staff height from final render",
                                 "Content preservation including faint annotations"]}
    (outdir / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
    print(json.dumps({"pages": len(final), "systems": len(rows), "output": str(outdir)},
                     ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect")
    inspect.add_argument("source", type=Path)
    inspect.add_argument("output_json", type=Path)
    generate = sub.add_parser("build")
    generate.add_argument("plan", type=Path)
    generate.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    if args.command == "inspect":
        inspect_pdf(args.source.resolve(), args.output_json.resolve())
    else:
        build(args.plan.resolve(), args.output_directory.resolve())


if __name__ == "__main__":
    main()
