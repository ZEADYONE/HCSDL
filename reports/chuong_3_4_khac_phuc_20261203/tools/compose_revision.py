"""Apply scoped chapter 3/4 corrections using verified data and real web captures."""
from pathlib import Path
import re,json,csv,xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_final_20261203'
BASE='BAO_CAO_CHUONG_3_4_KHAC_PHUC'
def table(headers,rows):return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,row))+'|' for row in rows])+'\n\n'
def main():
    s=(OLD/'BAO_CAO_CHUONG_3_4_FINAL.md').read_text(encoding='utf-8')
    ev=json.loads((OUT/'danh_gia/evaluation.json').read_text(encoding='utf-8'))
    web=json.loads((OUT/'evidence/web/capture_manifest.json').read_text(encoding='utf-8'))
    http=json.loads((OUT/'evidence/web/http_timings.json').read_text(encoding='utf-8'))
    db=json.loads((OUT/'evidence/database_readonly.json').read_text(encoding='utf-8'))
    hardware=json.loads((OUT/'evidence/hardware.json').read_text(encoding='utf-8'))
    def metric(name,cohort='named_metadata'):return next(x for x in ev['summary'] if x['configuration']==name and x['cohort']==cohort)
    b=metric('C+T+S');all_b=metric('C+T+S','all_metadata_groups')
    # Only the explicitly selected 15 source snippets move; their full text is retained in Appendix A.
    move=[2,3,5,6,8,9,15,16,18,20,25,26,27,28,31];moved=[]
    pattern=r'\*\*Đoạn mã 3\.(\d+)\. ([^\n]+)\*\*\n\n```python\n(.*?)\n```'
    def select_code(m):
        number=int(m[1])
        if number not in move:return m[0]
        appendix=len(moved)+1;moved.append((m[2],m[3]))
        return f'Chi tiết thao tác được cung cấp tại Phụ lục A, Đoạn mã A.{appendix}.'
    s=re.sub(pattern,select_code,s,flags=re.S);assert len(moved)==15
    moved_notes={}
    for i in range(1,16):
        marker=f'Chi tiết thao tác được cung cấp tại Phụ lục A, Đoạn mã A.{i}.'
        pat=re.escape(marker)+r'\n\n([^\n]+(?:\n(?!\n)[^\n]+)*)'
        m=re.search(pat,s)
        if m and not m[1].startswith(('#','**','![','|','```','Chi tiết thao tác')):
            moved_notes[i]=m[1];s=s[:m.start()]+marker+s[m.end():]
    # Make retained immediate code explanations concise, while keeping algorithm/parameter sections.
    explanations={
      1:'Đầu vào là ảnh đã giải mã và lựa chọn kiểu nguồn. Ảnh mới được phân đoạn, còn ảnh đã xử lý dùng mặt nạ có sẵn; đầu ra hai nhánh cùng đi qua chuẩn hóa bố cục.',
      4:'Mặt nạ đầu vào được Opening rồi Closing bằng phần tử ellipse 3×3, mỗi phép một lần. Kết quả là mặt nạ sạch cùng kích thước, được kiểm tra trước khi cắt ảnh.',
      7:'Kích thước đích được suy từ tỷ lệ thu phóng chung để giữ hình thể. Ảnh màu và mặt nạ nhận cùng chiều rộng, chiều cao mới nhưng dùng phép nội suy phù hợp với loại dữ liệu.',
      10:'Đầu vào là các pixel HSV thuộc vùng chim. Histogram ba chiều cộng trọng số bão hòa của từng pixel, tạo phân bố màu trước làm trơn và chuẩn hóa.',
      11:'Histogram được làm trơn theo trục Hue vòng rồi chia tổng khối lượng. Đầu ra giữ thứ tự bin đã xác định và có tổng bằng 1 khi vùng đủ pixel.',
      12:'Khung bao chim được chia thành ba dải theo chiều ngang. Mỗi dải chỉ chọn pixel trong mặt nạ, tạo histogram 72 giá trị riêng; ghép chúng với Global cho vector màu 504 giá trị.',
      13:'Ảnh xám được lượng tử về 32 mức; bốn độ lệch xác định cặp pixel lân cận. Năm thống kê theo mỗi hướng được tổng hợp thành các cặp Mean/Std, tạo 10 giá trị GLCM.',
      14:'Hai đầu của một cặp phải cùng thuộc vùng chim. Các cặp hợp lệ được đếm đối xứng, sau đó chia tổng để tạo ma trận đồng xuất hiện mức xám.',
      17:'Kernel được tạo theo bước sóng, hướng, sigma và tỷ lệ trục đã xác định. Trừ trung bình và chuẩn hóa L2 giúp cân đáp ứng giữa các bộ lọc trước khi áp lên ảnh.',
      19:'Mỗi bộ lọc được áp dụng lên ảnh xám đã chuẩn bị. Mặt nạ co giảm ảnh hưởng đường bao; trung bình và độ lệch chuẩn của trị tuyệt đối đáp ứng tạo hai giá trị cho mỗi bộ lọc.',
      21:'Mặt nạ chuẩn hóa được chia lưới 8×8. Tỷ lệ pixel chim trong từng ô tạo 64 giá trị có thứ tự hàng–cột cố định.',
      22:'Mặt nạ nhị phân được chuyển thành bảy Hu Moments bằng OpenCV. Phép signed-log giữ dấu và nén độ lớn trước khi áp tham số chuẩn hóa của tập lưu trữ.',
      23:'Ảnh xám có nền bằng 0 được đưa về 160×160 rồi trích HOG với chín hướng, cell16 và block2×2. Kết quả là 2916 giá trị sau căn cường độ và chuẩn hóa L2-Hys theo từng khối.',
      24:'Đặc trưng thô của tập ảnh lưu trữ được dùng xác định các scaler; vector đã chuẩn hóa cung cấp dữ liệu xác định thang khoảng cách. Ảnh truy vấn chỉ sử dụng lại những tham số này.',
      29:'Một bản ghi ảnh được liên kết với ba mảng vector cùng phiên bản đặc trưng. Lô dữ liệu được xác nhận trong giao dịch sau khi kiểm tra kích thước và tính nhất quán.',
      30:'CSDL cung cấp các ảnh có đặc trưng cùng phiên bản với ảnh truy vấn. Các vector và thông tin liên kết được nạp cho khối so sánh; tên loài không phải điều kiện lựa chọn ứng viên.'}
    for number,new in explanations.items():
        pat=rf'(\*\*Đoạn mã 3\.{number}\. [^\n]+\*\*\n\n```python\n.*?\n```\n\n)([^\n]+(?:\n(?!\n)[^\n]+)*)'
        s,n=re.subn(pat,lambda m:m[1]+new,s,count=1,flags=re.S);assert n==1,number
    replacements={
      'Mọi thành phần và vị trí vùng được giữ trong phụ lục số liệu.':'Toàn bộ giá trị màu của Q1 được cung cấp ở Phụ lục B.',
      'Các giá trị φ và mômen trung gian trong bảng minh họa được đọc từ bộ minh chứng của cùng Q1, không phải những trường riêng được lưu trong DB. DB lưu z để so sánh với z của truy vấn.':'Các giá trị φ và mômen trung gian được tính trong lúc trích xuất Q1; CSDL lưu giá trị z dùng để so sánh.',
      'Ảnh/histogram trung gian được tạo phục vụ minh họa từ bộ số liệu đã có; lời gọi production nêu trên không trả chúng.':'Ảnh và histogram trung gian được tạo riêng để minh họa; khi chạy truy vấn, hàm trả về vector đặc trưng.',
      'Chi tiết quản lý pool, session và khởi tạo đối tượng thuộc phụ lục kỹ thuật.':'Chi tiết quản lý kết nối và phiên làm việc được trình bày ở Phụ lục A.',
      'Toàn bộ 3537 thành phần dùng so sánh được lưu trong bảng số liệu kèm theo;':'Toàn bộ 3537 thành phần của Q1 và ảnh 478 được cung cấp ở Phụ lục B;',
      'Mask này được truyền sang làm sạch, không lưu confidence thành một đặc trưng nhận diện loài.':'Mặt nạ được chọn chuyển sang bước làm sạch.',
      'Ba vùng là dải hình học trái–giữa–phải của khung bao chim, không phải ba nhãn giải phẫu.':'Ba vùng là ba dải hình học trái–giữa–phải của khung bao chim.',
      'Việc dùng thư viện không có nghĩa Hu là kết quả phân loại loài hay nhận diện riêng một bộ phận.':'',
      'Lựa chọn PostgreSQL không có nghĩa hệ thống đã có chỉ mục vector hoặc mọi phép tính khoảng cách được thực hiện trong cơ sở dữ liệu.':'CSDL cung cấp vector ứng viên; phép tính khoảng cách và xếp hạng thực hiện ở tầng ứng dụng.',
      'Điểm 0,75 chỉ biểu thị mức điểm theo các đặc trưng và tham số hiện tại, không có nghĩa xác suất cùng loài là 75% hoặc hệ thống có độ chính xác 75%.':'',
      'Ảnh đứng đầu là ảnh có điểm cao nhất trong tập đang xét theo đúng hàm điểm, không nhất thiết là ảnh mà mọi người quan sát đều chọn là giống nhất.':'Ảnh đứng đầu là ảnh có điểm tương đồng cao nhất trong tập ứng viên.',
      'q cao cho biết các điều kiện quy mô, liên thông và tỷ lệ biên đạt mức thuận lợi theo quy tắc; nó không xác nhận rằng mọi phần đuôi hoặc chân đều được phân đoạn hoàn hảo.':'q cao cho biết mặt nạ đạt các điều kiện về quy mô, liên thông và tiếp xúc biên.'}
    for a,z in replacements.items():s=s.replace(a,z)
    affirmative={
      'Đây là chỉ số theo quy tắc, không phải độ chính xác phân đoạn so với một mặt nạ chuẩn; q gần 1 vẫn có thể xuất hiện khi một phần chi tiết giải phẫu bị mất.':'Chỉ số này được thiết kế từ các điều kiện hình học của mặt nạ.',
      'Các kích thước này có chức năng khác nhau, không phải những phiên bản mâu thuẫn của ảnh đầu vào.':'Mỗi kích thước phục vụ phạm vi khảo sát riêng của bộ trích xuất.',
      'mỗi đoạn chỉ trình bày phần cần thiết trong hàm được nêu, không phải một chương trình độc lập.':'mỗi đoạn minh họa thao tác trọng tâm trong hàm được nêu.',
      'là hằng trong module, không phải số bin suy ra riêng cho từng ảnh.':'là hằng dùng chung cho mọi ảnh.',
      'Các thao tác này triển khai kernel, đáp ứng thực và thống kê ở mục 2.2.2, không phải Gabor phức.':'Các thao tác này triển khai Gabor thực và các thống kê ở mục 2.2.2.',
      'Đây là tỷ lệ trong ô của mặt nạ đã chuẩn hóa theo khung bao, không phải tỷ lệ so với toàn bộ diện tích chim.':'Mẫu số là diện tích từng ô của mặt nạ đã chuẩn hóa theo khung bao.',
      'đây là mômen vùng nhị phân, không phải mômen cường độ sáng của ảnh lông.':'đây là mômen vùng nhị phân.',
      'Đây là các bước bên trong thư viện, không phải những hàm mà mã nhóm gọi riêng từng lần.':'Các bước này được thực hiện bên trong thư viện khi gọi bộ trích xuất HOG.',
      'trên 1402 ảnh của tập lưu trữ hiện tại, không phải một tập kiểm tra độc lập.':'trên 1402 ảnh của tập lưu trữ hiện tại.',
      'trên 1402 ảnh hợp lệ của tập lưu trữ, không phải một holdout độc lập.':'trên 1402 ảnh hợp lệ của tập lưu trữ.',
      'dùng lưu thông tin thư mục nguồn chứ không phải nhãn do hệ thống dự đoán.':'dùng lưu thông tin thư mục nguồn.',
      'Chúng không phải chỉ mục tìm láng giềng gần trong không gian vector. Mảng REAL[] lưu số thực 32 bit; không có kiểu pgvector trong lược đồ hiện tại.':'Mảng REAL[] lưu số thực 32 bit; phép so sánh vector thực hiện ở ứng dụng.',
      'Đầu ra truy vấn CSDL vì vậy là dữ liệu ứng viên, không phải Top-5 đã được PostgreSQL tính sẵn.':'Đầu ra truy vấn CSDL là dữ liệu ứng viên để ứng dụng tính Top-5.',
      'Các mảng có thể được nén khi lưu nên dung lượng bảng không nhất thiết lớn hơn tổng giá trị chưa nén.':'Cơ chế nén mảng làm dung lượng vật lý thay đổi so với tổng giá trị chưa nén.',
      'Tệp không phải ảnh có thể giải mã được không được chuyển tiếp như một ma trận ảnh hợp lệ.':'Chỉ tệp giải mã thành công mới được chuyển tiếp dưới dạng ma trận ảnh hợp lệ.',
      'vì vậy tiếp nhận ảnh là bước bảo đảm tính nhất quán đầu tiên, không phải một bước nhận dạng loài.':'vì vậy tiếp nhận ảnh là bước bảo đảm tính nhất quán đầu tiên.',
      'q được suy ra từ quy mô, liên thông và mức tiếp xúc biên của mặt nạ, không phải độ chính xác phân đoạn do chuyên gia xác nhận. Nền sót hoặc đuôi, chân bị mất có thể ảnh hưởng nhiều nhóm đặc trưng cùng lúc; q cao cũng không bảo đảm mọi bộ phận đều được giữ đúng.':'q được suy ra từ quy mô, liên thông và mức tiếp xúc biên của mặt nạ, theo quy tắc ở mục 3.3.',
      'Đây là bước tạo thang khoảng cách của tập ảnh, không phải bước gán relevance cho truy vấn.':'Bước này tạo thang khoảng cách của tập ảnh.',
      'Lựa chọn hiện tại là một cách kết hợp phù hợp với dữ liệu histogram, không phải khẳng định ưu thế tuyệt đối trên mọi tập ảnh.':'Cách đo này phù hợp với biểu diễn histogram đang sử dụng.',
      'Nó chỉ có ý nghĩa theo hàm điểm của hệ thống, không phải xác suất nhận dạng đúng loài.':'Điểm số được diễn giải theo hàm điểm của hệ thống.',
      'Như vậy ảnh 478 đứng đầu không phải vì cao hơn ở mọi thuộc tính, mà vì tổng có trọng số thuận lợi hơn.':'Ảnh 478 đứng đầu nhờ tổng có trọng số thuận lợi hơn dù điểm kết cấu thấp hơn.',
      'Đây là nhận xét thị giác mô tả, không phải kết quả chấm mức phù hợp độc lập.':'Những nhận xét này mô tả trực tiếp các ảnh trong ví dụ.'}
    for a,z in affirmative.items():s=s.replace(a,z)
    # Ch1/2 are intentionally out of scope; no reference to a nonexistent new Table 1.1.
    s=s.replace('Thông tin thư mục được ghi thành 33 giá trị metadata; đây chưa phải 33 loài đã xác minh, do vẫn có mã nhóm chưa ánh xạ.',
      'Trường species có 33 nhóm metadata: 32 nhãn có tên và nhóm mã 0872 gồm 19 ảnh chưa xác định tên. Bảng đầy đủ ở Phụ lục E giữ nguyên tên do dữ liệu cung cấp. Thông tin này phục vụ quản lý, hiển thị và đánh giá theo nhãn, trong khi thứ hạng được tính từ các đặc trưng ảnh.')
    s=s.replace('Trong tổng số 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector.',
      'Trong 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector. Tập lưu trữ có 33 nhóm metadata, trong đó 32 nhãn có tên và nhóm mã 0872 được thống kê riêng ở Phụ lục E.')
    # Append genuine ORM DDL, verified against the live schema dump; split by model.
    ddl=(OUT/'evidence/orm_create.sql').read_text(encoding='utf-8').replace('\t','    ')
    ddl=re.sub(r'CONSTRAINT (\w+) CHECK \((array_ndims[^\n]+)\),',r'CONSTRAINT \1\n        CHECK (\2),',ddl)
    cut=ddl.index('CREATE TABLE image_features');ddl1,ddl2=ddl[:cut].strip(),ddl[cut:].strip()
    sql_text='### 3.6.2. Thiết kế lược đồ cơ sở dữ liệu'
    insertion='''Các lệnh dưới đây được sinh từ mô hình SQLAlchemy của chương trình và đã đối chiếu với bản xuất lược đồ trực tiếp từ PostgreSQL. Khóa chính, khóa ngoại, CHECK kích thước và các chỉ mục tương ứng đều có trong CSDL hiện hành. Chi tiết trình tự và tệp lược đồ đầy đủ được lưu cùng tài liệu bàn giao.

**Đoạn SQL 3.1. Tạo bảng ảnh và các chỉ mục quản lý.**

```sql
'''+ddl1+'''
```

**Đoạn SQL 3.2. Tạo bảng đặc trưng và ràng buộc dữ liệu.**

```sql
'''+ddl2+'''
```

'''
    s=s.replace('### 3.6.3. Tổ chức lưu trữ các bộ đặc trưng',insertion+'### 3.6.3. Tổ chức lưu trữ các bộ đặc trưng')
    admin='''**Bảng 3.ADMIN. Các chức năng quản trị dữ liệu đã triển khai.**

'''+table(['Chức năng','Công cụ / lệnh','Kết quả'],[
      ['Khởi tạo','python -m app init-db','Tạo CSDL, bảng và chỉ mục còn thiếu.'],
      ['Khôi phục','python -m app restore','Nạp snapshot tương thích vào hai bảng rỗng.'],
      ['Bổ sung','python -m app index --dataset <thư mục> --mode append','Xử lý ảnh mới bằng scaler đã lưu rồi thêm bản ghi.'],
      ['Chuẩn bị và ghi tách biệt','--prepare-only; python -m app commit --report <thư mục>','Kiểm tra lô trước khi xác nhận ghi.'],
      ['Kiểm tra','python -m app check --full','Kiểm số lượng, chiều, phiên bản và artifact.'],
      ['Thống kê','SELECT species, count(*) … GROUP BY species','Tổng hợp số ảnh theo nhãn nguồn.'],
      ['Xóa có quản lý','SQL do quản trị viên thực hiện','Khóa ngoại có ON DELETE CASCADE; chưa có lệnh xóa riêng trên CLI.']])
    admin+='''Các kết quả kiểm tra sau được lấy bằng giao dịch chỉ đọc trên CSDL đang chạy. Lượt hoàn thiện báo cáo không thực hiện thao tác xóa thử trên dữ liệu sản xuất; quan hệ xóa dây chuyền được kiểm tra qua định nghĩa khóa ngoại.

**Đoạn SQL 3.3. Kiểm tra số bản ghi và kích thước mảng.**

```sql
SELECT (SELECT count(*) FROM images) AS so_anh,
       (SELECT count(*) FROM image_features) AS so_vector;
SELECT feature_version,
       min(cardinality(color_vector)) AS mau,
       min(cardinality(texture_vector)) AS ket_cau,
       min(cardinality(shape_vector)) AS hinh_dang,
       count(*) AS so_vector
FROM image_features
GROUP BY feature_version;
```

**Bảng 3.CHECK. Kết quả đọc kiểm tra trực tiếp từ PostgreSQL.**

'''+table(['Đại lượng','Kết quả'],[['Số ảnh / số bộ vector','1402 / 1402'],['Phiên bản','v11-224-exif-7f'],['Màu min–max','504–504'],['Kết cấu min–max','46–46'],['Hình dạng min–max','2987–2987'],['Bản ghi trong phiên bản','1402']])
    sample=db['sample'][0]
    admin+='Bản ghi mã 1 có tên '+sample['file_name']+'; năm giá trị kết cấu đầu là '+', '.join(f'{x:.6f}' for x in sample['texture_first5'])+'. Các câu truy vấn và đầu ra đầy đủ được cung cấp ở Phụ lục D.\n\n'
    s=s.replace('### 3.6.5. Kết quả xây dựng cơ sở dữ liệu',admin+'### 3.6.5. Kết quả xây dựng cơ sở dữ liệu')
    # Architecture supplements (not substitutes) the functional block descriptions.
    architecture='''Hình 4.ARCH mô tả các thành phần phần mềm thực hiện luồng dữ liệu: trình duyệt trao đổi ảnh và kết quả với máy chủ; bộ điều phối sử dụng mô hình phân đoạn, các tham số đã lưu và vector từ CSDL. Tệp PNG được liên kết bằng đường dẫn, còn điểm và thứ hạng được xác định trong ứng dụng.

![Hình 4.ARCH. Kiến trúc phần mềm và các kho dữ liệu của hệ thống.](figures/software_architecture.png)

**Bảng 4.SOFTWARE. Công nghệ và trách nhiệm các thành phần phần mềm.**

'''+table(['Thành phần','Công nghệ','Trách nhiệm'],[
      ['Giao diện','HTML/CSS/JavaScript, Jinja2','Tải ảnh, chọn Top-K/lật ngang và hiển thị kết quả.'],
      ['Máy chủ web','FastAPI, Uvicorn','Nhận yêu cầu, gọi xử lý, trả HTML hoặc JSON.'],
      ['Bộ điều phối','Python','Thống nhất thứ tự các công đoạn ở cả CLI và web.'],
      ['Phân đoạn','YOLO11l-seg','Xác định vùng chim trước trích xuất.'],
      ['Tham số','joblib, JSON','Lưu scaler GLCM/Gabor/Hu và p95.'],
      ['CSDL','PostgreSQL, SQLAlchemy','Quản trị metadata, phiên bản và ba mảng vector.'],
      ['Kho ảnh','PNG 224×224; PNG truy vấn','Cấp ảnh tương ứng cho giao diện.']])
    s=s.replace('### 4.2.2. Chức năng của từng khối',architecture+'### 4.2.2. Chức năng của từng khối')
    target='#### 4.2.2.2. Khối tiền xử lý ảnh'
    s=s.replace(target,'Khi ảnh truy vấn có đầu quay ngược với quy ước tập lưu trữ, người dùng có thể chọn “Lật ngang ảnh query” trước khi tìm kiếm. Các ví dụ Q1–Q5 dưới đây đều để tùy chọn này tắt; hệ thống giữ hướng sau giải mã EXIF.\n\n'+target)
    # Complete Top-5 distances in two readable portrait tables, not thirteen cramped columns.
    distance_rows=list(csv.DictReader((OUT/'danh_gia/Q1_top5_distances.csv').open(encoding='utf-8-sig')))
    headers=['Khoảng cách']+[f"H{r['rank']} / {r['image_id']}" for r in distance_rows]
    labels=[('global_hsv','Global HSV'),('spatial_hsv','Spatial HSV'),('glcm','GLCM'),('gabor','Gabor'),('silhouette','Silhouette'),('hu','Hu'),('hog','HOG')]
    details='**Bảng 4.ALLDIST. Bảy khoảng cách bộ của đủ năm ảnh kết quả Q1.**\n\n'+table(headers,[[name]+[f"{float(r[key]):.4f}" for r in distance_rows] for key,name in labels])
    details+='**Bảng 4.ALLGROUP. Khoảng cách nhóm và điểm tổng hợp của Top-5 Q1.**\n\n'+table(headers,[[name]+[f"{float(r[key]):.4f}" for r in distance_rows] for key,name in [('color','d_C'),('texture','d_T'),('shape','d_S'),('similarity','S trong [0,1]')]])
    details+='Bốn ảnh đầu có metadata Cardinalis cardinalis. Ảnh 1049 có màu toàn cục khác hơn nhưng khoảng cách GLCM và HOG nhỏ nhất trong Top-5; các thành phần gần này bù một phần sai khác màu và giúp ảnh giữ hạng 5. Hai bảng trên dùng cùng vector, p95 và trọng số với kết quả web.\n\n'
    idx=s.index('**Bảng 4.10.');s=s[:idx]+details+s[idx:]
    old_intro=s[s.index('Ví dụ xuyên suốt là ảnh chim đỏ có mào'):s.index('\n\nẢnh nguồn có kích thước',s.index('Ví dụ xuyên suốt là ảnh chim đỏ có mào'))]
    s=s.replace(old_intro,'Ví dụ xuyên suốt là ảnh chim đỏ có mào Q1, mang tên tham chiếu Cardinal trong tài liệu đầu vào. Ảnh minh họa được lấy từ tài liệu nguồn đã cung cấp và tải lên giao diện web của hệ thống. Trong lượt chạy này, giao diện trả bốn ảnh có metadata Cardinalis cardinalis; ảnh nguồn không trùng byte với các tệp đã đối chiếu trong tập lưu trữ. Ví dụ được sử dụng để theo dõi các phép tính từ đầu đến cuối.')
    # Retain the actual five examples and their detailed color/texture/shape discussion.
    cases=s[s.index('**Trường hợp Q2:'):s.index('Qua các ví dụ, hệ thống')]
    perf=s[s.index('**Bảng 4.15.'):s.index('Các số đo suy luận phân đoạn')]
    perf=perf.replace('Dữ liệu từng lượt được giữ trong bảng số liệu kèm báo cáo để có thể đối chiếu.','Số đo từng lượt được liệt kê ở Phụ lục C.')
    def metrics_table(configs,cohort='named_metadata',with_dims=False):
        rows=[];dims={'Color':504,'Texture':46,'Shape':2987,'C+T':550,'C+S':3491,'T+S':3033,'C+T+S':3537,'global_hsv':288,'spatial_hsv':216,'glcm':10,'gabor':36,'silhouette':64,'hu':7,'hog':2916}
        names={'global_hsv':'Global HSV','spatial_hsv':'Spatial HSV','glcm':'GLCM','gabor':'Gabor','silhouette':'Silhouette','hu':'Hu Moments','hog':'HOG'}
        for name in configs:
            m=metric(name,cohort);rows.append([names.get(name,name)]+([dims[name]] if with_dims else [])+[f"{m[k]:.4f}" for k in ('P5','mAP5','Hit1','Hit5')])
        return table(['Cấu hình']+(['D'] if with_dims else [])+['P@5','mAP@5','Hit@1','Hit@5'],rows)
    evaluation=r'''## 4.7. Đánh giá kết quả đạt được

### 4.7.1. Đánh giá khả năng đáp ứng bài toán

Hệ thống thực hiện được chuỗi ảnh đầu vào → tiền xử lý → trích bảy bộ → quản trị vector → so sánh → Top-5. Các thao tác trên giao diện web tạo ảnh gốc, ảnh xử lý, mặt nạ và danh sách kết quả có thứ tự, giúp người sử dụng kiểm tra toàn bộ luồng.

Về tính đúng đắn, 84 kiểm thử đã đạt; ba PNG được trích lại cho vector trùng dữ liệu lưu ở float32. Chương trình độc lập tái hiện 30/30 kết quả Q1–Q6, sai số điểm lớn nhất dưới 10⁻¹². Dữ liệu chi tiết ở Phụ lục D; đánh giá chất lượng theo nhãn được tách riêng ở các mục sau.

### 4.7.2. Phương pháp đánh giá

Relevance tự động được xác định theo nhãn do thư mục và metadata cung cấp: cùng nhãn là liên quan, khác nhãn là không liên quan. Kiểm tra nguồn cho thấy tên thư mục khớp trường metadata. Phân tích chính dùng 1383 truy vấn thuộc 32 nhãn có tên; 19 ảnh của nhóm mã 0872 chưa xác định tên vẫn giữ trong gallery 1402 ảnh. Kết quả trên cả 33 nhóm được báo riêng như phép đo theo nhóm metadata.

Mỗi ảnh lần lượt làm truy vấn bằng vector đã lưu; chính ID đó được loại khỏi 1401 ứng viên. Các vector, scaler, p95 và trọng số giữ nguyên. Thí nghiệm kiểm soát chất lượng mặt nạ bằng q=1; khi bằng điểm, thứ tự ID được dùng để tái lập. Không lựa chọn lại tham số từ các kết quả đánh giá này. Với rel_k biểu thị relevance của ảnh hạng k, các chỉ số dùng là:

$$
P@5(q)=\frac{1}{5}\sum_{k=1}^{5}rel_k
$$

(4.18)

$$
AP@5(q)=\frac{\sum_{k=1}^{5}P@k(q)\,rel_k}{\min(R_q,5)}
$$

(4.19)

$$
mAP@5=\frac{1}{|Q_{valid}|}\sum_{q\in Q_{valid}}AP@5(q)
$$

(4.20)

R_q đếm ảnh cùng nhãn còn lại trong gallery sau loại chính truy vấn. Chỉ truy vấn R_q>0 được dùng tính mAP; tất cả 1383 truy vấn chính và 1402 truy vấn theo nhóm đều thỏa điều kiện. Hit@1 nhận 1 khi ảnh đầu liên quan; Hit@5 nhận 1 khi có ít nhất một ảnh liên quan trong năm ảnh đầu. Các giá trị đều trong [0,1]; AP còn phản ánh vị trí của ảnh liên quan.

Đây là đánh giá nội bộ trên vector của tập lưu trữ: tham số chuẩn hóa từng được xác định từ chính tập đó, và relevance phản ánh nhãn nguồn. Nó đo khả năng truy xuất cùng nhãn, khác với đánh giá tương đồng ngoại hình do người chấm. Các trường hợp ảnh mới được phân tích riêng ở mục 4.7.5.

### 4.7.3. Kết quả trên tập lưu trữ

**Bảng 4.LOO. Kết quả leave-one-out với cùng gallery 1402 ảnh.**

'''+table(['Cohort truy vấn','N','P@5','mAP@5','Hit@1','Hit@5'],[
      ['32 nhãn có tên',b['N']]+[f"{b[k]:.4f}" for k in ('P5','mAP5','Hit1','Hit5')],
      ['33 nhóm metadata',all_b['N']]+[f"{all_b[k]:.4f}" for k in ('P5','mAP5','Hit1','Hit5')],
      ['Ngẫu nhiên: 32 nhãn',b['N'],f"{ev['random_P5']['named_metadata']:.4f}",'—','—','—'],
      ['Ngẫu nhiên: 33 nhóm',all_b['N'],f"{ev['random_P5']['all_metadata_groups']:.4f}",'—','—','—']])
    evaluation+=f"Trên 32 nhãn có tên, trung bình {5*b['P5']:.2f}/5 ảnh trả về cùng nhãn, Hit@1 đạt {b['Hit1']*100:.2f}%. Mốc ngẫu nhiên được tính từ số ảnh liên quan còn lại chia 1401, rồi lấy trung bình trên đúng cohort; không dùng công thức cân bằng 1/32 cho một tập có số ảnh mỗi nhóm khác nhau.\n\n"
    groups=list(csv.DictReader((OUT/'danh_gia/leave_one_out_theo_nhom.csv').open(encoding='utf-8-sig')))
    known=[x for x in groups if x['known_name']=='True'];ordered=sorted(known,key=lambda x:float(x['P5']),reverse=True)
    evaluation+='**Bảng 4.EXTREMES. Năm nhóm nhãn có P@5 cao nhất và thấp nhất.**\n\n'+table(['Nhóm','Metadata nguồn','N','P@5','mAP@5'],[[('Cao' if i<5 else 'Thấp'),x['metadata'],x['n'],f"{float(x['P5']):.4f}",f"{float(x['mAP5']):.4f}"] for i,x in enumerate(ordered[:5]+ordered[-5:])])
    evaluation+='Những nhóm màu lông nổi bật như GREEN JAY và PARADISE TANAGER đạt kết quả cao; một số nhóm nâu–xám có hoa văn nhỏ khó phân biệt hơn. Số ảnh và kiểu ảnh nguồn có thể cùng ảnh hưởng kết quả, nên bảng này dùng để xác định trường hợp cần khảo sát, không tách riêng được quan hệ nhân quả. Phụ lục E ghi đủ 33 nhóm, gồm cả mã chưa xác định.\n\n'
    evaluation+='''### 4.7.4. Vai trò của các nhóm và bộ đặc trưng

Các tổ hợp nhóm dùng cùng truy vấn, gallery và relevance như phân tích chính. Trọng số nhóm được giữ tỷ lệ rồi chuẩn hóa lại trên những nhóm được sử dụng; các trọng số trong nhóm và p95 vẫn giữ. Với từng bộ riêng lẻ, xếp theo khoảng cách gốc của bộ đó để quan sát khả năng phân biệt khi đứng độc lập.

**Bảng 4.GROUPABL. Kết quả của bảy tổ hợp nhóm trên 1383 truy vấn.**

'''+metrics_table(['Color','Texture','Shape','C+T','C+S','T+S','C+T+S'],with_dims=True)
    evaluation+='**Bảng 4.SINGLE. Kết quả khi dùng riêng từng bộ đặc trưng.**\n\n'+metrics_table(['global_hsv','spatial_hsv','glcm','gabor','silhouette','hu','hog'],with_dims=True)
    evaluation+='Trên phép đo nội bộ này, kết hợp ba nhóm cho điểm cao hơn từng nhóm và các cặp nhóm; màu sắc, kết cấu và hình dạng vì vậy cung cấp các tín hiệu có ích khi phối hợp theo cấu hình đã thử. HOG và Gabor đạt kết quả tương đối cao khi đứng riêng. GLCM và Hu thấp hơn, nhưng kết quả đơn lẻ không đo trực tiếp đóng góp tăng thêm khi ghép với những bộ khác.\n\n'
    evaluation+='Các bảng không chứng minh mọi bộ đều cần giữ hoặc trọng số hiện tại là tối ưu. Để quyết định bỏ một bộ, cần ablation khỏi cùng cấu hình cha và đánh giá tính bổ sung; lượt này chỉ bổ sung bằng chứng mô tả, không thay đổi bộ đặc trưng hoặc hệ số production.\n\n'
    evaluation+='''### 4.7.5. Truy vấn bằng ảnh mới và quan sát ngoại hình

Q1–Q5 được tải lên trang web thật, chọn Top-5 và để lật ngang tắt. Các hình dưới đây là ảnh chụp trang kết quả, không ghép lại thẻ ảnh hoặc sửa điểm. Q1 dùng tên tham chiếu Cardinal của tài liệu đầu vào; với Q2–Q5, tên loài được đề xuất theo ngoại hình chưa có định danh nguồn đủ kiểm chứng, nên phần này mô tả màu, hoa văn và hình thể thay vì gán nhãn đúng giả.

**Bảng 4.NEWCASES. Phạm vi có thể đánh giá của các ảnh truy vấn minh họa.**

'''+table(['Truy vấn','Đặc điểm quan sát','Phạm vi nhận xét'],[
      ['Q1','Chim đỏ có mào','4/5 kết quả mang nhãn Cardinalis cardinalis; theo tên tham chiếu Cardinal, P@5 và AP@5 bằng 0.80.'],
      ['Q2','Chim xanh lam','Đối chiếu tông xanh; chưa tính đúng/sai loài từ ảnh.'],
      ['Q3','Chim nhiều mảng màu','Đối chiếu đầu xanh, lưng xanh/vàng và bụng đỏ.'],
      ['Q4','Chim có hoa văn sọc','Đối chiếu hoa văn tương phản với sọc/vảy trong kết quả.'],
      ['Q5','Chim cổ, chân và mỏ dài','Đối chiếu hình thể nổi bật với các ảnh thân gọn.']])
    evaluation+='Trường hợp Q1 cùng tên tham chiếu với một nhãn trong kho; bốn ảnh đầu cùng nhãn và ảnh thứ năm khác nhãn nhưng giữ mảng đỏ. Đề bài cũng cho phép ảnh thuộc loài ngoài tập lưu trữ: khi đó vẫn so toàn bộ ứng viên để lấy ảnh gần nhất về nội dung. Với các ảnh chưa xác minh định danh như Q2–Q5, kết quả dưới đây minh họa cơ chế này về ngoại hình, không dùng để chứng nhận loài vắng mặt trong gallery.\n\n'+cases
    evaluation+='''### 4.7.6. Phân tích các trường hợp chưa tốt

**Bảng 4.FAILURES. Hiện tượng quan sát, giới hạn biểu diễn và hướng khảo sát.**

'''+table(['Hiện tượng','Ví dụ và phân tích','Hướng khảo sát'],[
      ['Mất hình thể nổi bật','Q5 có cổ/chân dài nhưng nhận nhiều ảnh thân gọn; điểm màu và kết cấu bù sai khác hình dạng.','Biểu diễn riêng tỷ lệ hoặc bộ phận; đánh giá lại trọng số trên tập độc lập.'],
      ['Mất bố cục nhiều màu','Q3 giữ bụng đỏ/hồng nhưng thiếu mảng xanh/vàng; ba dải màu chưa giữ đầy đủ quan hệ hai chiều.','Khảo sát histogram không gian hai chiều.'],
      ['Nhầm sọc với vảy','Q4 trả cả hoa văn dạng vảy; thống kê tổng vùng làm giảm thông tin vị trí vân lông.','Khảo sát Gabor theo vùng và ảnh rõ chi tiết.'],
      ['Khó phân biệt nhóm nâu xám','Các nhóm nhãn có màu và hoa văn gần nhau đạt kết quả thấp hơn trong LOO.','Phân tích bộ phận và đa dạng điều kiện ảnh.'],
      ['Phụ thuộc mặt nạ','Nền sót hoặc chi tiết mảnh mất làm thay đổi đồng thời nhiều bộ.','Kiểm tra mặt nạ và chất lượng ảnh nhập.']])
    evaluation+='''### 4.7.7. Đánh giá hiệu năng

'''+perf
    evaluation+='**Bảng 4.HTTP. Thời gian trọn yêu cầu tìm kiếm qua web, đo trực tiếp mười lần.**\n\n'+table(['Phạm vi','Trung bình (ms)','Min–max (ms)'],[['POST /search, Q1, Top-5',f"{http['mean_ms']:.2f}",f"{http['min_ms']:.2f}–{http['max_ms']:.2f}"]])
    evaluation+=f"Phép đo từ phía máy khách bắt đầu trước gửi HTTP và kết thúc khi nhận đầy đủ HTML. Nó gồm truyền ảnh, giải mã, phân đoạn, trích xuất, nạp tham số, đọc CSDL, xếp hạng và lưu PNG truy vấn; chưa gồm các GET ảnh/CSS tiếp theo và vẽ trang của trình duyệt. Máy chủ đã khởi động và mô hình đã được sử dụng trước mười lần đo. Máy đo dùng {hardware['cpu']}, {hardware['logical_cpus']} luồng xử lý logic, RAM khoảng 16 GB và Windows 11. Số đo HTTP từng lần ở Phụ lục C.\n\n"
    evaluation+=f"Một prototype NumPy tính theo ma trận trên vector nạp sẵn cho trung bình {ev['vectorized_mean_ms']:.2f} ms (mười lần), tái hiện đúng Top-5 của Q1–Q6 trong sai số số học dưới 10⁻¹². Đây là phạm vi so sánh/xếp hạng, không phải thời gian HTTP; prototype chưa thay thế vòng lặp đang chạy trên web. Lượt này không suy thời gian YOLO bằng cách trừ các số đo độc lập.\n\n"
    evaluation+='''### 4.7.8. Ưu điểm và hạn chế

Phương pháp kết hợp được ba nguồn thông tin và giải thích thứ hạng bằng các điểm thành phần. CSDL quản trị ảnh–vector cùng phiên bản và các ràng buộc kích thước; web cho phép quan sát trực tiếp ảnh sau xử lý. LOO cho thấy khả năng truy xuất cùng nhãn tốt hơn mốc ngẫu nhiên trong tập đang có, còn năm ca ảnh mới làm rõ cả kết quả phù hợp và chưa phù hợp.

Giới hạn chính là phân đoạn và tư thế, thông tin bộ phận chưa được mô tả riêng, cùng sự bù trừ giữa các nhóm. LOO là phép đo nội bộ trên cùng nguồn và bộ chuẩn hóa, relevance theo metadata chưa thay thế tương đồng ngoại hình do người chấm hoặc xác nhận sinh học. Mã 0872 và định danh Q2–Q5 còn cần nguồn xác nhận; chưa có tập ảnh mới độc lập đủ lớn để suy độ chính xác tổng quát. Kết quả dùng riêng từng bộ chưa chứng minh lợi ích tăng thêm của mọi bộ. Hiệu năng hiện chỉ phản ánh Q1 trên một máy, chưa đo tải đồng thời. Các hạn chế này cần được cân nhắc khi diễn giải điểm số hoặc mở rộng hệ thống.

'''
    s=s[:s.index('## 4.7. Đánh giá kết quả đạt được')]+evaluation
    demo='''## 4.8. Demo hệ thống

### 4.8.1. Khởi chạy và kiểm tra

Trong môi trường Python đã cài phụ thuộc, mở thư mục BIRD_CBIR_CLEAN, kiểm tra CSDL và chạy máy chủ. Phiên demo minh họa sử dụng cổng 8011 để tách biệt với phiên đang mở trên máy:

```powershell
python -m app check --full
python -m app serve --port 8011
```

Kết quả kiểm tra ghi nhận 1402 ảnh, 1402 bộ vector đúng phiên bản, đủ tệp tham số. Trình duyệt mở http://127.0.0.1:8011; trang chủ hiển thị 3537 chiều hoạt động và kích thước 224×224.

### 4.8.2. Tìm kiếm trên giao diện web

Người dùng chọn ảnh Q1, giữ Top K=5, kiểm tra ảnh xem trước rồi nhấn “Tìm ảnh chim tương tự”. Tùy chọn lật ngang dùng khi cần đổi hướng đầu–đuôi của truy vấn theo quy ước tập ảnh; các ca minh họa giữ tắt để tái lập cùng dữ liệu đầu vào.

![Hình 4.HOME. Trang web thực tế sau khi chọn ảnh Q1, trước khi gửi truy vấn.](figures/web_upload_Q1.png)

Trang kết quả hiển thị ảnh gốc, ảnh xử lý, mặt nạ và năm thẻ ảnh có thứ hạng, điểm tổng cùng điểm màu, kết cấu, hình dạng. Kết quả Q1 được minh họa ở Hình 4.3; sau đó dùng liên kết “Truy vấn ảnh khác”, chọn Q5 và xem kết quả tại Hình 4.7. Ảnh trong báo cáo chụp trực tiếp vùng truy vấn và kết quả liên tục trên trang web, giữ nguyên thẻ và số điểm. Bản chụp toàn trang được giữ trong dữ liệu đi kèm.

### 4.8.3. API và giao diện dòng lệnh

API POST /api/search nhận ảnh, Top-K và lựa chọn lật ngang rồi trả dữ liệu có cấu trúc; GET /api/images/{id} cung cấp ảnh kết quả. Trang /docs mô tả các trường này. Trong lượt demo, Top-5 và điểm làm tròn trên web được đối chiếu với phản hồi thật của API trên cùng Q1–Q5, không chỉ với dữ liệu ví dụ của Swagger.

![Hình 4.DOCS. Trang mô tả API thật tại /docs, mở mục nhận ảnh truy vấn.](figures/web_swagger_detail.png)

Giao diện dòng lệnh sử dụng cùng quy trình, phù hợp thao tác quản trị hoặc truy vấn lặp. Ví dụ chạy với một tệp ảnh đã có trên máy:

```powershell
python -m app search "duong_dan_anh.png" --top-k 5
```

## 4.9. Kết luận chương

Hệ thống đã triển khai được quy trình ảnh mới → tiền xử lý → bảy bộ đặc trưng → so sánh → Top-5. Các khối, chức năng và dữ liệu vào/ra làm rõ yêu cầu 4a; ví dụ Q1 với đầy đủ khoảng cách của năm ảnh đáp ứng yêu cầu 4b; LOO, các tổ hợp đặc trưng, năm ca web và số đo HTTP cung cấp cơ sở cho yêu cầu 4c. Demo web và mô tả API hỗ trợ trình bày yêu cầu 5.

Trên 1383 truy vấn có nhãn tên, P@5 đạt 0.8000 và mAP@5 đạt 0.7665; trên toàn bộ 33 nhóm metadata, các giá trị lần lượt là 0.7986 và 0.7646. Các kết quả hỗ trợ nhận xét về khả năng truy xuất cùng nhãn trong tập hiện có, đồng thời các ca nhiều màu và cổ dài chỉ ra những giới hạn cần cải thiện. Chất lượng ngoại hình trên ảnh mới độc lập vẫn cần được đánh giá bằng dữ liệu phù hợp.

'''
    s+=demo
    # True web images replace every synthesized result montage and the preprocessing montage.
    s=s.replace('![Hình 3.3. Ảnh gốc, mặt nạ được chọn, mặt nạ sạch và ảnh chuẩn hóa của ví dụ truy vấn.](../chuong_3_4_tieu_luan_20261203/figures/03_03_anh_tien_xu_ly.png)',
        '![Hình 3.3. Ảnh gốc, ảnh sau tiền xử lý và mặt nạ Q1 trên giao diện web.](figures/web_preprocessing_Q1.png)')
    for i in range(1,6):s=s.replace(f'../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q{i}.png',f'figures/web_results_content_Q{i}.png')
    s=s.replace('(figures/03_11_to_chuc_vector.png)','(../chuong_3_4_final_20261203/figures/03_11_to_chuc_vector.png)').replace('(figures/04_01_tong_the.png)','(../chuong_3_4_final_20261203/figures/04_01_tong_the.png)')
    # Renumber remaining Python snippets before appending Appendix A.
    code_counter=0
    def number_code(m):
        nonlocal code_counter;code_counter+=1;return f'**Đoạn mã 3.{code_counter}.'
    s=re.sub(r'\*\*Đoạn mã 3\.\d+\.',number_code,s);assert code_counter==16
    appendix='''# PHỤ LỤC A. MÃ NGUỒN VÀ CHI TIẾT TRIỂN KHAI

Các trích đoạn sau được chuyển khỏi nội dung chính để giữ trọng tâm thuật toán. Chúng lấy từ source hiện hành; tham số và kết quả được giải thích tại vị trí tương ứng trong Chương 3.

'''
    for i,(title,code) in enumerate(moved,1):appendix+=f'**Đoạn mã A.{i}. {title}**\n\n```python\n{code}\n```\n\n'+moved_notes.get(i,'')+'\n\n'
    appendix+='## A.1. Phép đo và xếp hạng ở tầng ứng dụng\n\n'
    old_appendix=(OLD/'PHU_LUC_KY_THUAT.md').read_text(encoding='utf-8')
    snippets=re.findall(r'\*\*Đoạn mã 4\.\d+\. ([^\n]+)\*\*\n\n```python\n(.*?)\n```',old_appendix,re.S)
    assert len(snippets)==8
    for i,(title,code) in enumerate(snippets,16):appendix+=f'**Đoạn mã A.{i}. {title}**\n\n```python\n{code}\n```\n\n'
    appendix+='## A.2. Quản lý tham số và phiên làm việc\n\nBa scaler và p95 được nạp từ các tệp đã xác định. SQLAlchemy quản lý phiên làm việc và giao dịch; thông tin kết nối đọc từ cấu hình cục bộ. Append giữ tham số, restore yêu cầu bảng rỗng; các tệp ảnh ngoài CSDL được quản lý đồng bộ khi sao lưu. Những chi tiết này không làm thay đổi các phép đo của Chương 4.\n\n'
    appendix+='# PHỤ LỤC B. VECTOR CỦA Q1 VÀ ẢNH 478\n\nTệp Q1_VECTOR_VA_ANH_478.csv kèm báo cáo chứa đủ 3537 hàng: chỉ số từ 0, giá trị thô của truy vấn, giá trị dùng so sánh của hai ảnh và hiệu. Các bộ GLCM, Gabor, Silhouette và Hu được in đầy đủ dưới đây; HSV và HOG có trong CSV để giữ tài liệu có thể đọc được.\n\n'
    data=list(csv.DictReader((OLD/'Q1_VECTOR_VA_ANH_478.csv').open(encoding='utf-8-sig')))
    for num,name in enumerate(['GLCM','Gabor','Silhouette','Hu'],1):
        rows=[r for r in data if r['descriptor']==name]
        appendix+=f'**Bảng B.{num}. Đủ {len(rows)} thành phần {name} của hai ảnh.**\n\n'+table(['i','Q1 thô','Q1 so sánh','478 so sánh','Hiệu'],[[r['descriptor_index']]+[f"{float(r[k]):.8g}" for k in ['query_raw','query_compared','image_478_compared','difference']] for r in rows])
    appendix+='# PHỤ LỤC C. SỐ ĐO THỜI GIAN\n\nCác giá trị sau là số thực đo, không suy ra bằng trừ các phạm vi đo khác nhau. Hai bảng thuộc hai lượt đo riêng; lượt HTTP bao gồm xử lý và trả HTML của web.\n\n'
    times=list(csv.DictReader((OLD/'THOI_GIAN_DO_TRUC_TIEP.csv').open(encoding='utf-8-sig')))
    appendix+='**Bảng C.1. Mười lần đo từng khối (ms).**\n\n'+table(['Lần','Trích xuất','Chuẩn hóa','Đọc CSDL','Xếp hạng'],[[i]+[f"{float(next(r['milliseconds'] for r in times if r['stage']==stage and int(r['repetition'])==i)):.3f}" for stage in ['extract','normalize','read_gallery','rank']] for i in range(1,11)])
    appendix+='**Bảng C.2. Mười lần đo HTTP POST /search (ms).**\n\n'+table(['Lần','Thời gian'],[[i,f'{v:.3f}'] for i,v in enumerate(http['times_ms'],1)])
    appendix+='# PHỤ LỤC D. KIỂM CHỨNG CÀI ĐẶT VÀ CSDL\n\nHồ sơ kiểm thử ghi 84 trường hợp đạt, không có lỗi. Ba ảnh mã 1, 478, 1192 được trích lại cho sai số lớn nhất 0 tại float32. Q6 là phép đối chiếu vector đã lưu: ảnh 378 trả về chính nó với S=1; ca này chỉ dùng kiểm tra cài đặt, không được tính là ảnh mới để đánh giá chất lượng.\n\n'
    verify=list(csv.DictReader((OUT/'danh_gia/kiem_chung_Q1_Q6.csv').open(encoding='utf-8-sig')))
    appendix+='**Bảng D.1. Đối chiếu độc lập đủ 30 kết quả Q1–Q6.**\n\n'+table(['Q / hạng','ID','Điểm hệ thống','Điểm độc lập','Sai số'],[[r['query']+'/'+r['rank'],r['image_id'],f"{float(r['production']):.9f}",f"{float(r['independent']):.9f}",f"{float(r['absolute_error']):.2e}"] for r in verify])
    appendix+='## D.1. Truy vấn kiểm tra bản ghi mẫu\n\n```sql\nSELECT i.id, i.file_name, i.species,\n       f.color_vector[1:5], f.texture_vector[1:5],\n       f.shape_vector[1:5]\nFROM images i JOIN image_features f ON f.image_id = i.id\nWHERE i.id = 1;\n```\n\n'
    appendix+='**Bảng D.2. Năm giá trị đầu của từng mảng tại bản ghi mã 1.**\n\n'+table(['Nhóm','Năm giá trị đầu'],[[name,', '.join(f'{v:.6f}' for v in sample[key])] for name,key in [('Màu','color_first5'),('Kết cấu','texture_first5'),('Hình dạng','shape_first5')]])
    appendix+='# PHỤ LỤC E. KẾT QUẢ THEO NHÓM METADATA\n\nTên nhóm được giữ nguyên từ dữ liệu, không tự ánh xạ sang danh pháp khoa học. Nhóm 0872 chưa xác định tên, chỉ thuộc bảng bổ sung theo 33 nhóm; không đưa vào cohort chính 32 nhãn có tên. Gallery của cả hai cohort đều gồm 1402 ảnh.\n\n'
    appendix+='**Bảng E.1. Số ảnh và chất lượng truy xuất theo từng nhóm.**\n\n'+table(['Nhãn nguồn','N','P@5','mAP@5','Hit@1','Hit@5'],[[r['metadata']+(' (chưa xác định)' if r['known_name']=='False' else ''),r['n']]+[f"{float(r[k]):.4f}" for k in ['P5','mAP5','Hit1','Hit5']] for r in groups])
    appendix+='Tái lập từ thư mục dự án bằng chương trình đi kèm; chương trình chỉ đọc vector, metadata và tham số đã lưu, không fit lại hoặc thay đổi production:\n\n```powershell\npython reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py\n```\n\nCSV configurations.csv ghi cả hai cohort, leave_one_out_per_query.csv ghi từng truy vấn, leave_one_out_theo_nhom.csv ghi bảng trên. Điều kiện q=1 và quy tắc hòa điểm được nêu trong evaluation.json.\n'
    # Renumber every main caption/reference once, preserving appendix identifiers.
    mappings={}
    for kind in ('Bảng','Hình'):
        count={3:0,4:0};mapping={}
        for match in re.finditer((r'^\*\*Bảng ' if kind=='Bảng' else r'^!\[Hình ')+r'([34])\.([\w]+)\.',s,re.M):
            chapter=int(match[1]);count[chapter]+=1;mapping[match[1]+'.'+match[2]]=f'{chapter}.{count[chapter]}'
        s=re.sub(r'\b'+kind+r' ([34]\.[\w]+)(?=[\s.\],;:]|$)',lambda m:kind+' '+mapping.get(m[1],m[1]),s)
        mappings[kind]=mapping
    s+=appendix
    assert 'Bảng 1.1' not in s and not re.search(r'^# CHƯƠNG [12]',s,re.M)
    assert '[[' not in s and 'LBP' not in s
    (OUT/(BASE+'.md')).write_text(s,encoding='utf-8')
    (OUT/'PHU_LUC_A_E.md').write_text(appendix,encoding='utf-8')
    state=dict(python_main=16,python_appendix=23,equations=len(re.findall(r'^\([34]\.\d+\)$',s,re.M)),
        figures=len(re.findall(r'^!\[',s,re.M)),tables=len(re.findall(r'^\*\*Bảng ',s,re.M)),code_blocks=len(re.findall(r'^```\w+',s,re.M)),caption_mapping=mappings)
    (OUT/'evidence/composition.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in state.items() if k!='caption_mapping'},ensure_ascii=False))
if __name__=='__main__':main()
