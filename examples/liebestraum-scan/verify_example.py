"""Independent final-PDF measurements, unchanged-ink checks and visual artifacts."""
import argparse
import io
import json
from pathlib import Path
import sys

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/"skills/score-reflow/scripts"))
from clean_scan import fingerprint, require, write_json


def measure(a,guess,dguess,x0,x1):
    prof=np.maximum(0,200-a[:,x0:x1].astype(float)).mean(axis=1)
    prof=np.convolve(prof,np.ones(3)/3,mode="same")
    ys=np.arange(round(guess)-16,round(guess)+17,.5)
    best=None
    for d in np.arange(dguess-2,dguess+2.01,.1):
        lines=ys[:,None]+np.arange(5)*d
        between=ys[:,None]+(np.arange(4)+.5)*d
        v=np.interp(lines,np.arange(len(prof)),prof)
        b=np.interp(between,np.arange(len(prof)),prof)
        scores=v.mean(axis=1)-b.mean(axis=1)+v.min(axis=1)*.4
        k=int(scores.argmax())
        if best is None or scores[k]>best[0]:best=(float(scores[k]),float(d*4))
    return best[1]


def page_image(path):
    with fitz.open(path) as src,fitz.open() as dst:
        p=dst.new_page(width=612,height=792);p.show_pdf_page(p.rect,src,0)
        px=p.get_pixmap(dpi=120)
        return Image.frombytes("RGB",(px.width,px.height),px.samples)


