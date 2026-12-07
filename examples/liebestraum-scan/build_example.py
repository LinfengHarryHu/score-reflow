"""Rebuild the reviewed 1850 Liszt scan example into a NEW output directory."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import fitz
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
HELPERS = ROOT.parents[1] / "skills/score-reflow/scripts"
sys.path.insert(0, str(HELPERS))
from clean_scan import clean_plan, fingerprint, require, write_json, relative
from layout_score import build

SOURCE_HASH = "ed89ebffe6d78a6e8cc55a24eb18beaa8054d180356604d0f90b2f64b67de115"


def run(out):
    out = out.resolve()
    require(not out.exists(), "Use a new example output directory")
    source = ROOT / "original.pdf"
    source_fp = fingerprint(source)
    require(source_fp["sha256"] == SOURCE_HASH, "Unexpected source edition/file")
    audit = json.loads((ROOT / "reviewed-crops.json").read_text(encoding="utf-8"))
    require([r["id"] for r in audit] == list(range(1, 31)), "Reviewed example must have 30 systems")
    out.mkdir(parents=True)
    (out / "native").mkdir(); (out / "crops").mkdir()
    rows=[]; mask_fps={}
    with fitz.open(source) as doc:
        require(len(doc) == 6, "Expected six source pages")
        for pi, page in enumerate(doc, 1):
            info = page.get_image_info(xrefs=True)
            require(len(info) == 1 and page.rotation == 0, "Example expects one unrotated full-page image")
            require(max(abs(a-b) for a,b in zip(info[0]["bbox"], page.rect)) < .02,
                    "Image placement differs from reviewed source")
            image = Image.open(io.BytesIO(doc.extract_image(info[0]["xref"])["image"])).convert("L")
            require(image.size == (3752, 4816), "Native size differs from reviewed coordinates")
            image.save(out / "native" / f"page_{pi}.png")
            for r in [r for r in audit if r["source_page"] == pi]:
                raw = np.asarray(image.crop(tuple(r["crop_native_px"])))
                mask_path = ROOT / r["assignment_mask"]
                mask_fps[r["assignment_mask"]] = fingerprint(mask_path)
                mask = np.asarray(Image.open(mask_path)).astype(bool)
                require(mask.shape == raw.shape, "Mask and source crop differ in dimensions")
                crop = np.where(mask, raw, 255).astype(np.uint8)
                name = f"system_{r['id']:02}.png"
                Image.fromarray(crop).save(out / "crops" / name)
                rows.append({"id":r["id"], "source_page":pi,"source_system":r["source_system"],
                             "kind":"image", "image_path":f"crops/{name}", "staff_height_native":89.6,
                             "cleanup_mask_path":relative(mask_path,out)})
    plan = {"version":1,"source_pdf":relative(source,out),
            "title":"Liszt - Liebestraum No.3 - Kistner 1850 - reviewed scan layout",
            "paper":"Letter","margins_mm":[10,14,10,12],"systems_per_page":4,
            "gap_mm":10.5,"target_staff_mm":7.5,"expected_system_count":30,"systems":rows}
    write_json(out / "plan.json",plan)
    write_json(out / "build-inputs.json",{"source":source_fp,"masks":mask_fps})
    clean_plan(out / "plan.json",out / "cleanup",strength=1.0,protect=180,tile=128,radius=1)
    for mode, plan_name, title in [
        ("original","original-plan.json","Original scan / reflow only"),
        ("cleaned","cleaned-plan.json","Conservative background cleanup / reflow")]:
        layout = out / f"{mode}-layout"
        build(out / "cleanup" / plan_name,layout)
        with fitz.open(layout / "score.pdf") as pdf:
            for page in pdf:
                page.insert_text((29,22),"Franz Liszt - Liebestraum No.3",fontname="tiro",fontsize=12)
                page.insert_text((29,33),f"Kistner [1850] / Juilliard / IMSLP #13549 / Public Domain | {title}",fontsize=6)
            pdf.set_metadata({"title":f"Liebestraum No.3 - {title}","author":"Franz Liszt",
                              "subject":"Score Reflow 0.2.0 / Letter portrait / print Actual Size 100%"})
            pdf.save(out / f"Liebestraum-{mode}-Letter.pdf",garbage=4,deflate=True)
    require(fingerprint(source)==source_fp,"Source changed during build")
    require(all(fingerprint(ROOT/p)==fp for p,fp in mask_fps.items()),"Reviewed masks changed")
    print(json.dumps({"example_output":str(out)},ensure_ascii=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory",type=Path)
    run(parser.parse_args().output_directory)
