from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math
OUT=Path(__file__).resolve().parents[1];F=OUT/'figures';F.mkdir(exist_ok=True)
im=Image.new('RGB',(2000,1280),'white');d=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',42)
def box(x,y,w,h,t):
    d.rectangle((x,y,x+w,y+h),outline='black',width=4)
    size=42;local_font=font
    while max(local_font.getlength(line) for line in t.splitlines())>w-32:
        size-=1;local_font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',size)
    d.multiline_text((x+w/2,y+h/2),t,font=local_font,fill='black',anchor='mm',align='center',spacing=8)
def arrow(points):
    d.line(points,fill='black',width=4);a,b=points[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0])
    for delta in (-.4,.4):d.line([b,(b[0]-22*math.cos(angle+delta),b[1]-22*math.sin(angle+delta))],fill='black',width=4)
box(40,80,510,180,'Trình duyệt\nTải ảnh, hiển thị Top-5')
box(740,80,510,180,'Máy chủ web\nFastAPI / Uvicorn')
box(740,440,510,180,'Bộ điều phối xử lý\nẢnh → đặc trưng → thứ hạng')
box(40,440,510,180,'Giao diện dòng lệnh\nQuản trị và truy vấn')
box(1450,80,510,180,'PostgreSQL\nThông tin ảnh và vector')
box(1450,440,510,180,'Kho ảnh PNG 224×224\nTệp ảnh được CSDL liên kết')
box(40,900,510,180,'Mô hình YOLO11l-seg\nPhân đoạn vùng chim')
box(740,900,510,180,'Tệp tham số chuẩn hóa\nScaler và p95')
box(1450,900,510,180,'Thư mục ảnh truy vấn\nẢnh gốc, xử lý, mặt nạ')
arrow([(555,125),(730,125)]);arrow([(730,210),(555,210)])
d.text((640,55),'Ảnh / yêu cầu',font=font,fill='black',anchor='mm')
d.text((640,305),'HTML / JSON',font=font,fill='black',anchor='mm')
arrow([(995,265),(995,430)]);arrow([(555,530),(730,530)])
arrow([(1255,120),(1440,120)]);arrow([(1440,220),(1255,220)])
arrow([(1705,435),(1705,270)])
d.text((1710,350),'Đường dẫn ảnh',font=font,fill='black',anchor='mm')
arrow([(1255,530),(1370,530),(1370,170),(1440,170)])
arrow([(780,625),(295,890)]);arrow([(995,625),(995,890)]);arrow([(1210,625),(1705,890)])
d.text((1010,1210),'CSDL giữ vector; phép so sánh và xếp hạng thực hiện ở tầng ứng dụng.',font=font,fill='black',anchor='mm')
im.save(F/'software_architecture.png',dpi=(300,300))