def run(out):
    out=out.resolve()
    audit=json.loads((ROOT/"reviewed-crops.json").read_text())
    inputs=json.loads((out/"build-inputs.json").read_text())
    cleanup=json.loads((out/"cleanup/cleanup-report.json").read_text(encoding="utf-8"))
    require(fingerprint(ROOT/"original.pdf")==inputs["source"],"Source fingerprint changed")
    native=[np.asarray(Image.open(out/f"native/page_{i}.png")) for i in range(1,7)]
    measurements=[]; records=[]; outputs={}; protected_total=0
    paper_before=[];paper_after=[];paper_count=[]
    for mode in ["original","cleaned"]:
        preview=out/f"previews-{mode}";preview.mkdir(exist_ok=True)
        thumbnails=[];page_counts=[]
        with fitz.open(out/f"Liebestraum-{mode}-Letter.pdf") as doc:
            require(len(doc)==8,"Expected eight pages")
            index=0
            for pi,page in enumerate(doc,1):
                require(tuple(page.rect)==(0,0,612,792),"Unexpected paper size")
                infos=page.get_image_info(xrefs=True);page_counts.append(len(infos))
                px=page.get_pixmap(dpi=300,colorspace=fitz.csGRAY)
                arr=np.frombuffer(px.samples,np.uint8).reshape(px.height,px.width)
                px.save(preview/f"page_{pi:02}.png")
                if pi==1:px.save(out/f"preview_{mode}_p1.png")
                thumb=Image.fromarray(arr).convert("RGB");thumb.thumbnail((360,470));thumbnails.append(thumb)
                last=None
                for info in infos:
                    r=audit[index];index+=1;ident=r["id"];box=r["crop_native_px"]
                    crop=np.asarray(Image.open(out/f"cleanup/{mode}/system_{ident:03}.png"))
                    original=np.asarray(Image.open(out/f"crops/system_{ident:02}.png"))
                    mask=np.asarray(Image.open(ROOT/r["assignment_mask"])).astype(bool)
                    source=native[r["source_page"]-1][box[1]:box[3],box[0]:box[2]]
                    require(np.array_equal(original[mask],source[mask]),"Source/crop mismatch")
                    require(bool((original[~mask]==255).all()),"Bad padding")
                    embedded=np.asarray(Image.open(io.BytesIO(doc.extract_image(info["xref"])["image"])).convert("L"))
                    require(np.array_equal(embedded,crop),"PDF pixels differ from crop")
                    rect=fitz.Rect(info["bbox"]);scale=rect.width/crop.shape[1]
                    require(abs(scale-rect.height/crop.shape[0])<1e-6,"Non-uniform scaling")
                    require(rect.x0>=10*72/25.4-.01 and rect.x1<=612-10*72/25.4+.01,"Horizontal margin")
                    require(rect.y0>=14*72/25.4-.01 and rect.y1<=792-12*72/25.4+.01,"Vertical margin")
                    if last is not None:require((rect.y0-last.y1)*25.4/72>=10.49,"Overlap/gap")
                    last=rect
                    for st,anchor in enumerate(r["staff_anchors_native_y"],1):
                        expected=(rect.y0+(anchor-box[1])*scale)*300/72
                        x0=round((rect.x0+(1750-box[0])*scale)*300/72)
                        x1=round((rect.x0+(2050-box[0])*scale)*300/72)
                        measured=measure(arr,expected,22.4*scale*300/72,x0,x1)*25.4/300
                        require(7.3<measured<7.7,"Unexpected measured staff size")
                        measurements.append({"mode":mode,"system":ident,"staff":st,"mm":measured})
                    if mode=="cleaned":
                        strong=original<=180
                        require(np.array_equal(crop[strong],original[strong]),"Dark ink changed")
                        require(np.array_equal(crop<=180,strong),"Dark structure changed")
                        require(bool((crop>=original).all()),"Unexpected darkening")
                        protected=np.asarray(Image.open(out/f"cleanup/protected/system_{ident:03}.png"))>0
                        require(np.array_equal(crop[protected],original[protected]),"Protected edge changed")
                        protected_total+=int(protected.sum())
                        paper=mask&~protected&(original>200)&(original<253)
                        paper_before.append(float(original[paper].sum()));paper_after.append(float(crop[paper].sum()));paper_count.append(int(paper.sum()))
                    records.append({"mode":mode,"system":ident,"source_page":r["source_page"],
                                    "source_system":r["source_system"],"output_page":pi,
                                    "rect_pt":list(rect),"effective_dpi":72/scale,"embedded_pixels_match":True})
            require(page_counts==[4,4,4,4,4,4,4,2],"System count/order differs")
        sheet=Image.new("RGB",(1140,1530),"#e5e5e5");d=ImageDraw.Draw(sheet)
        for i,thumb in enumerate(thumbnails):
            x=(i%3)*380;y=(i//3)*510;sheet.paste(thumb,(x+10,y+25));d.text((x+12,y+5),f"{i+1}/8",fill="black")
        sheet.save(out/f"contact_{mode}.png")
        mm=[m["mm"] for m in measurements if m["mode"]==mode]
        outputs[mode]={"pages":8,"systems":30,"page_systems":page_counts,"staff_count_measured":60,
                       "staff_mm_range":[min(mm),max(mm)],"staff_mm_median":float(np.median(mm))}
    before_mm=[]
    for r in audit:
        for anchor in r["staff_anchors_native_y"]:
            px=measure(native[r["source_page"]-1],anchor,22.4,1750,2050)
            before_mm.append(px*(900.47998046875/3752)*min(612/900.47998046875,792/1155.8399658203125)*25.4/72)
    # Same page frame for all three variants. Actual PDF rendering, never generated notes.
    images=[page_image(ROOT/"original.pdf"),page_image(out/"Liebestraum-original-Letter.pdf"),page_image(out/"Liebestraum-cleaned-Letter.pdf")]
    comparison=Image.new("RGB",(1920,920),"#f5f1e9");d=ImageDraw.Draw(comparison)
    try:
        caption_font=ImageFont.load_default(size=23)
    except TypeError:
        caption_font=ImageFont.load_default()
    for i,(label,im) in enumerate(zip(["ORIGINAL SCAN / 6 pages / 5.1 mm","REFLOW ONLY / 8 pages / 7.5 mm","CLEANUP + REFLOW / 8 pages / 7.5 mm"],images)):
        d.text((i*640+20,15),label,fill="#263b36",font=caption_font)
        comparison.paste(im.resize((600,776),Image.Resampling.LANCZOS),(i*640+20,55))
    d.text((20,855),"Same Letter page scale. Dark pixels preserved; some noise remains. No transcription.",fill="#263b36",font=caption_font)
    comparison.save(out/"comparison.png")
    # Fixed source-coordinate details chosen to cover pedal signs, faint markings,
    # low stems, high accents, crossing boundaries and the final ending.
    details=[(1,[1100,1050,1850,1330],"Expression / pedal signs"),
             (3,[1190,2470,1590,2700],"Thin descending stem"),
             (7,[1900,1600,2700,2020],"Fingerings / note dots"),
             (9,[1750,2770,2700,3220],"Cadenza / fine marks"),
             (16,[850,650,1600,1050],"High accents / stem tips"),
             (18,[1000,2020,1800,2470],"Interleaved upper stems"),
             (26,[900,1120,1700,1480],"Lower marks"),
             (30,[2050,3420,2970,4030],"Final slurs / FIN")]
    detail_sheet=Image.new("RGB",(1500,8*440),"#eee")
    for i,(ident,box,label) in enumerate(details):
        r=audit[ident-1];cx,cy,_,_=r["crop_native_px"]
        local=(box[0]-cx,box[1]-cy,box[2]-cx,box[3]-cy)
        for j,mode in enumerate(["original","cleaned"]):
            src=Image.open(out/f"cleanup/{mode}/system_{ident:03}.png")
            clipped=(max(0,local[0]),max(0,local[1]),min(src.width,local[2]),min(src.height,local[3]))
            im=src.crop(clipped).convert("RGB")
            im.thumbnail((730,395));detail_sheet.paste(im,(j*750+10,i*440+35))
            ImageDraw.Draw(detail_sheet).text((j*750+10,i*440+10),f"System {ident}: {label} / {mode}",fill="black")
    detail_sheet.save(out/"detail-review.png")
    for i in range(4):detail_sheet.crop((0,i*880,1500,(i+1)*880)).save(out/f"details_{i+1}.png")
    summary={"version":"0.2.0","source_unchanged":True,"source_fingerprint":inputs["source"],
             "source_pages":6,"source_systems_visually_confirmed":30,"output":outputs,
             "original_Letter_staff_mm_median":float(np.median(before_mm)),
             "cleaned_staff_enlargement_percent":100*(outputs["cleaned"]["staff_mm_median"]/np.median(before_mm)-1),
             "page_pt":[612,792],"render_dpi":300,"effective_dpi":records[-1]["effective_dpi"],
             "protected_pixels":protected_total,"protected_pixels_changed":0,
             "dark_ink_threshold":180,"dark_masks_identical":True,"geometry_changed":False,
             "paper_sample_pixels":sum(paper_count),"paper_mean_gray_before":sum(paper_before)/sum(paper_count),
             "paper_mean_gray_after":sum(paper_after)/sum(paper_count),
             "paper_sample_definition":"Same source pixels >200 and <253, inside reviewed assignment, outside protected mask; an estimate, not semantic paper segmentation.",
             "physical_print_test":False,"ipad_test":False,"visual_review":"pending",
             "limitations":["Gray pixels above 180 may change; automatic invariants do not prove musical equivalence",
                            "Dark speckles are deliberately retained; no despeckling, dewarp or reconstruction"],
             "measurements":measurements,"placements":records}
    require(fingerprint(ROOT/"original.pdf")==inputs["source"],"Source changed")
    write_json(out/"acceptance.json",summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ["measurements","placements","source_fingerprint"]}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory",type=Path)
    run(parser.parse_args().output_directory)
