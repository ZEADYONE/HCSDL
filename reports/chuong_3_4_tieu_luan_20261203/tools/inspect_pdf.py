"""Render actual Word-generated PDF pages and report text/layout checks."""
from pathlib import Path
import sys,json,re
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_20261203'
sys.path.insert(0,str(OLD/'tools/vendor'))
import pymupdf as fitz
from PIL import Image,ImageDraw,ImageFont
BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN'

def main():
    target=OUT/'evidence/layout_review';target.mkdir(exist_ok=True)
    pdf=fitz.open(OUT/(BASE+'.pdf'));pages=[];fontset=set();overflow=[];alltext=[]
    for i,p in enumerate(pdf):
        text=p.get_text();alltext.append(f'\n--- TRANG {i+1} ---\n'+text)
        spans=[s for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
        for s in spans:
            fontset.add((s['font'],round(s['size'],2)))
            # Exclude page footer; all body content must remain on the page and within printable width.
            x0,y0,x1,y1=s['bbox']
            if x0<60 or x1>p.rect.width-45 or y0<40 or y1>p.rect.height-15:overflow.append(dict(page=i+1,text=s['text'],bbox=list(s['bbox'])))
        path=target/f'page_{i+1:02d}.png';p.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(path)
        labels=re.findall(r'\([34]\.\d+\)',text)
        pages.append(dict(page=i+1,text_length=len(text),equation_labels=labels,first_lines=text.splitlines()[:4],png=str(path.relative_to(OUT))))
    thumbs=[];font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',20)
    for a in range(0,len(pages),12):
        subset=pages[a:a+12];sheet=Image.new('RGB',(4*240,3*360),'white');draw=ImageDraw.Draw(sheet)
        for j,row in enumerate(subset):
            im=Image.open(OUT/row['png']);im.thumbnail((230,325));x=(j%4)*240+(240-im.width)//2;y=(j//4)*360
            sheet.paste(im,(x,y+24));draw.text((x+5,y),str(row['page']),font=font,fill='black')
        sheet.save(target/f'contact_{a//12+1:02d}.png')
    (target/'pdf_text.txt').write_text(''.join(alltext),encoding='utf-8')
    report=dict(pages=len(pages),fonts=sorted(fontset),page_details=pages,overflow=overflow,replacement_characters=sum(t.count('\ufffd') for t in alltext))
    (OUT/'evidence/pdf_layout_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(pages=len(pages),fonts=sorted(fontset),overflow=overflow,replacement_characters=report['replacement_characters']),ensure_ascii=False))

if __name__=='__main__':main()
