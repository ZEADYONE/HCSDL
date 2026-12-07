"""Inspect the revised PDF without overwriting the original evidence directory."""
from pathlib import Path
import sys,json,re
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT.parent/'chuong_3_4_20261203/tools/vendor'))
import pymupdf as fitz
from PIL import Image,ImageDraw,ImageFont
CHECK=OUT/'_kiem_tra_sau_sua';BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC'
if '--output-base' in sys.argv:BASE=sys.argv[sys.argv.index('--output-base')+1]
if '--check-dir' in sys.argv:CHECK=OUT/sys.argv[sys.argv.index('--check-dir')+1]

def main():
    target=CHECK/'layout_review';target.mkdir(parents=True,exist_ok=True)
    pdf=fitz.open(OUT/(BASE+'.pdf'));pages=[];fonts=set();overflow=[];text=[]
    for i,p in enumerate(pdf):
        text.append(p.get_text())
        for b in p.get_text('dict')['blocks']:
            for line in b.get('lines',[]):
                for span in line['spans']:
                    fonts.add((span['font'],round(span['size'],2)))
                    x0,y0,x1,y1=span['bbox']
                    if x0<60 or x1>p.rect.width-45 or y0<40 or y1>p.rect.height-15:
                        overflow.append(dict(page=i+1,text=span['text'],bbox=list(span['bbox'])))
        dest=target/f'page_{i+1:02d}.png';p.get_pixmap(matrix=fitz.Matrix(1.1,1.1),alpha=False).save(dest)
        pages.append(dict(page=i+1,png=str(dest),first_lines=text[-1].splitlines()[:4]))
    font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',20)
    for a in range(0,len(pages),12):
        sheet=Image.new('RGB',(960,1080),'white');draw=ImageDraw.Draw(sheet)
        for j,row in enumerate(pages[a:a+12]):
            im=Image.open(row['png']);im.thumbnail((230,325));x=(j%4)*240+(240-im.width)//2;y=(j//4)*360
            sheet.paste(im,(x,y+24));draw.text((x+5,y),str(row['page']),font=font,fill='black')
        sheet.save(target/f'contact_{a//12+1:02d}.png')
    (CHECK/'pdf_text.txt').write_text('\n'.join(text),encoding='utf-8')
    data=dict(pages=len(pdf),fonts=sorted(fonts),page_details=pages,overflow=overflow,replacement_characters=sum(t.count('\ufffd') for t in text))
    (CHECK/'pdf_layout_review.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in data.items() if k!='page_details'},ensure_ascii=False))

if __name__=='__main__':main()
