"""Check this example's PDF geometry and create same-scale previews.

Requires PyMuPDF, numpy, Pillow. Detection thresholds are example-specific.
"""
from pathlib import Path
import json
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DPI = 300


def groups_of_five(ys, min_gap, max_gap, tolerance):
    groups, i = [], 0
    while i+4 < len(ys):
        part = ys[i:i+5]
        gaps = np.diff(part)
        if min_gap < np.mean(gaps) < max_gap and max(gaps)-min(gaps)<tolerance:
            groups.append(part)
            i += 5
        else:
            i += 1
    return groups


def geometry(page):
    drawings = page.get_drawings()
    ys = sorted(set(round(i[1].y,3) for d in drawings for i in d['items']
                    if i[0]=='l' and abs(i[1].y-i[2].y)<.02 and abs(i[1].x-i[2].x)>250))
    staves = groups_of_five(ys,3,6,.02)
    assert len(staves)%2 == 0
    measures = []
    for k in range(0,len(staves),2):
        candidates = []
        for staff in staves[k:k+2]:
            candidates.append([(d['rect'].x0+d['rect'].x1)/2 for d in drawings
                if d['rect'].width<2.5 and abs(d['rect'].y0-staff[0])<.4
                and abs(d['rect'].y1-staff[-1])<.4])
        xs = sorted(set(round(x,2) for x in candidates[0]
                        if any(abs(x-y)<.2 for y in candidates[1])))
        clusters = []
        for x in xs:
            if not clusters or x-clusters[-1][-1]>5:
                clusters.append([x])
            else:
                clusters[-1].append(x)
        measures.append(len(clusters))
    return staves, measures


def raster(page):
    pix=page.get_pixmap(dpi=DPI,colorspace=fitz.csGRAY,alpha=False)
    return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)


def main():
    source=fitz.open(ROOT/'original.pdf')
    output=fitz.open(ROOT/'reflow/arabesque-3bars.pdf')
    source_staffs, source_counts=geometry(source[0])
    assert source_counts==[6,7,6,7,7]
    counts, heights, margins, pages=[],[],[],[]
    for index,page in enumerate(output,1):
        assert list(page.rect)==[0,0,612,792]
        assert not page.get_image_info()
        staffs,bars=geometry(page)
        assert all(n==3 for n in bars)
        counts.append(bars)
        a=raster(page)
        projection=(a<180).sum(axis=1)
        selected=np.where(projection>a.shape[1]*.65)[0]
        runs=np.split(selected,np.where(np.diff(selected)>1)[0]+1)
        centers=[float(np.average(run,weights=projection[run])) for run in runs if len(run)]
        rendered=groups_of_five(centers,18,25,1.8)
        assert len(rendered)==len(staffs)
        heights.extend((g[-1]-g[0])*25.4/DPI for g in rendered)
        yy,xx=np.where(a<200)
        bounds=[float(xx.min()*25.4/DPI),float(yy.min()*25.4/DPI),
                float((a.shape[1]-1-xx.max())*25.4/DPI),
                float((a.shape[0]-1-yy.max())*25.4/DPI)]
        assert min(bounds)>=8, bounds
        margins.append(bounds)
        text=page.get_text()
        assert str(index) in page.get_text(clip=fitz.Rect(0,0,612,80)).split()
        assert 'Public Domain' in output[0].get_text()
        assert 'Bas Wassink' in output[-1].get_text()
        image=Image.fromarray(a)
        image.save(ROOT/f'page_{index:02}.png',dpi=(DPI,DPI))
        if index==1:image.save(ROOT/'preview_p1.png',dpi=(DPI,DPI))
        thumb=image.convert('RGB');thumb.thumbnail((360,480));pages.append(thumb)
    assert [len(x) for x in counts]==[4,4,3]
    assert sum(sum(x) for x in counts)==sum(source_counts)==33
    old_mm=float(np.median([s[-1]-s[0] for s in source_staffs])*25.4/72)
    old_fit=old_mm*min(612/source[0].rect.width,792/source[0].rect.height)
    new_vector=float(np.median([s[-1]-s[0] for p in output for s in geometry(p)[0]])*25.4/72)
    data={'paper_pt':[612,792],'source_system_count':5,'output_system_count':11,
          'source_measures_per_system':source_counts,'output_measures_per_system':counts,
          'source_and_output_printed_measure_count':[33,33],
          'source_A4_staff_mm':old_mm,'source_Letter_fit_staff_mm':old_fit,
          'output_vector_staff_mm':new_vector,'output_300dpi_staff_mm':[min(heights),max(heights)],
          'enlargement_percent_vs_original_Letter_fit':(new_vector/old_fit-1)*100,
          'ink_margins_mm_left_top_right_bottom':margins,
          'output_is_vector':True,'physical_print_test':False,
          'mode':'Authorized re-engraving from original source; not pixel-preserving PDF crops',
          'checks_not_proved_by_MIDI':'Fingerings, slurs, text and repeat notation are additionally checked by unchanged music definitions and visual review.'}
    (ROOT/'pdf-validation.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    contact=Image.new('RGB',(1140,520),'#e4e4e4');draw=ImageDraw.Draw(contact)
    for index,im in enumerate(pages):
        draw.text((index*380+10,5),f'{index+1} / 3',fill='black');contact.paste(im,(index*380+10,25))
    contact.save(ROOT/'contact_sheet.png')
    fitted=fitz.open();p=fitted.new_page(width=612,height=792)
    p.show_pdf_page(p.rect,source,0,keep_proportion=True)
    before=Image.fromarray(raster(p)).convert('RGB')
    after=Image.open(ROOT/'preview_p1.png').convert('RGB')
    sheet=Image.new('RGB',(1304,940),'#e7e9ec');draw=ImageDraw.Draw(sheet)
    try:
        font=ImageFont.truetype('arial.ttf',20);small=ImageFont.truetype('arial.ttf',15)
    except OSError:font=small=ImageFont.load_default()
    labels=[('BEFORE: original A4 fitted to Letter','6-7 bars/system | 5.29 mm staff | 1 page'),
            ('AFTER: 3 bars per system','3 bars/system | 7.50 mm staff | 3 pages')]
    for index,im in enumerate([before,after]):
        x=20+index*642
        draw.text((x,20),labels[index][0],font=font,fill='#14213d')
        draw.text((x,49),labels[index][1],font=small,fill='#455168')
        im.thumbnail((612,792));sheet.paste(im,(x,80))
    draw.text((20,895),'Equal physical page scale. Reflowed from the public-domain source; music definitions unchanged.',font=small,fill='#455168')
    sheet.save(ROOT/'comparison.png')
    print(json.dumps(data,indent=2))


if __name__=='__main__':main()
