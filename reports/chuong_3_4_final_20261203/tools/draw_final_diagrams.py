"""Black/white, Times New Roman academic process diagrams."""
from pathlib import Path
import math,json
from PIL import Image,ImageDraw,ImageFont
OUT=Path(__file__).resolve().parents[1];F=OUT/'figures';F.mkdir(exist_ok=True)
def font(size=42,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('timesbd.ttf' if bold else 'times.ttf'),size)
def center(draw,x,y,text,size=42,bold=False):
    draw.multiline_text((x,y),text,font=font(size,bold),fill='black',anchor='mm',align='center',spacing=9)
def box(draw,x,y,w,h,text,size=42):
    draw.rectangle((x,y,x+w,y+h),outline='black',width=4);center(draw,x+w/2,y+h/2,text,size)
def arrow(draw,points,label=None,at=None):
    draw.line(points,fill='black',width=4)
    a,b=points[-2:];ang=math.atan2(b[1]-a[1],b[0]-a[0]);L=23
    for delta in [-.42,.42]:draw.line([b,(b[0]-L*math.cos(ang+delta),b[1]-L*math.sin(ang+delta))],fill='black',width=4)
    if label and at:
        bounds=draw.textbbox((0,0),label,font=font(35));tw=bounds[2]-bounds[0]
        draw.rectangle((at[0]-tw/2-6,at[1]-24,at[0]+tw/2+6,at[1]+24),fill='white')
        center(draw,*at,label,35)
def main():
    im=Image.new('RGB',(2200,2180),'white');d=ImageDraw.Draw(im)
    center(d,440,42,'CHUẨN BỊ DỮ LIỆU',45,True);center(d,1590,42,'TÌM KIẾM ẢNH',45,True)
    left=['Tập ảnh thu thập','Tiền xử lý\nẢnh và mặt nạ 224 × 224',
        'Trích xuất bảy bộ đặc trưng\n504 + 46 + 2987 giá trị',
        'Xác định μ, s từ tập lưu trữ\nChuẩn hóa đặc trưng',
        'CSDL ảnh và đặc trưng\nVector + mã + liên kết ảnh',
        'Lấy mẫu cặp ảnh lưu trữ\nTính khoảng cách nhóm',
        'Xác định và lưu ba p95\nMàu sắc, kết cấu, hình dạng']
    right=['Tiếp nhận tệp ảnh truy vấn\nMa trận ảnh nguồn H × W × 3',
        'Tiền xử lý ảnh\nẢnh, mặt nạ 224 × 224; q',
        'Trích xuất bảy bộ đặc trưng\n504 + 46 + 2987 giá trị',
        'Chuẩn hóa đặc trưng\nÁp dụng cùng μ, s đã lưu',
        'So sánh với vector từ CSDL\nBảy khoảng cách bộ',
        'Kết hợp theo nhóm\nBa khoảng cách màu, kết cấu, dáng',
        'Chuẩn hóa khoảng cách\nChia p95, giới hạn [0,1]',
        'Tính độ tương đồng\nTrọng số, q → điểm tổng và nhóm',
        'Xếp hạng điểm giảm dần\nChọn tối đa năm ảnh',
        'Hiển thị năm ảnh kết quả\nThứ hạng và điểm tương đồng']
    y0=100;step=195;h=136
    for i,text in enumerate(left):
        y=y0+i*step;box(d,30,y,820,h,text,41)
        if i<len(left)-1:arrow(d,[(440,y+h+6),(440,y+step-8)])
    for i,text in enumerate(right):
        y=y0+i*step;box(d,1170,y,840,h,text,40)
        if i<len(right)-1:arrow(d,[(1590,y+h+6),(1590,y+step-8)])
    for row,label in [(3,'μ, s'),(4,'Vector và thông tin ảnh'),(6,'p95')]:
        yy=y0+row*step+h/2;arrow(d,[(856,yy),(1163,yy)],label,(1010,yy-35))
    box(d,30,1518,820,150,'Trọng số trong nhóm và giữa nhóm\nCác hệ số cấu hình được giữ cố định',40)
    arrow(d,[(856,1586),(1163,1586)],'Trọng số',(1010,1550))
    # q bypasses descriptor extraction, normalization and distance computation.
    arrow(d,[(2016,363),(2142,363),(2142,1535),(2017,1535)])
    center(d,2100,1045,'q',45,True)
    center(d,450,1835,'μ, s và p95 được lưu riêng;\ntruy vấn chỉ sử dụng lại tham số.\nThông tin ảnh được giữ cùng vector\nđể liên kết khi hiển thị kết quả.',40)
    center(d,1100,2130,'Mũi tên: dữ liệu hoặc tham số được chuyển đến khối sử dụng.',37)
    im.save(F/'04_01_tong_the.png',dpi=(300,300))
    im=Image.new('RGB',(1800,1140),'white');d=ImageDraw.Draw(im)
    for y,text in [(40,'Màu sắc: 504 giá trị\nGlobal HSV: 288 (0–287)  |  Spatial HSV: 216 (288–503)'),
        (375,'Kết cấu: 46 giá trị\nGLCM: 10 (0–9)  |  Gabor: 36 (10–45)'),
        (710,'Hình dạng: 2987 giá trị\nSilhouette: 64 (0–63)  |  Hu: 7 (64–70)\nHOG: 2916 (71–2986)')]:
        box(d,35,y,1730,280,text,47)
    center(d,900,1080,'Tổng: 3537 giá trị / ảnh; chỉ số từ 0 trong từng vector.',44,True)
    im.save(F/'03_11_to_chuc_vector.png',dpi=(300,300))
if __name__=='__main__':main()
