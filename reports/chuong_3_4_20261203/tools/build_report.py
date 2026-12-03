"""Build complete Vietnamese chapters from frozen, actually executed evidence."""
from pathlib import Path
import json
import math
import statistics
import re
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]


def normalize_prose(text):
    """Mechanical whitespace cleanup; never touch code, formula or inline-code spans."""
    from functools import lru_cache
    task=Path(r'C:\Users\ZEADYONE\.codex\attachments\a96823e1-f848-4bf7-9cf3-835289aa18d7\Pasted text.txt').read_text(encoding='utf-8')
    source=(OUT/'source_word/extracted.md').read_text(encoding='utf-8')
    words=re.findall(r'[A-Za-zÀ-ỹ]+',task+' '+source)
    lex={w.casefold() for w in words if len(w)>1}
    lex.update('API ORM SQL HTTP HTML JSON CSV PNG JPEG RGBA BGRA BGR HSV YOLO GLCM Gabor HOG Hu LBP PCA SVM ANN CLI PK FK DB CPU GPU ASGI UUID FK CASE SELECT REAL ARRAY null false true zero affine loop exact raw mean std phi nu sigma gamma psi float uint int bit cast dtype bins bin block cell cells blocks pixel pixels query gallery candidate candidates descriptor descriptors feature features vector vectors mask masks artifact artifacts scalar scalers scaler p95 p5 qrels score scores metadata version versioned profile production runtime index commit checkpoint checkpointed snapshot restore rebuild prepare append source input output encoder decoder decode crop pad resize width height entropy energy contrast homogeneity correlation convolution filter filter2D magnitude signed log unsigned signedlog classifier embedding train test heldout independent holdout threshold otherwise first last default stable hard hardbin hardfilter histogram norm normalized normalization standardizer percentile quartile min max seed fit transform clip ravel flatten kernels kernel params parameter parameters multiuser float32 float64 uint8 uint16 epsilon dynamic backbone preprocessing segmentation posterior prior probability accuracy latency throughput table code finite nonnegative fallback interpolation angular syntax roundtrip regenerate generated assert elif else return fields types extended double ndarray cellhist fullcellhist population sample deterministic nan inf finite invalid valid readonly read-only lazyload selfmatch self group groupweight subweight subweights selfexclude duplicate SHA foreach weight weights domain benchmark metrics metric nDCG mAP AP Precision Recall PrecisionAt mode method report module modules function entity relationship diagram interface template templates router pytest server lifespan health upload filename file files path hash hashes range mean_ scale_ var_ statistics initialized predictor detect boxes confidence border boundaries config settings configparser infer inference initialize splitter call counter size sizeof relation distribution math coordinate provenance render records true false improve claim guarantee guaranteePositive candidate-generation contrastmean texture shape color Score Top datasets dataset sourcecode direct directness body link likelihood lower upper bootstrap float4 nul unchanged rounding freeze frozen arithmetic bitexact.3 substring stddev clip.2'.split())
    # A technical word already present in normal prose remains intact.
    @lru_cache(None)
    def split_word(word):
        w=word.casefold()
        if w in lex or len(w)<5 or word.isascii():return word
        n=len(word);best={n:[]}
        for i in range(n-1,-1,-1):
            options=[]
            for j in range(i+2,min(n,i+32)+1):
                piece=w[i:j]
                if piece in lex and j in best:options.append([word[i:j]]+best[j])
            if options:best[i]=min(options,key=lambda s:(len(s),-len(s[0])))
        return ' '.join(best[0]) if 0 in best and len(best[0])>1 else word
    pattern=r'(```[\s\S]*?```|\$\$[\s\S]*?\$\$|`[^`\n]+`|\$[^$\n]+\$|!\[[^\]]*\]\([^\n]*?\))'
    pieces=re.split(pattern,text)
    for i in range(0,len(pieces),2):
        s=pieces[i]
        s=re.sub(r'[A-Za-zÀ-ỹ]+',lambda m:split_word(m.group()),s)
        # Digit/word boundaries in prose, preserving compact dimensions like 2916D.
        s=re.sub(r'(\d)(?=[A-CF-Za-zÀ-ỹ])',r'\1 ',s)
        s=re.sub(r'(?<=[À-ỹ])(?=\d)', ' ',s)
        s=s.replace('đán đổi','đánh đổi').replace('đánđổi','đánh đổi').replace('thàn tích','thành tích').replace('thàntích','thành tích')
        pieces[i]=s
    return ''.join(pieces)


def load(p):return json.loads((OUT/p).read_text(encoding='utf-8'))


def fmt(x,d=6):
    if isinstance(x,float):return f'{x:.{d}g}'
    if isinstance(x,(list,tuple)):return ', '.join(fmt(v,d) for v in x)
    return str(x)


def table(headers,rows):
    clean=lambda v:str(v).replace('|',' / ').replace('\n','; ')
    return '\n|'+'|'.join(clean(h) for h in headers)+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(clean(v) for v in row)+'|' for row in rows)+'\n'


def clean_report(text):
    # Only whitespace/style corrections, never dictionary-based resegmentation of code identifiers.
    protected=r'(```[\s\S]*?```|\$\$[\s\S]*?\$\$|`[^`\n]+`|!\[[^\]]*\]\([^\n]*?\))'
    p=re.split(protected,text)
    fixes={'``app/preprocessing/core.py:100` — `load_image``':'`app/preprocessing/core.py:100` — `load_image`',
        'PostgreSQL PostgreSQL':'PostgreSQL','coveragefloat':'coverage float','castfloat32':'cast float32',
        'indexvectorHOG':'index vector HOG','IDtie-break':'ID tie-break','sortPythonstable':'sort Python stable',
        'ORDER BYtrong':'ORDER BY trong','queryLBP':'query LBP','DBz':'DB z','payloadDB':'payload DB',
        'HOG2916':'HOG 2916','COLOR_BGR2 GRAY':'COLOR_BGR2GRAY','COLOR_BGR2 HSV':'COLOR_BGR2HSV',
        'yảnh':'y ảnh','AREAresize':'AREA resize ','indexvector':'index vector ','histogramL1':'histogram L1',
        'ShapeScalar':'Shape Scalar','UIđã':'UI đã','toànHOG':'toàn HOG','cả2':'cả 2','hai2':'hai 2',
        'max / ΔColor /':'max abs ΔColor','max / ΔTexture /':'max abs ΔTexture','max / ΔShape /':'max abs ΔShape'}
    for i in range(0,len(p),2):
        s=p[i]
        for a,b in fixes.items():s=s.replace(a,b)
        words='Chương|ảnh|vùng|thành|tổng|chiều|bước|hơn|năm|cột|biên|độ|trong|hướng|không|toàn|hàng|tạo|ghép|cộng|bằng|gán|clip|trực tiếp|điều kiện|mẫu|chuẩn hóa|liên thông|lưới|nguyên|đủ|chọn|cả|thể|phải|này|variance|mask|canvas|block|cell|histogram|profile|artifacts|zeros|bool|HOG|GLCM|Gabor|Global|Spatial|Hu|Color|Texture|Sil|LBP|vector|PNG|tích|Euclidean|chia|code|số|ảnh|gallery|SQLAlchemy|psycopg|boundary'
        s=re.sub(r'('+words+r')(?=\d)',r'\1 ',s)
        s=re.sub(r'\b(\d+(?:\.\d+)?)\s+([eE][+−-]\d+)',r'\1\2',s)
        s=re.sub(r'(?<=[,;])(?=[A-Za-zÀ-ỹ])',' ',s)
        p[i]=s
    text=''.join(p)
    return text.replace('``app/preprocessing/core.py:100` — `load_image``','`app/preprocessing/core.py:100` — `load_image`')


def main():
    t=load('QUERY_TRACE.json');db=load('evidence/database_schema.json');env=load('evidence/environment.json');storage=load('evidence/storage.json');proof=load('evidence/stored_vector_roundtrip.json');checks=load('evidence/api_checks.json');idx={k.replace('\\','/'):v for k,v in load('evidence/source_index.json').items()};eqs=load('source_word/equations.json')
    sections=[]; formulas=[]
    def add(s):sections.append(s.strip()+'\n')
    def equation(id,latex,file,symbols,io,source):
        formulas.append(dict(id=id,latex=latex,file=file,symbols=symbols,io=io,source=source))
        return f'\n({id})\n\n$$\n{latex}\n$$\n'
    def ref(file,name):
        sym=next((v for v in idx[file]['symbols'] if v['name']==name),None)
        return f'`{file}:{sym["line"] if sym else 1}` — `{name}`'
    add(r'''# CHƯƠNG 3. TRIỂN KHAI TRÍCH XUẤT VÀ QUẢN TRỊ CÁC BỘ ĐẶC TRƯNG TRONG CƠ SỞ DỮ LIỆU

Phạm vi khảo sát: `D:/PROJECT/BIRD_CBIR_CLEAN`, ngày 03/12/2026. Nội dung này là hai chương viết tiếp, không sửa Chương 1–2 hoặc file Word gốc. Kích thước tiền xử lý đang sử dụng là **224×224**, không còn 384×384 như bản Word cũ. Mọi số liệu không ghi “lịch sử” đều lấy từ cấu hình và lần chạy được lưu cùng báo cáo.

Quy ước bằng chứng: **[Mã nguồn]** là hành vi xác nhận từ chương trình; **[Chạy thực tế]** là số liệu thực thi trong vòng khảo sát này; **[Lịch sử]** là thí nghiệm trước đây khác profile; **[Lý thuyết]** là phân tích lợi ích/đánh đổi, không chứng minh tối ưu; **[Chưa xác minh]** là điều chưa đủ căn cứ. Các phân tích lựa chọn phương pháp dưới đây thuộc mức [Lý thuyết] trừ khi ghi rõ kết quả thực nghiệm. Không suy ra quyết định lịch sử của nhóm chỉ từ một giá trị hằng trong code.

## 3.1. Tổng quan quy trình trích xuất đặc trưng

### 3.1.1. Dữ liệu hiện có và đơn vị quản lý

[Chạy thực tế] Thư mục nguồn `D:/PROJECT/DATA_SET` có 1407 file ảnh được chương trình nhận diện theo phần mở rộng. DB đang hoạt động là `bird_cbir_clean_v2`: 1402 bản ghi ảnh và 1402 bản ghi đặc trưng, không có ảnh thiếu feature hoặc feature mồ côi. Có 5 nguồn chưa vào DB; báo cáo nhập `runs/dataset_v2_224_20261203/report.md` ghi nhận chúng không vượt bước phát hiện chim bằng YOLO. Lượt khảo sát này chỉ đối chiếu danh sách, không chạy nhập lại 5 ảnh đó.

Toàn bộ 1402 ảnh đã xử lý được đọc kiểm tra: PNG RGBA, 224×224×4. Kích thước này áp dụng cho canvas đầu ra, không phải kéo giãn bbox chim thành hình vuông. Ảnh gốc có kích thước khác nhau; trường `images.width/height` lưu kích thước gốc sau giải mã và EXIF. Nguồn có 32 thư mục cấp đầu nhưng DB có 33 giá trị `species`, do lấy tên thư mục cha trực tiếp, trong đó có mã số `0872`. Vì vậy không được viết “đã xác minh 33 loài” hoặc kế thừa số “khoảng 200 loài” của Word. Số lượng và hình thức tổ chức hiện tại khác bản thu thập mô tả trước đó; chưa xác minh nguồn gốc sinh học của từng nhóm mới và chưa xác nhận DATA_SET chính là CUB/NABirds được nhắc ở Chương 1.

Một ảnh có hai dạng liên kết: file gốc để truy nguồn và file PNG đã tách nền dùng hiển thị/kiểm chứng; ba mảng số thực lưu biểu diễn nội dung để so sánh. Alpha của PNG lưu mask, không nằm trong vector màu. Nhãn `species` chỉ là metadata, không tham gia tính điểm.

### 3.1.2. Luồng chuẩn bị gallery

![Hình 3.1. Luồng chuẩn bị gallery, đầu vào/đầu ra và module thực hiện.](figures/gallery_flow.png)

Lệnh vào thực tế là `python -m app`: `app/__main__.py` gọi `app.cli.main`. Đối với tạo gallery ban đầu, CLI chỉ cho `index --mode rebuild` khi DB rỗng; `app.datasets.rebuild.index_dataset` duyệt đệ quy, đọc ảnh, gọi `BirdCBIRPipeline.process`, ghi PNG và giữ `FeatureBundle` thô trong danh sách chờ. Khi có ít nhất hai ảnh hợp lệ, `fit_dataset` fit scaler, transform tất cả vector, fit thống kê khoảng cách và ghi DB. Lỗi từng ảnh được ghi log; không dùng mask giả để ép ảnh lỗi vào gallery. Bộ hiện tại được chuyển nguyên PNG/vector/artifact từ profile 224 cùng tên của TEST CSDL sang CLEAN; việc sao chép không đồng nghĩa vừa fit lại hoặc vừa chạy lại YOLO toàn bộ ảnh.

Đối với bổ sung dữ liệu, `app.datasets.incremental.prepare` tải scaler/p95 đã có, giữ `include_lbp=True`, chuẩn bị batch trong thư mục mới. Nguồn đã có đường dẫn hoặc trùng byte SHA-256 bị bỏ qua và ghi lý do. Batch và checkpoint chứa hash nguồn/PNG/artifact, trạng thái và vector. `commit` kiểm tra lại, khóa giao dịch, chỉ INSERT ảnh chưa có, không refit và không cập nhật vector cũ. Phân biệt “đã xử lý/chưa xử lý” dựa trên bản ghi/checkpoint/path/hash và cờ `already_preprocessed`; code không tự đoán một ảnh đã chuẩn hóa chỉ bằng kích thước 224×224.

Đầu ra logic của extractor là Color 504D, Texture 74D, Shape 2987D. Layout tổng 3565D gồm 28 slot LBP duy trì để tương thích, mặc dù LBP không đóng góp điểm. Bảy descriptor trọng số dương cộng lại 3537D. Không có Shape Scalar, PCA, SVM, weighted species-kNN hoặc embedding trong đường truy vấn production hiện tại.

## 3.2. Công cụ, thư viện và môi trường triển khai

[Chạy thực tế] Lần chạy báo cáo sử dụng Python đã cài đủ dependency tại `D:/PROJECT/TEST CSDL/.venv/Scripts/python.exe` nhưng import mã từ **BIRD_CBIR_CLEAN**. CLEAN hiện chưa có `.venv` riêng; vị trí interpreter không làm đổi project/DB. Cần chọn đúng interpreter khi demo; lỗi `No module named sqlalchemy` của Python hệ thống là lỗi môi trường, không phải kết luận DB hỏng.
''')
    roles={
        'numpy':'Mảng float32/64; histogramdd, chuẩn hóa, norm, percentile; không dùng để train classifier.',
        'opencv-python':'imdecode/cvtColor/resize; morphologyEx, connectedComponents; getGaborKernel/filter2D; moments/HuMoments.',
        'scikit-image':'hog, local_binary_pattern (LBP chỉ lưu gallery); HOG được đối chiếu với implementation phiên bản này.',
        'scikit-learn':'StandardScaler cho GLCM/Gabor/Hu, không dùng SVM/classifier trong retrieval.',
        'ultralytics':'YOLO11l-seg đã huấn luyện để phân đoạn vùng bird; version package không phải số thế hệ model.',
        'torch':'Thực thi mạng phân đoạn qua Ultralytics.',
        'sqlalchemy':'ORM, SELECT/JOIN, giao dịch và ánh xạ REAL[]; psycopg là driver PostgreSQL.',
        'psycopg':'Kết nối PostgreSQL qua SQLAlchemy.',
        'fastapi':'UploadFile, Form, kiểm tra request, route JSON/HTML.',
        'uvicorn':'Máy chủ ASGI qua lệnh serve.',
        'pydantic':'Kiểm tra Settings/response; pydantic-settings đọc .env.',
        'pydantic-settings':'Nạp .env tương đối PROJECT_ROOT, kiểm tra tổng trọng số bằng 1.',
        'pillow':'Đọc metadata EXIF orientation, không thay OpenCV trong trích descriptor.',
        'jinja2':'Render trang upload và bảng Top-K.',
        'joblib':'Lưu/tải ba StandardScaler của gallery.'}
    add(table(['Thư viện','Phiên bản thực tế','Vai trò/hàm chính'],[(p,v,roles[p]) for p,v in env['versions'].items()]))
    add(f'''Hệ điều hành: {env['platform']}; Python {env['python'].split()[0]}; PostgreSQL {db['server'][0]['version'].split(' on ')[0]}. Các phiên bản được chụp trong `evidence/environment.json`; không suy rằng mọi máy cài `requirements.txt` không pin sẽ cho số giống tuyệt đối. HOG có thể khác cách gán bin ở implementation khác; OpenCV có khác biệt đọc EXIF giữa định dạng, làm tròn resize và xử lý biên. Vì vậy tái lập phải giữ model, phiên bản thư viện, tham số, scaler/p95 và vector cùng profile, không chỉ giữ tên thuật toán.

## 3.3. Tiền xử lý ảnh và xác định vùng chim

### 3.3.1. Đọc, kiểm tra và định hướng ảnh

{ref('app/preprocessing/core.py','decode_image')} nhận bytes upload; `{ref('app/preprocessing/core.py','load_image')}` đọc file theo đường dẫn Unicode bằng `np.fromfile`. Cả hai gọi `_decode_oriented`, dùng `cv2.imdecode(..., IMREAD_UNCHANGED)`. Đầu vào nén JPEG/PNG/WebP/BMP/TIFF được chuyển thành mảng ảnh, không phải vector đặc trưng. Ảnh màu có thứ tự BGR hoặc BGRA, ảnh xám là H×W; `bgr_and_alpha` đưa về BGR uint8 H×W×3 và alpha H×W nếu có. `_to_uint8` xử lý NaN/Inf, dải [0,1] và clip [0,255] cho trường hợp không phải uint8; ảnh uint8 giữ nguyên.

Pillow đọc tag EXIF 274; các mã 2–8 thực hiện phép lật/xoay tương ứng, mã 1 giữ nguyên. TIFF không áp dụng lần hai vì decoder OpenCV đã xử lý orientation. Metadata lỗi được log và bảo toàn pixels. Đây là tuân thủ hướng hiển thị, **không phải nhận diện đầu/đuôi**. `ORIENTATION_MODE=none`; mặc định `flip_horizontal=False`. Code không bảo đảm mọi chim đầu trái; trách nhiệm chuẩn hóa bố cục thuộc dataset và lựa chọn flip thủ công. Tự đoán đầu bằng hình dáng có thể sai với đuôi vểnh hoặc chim chụp chéo, nhưng hiện không có mô hình đo bộ phận giải phẫu để kiểm chứng hướng.

Bytes rỗng/không giải mã được gây ValueError; API từ chối MIME không bắt đầu `image/` với HTTP415, quá 15 MiB với413 và nội dung ảnh không hợp lệ với422. MIME chỉ là lớp kiểm tra đầu, không thay cho giải mã. Ảnh mới/gallery phải dùng cùng quy tắc EXIF và kích thước; nếu một bên lật còn bên kia không, Spatial/HOG/Silhouette sẽ so vị trí khác nhau.

### 3.3.2. Phân đoạn đối tượng chim

{ref('app/preprocessing/core.py','YoloBirdSegmenter')} lazy-load file `models/yolo11l-seg.pt`, tức YOLO11 **l-seg**, không phải yolo11n hoặc model classification. Input là BGR nguyên kích thước đã giải mã, chưa resize/pad224. `predict(source=image_bgr, conf=0.001, retina_masks=True, verbose=False)` sinh danh sách box/class/confidence/mask. Ngưỡng .001 là hằng trong lời gọi mô hình để lấy ứng viên; ngưỡng chấp nhận bird cuối cùng `.env` là `YOLO_CONFIDENCE=0.05`. Không được ghi hai ngưỡng này thành một.

Code tra tên class bằng `result.names`, chỉ giữ tên `bird` và confidence ≥.05. Box `xyxy` là phát hiện mô hình; bbox để crop cuối được tính lại từ mask đã làm sạch, không lấy nguyên box phát hiện. Mask float Hm×Wm được squeeze, nếu cần resize INTER_LINEAR về H×W gốc, rồi nhị phân `>0.5`. Nếu có nhiều bird, chọn theo confidence nhân căn diện tích tương đối, không chọn theo nhãn loài hoặc độ giống query:
''')
    add(equation('C3-01',r'j^*=\arg\max_j c_j\sqrt{\max(A_j/(HW),10^{-8})}', 'app/preprocessing/core.py:YoloBirdSegmenter.segment','c_j=confidence; A_j=sum(binary); H,W=image_bgr.shape; tên class từ result.names','BGR H×W×3 → mask bool H×W','c_j/A từ YOLO đang chạy; .05 từ Settings; 1e-8 và conf=.001 trong code'))
    add(r'''Ở đây tập argmax chỉ gồm ứng viên bird vượt ngưỡng; nếu rỗng, ném lỗi, không trả toàn bộ khung làm chim. Bộ khóa `threading.Lock` bảo vệ predictor dùng chung do trạng thái inference có thể thay đổi. Trong lần chạy này kích thước inference thực tế được lưu trong `QUERY_TRACE.json/preprocessing/predictor_imgsz`; code không truyền `imgsz=224`. 224 chỉ thuộc normalize đầu ra.

[Lý thuyết] Mask giúp loại màu cây/cành/nền khỏi histogram và giảm gradient không thuộc chim. Nếu không có mask, màu nền có thể lấn át màu lông. Thay thế như threshold nền trắng rẻ hơn nhưng chỉ phù hợp ảnh đã tách nền; alpha có sẵn được dùng khi người gọi khai báo `already_preprocessed=True`. Với ảnh upload mới, code luôn phân đoạn bằng YOLO, kể cả file có alpha. Sai mask vẫn truyền tới mọi descriptor; confidence cao không bảo đảm giữ trọn mỏ/chân/đuôi.

### 3.3.3. Làm sạch mask và đánh giá tính sử dụng được

`clean_mask` chuyển mask thành uint8 0/1, tạo kernel ellipse 3×3 (cỡ chẵn được nâng thành lẻ), MORPH_OPEN rồi MORPH_CLOSE một lần. Opening loại đốm nhỏ nhưng có nguy cơ mất chân/mỏ mảnh; closing lấp lỗ nhỏ nhưng có thể nối vùng gần nhau. Đây là xử lý nhẹ, không phải đảm bảo biên phân đoạn đúng. Bỏ morphology có thể giữ nhiễu; tăng kernel quá mạnh có thể phá chi tiết. Chưa có benchmark IoU mask để chứng minh 3×3 là tối ưu.

`validate_mask` đo tỷ lệ A/(HW), bbox half-open `(x1,y1,x2,y2)`; hợp lệ nếu tỷ lệ ≥.01 và min(width,height)≥8. Connected components với liên thông8 chỉ tính các vùng diện tích ≥max(4, floor(.001A)). Cờ touches_border bật khi tỷ lệ foreground lớn nhất trên một trong bốn cạnh >.35; đây không phải “chỉ cần một pixel chạm mép”. Nhiều component hoặc cờ biên làm giảm điểm, không tự động vô hiệu mask nếu hai tiêu chí diện tích/bbox vẫn đạt.
''')
    add(equation('C3-02',r'q=0.45q_A+0.25q_B+0.20q_C+0.10q_E', 'app/preprocessing/core.py:validate_mask','q_A=min(1,ratio/(2*MASK_MIN_RATIO)); q_B=min(1,min_bbox_dim/(2*MASK_MIN_DIMENSION)); q_C=1 nếu một component, ngược lại max(.25,1/max(1,n)); q_E=.65 nếu cờ biên, ngược lại1','mask H×W → MaskQuality(valid,ratio,n,touches,q)','ratio/bbox/components từ mask; hệ số .45/.25/.20/.10 và .65/.25 trong code, ngưỡng từ .env'))
    add(r'''Mask không hợp lệ có q=0 và `normalize_bird` dừng bằng ValueError. q là heuristic “tính sử dụng được”, không phải phần trăm pixels phân đoạn đúng. Do đó UI hiện “Mask quality 100%” chỉ cho biết heuristic bão hòa, không phải IoU=1. q của query về sau giảm ảnh hưởng nhóm Shape; không dùng chất lượng mask từng ảnh gallery trong fusion.

### 3.3.4. Crop, resize giữ tỷ lệ, pad và ảnh đầu ra

`mask_bbox` lấy min/max tọa độ foreground, max cộng1 để tạo khoảng half-open. `_padded_bbox` nới mỗi bên ceil(.10×w) và ceil(.10×h), chặn trong khung nguồn. Crop ảnh và mask cùng tọa độ; không crop riêng màu rồi resize mask tùy ý.
''')
    add(equation('C3-03',r's=\min(224/w,224/h),\quad w^\prime=\max(1,\min(224,\operatorname{round}(sw))),\quad h^\prime=\max(1,\min(224,\operatorname{round}(sh)))','app/preprocessing/core.py:normalize_bird','w,h=crop_mask.shape đảo thứ tự; s=scale; w′/h′=new_width/new_height; T=Settings.target_size','crop BGR/mask → resize + canvas224','224 từ .env; padding .10 từ .env; phép round Python và clamp trong code'))
    add(r'''Ảnh dùng INTER_AREA khi s<1, INTER_CUBIC khi phóng; mask luôn NEAREST để không trộn nhãn. Canvas BGR zeros224×224, offset mỗi chiều floor((224−kích thước mới)/2); mask bool tương ứng. Cuối cùng đặt màu ngoài mask bằng0, áp dụng flip thủ công nếu yêu cầu. `rgba_image` ghép alpha=255×mask thành BGRA khi ghi OpenCV PNG; trình đọc ảnh khác hiển thị RGBA.

[Lý thuyết] Resize/pad giữ tỷ lệ hình thể và đặt chim giữa ảnh, tốt hơn kéo giãn bbox độc lập hai chiều nếu muốn so hình học. Đổi kích thước 384→224 giảm chi phí/số pixel nhưng có thể mất vân nhỏ; HOG/Gabor lại có kích thước nội bộ160/128 nên không được coi chúng dùng nguyên224. Việc giảm size đã được đồng bộ gallery/scaler/p95 qua profile, chưa có đánh giá relevance độc lập chứng minh224 tốt hơn384.

![Hình 3.2. Dữ liệu thật từ ảnh Word: ảnh truy vấn, mask YOLO, mask sạch và canvas224.](figures/query_preprocessing.png)

## 3.4. Triển khai bảy bộ đặc trưng

Quy ước chung: input là `processed.image` BGR uint8 224×224×3, `processed.mask` bool224×224. Pixel thuộc chim có mask=True; không diễn giải nền zero thành lông đen vì các phép histogram/moment đều sử dụng mask. Mỗi extractor kiểm tra hình dạng/mask không rỗng và xuất float32 hữu hạn. `BirdFeatureExtractor.extract` ghép descriptor thành ba nhóm, `FeatureBundle.validate` kiểm tra chiều và finite. Kích thước và hằng thuật toán nằm trong các module `app/features`, không phải mọi thứ đều chỉnh từ `.env`.

### 3.4.1. Global HSV Histogram — 288D

Module `app.features.color`, hàm `extract_color_features` gọi `cv2.cvtColor(image, COLOR_BGR2HSV)`. HSV OpenCV uint8 có H∈[0,179], S,V∈[0,255]; không dùng H theo độ0..360. `_joint_hsv_histogram` lấy `pixels=hsv[mask]`, giữ từ một pixel trở lên cho Global. 18×4×4 bin phủ các khoảng [0,180),[0,256),[0,256); H bước10, S/V bước64. `histogramdd` thực hiện đếm chung H/S/V, không ghép ba histogram biên độc lập.
''')
    add(equation('C3-04',r'w(p)=a+(1-a)\frac{S(p)}{255},\quad C_{hsv}=\sum_{p\in\Omega}w(p)\,\mathbf{1}[p\mapsto(h,s,v)]','app/features/color.py:_joint_hsv_histogram','S(p)=pixels[:,1]; saturation_weights=w; histogram=C; Ω=mask true; h/s/v là chỉ số bin, không phải giá trị H/S/V','HSV uint8 + mask → weighted count288','a=.10 hardcoded; .90=1−a; bins=(18,4,4) hằng; S do cvtColor từ processed.image'))
    add(equation('C3-05',r'\widetilde C_{hsv}=bC_{hsv}+\frac{1-b}{2}C_{(h-1)\bmod H_b,s,v}+\frac{1-b}{2}C_{(h+1)\bmod H_b,s,v},\quad f_i=\frac{\widetilde C_i}{\sum_j\widetilde C_j}','app/features/color.py:_joint_hsv_histogram','histogram trước/sau np.roll; H_b=18 Global hoặc12 Spatial; f=histogram sau /=total','weighted counts → smoothing chỉ Hue → histogram L1 float32','b=.50 hardcoded; hai lân cận=.25; np.roll axis0; total tính từ histogram đã ravel'))
    add(r'''Trọng số Saturation là của **pixel**, không phải trọng số nhóm Color. Pixel S≈0 có Hue thiếu ổn định nhưng vẫn giữ w≥.1 để không xóa hoàn toàn thông tin sáng/tối. Làm trơn vòng nối bin đỏ gần0 và179, không làm trơn theo S hoặc V trong implementation này. Nó giảm nhạy với Hue gần ranh nhưng làm giảm sắc nét phân biệt các bin kề. Thay thế đếm đều hoặc kernel rộng hơn là phương án hợp lý cần ablation; chưa có bằng chứng18bin, a=.1, b=.5 tối ưu trên dataset mới.

Kết quả cuối là phân bố không âm, tổng≈1 nếu đủ pixels, flatten C-order `i=16h+4s+v`; đưa vào Color[0:288], về sau dùng chi-square. Không phải288 kênh ảnh hay288 màu định danh. Nhánh quá ít pixels trả vector0; trường hợp mask hoàn toàn rỗng bị chặn sớm. Bỏ L1 làm histogram phụ thuộc diện tích chim, gây khoảng cách phản ánh số pixel thay vì phân bố.
''')
    cp=t['color']['pixel'];s0=t['color']['stages'][0];ci=cp['global_flat']
    add(f'''[Chạy thực tế] Pixel `(x,y)=({cp['x']},{cp['y']})`, mask=True, BGR=({fmt(cp['bgr'])}), HSV=({fmt(cp['hsv'])}). Bin Global=({fmt(cp['global_bin'])}), index {ci}. w=.10+.90×{cp['hsv'][1]}/255={cp['weight']:.8f}. Histogram tại bin này **sau khi cộng mọi pixel**: C={s0['weighted_counts'][ci]:.8f}; sau làm trơn={s0['smoothed_counts'][ci]:.8f}; tổng sau smoothing={sum(s0['smoothed_counts']):.8f}; sau L1={s0['normalized'][ci]:.8f}. Giá trị histogram không phải riêng đóng góp của pixel ví dụ. Toàn bộ các giai đoạn của288bin được lưu trong QUERY_FEATURES.csv.

![Hình 3.3. Weighted counts, Hue smoothing và histogram ba vùng của truy vấn thật.](figures/color_stages.png)

### 3.4.2. Spatial HSV Histogram — 216D

Spatial dùng cùng HSV/mask, bbox **của mask đầu ra224** không phải bbox YOLO gốc. `boundaries=np.linspace(x1,x2,4,dtype=int)` chia chiều ngang thành3khoảng half-open; khi không chia hết, biên nguyên do linspace quyết định, không vứt các cột dư. Mỗi region_mask chỉ giữ foreground trong vùng `(y1:y2, boundaries[r]:boundaries[r+1])`. Có ít hơn8pixels thì72số0; ngược lại histogram12×3×2, saturation-weight, smoothing Hue modulo12 và L1 riêng như C3-04/05. Dải S dùng3bin [0,256), nên biên85⅓ và170⅔, không đơn giản S//85. V dùng2bin bước128.

Ghép r=0,1,2 tạo216D; local index `72r+6h+2s+v`, vị trí trong Color cộng288. Mỗi vùng hợp lệ tổng1; Spatial tổng tối đa3, Color504 tổng tối đa4, **không phải toàn vector Color được L1 một lần**. Khoảng cách Spatial về sau lấy trung bình ba chi-square, không cộng ba phân bố thành Global.

Ba vùng biểu diễn màu ở trái/giữa/phải, không chứng minh mỗi vùng đúng là đầu/thân/đuôi. [Lý thuyết] Bố cục chim ngang nhất quán giúp lưu vị trí màu với ít chiều hơn lưới2D; chia2vùng thô hơn, chia4/lưới nhiều ô chi tiết hơn nhưng nhạy dịch chuyển/tư thế và ít pixel mỗi vùng. Bins Spatial thô hơn Global có thể giảm độ thưa trong vùng nhỏ. Không có thí nghiệm hiện tại chứng minh các lựa chọn này là tối ưu hoặc đây chắc chắn là ý định lịch sử của tác giả.

[Chạy thực tế] Bbox cuối: {t['preprocessing']['output_mask_bbox']}; biên3vùng: {t['color']['spatial_boundaries']}. Số pixel foreground từng vùng: {fmt([d['foreground_pixels'] for d in t['color']['stages'][1:]])}. Các vùng đều đạt điều kiện8pixels trong ví dụ này. Vector gửi tới chi-square từng vùng; chưa StandardScaler.

### 3.4.3. GLCM — 10D

`extract_texture_features` chuyển BGR thành ảnh xám uint8 bằng COLOR_BGR2GRAY. Lượng tử hóa `min(gray.astype(uint16)*32//256,31)` tạo q∈0..31; dùng uint16 để tránh tràn tích32. Offset `(dy,dx)` lần lượt `(0,1),(-1,1),(-1,0),(-1,-1)`. Ngang/dọc có độ dài1pixel, chéo√2pixel; không khẳng định bốn offset cùng khoảng cách Euclidean1. `_masked_glcm` cắt các lát nguồn/đích cùng kích thước, chỉ đếm khi cả hai mask=True. Mỗi cặp tăng C(i,j) và C(j,i), kể cả i=j tăng hai lần; sau đó chia tổng để P đối xứng tổng1. Không dùng nền và không gọi graycomatrix trên toàn ảnh.

[Lý thuyết] 32mức giảm bảng từ65536ô xuống1024ô và giảm độ thưa khi mask nhỏ; đổi lại mất chênh sáng dưới8mức. Bốn hướng mô tả quan hệ lân cận theo các trục/cạnh chéo; chưa kiểm chứng32hoặc4hướng tối ưu. GLCM mô tả thống kê cặp mức xám, không đo trực tiếp “loài chim” hay vị trí chính xác vân lông.

Ví dụ **lý thuyết**, không phải dữ liệu ảnh truy vấn: ma trận q nhỏ2×2 `[[0,1],[1,1]]`, mask toàn1, offset(0,1) có hai cặp(0,1),(1,1). Sau đối xứng C=[[0,1],[1,2]], tổng4; P=[[0,.25],[.25,.5]]. Contrast=.5; ASM=.375; Energy=sqrt(.375)=.612372; Homogeneity=.75; Correlation=−1/3; Entropy≈1.5. Ví dụ này chỉ giải thích nguyên lý đếm, không thay cho GLCM32×32 thật dưới đây.
''')
    add(equation('C3-06',r'\operatorname{Contrast}=\sum_{i,j}(i-j)^2P_{ij},\quad \operatorname{Energy}=\sqrt{\sum_{i,j}P_{ij}^2},\quad \operatorname{Homogeneity}=\sum_{i,j}\frac{P_{ij}}{1+(i-j)^2}','app/features/texture.py:_glcm_properties','matrix=P; i,j=np.indices; delta=i−j; energy không phải ASM','P32×32 xác suất →3stats','P từ _masked_glcm; công thức hằng trong code'))
    add(equation('C3-07',r'\operatorname{Corr}=\frac{\sum_{i,j}(i-\mu_i)(j-\mu_j)P_{ij}}{\sigma_i\sigma_j},\quad \operatorname{Entropy}=-\sum_{P_{ij}>0}P_{ij}\log_2(P_{ij}+10^{-12})','app/features/texture.py:_glcm_properties','μ_i/μ_j=marginal means; σ_i/σ_j=marginal std; positive=matrix[matrix>0]','P32×32 → corr,entropy','marginals tính từ ảnh; ngưỡng denominator>1e-12 trong code, nếu không thìcorr=1'))
    add(r'''Ma trận không có cặp trả năm0; Correlation nếu tích std≤1e−12 trả1 theo quy ước code, không phải phép chia0. Entropy dùng eps trong log; với phân bố tất định có thể âm rất nhỏ do ổn định số học, không phải entropy vật lý âm đáng kể. Energy là căn ASM; báo cáo không đổi hai tên cho nhau.

Bốn vector5stats được gom theo từng cột: Mean và Std population(ddof=0), không phải standard error. `column_stack((mean,std)).ravel()` trả thứ tự ContrastMean/Std, EnergyMean/Std, HomogeneityMean/Std, CorrelationMean/Std, EntropyMean/Std. [Lý thuyết] Mean giảm nhạy hướng, Std giữ độ khác nhau giữa hướng với10thay vì20D; đổi lại mất thông tin hướng nào có cực trị. GLCM10 nằm ở Texture[28:38], sau đó StandardScaler trước khi L2. 28slot đầu thuộc LBP, không phải GLCM.

![Hình 3.4. Bốn GLCM thật, chỉ đếm cặp foreground.](figures/glcm_matrices.png)
''')
    add(table(['Thành phần','Giá trị thô query','Mean scaler','Scale scaler','Giá trị so sánh z'],[(n,fmt(t['glcm']['raw10'][j]),fmt(t['scalers']['glcm']['mean'][j]),fmt(t['scalers']['glcm']['scale'][j]),fmt(t['scalers']['glcm']['transformed'][j])) for j,n in enumerate(['Contrast Mean','Contrast Std','Energy Mean','Energy Std','Homogeneity Mean','Homogeneity Std','Correlation Mean','Correlation Std','Entropy Mean','Entropy Std'])]))
    pair=t['glcm']['pair_example'];d0=t['glcm']['directions'][0]
    add(f'''Cặp thật offset(0,1): nguồn `(y,x)=({pair['y']},{pair['x']})`, đích {pair['neighbor']}, gray={pair['gray']} → mức q={pair['quantized']}. Cả hai là foreground nên tăng hai ô đối xứng. Khi gộp mọi cặp, P hướng này tổng={sum(map(sum,d0['matrix'])):.8f},5stats lần lượt={fmt(d0['stats'])}. QUERY_TRACE.json giữ đủ4ma trận32×32, có thể tính lại từng thống kê; đây không phải ma trận minh họa2×2 ở trên.

### 3.4.4. Gabor — 36D

Module `app.features.gabor` dùng ảnh gray/255 float32; đặt nền ngoài mask bằng **trung bình gray của foreground**, không bằng0 như HOG. Resize ảnh về128×128 bằng INTER_AREA; mask128 dùng NEAREST. Nền trung bình giảm bước nhảy nhân tạo ở viền nhưng không loại hết tác động contour. Các thông số hằng: λ=(4,8,16), θ=kπ/6 với k=0..5; σ=.56λ, γ=.5, ψ=0. Có18kernel thực, Mean/Std cho mỗi kernel tạo36D.
''')
    add(equation('C3-08',r'x^\prime=x\cos\theta+y\sin\theta,\quad y^\prime=-x\sin\theta+y\cos\theta,\quad g(x,y)=\exp\left(-\frac{x^{\prime2}+\gamma^2y^{\prime2}}{2\sigma^2}\right)\cos\left(\frac{2\pi x^\prime}{\lambda}+\psi\right)','app/features/gabor.py:_kernel','σ=sigma; θ=orientation; λ=wavelength; gamma=.5,psi=0; cv2.getGaborKernel tính tọa độ centered từ −(K−1)/2..+(K−1)/2','tham số kernel → ma trận K×K float32','λ/θ/sigma/gamma/psi hằng trong module, không đọc .env'))
    add(equation('C3-09',r'K=\operatorname{oddceil}(6\sigma),\quad \widehat g=\frac{g-\overline g}{\sqrt{\sum(g-\overline g)^2}+10^{-8}},\quad Q=|\operatorname{filter2D}(I_{128},\widehat g)|','app/features/gabor.py:_kernel,extract_gabor_features','kernel trừ mean rồi L2; resized=I128 đã fill nền; response=Q','gray128 +18kernel →18abs response128','oddceil:ceil rồi tăng1 nếu chẵn; BORDER_REFLECT; EPSILON1e−8 ngoài sqrt'))
    add(r'''Các K tương ứng15,27,55. Gaussian giới hạn vùng hỗ trợ và cân bằng đóng góp theo vị trí; cosin dò biến thiên có chu kỳ/hướng. θ là hướng trục x′ theo đó pha thay đổi; đường vân cosin hằng pha thường vuông góc trục này, không đồng nhất “góc filter” với “góc sợi lông”. Bộ lọc nhiều λ/θ khảo sát thang và hướng khác nhau nhưng tăng chi phí; chưa đo lựa chọn18filter tối ưu trên dataset mới.

OpenCV `filter2D` thực hiện **tương quan**, không lật kernel như định nghĩa convolution. Với ψ=0 và kernel lẻ centered đối xứng qua gốc ở đây, kernel lật180° khớp trong kiểm chứng số, nên đáp ứng convolution lý tưởng tương ứng; trong báo cáo vẫn ghi đúng hàm, dtype, BORDER_REFLECT. Không phải Gabor phức: `abs(real response)` tránh triệt tiêu giữa dấu âm/dương khi lấy mean, nhưng còn nhạy pha hơn magnitude sqrt(real²+imag²) của cặp phức; không tự bổ sung phần imaginary vào mô tả code.

Co mask trước thống kê bằng ellipse bán kính max(1,round(λ/2))→2,4,8; kernel co5,9,17. Đây không phải bán kính toàn kernel Gabor15/27/55: co mask chỉ giảm, không bảo đảm hoàn toàn không nhận ảnh hưởng viền. Mask co rỗng thì quay về mask128 chưa co. Lấy response[valid].mean/std(ddof=0); λ outer, θ inner, Mean rồi Std. Gabor thô36 nằm Texture[38:74]; sau StandardScaler được L2. Mean biểu diễn đáp ứng trung bình; Std mức phân tán, không phải tọa độ vân hoặc tần số đã nhận dạng chính xác.

![Hình 3.5. Ba kernel/abs-response thật, không phải Gabor phức.](figures/gabor_kernels_responses.png)
''')
    add(table(['λ','θ độ','K','N pixel hợp lệ','Mean thô','Std thô'],[(d['wavelength'],fmt(d['orientation']*180/math.pi),d['kernel_size'],d['valid_pixels'],fmt(d['mean']),fmt(d['std'])) for d in t['gabor']['filters']]))
    add(f'''Trong query thật, giá trị nền dùng để fill={t['gabor']['foreground_fill']:.8f}; số filter phải fallback mask={sum(d['fallback'] for d in t['gabor']['filters'])}. Toàn bộ36giá trị chuẩn hóa kèm μ/scale được ghi QUERY_FEATURES.csv; bảng trên là36giá trị **trước StandardScaler**, không lẫn với vector đã lưu/so sánh.

### 3.4.5. BBox Silhouette Grid — 64D

`app.features.shape._bbox_normalized_mask` lấy bbox foreground từ mask224, crop bỏ phần pad ngoài bbox, đệm zeros thành hình vuông cạnh max(h,w), đặt giữa bằng chia nguyên2. Sau đó `cv2.resize(...,128×128,INTER_AREA)>=.5`. Cần lưu ý resize input uint8{0,1} trả uint8 trước so≥.5, nên có làm tròn số nguyên; không diễn giải là giữ ma trận coveragefloat liên tục. Mask128 bool được tách8hàng×8cột, mỗi ô16×16; `_silhouette_grid` lấy mean từng ô, flatten row-major.
''')
    add(equation('C3-10',r'f_{8r+c}=\frac{1}{256}\sum_{y=16r}^{16r+15}\sum_{x=16c}^{16c+15}M_{128}(y,x),\quad 0\leq r,c<8','app/features/shape.py:_silhouette_grid','normalized=M128; cell là lát16×16; cells là list64 occupancy','mask128bool →64float32[0,1]','128/8 và square pad hằng; mask lấy từ processed.mask'))
    add(r'''Mỗi giá trị cho biết phần chim chiếm trong vùng tương đối, không phải diện tích vật lý hoặc nhãn bộ phận. Tổng64giá trị không bị ép bằng1; không StandardScaler/L1 riêng. Output nằm Shape[0:64], đi tới L2. Đệm vuông bảo toàn tỷ lệ bbox, còn kéo giãn trực tiếp bbox thành128vuông làm chim thon và chim tròn giống nhau hơn. Lưới8×8 là cân bằng phân giải/chống nhiễu: lưới thô mất vị trí, lưới dày hơn tăng nhạy pose/biên. Chưa có xác nhận lưới8tối ưu trên dữ liệu mới; đuôi vểnh và crop sai vẫn ảnh hưởng mạnh.

![Hình 3.6. Mask bbox-normalized có lưới và64occupancy của query thật.](figures/silhouette_grid.png)
''')
    add(table(['r / c']+[str(c) for c in range(8)],[[r]+[f'{v:.6f}' for v in row] for r,row in enumerate(t['silhouette']['grid'])]))
    ex=t['silhouette']['example_cell']
    add(f'''Ô thật (r,c)=({ex['row']},{ex['col']}) có {ex['foreground']} pixel chim trong256pixel, occupancy={ex['foreground']}/256={ex['value']:.8f}; index=8×{ex['row']}+{ex['col']}={8*ex['row']+ex['col']}. Đây là occupancy của mask sau bbox normalization128, không chia cho tổng diện tích chim.

### 3.4.6. Hu Moments — 7D

`app.features.hu.extract_hu_moments` dùng mask224uint8{0,1}, gọi `cv2.moments(binary,binaryImage=True)` rồi `cv2.HuMoments(moments).ravel()`. Không dùng intensities hoặc contour duy nhất. Chuỗi đại lượng phải phân biệt: m→trọng tâm→μ→η→φ→ℓ→z. Ký hiệu μ của moment khác μ của StandardScaler; khi cần dùng μ^(data) để tránh nhầm.
''')
    add(equation('C3-11',r'm_{pq}=\sum_{x,y}x^py^qM(x,y),\quad \bar x=m_{10}/m_{00},\quad \bar y=m_{01}/m_{00}','app/features/hu.py:extract_hu_moments','cv2.moments keys m00,m10,m01,m20,m11,m02,m30,m21,m12,m03; x=col,y=row','maskbool224 → raw moments float64 +centroid','coords từ ảnh raster224, không phải kích thước thật của chim'))
    add(equation('C3-12',r'\mu_{pq}=\sum_{x,y}(x-\bar x)^p(y-\bar y)^qM(x,y),\quad \eta_{pq}=\frac{\mu_{pq}}{m_{00}^{1+(p+q)/2}}','app/features/hu.py:extract_hu_moments','moments[mu20/mu11/...], moments[nu20/nu11/...]; η tương ứng nu chứ không m','raw moments → centered/normalized moments → cv2.HuMoments','tính bởi OpenCV; mẫu số diện tích m00 từ mask không rỗng'))
    add(r'''Moment thô thay đổi khi dịch tọa độ; trừ trọng tâm bỏ dịch chuyển. Chia lũy thừa diện tích giảm ảnh hưởng scale; bảy tổ hợp đa thức Hu của η đã nêu đầy đủ ở EQ041–EQ047 Chương2. Hu biểu diễn hình học toàn thể, không được gọi φ1là chiều dài mỏ hoặc φ2là rộng thân. Tính bất biến xoay/scale là lý tưởng liên tục; raster/resize/mask sai làm giá trị thay đổi; φ7đổi dấu dưới phản chiếu nên EXIF/flip vẫn quan trọng. Bỏ Hu có thể mất tóm tắt hình học7D, nhưng chưa thể kết luận mức đóng góp hiện tại chỉ từ tên “bất biến”.
''')
    add(equation('C3-13',r'\ell_i=\begin{cases}-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\0,&\text{otherwise},\end{cases}\quad z_i=\frac{\ell_i-\mu_i^{(data)}}{s_i^{(data)}}','app/features/hu.py:extract_hu_moments;app/features/normalization.py:transform','raw=φ float64; result=ℓ float32; shape[64:71] sau normalizers=z','7Hu →7signedlog →7z','1e−30 hardcoded; mean_/scale_ từ hu_scaler.joblib; nan_to_num nan0,+inf30,−inf−30'))
    add(r'''Signed-log nén dải nhiều bậc độ lớn và giữ dấu; không phải log tự nhiên hoặc log chung mọi descriptor. Code không clip mọi giá trị hữu hạn vào[−30,30]; chỉ thay Inf và gán0khi quá nhỏ. StandardScaler tiếp theo đưa từng ℓ về thang thống kê của gallery, không biến Hu thành phân bố xác suất. Nếu chỉ lấy log|φ| sẽ mất dấu; nếu bỏ log thì các moment rất nhỏ/khác dải khó so Euclidean cân bằng; nếu fit lại riêng query thì không cùng hệ tọa độ DB.
''')
    moms=t['hu']['moments']
    add(f'''[Chạy thực tế] m00=diện tích mask={moms['m00']:.0f}; trọng tâm (x̄,ȳ)=({moms['m10']/moms['m00']:.8f},{moms['m01']/moms['m00']:.8f}). Dưới đây giữ riêng mọi tầng cần thiết.
''')
    add(table(['pq','m_pq','μ_pq (nếu OpenCV xuất)','η_pq (nu)'],[(k,fmt(moms['m'+k],10),fmt(moms.get('mu'+k,'—'),10),fmt(moms.get('nu'+k,'—'),10)) for k in ['00','10','01','20','11','02','30','21','12','03']]))
    add(table(['i','φ_i gốc','ℓ_i signed-log','μ_i dữ liệu','s_i dữ liệu','z_i so sánh'],[(j+1,fmt(t['hu']['phi'][j],10),fmt(t['hu']['signed_log'][j],9),fmt(t['scalers']['hu']['mean'][j]),fmt(t['scalers']['hu']['scale'][j]),fmt(t['hu']['standardized'][j],9)) for j in range(7)]))
    add(f'''Công thức7Hu được tính lại độc lập từ các nu của mask, sai số lớn nhất {t['verification']['hu_formula_max_error']:.3g}. Điều này kiểm chứng mapping đa thức cho ảnh này, không chứng minh bất biến tuyệt đối với mọi pose hay chất lượng retrieval.

### 3.4.7. HOG — 2916D

`app.features.hog.extract_hog_features` chuyển BGR→gray, float32/255, gán ngoài mask bằng0, AREAresize160×160. Sau đó `skimage.feature.hog` với orientations=9, pixels_per_cell=(16,16), cells_per_block=(2,2), block_norm=L2-Hys, transform_sqrt=True, feature_vector=True. Kích thước160là **ảnh nội bộ riêng của HOG**, không mâu thuẫn canvas224. Không còn HOG224/6084D hoặc HOG384trong profile đang xét.

Đã đọc `_hog.py` cài thực tế của scikit-image0.26.0 và gọi đúng extension `_hoghistogram.hog_histograms`; tính lại cell hist và toàn vector để kiểm chứng quy tắc. Không chỉ lấy công thức HOG tổng quát từ tài liệu khác.
''')
    add(equation('C3-14',r'J=\sqrt{\operatorname{Resize}_{160}(M I_{gray}/255)},\quad G_x(y,x)=J(y,x+1)-J(y,x-1),\quad G_y(y,x)=J(y+1,x)-J(y-1,x)','app/features/hog.py:extract_hog_features;skimage.feature._hog:_hog_channel_gradient','resized=grayresize; transform_sqrt tạo J; g_col=Gx,g_row=Gy','float32gray224+mask →J160→2gradient160','sqrt=True,AREAresize; central differences không chia2; biên g_row hàng đầu/cuối=0, g_col cột đầu/cuối=0'))
    add(equation('C3-15',r'm=\sqrt{G_x^2+G_y^2},\quad \theta=(\operatorname{atan2}(G_y,G_x)180/\pi)\bmod180,\quad H_{rck}=\frac{1}{256}\sum_{p\in cell(r,c)}m(p)\mathbf1[20k\leq\theta(p)<20(k+1)]','skimage.feature._hog:_hog_channel_gradient;skimage.feature._hoghistogram:hog_histograms','orientation_histogram=H10×10×9; unsigned angle[0,180); gradient chuyển float64 trước extension','Gx/Gy160 →cellhist10×10×9','9binhard assignment; không nội suy góc/không bỏ chia diện tích; kiểm chứng độc lập fullcellhist'))
    add(r'''Gradient mô tả thay đổi cường độ, nên nhấn đường bao và cấu trúc lông hơn màu tuyệt đối; ảnh xám giảm số kênh nhưng mất màu (đã có HSV bổ sung). Sqrt giảm ảnh hưởng tương phản mạnh của vùng sáng; unsigned gộp hai gradient đối hướng, giảm nhạy đảo sáng/tối nhưng mất dấu. Gradient thường vuông góc đường biên, không phải hướng kéo dài đường nét. Việc hard-bin khác biến thể HOG có nội suy hai bin; phải giữ đúng phiên bản khi tái lập.

160/16=10cell mỗi chiều; block2×2trượt bước1cell nên9×9=81block, mỗi block36giá trị. Một cell có thể tham gia4block (nội vùng), được chuẩn hóa theo lân cận khác nhau nên cùng histogram cell tạo nhiều giá trị cuối khác nhau. Block chồng lấn bổ sung chuẩn hóa cục bộ nhưng tăng số chiều và chi phí; cell/lưới mịn hơn nhạy pose và dịch vị trí, không tự động giúp truy xuất tốt hơn.
''')
    add(equation('C3-16',r'u=\frac{v}{\sqrt{\sum_i v_i^2+\epsilon^2}},\quad c_i=\min(u_i,0.2),\quad z=\frac{c}{\sqrt{\sum_i c_i^2+\epsilon^2}},\quad\epsilon=10^{-5}','skimage.feature._hog:_hog_normalize_block','v=36cellhist(block); u=L2first; c=clipped; normalized_blocks=z','36nonnegative →36L2-Hys float32','eps1e−5 và clip.2 trong installed _hog.py; không phải EPSILON1e−10 của similarity'))
    add(r'''Clip giới hạn thành phần trội sau L2 lần đầu, rồi renorm để đưa block về độ lớn gần1. Sau renorm có thể có thành phần >.2, nên không ghi “mọi phần tử HOG≤.2”. So với chỉ L2, Hys giảm sự thống trị gradient mạnh, đổi lại phi tuyến và mất một phần tương phản. Chưa có ablation mới chứng minh Hys tốt hơn mọi biến thể cho gallery này. HOG không StandardScaler hoặc L1 toàn vector ở bước sau.
''')
    add(equation('C3-17',r'i=((((9b_r+b_c)2+c_r)2+c_c)9+k),\quad D=9\cdot9\cdot2\cdot2\cdot9=2916','app/features/hog.py:extract_hog_features;skimage.feature._hog:hog','normalized_blocks shape(9,9,2,2,9); ravel Corder; br/bc0..8;cr/cc0..1;k0..8','blocktensor →2916float32','HOG_SIZE160,CELL16,BLOCK2,BINS9 constants; Shape storage offset71'))
    add(r'''Đảo index bằng chia/lấy dư liên tiếp theo9,2,2,9 sẽ ra k,c_c,c_r,b_c,b_r. Cell tuyệt đối=(b_r+c_r,b_c+c_c), bin k=[20k,20(k+1))độ. Chỉ số trong `shape_vector`=71+i, không phải i đơn độc. Mỗi thành phần là lượng gradient của một bin trong một cell **đã được chuẩn hóa theo block cụ thể**, không tương ứng một pixel duy nhất.

![Hình 3.7. Ảnh sqrt160, magnitude và HOG visualization từ thư viện đang cài.](figures/hog_pipeline.png)

![Hình 3.8. Histogram9bin của cell và các bước L2-Hys block thật.](figures/hog_cell_block.png)
''')
    hp=t['hog']['pixel'];hc=t['hog']['cell'];hb=t['hog']['block']
    add(f'''Pixel thật `(y,x)=({hp['y']},{hp['x']})`: Jtrái={hp['J_left']:.9f}, Jphải={hp['J_right']:.9f}, Jtrên={hp['J_up']:.9f}, Jdưới={hp['J_down']:.9f}. Gx={hp['gx']:.9f}; Gy={hp['gy']:.9f}; magnitude={hp['magnitude']:.9f}; θ={hp['angle']:.6f}°; bin={hp['bin']}. Gy dương theo chiều yảnh đi xuống, không phải hệ tọa độ y hướng lên.

Cell ({hc['row']},{hc['col']})9giá trị trước chuẩn hóa block: {fmt(hc['histogram'],9)}. Block ({hb['row']},{hb['col']}) có indexvectorHOG bắt đầu {hb['flat_start']}; bảng36giá trị cho thấy các bước không bị gộp. Sai số lớn nhất histogram tính độc lập={t['hog']['histogram_reconstruction_max_error']:.3g}; sai số HOG2916={t['hog']['full_hog_max_error']:.3g}, phù hợp float accumulator/castfloat32.
''')
    add(table(['j trong block','Cell r,c; bin','v trước norm','u L2','c sau clip','z L2-Hys cuối'],[(j,f'{j//18},{j//9%2};{j%9}',fmt(hb['before'][j],9),fmt(hb['first_norm'][j],9),fmt(hb['clipped'][j],9),fmt(hb['renormalized'][j],9)) for j in range(36)]))
    add(r'''## 3.5. Chuẩn hóa và tổ chức các bộ đặc trưng

### 3.5.1. Những phép biến đổi khác mục tiêu

L1 của histogram biến đếm thành tỷ lệ; signed-log Hu nén độ lớn và giữ dấu; L2-Hys HOG chuẩn hóa36chiều trong từng block; StandardScaler cân từng chiều số học theo dataset; chia p95 đưa **khoảng cách nhóm** về thang dùng fusion. Không thể thay tất cả bằng một câu “vector đã chuẩn hóa về[0,1]”: z có thể âm hoặc >1, HOG nhiều block không có L2 toàn vector=1, Silhouette có tổng thay đổi.
''')
    add(equation('C3-18',r'\mu_j^{(data)}=\frac{1}{N}\sum_{n=1}^N x_{nj},\quad v_j^{(data)}=\frac{1}{N}\sum_{n=1}^N(x_{nj}-\mu_j^{(data)})^2,\quad z_j=\frac{x_j-\mu_j^{(data)}}{s_j^{(data)}}','app/features/normalization.py:FeatureNormalizers.fit,transform','StandardScaler.mean_/var_/scale_; scale thường sqrt(var), phương sai0/nearconstant dùngscale1 theo sklearn; không thêm epsilon tùy ý','rawGLCM10/Gabor36/Husignedlog7 →standardized corresponding dimensions','load ba joblib tại models/dataset_v2_224; fit_scope toàn1402galleryproduction; không fit trong query'))
    add(r'''### 3.5.2. Nguồn scaler và tính tương thích

`FeatureNormalizers.fit` stack các descriptor theo ảnh, tạo ba StandardScaler độc lập. `transform` copy texture/shape, thay Texture[28:38],Texture[38:74],Shape[64:71], giữ Color/Silhouette/HOG nguyên. Mảng đầu ra float32 và validate. Mean/var/scale được lưu bằng joblib thành `glcm_scaler.joblib`, `gabor_scaler.joblib`, `hu_scaler.joblib`. Lần khảo sát chỉ load các file này, không gọi fit_dataset. Fit ảnh query riêng lẻ thường làm chiều có variance0và z≈0, đồng thời đổi hệ tọa độ so DB; đó không phải cách truy xuất hợp lệ.

Profile hiện tại ghi `images_fit=1402`, `fit_scope=New production gallery, not a holdout evaluation`; ba scaler đều có n_samples_seen tương ứng. Vector/scaler/p95 được sao đồng bộ từ profile224đã sửa EXIF, không dùng artifacts1784ảnh384còn trong models gốc. Đây là fit production trên toàn gallery, **không gọi là train/calibration độc lập**. Khi cần đánh giá tổng quát hóa, phải fit trên tập quy định trước và giữ holdout riêng; báo cáo truy vết kỹ thuật này không tối ưu tham số bằng query minh họa.

Version `v10-224-exif` là nhãn tương thích do dự án quy định, không phải phiên bản thuật toán toán học và không tự chứa hash toàn bộ scaler/code/weights. Chỉ kiểm tra version giống nhau chưa chứng minh scalers đồng bộ. Lượt khảo sát đối chiếu profile/hash/migration, đọc chiều mọi vector và tái trích trực tiếp3PNG để kiểm chứng mạnh hơn. Lần chuyển profile trước có kiểm tra8ảnh; kết quả đó là bằng chứng lịch sử của migration, không cộng thành11ảnh test độc lập.
''')
    add(table(['Đối tượng','Global','Spatial','LBP','GLCM','Gabor','Silhouette','Hu','HOG','Tổng'],[
        ['Chương2 / score hiện tại',288,216,0,10,36,64,7,2916,3537],
        ['Gallery: trích và lưu',288,216,28,10,36,64,7,2916,3565],
        ['Query: giá trị thực sự tính',288,216,'0 (28slot zeros)',10,36,64,7,2916,'3537 tính +28slot'],
        ['Tham gia khoảng cách với weight>0',288,216,0,10,36,64,7,2916,3537]]))
    add(r'''### 3.5.3. Bố trí vector và hệ quả thay đổi tham số

Color[0:288]=Global, [288:504]=Spatial ba vùng. Texture[0:28]=LBP, [28:38]=GLCM, [38:74]=Gabor. Shape[0:64]=Silhouette, [64:71]=Hu sau signed-log/scaler, [71:2987]=HOG. Tắt weight không bảo đảm không trích: gallery vẫn giữ LBP; query skip LBP khi0; một số descriptor khác vẫn tính dù weight0. Vì vậy giảm chiều hoạt động khác giảm storage hoặc latency extraction.

Đổi a,b/bins/HOG_SIZE/quy tắc mask tạo **vector khác**, cần quản lý version và tái đồng bộ gallery/scaler/p95 thay vì chỉ đổi query. Đổi trọng số không nhất thiết cần chạy lại YOLO, nhưng thay phân bố khoảng cách nhóm nên p95 phải được kiểm tra/refit theo quy trình có kiểm soát; không tự dùng p95 cũ như thể score còn cùng ý nghĩa. Chỉ đổi scaler rồi giữ vector DB cũ là so khác hệ tọa độ. Không có di trú nào được thực hiện trong vòng làm báo cáo này.

## 3.6. Thiết kế cơ sở dữ liệu quản trị ảnh và đặc trưng

### 3.6.1. Lựa chọn PostgreSQL và ranh giới trách nhiệm

PostgreSQL lưu metadata quan hệ, khóa/ràng buộc, mảng REAL[] và giao dịch; ảnh PNG nằm ngoài DB, DB giữ đường dẫn. [Lý thuyết] So với CSV/JSON, quan hệ FK/UNIQUE và transaction hỗ trợ nhất quán/quản trị khi thêm batch; so với NumPy, truy vấn metadata và giao dịch thuận lợi hơn. File NPZ vẫn phù hợp snapshot/thí nghiệm nhanh; PostgreSQL không mặc nhiên tính khoảng cách nhanh hơn mọi vector engine. So với BLOB, lưu file giảm payloadDB và thuận hiển thị nhưng cần backup file và DB đồng bộ. Không có ràng buộc SQL tự kiểm tra file trên đĩa tồn tại.

Hệ đang dùng SQLAlchemy2và psycopg3, không có pgvector, HNSW/IVFFlat hay cosine SQL. Chỉ mục B-tree lọc ID/path/version, không là chỉ mục tìm láng giềng trong không gian đặc trưng. Quét khoảng cách thực hiện bên Python sau SELECT.

### 3.6.2. Lược đồ thực tế, ràng buộc và ERD

![Hình 3.9. ERD đúng với ORM và schema PostgreSQL được kiểm tra.](figures/erd.png)

`images` lưu một hàng mỗi ảnh, `image_features` lưu một bộ ba vector cho ảnh đó. FK NOTNULL `image_id` → images.id, ON DELETE CASCADE; unique index trên image_id khiến quan hệ một ảnh có tối đa một feature(1→0..1), không tự bắt buộc mọi ảnh phải có feature. Trong DB hiện tại mọi ảnh đều có. ORM `uselist=False` và `cascade=all,delete-orphan` tương ứng quản lý đối tượng nhưng không thay thế kiểm tra đầy đủ ở tầng DB.
''')
    meaning={
        'images.id':'ID sequence/PK do DB cấp hoặc restore snapshot bảo toàn.',
        'images.file_name':'Tên file nguồn từ Path.name.',
        'images.file_path':'Đường dẫn tuyệt đối nguồn từ source.resolve(); unique B-tree.',
        'images.processed_path':'Đường dẫn PNG RGBA dùng hiển thị; không phải BLOB.',
        'images.species':'Tên parent folder nếu có; nullable; không phải classifier dự đoán.',
        'images.width':'Chiều rộng ảnh gốc sau giải mã/EXIF, không nhất thiết224.',
        'images.height':'Chiều cao ảnh gốc sau giải mã/EXIF.',
        'images.created_at':'Thời điểm ghi; server_default now(), hoặc khôi phục từ snapshot.',
        'image_features.id':'PK/sequence của bản ghi feature.',
        'image_features.image_id':'FK NOTNULL, UNIQUE index; ảnh liên kết.',
        'image_features.color_vector':'504REAL: Global288+Spatial216, histogramL1theo phần.',
        'image_features.texture_vector':'74REAL: LBP28+GLCM10z+Gabor36z.',
        'image_features.shape_vector':'2987REAL: Sil64+Hu7z+HOG2916.',
        'image_features.feature_version':'Settings.feature_version tại indexing/restore.',
        'image_features.created_at':'Thời gian lưu feature; now() hoặc snapshot.'}
    rows=[]
    for c in db['columns']:
        typ='REAL[]' if c['udt_name']=='_float4' else c['data_type']
        if c['character_maximum_length']:typ+=f'({c["character_maximum_length"]})'
        rows.append([c['table_name']+'.'+c['column_name'],typ,c['is_nullable'],c['column_default'] or '—',meaning[c['table_name']+'.'+c['column_name']]])
    add(table(['Bảng.trường','Kiểu thực tế','NULL?','Default','Ý nghĩa / nguồn'],rows))
    add(table(['Bảng','Tên chỉ mục','Phạm vi'],[(d['tablename'],d['indexname'],d['indexdef'].split(' USING ')[-1]) for d in db['indexes']]))
    add(r'''Các cột có NOTNULL trừ species. Không có CHECK cardinality504/74/2987hoặc finite trong schema; các điều kiện này do `FeatureBundle.validate`/lệnh check thực thi. Không có CHECKwidth>0tại DB trong schema được xem. Không có bộ migration Alembic được triển khai; `Base.metadata.create_all` tạo các bảng chưa tồn tại, không tự di trú schema tùy ý. Không mô tả “đã triển khai phiên bản/migration đầy đủ” chỉ từ một cột feature_version.

### 3.6.3. Quy trình ghi và minh chứng bản ghi thật

Đối với rebuild, `PendingImage` giữ path/species/originalsize/processedpath/rawfeatures. Pipeline fit/transform, `session.scalars(select(ImageRecord).where(file_path.in_(...)))` tra hàng cũ trong hàm nội bộ, nếu thiếu tạo ImageRecord. Tạo feature quan hệ nếu chưa có; các mảng `.astype(float).tolist()` chuyển NumPy thành Python list số thực trước psycopg/REAL[] làm tròn về float4. Đặt feature_version, `session.commit()` sau vòng ghi. Hàm có khả năng upsert nội bộ nhưng CLI chặn rebuild khi DB có dữ liệu; không được hướng dẫn người dùng gọi nó để cập nhật production tùy tiện.

Append chuẩn bị độc lập và đóng băng scaler; commit kiểm hash dữ liệu/mã/artifacts và fingerprint DB, kiểm đường dẫn/hash tránh ghi trùng, dùng advisory transaction lock rồi INSERT trong một transaction. Rollback bảo vệ hàng DB nếu giao dịch lỗi, nhưng filesystem/scaler không thuộc cùng transaction SQL: rebuild ghi PNG/artifact trước commit, có thể còn file dở nếu fail. Snapshot/restore và checkpoint là cơ chế hỗ trợ, không phải atomic transaction xuyên DB/file tự động.
''')
    p=proof[0]
    add(f'''[Chạy thực tế] Bản ghi `images.id={p['image_id']}`, file `{p['file_name']}`. Đọc PNG224RGBA, lấy BGR và alpha>0, gọi extractor trực tiếp(include_lbp=True), rồi load đúng scaler để transform. Không normalize/crop PNG một lần nữa vì cần đối chiếu đúng ảnh đã lưu. GLCM[0] thô={p['raw_glcm'][0]:.9f}, sau StandardScaler={p['regenerated_glcm'][0]:.9f}, đọc DB Texture[28]={p['db_glcm'][0]:.9f}. Huℓ1={p['raw_hu'][0]:.9f}, DB Shape[64]={p['db_hu'][0]:.9f}; không so Hu thô với DBz.
''')
    add(table(['ID tái trích PNG','max|ΔColor|','max|ΔTexture|','max|ΔShape|'],[(d['image_id'],d['max_abs_error']['color'],d['max_abs_error']['texture'],d['max_abs_error']['shape']) for d in proof]))
    add(r'''Ba bản ghi đều khớp float32chính xác, gồm28LBP lưu và toànHOG; chứng minh chuỗi extractor→scaler→DB phù hợp trên các ảnh đã kiểm, không suy rộng thành đã tái trích toàn bộ1402ảnh trong lượt này. `evidence/stored_vector_roundtrip.json` lưu các số cần truy vết; migration log ghi kiểm hash toàngallery/artifact ở thời điểm chuyển profile.

### 3.6.4. Thao tác quản trị và đọc vector khi tìm kiếm
''')
    add(table(['Thao tác','Đã có ở đâu','Giới hạn'],[
        ['Thêm gallery ban đầu','CLI index --mode rebuild','Chỉ DB rỗng, fit scaler/p95.'],
        ['Bổ sung batch','index --mode append; commit','Freeze artifacts; không thay dữ liệu cũ.'],
        ['Đọc metadata/vector','ORM SELECT/JOIN; API stats/images','Stats species_count là số giá trị metadata, chưa xác minh taxonomy.'],
        ['Kiểm tra tương thích','check --full','Kiểm model/artifact/version/dimension; không đo relevance.'],
        ['Snapshot/restore','app.datasets.snapshot; CLI restore','Restore cần cả2bảng rỗng, kiểm hash, đặt lại sequence.'],
        ['Cập nhật/xóa một ảnh','Không có CLI/API CRUD tổng quát','ORM/cascade có cơ chế nền; không gọi là UIđã triển khai.'],
        ['Trích lại tại chỗ','Chưa có workflow di trú tổng quát an toàn','Tạo profile/DB rỗng mới và đồng bộ artifacts; cần phê duyệt.'],
        ['Nhiều version một ảnh','Không hỗ trợ đồng thời bởi unique image_id','feature_version lọc tương thích, không là lịch sử nhiều feature rows/ảnh.']]))
    add(r'''Ví dụ truy vấn chỉ đọc phản ánh hành vi hiện tại:

```sql
SELECT i.id, i.file_name, i.species, i.processed_path,
       f.color_vector, f.texture_vector, f.shape_vector
FROM images AS i
JOIN image_features AS f ON f.image_id = i.id
WHERE f.feature_version = 'v10-224-exif';
```

Đây là dạng SQL tương đương về dữ liệu chọn, không sao chép nguyên chuỗi SQLAlchemy tự sinh. Code thật `search_similar_images` dùng select(ImageRecord), joinedload(feature), join(ImageFeature), where(version==config.feature_version). Chỉ lọc version, không `WHERE species=...`. `joinedload` tránh truy vấnN+1cho từng vector. Không có ORDER BYtrong đường search; khi điểm hòa, sortPythonstable giữ thứ tự đầu vàoSQL nhưng SQL không cam kết thứ tự đó ổn định giữa các lần; đây là giới hạn tái lập, không tự thêm IDtie-break trong báo cáo.

Từ list REAL[], Python tạo float32FeatureBundle rồi validate; pipeline lặp từng candidate, tính khoảng cách, gom3nhóm và sắp xếp. Không tính khoảng cách trong PostgreSQL, không tìm nhị phân/tam phân/k-means, không KD-tree/FAISS. File PNG chỉ được đọc để hiển thị kết quả, không cần chạy YOLOlại toàngallery mỗi query. Các lệnh SQL kiểmschema/hash/size trong vòng khảo sát dùng kết nối `default_transaction_read_only=on`; không INSERT/UPDATE/DELETE/DDL.

### 3.6.5. Dung lượng vector và số đo DB
''')
    add(equation('C3-19',r'B_{vector}=N\cdot(504+74+2987)\cdot4=1402\cdot3565\cdot4=19992520\;\mathrm{bytes}','app/models/feature.py:ImageFeature','N=count(image_features);3cardinality từ SQL;REAL=_float4 bốn byte thành phần','sốảnh/chiều/kiểu →payload lý thuyết','count/schema PostgreSQL live; chưa tínhheader,arrayalignment,metadata,index,TOAST'))
    add(f'''Mỗi ảnh14260byte payload float4; cả gallery19,992,520byte≈{19992520/1048576:.3f}MiB. Nếu chỉ đếm3537chiều score sẽ thiếu28slot đang lưu, không đúng dung lượng thực. Số đo `pg_total_relation_size` tại khảo sát: images={db['sizes'][0]['bytes']:,}byte; image_features={db['sizes'][1]['bytes']:,}byte; `pg_database_size`={storage['database_bytes']:,}byte. Tổng `pg_column_size` ba cột vector={int(storage['vector_storage_column_bytes']):,}byte, có thể thấp hơn payload giải nén do array/TOAST compression; `attstorage=x` cho phép lưu extended. Không coi số bảng nhỏ hơn payload là mất chiều. Kích thước DB còn gồm catalog/metadata/index/overhead; không cộng payload vào sizebảng lần hai. File ảnh và model ngoài DB phải tính riêng khi ước lượng backup toàn hệ thống.

## 3.7. Kết luận Chương 3

Đã xác nhận7descriptor3537D tham gia score, layout3565D duy trìLBP0; nguyên lý/công thức Chương2 phù hợp với triển khai hiện tại khi bổ sung hằng/ngoại lệ số học, quy tắc biên và nguồn artifact. Chuỗi xử lý có7bộ mô tả ngoại hình thủ công; YOLO là thành phần AIphân đoạn, không suy ra “toàn hệ thống không dùng AI”. DB quan hệ quản lý ảnh/path/vector/version; cơ chế append giữ chuẩn thống kê có sẵn.

Các vấn đề chưa giải quyết gồm chất lượng mask chưa có groundtruth, taxonomy metadata chưa xác minh, thiếu CHECKvector tại DB và di trú/CRUDđầy đủ, ràng buộc file/DB chưa atomic, cùng yêu cầu cập nhật Chương1từ384về224và từ số liệu bộ cũ sang1402ảnh hiện có. Bảng mapping59Equation và những lưu ý cụ thể nằm trong MAPPING_REPORT_CODE.md; không âm thầm sửa Wordgốc.
''')
    # Chapter 4 is appended in the next block, using the exact same frozen evidence.
    build_chapter4(add,equation,t,db,checks,ref)
    content='\n\n'.join(sections)
    # Normalize accidental technical-word adjacency in common Vietnamese units.
    for a,b in [('36giá','36 giá'),('7descriptor','7 descriptor'),('1402ảnh','1402 ảnh'),('224RGBA','224 RGBA'),('32mức','32 mức'),('32hoặc','32 hoặc'),('4hướng','4 hướng'),('3vùng','3 vùng'),('28slot','28 slot'),('28LBP','28 LBP'),('160là','160 là'),('224vuông','224 vuông'),('8tối','8 tối'),('10thay','10 thay'),('5stats','5 stats'),('18kernel','18 kernel'),('18filter','18 filter'),('5file','5 file'),('7bộ','7 bộ'),('2bảng','2 bảng'),('4block','4 block'),('81block','81 block'),('36giá','36 giá'),('36nonnegative','36 nonnegative'),('16cell','16 cell'),('10cell','10 cell'),('4giá','4 giá'),('9giá','9 giá'),('2916D','2916D')]:content=content.replace(a,b)
    content=content.replace('Mask không hợp lệ có q=0', 'Trong C3-02, q_A=min(1,ratio/(2×.01)); q_B=min(1,min_bbox_dim/(2×8)); q_C=1 nếu chỉ một component, ngược lại max(.25,1/max(1,n_components)); q_E=.65 nếu touches_border=True, ngược lại 1. Các ngưỡng .01/8/.35 lấy từ Settings; hệ số .45/.25/.20/.10 và .65/.25 là hằng trong validate_mask. Đầu ra MaskQuality chuyển sang normalize_bird rồi dùng q ở fusion. Mask không hợp lệ có q=0')
    content=content.replace('Ma trận không có cặp trả năm0;', 'Trong C3-06/07, i,j là hai mức xám lượng tử; P là ma trận xác suất của một offset. Marginal p_i=sum_j(P_ij), p_j=sum_i(P_ij); μ_i=sum_i(i×p_i), μ_j tương tự; σ_i=sqrt(sum_i((i−μ_i)²p_i)), σ_j tương tự. Các thống kê là scalar float64 trước khi tổng hợp Mean/Std thành float32. Ma trận không có cặp trả năm0;')
    content=content.replace('Các K tương ứng15,27,55.', 'Trong C3-08/09, x,y là tọa độ kernel centered từ −(K−1)/2 đến +(K−1)/2, x′/y′ là tọa độ sau xoay; g là kernel thực trước trừ mean; ḡ là mean mọi phần tử; ĝ là kernel sau chuẩn hóa. I128 là ảnh đã fill nền và resize; Q là abs-response. oddceil nghĩa là ceil(6σ) rồi tăng 1 nếu chẵn. Các K tương ứng15,27,55.')
    content=content.replace('### 3.5.2. Nguồn scaler và tính tương thích', 'Trong C3-18, N=1402 ảnh dùng fit theo profile; x_nj là giá trị thô của chiều j tại ảnh n (riêng Hu là signed-log). μ^(data), v^(data), s^(data) tương ứng mean_, var_, scale_ trong joblib; var dùng mẫu số N. Thông thường scale=sqrt(var); chiều phương sai bằng 0 hoặc được sklearn xem là gần hằng dùng scale=1 để tránh chia 0. Query chỉ cung cấp x_j, không tính lại các thống kê. Toàn bộ mean/scale/input/output của query được lưu trong QUERY_TRACE.json/scalers.\n\n### 3.5.2. Nguồn scaler và tính tương thích')
    content=content.replace('Trong lần chạy này kích thước inference thực tế được lưu trong `QUERY_TRACE.json/preprocessing/predictor_imgsz`; code không truyền `imgsz=224`.', 'Tham số kích thước mục tiêu của predictor sau lần chạy được lưu trong `QUERY_TRACE.json/preprocessing/predictor_imgsz`. Đây chưa phải shape tensor sau letterbox; auto-rect có thể làm shape tensor khác cỡ mục tiêu. Chưa chụp tensor để khẳng định kích thước đó. Code không truyền `imgsz=224`.')
    content=clean_report(content)
    (OUT/'BAO_CAO_CHUONG_3_4.md').write_text(content,encoding='utf-8')
    (OUT/'evidence/new_formulas.json').write_text(json.dumps(formulas,ensure_ascii=False,indent=2),encoding='utf-8')
    build_mapping(eqs,formulas,idx)
    build_audit(t,db,checks)
    print('Report words:',len(content.split()),'; new formulas:',len(formulas))


def build_chapter4_evidence(add,equation,t,db,checks,ref):
    add(r'''# CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG TÌM KIẾM ẢNH CHIM TƯƠNG ĐỒNG

## 4.1. Phát biểu bài toán và nguyên tắc truy xuất

Đầu vào là ảnh về một con chim, có thể cùng hoặc khác nhóm metadata đang lưu. Đầu ra mặc định là5ảnh gallery được xếp giảm dần theo điểm nội dung của hệ thống. Query được đưa về cùng biểu diễn và scaler của gallery; không yêu cầu biết tên loài. Kết quả khác loài có thể hợp lý nếu giống màu/kết cấu/hình thể; ngược lại cùng loài nhưng khác màu giới tính, tuổi, tư thế có thể điểm thấp. Nhãn không tham gia xếp hạng hoặc hardfilter. Điểm75% là giá trị của hàm similarity thiết kế, không phải xác suất75%đúng loài hoặc phần trăm pixel giống nhau.

Không có training classifier trong đường query. Một truy vấn ảnh gallery trùng chính nó có thể đứng đầu vớiS≈1; production chưa loại self-match bằng hash. Vì vậy minh họa dưới đây dùng ảnh ngoài đường dẫn gallery và kiểm tra trùng byte, thay vì lấy một ảnh DBtự truy vấn rồi gọi đó là độ chính xác.

## 4.2. Kiến trúc, module và các luồng thực thi

### 4.2.1. Kiến trúc tổng thể

![Hình 4.1. Kiến trúc tổng thể theo chuỗi gọi hàm thật.](figures/architecture.png)

Trình duyệt gửi multipart image/top_k/flip_horizontal → FastAPIroute → `search_similar_images` → decoder → `BirdCBIRPipeline.from_saved_artifacts` → process → normalize → ORMread → rank → `SearchResponse`. Module nghiệp vụ tập trung pipeline, nhưng mỗi descriptor là hàm riêng để kiểm thử. CSDL không biết cách giải mã ảnh hoặc tính chi-square; frontend không tự sắp lại điểm. Đường CLIsearch gọi cùng service nên có thể kiểm chứng không cần browser.
''')
    add(table(['Module / entry','Đầu vào → đầu ra','Trách nhiệm / giới hạn'],[
        ['app/__main__.py → app.cli.main','argv → lệnh serve/index/check/search','Điểm vàoCLI, không tự đổi DB khi serve.'],
        ['app.main:app','Settings → FastAPI app/router/static','Khởi tạo app ở module; lifespan chỉ ensure_directories, không tạo DB.'],
        ['app.routes.api / web','HTTPbytes/form → JSON/HTML','Kiểm upload, bắt lỗi, mặc địnhTop5.'],
        ['app.preprocessing.core / orientation','bytes hoặc ndarray → ProcessedBird','EXIF,YOLO,mask,q,224canvas,flipthủcông.'],
        ['app.features.* / extractor','BGR224+mask → FeatureBundle raw','7active, gallerycònLBP28.'],
        ['app.features.normalization','rawbundle+joblib → bundlez','Transform3descriptor, khôngfitquery.'],
        ['app.models / database','ORMrecords ↔ PostgreSQL','Paths,metadata,3REAL[],version,giao dịch.'],
        ['app.retrieval.similarity','query/candidate/scales/weights →4scores','χ²/L2,3groups,p95,qfusion.'],
        ['app.pipeline.rank','query+listcandidate →RankedFeatureTopK','Quét/sortexact, candidate_indexliênkếtmetadata.'],
        ['app.templates/results.html','SearchResponse → cardsảnh+bars','In tênmetadata và similarity×100, không giải thích xác suất.'],
        ['app.datasets / CLIindex/restore','nguồn/snapshot →PNG+DB+artifacts','Quản trị gallery, tách khỏiqueryonline.']]))
    add(r'''### 4.2.2. Luồng gallery và luồng query

Luồng gallery đã thể hiện ở Hình3.1: decode/preprocess/extract → fit hoặc load artifact → transform → SQLwrite. Khi tạo gallery, fitp95 sau transform; khi append, khôngfit lại. Truy vấn chỉ đọc model/scaler/p95/DB, tạo artifactqueryriêng, không gọiindex.

![Hình 4.2. Luồng truy vấn ảnh mới và kiểu dữ liệu chuyển giữa module.](figures/query_flow.png)

Trong `search_similar_images`, ORM trả records còn giữ quan hệ feature; chuyển3listREALsangfloat32và validate. Pipeline trả candidate_index thay vì nhân bản metadata vào extractor. Service dùng index lấy ImageRecordtương ứng, tạo `/api/images/{id}`, điểm tổng và3điểmnhóm. `_save_query_artifacts` lưu original/processed/mask vào thư mụcUUID; việc lưu chỉ phục vụ hiển thị và không đăng ký ảnh query vào gallery. Trong khảo sát, đích ghi đã chuyển **trong đối tượng Settings ở bộ nhớ** sang `reports/.../evidence/http_queries`; thuật toán, weights,scalers,versionkhông đổi, `.env` không sửa.

## 4.3. Tính khoảng cách từ các vector

### 4.3.1. Khoảng cách histogram
''')
    add(equation('C4-01',r'd_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+10^{-10}}','app/retrieval/similarity.py:chi_square_distance','first/second là histogram float32 từ query/DB, castfloat64 trước tính;EPSILON1e−10','hai histogram cùngchiều khôngâm →scalar d≥0','query từ extractor; candidate từDB;epsilon/codehằng, khôngphải giátrịfit'))
    add(r'''Global dùng288bin; Spatial tính riêng3hist72rồi mean, không chi-square chung trên216như một histogram tổng1. [Lý thuyết] χ² đo chênh tương đối theo khối lượng bin, phù hợp phân bố không âm và làm giảm tác động đơn thuần của lượng pixel sauL1; L2hist/cosine cũng có thể dùng nhưng không phải code hiện tại. Epsilon tránh0/0ở bin cả hai0; không phải additive smoothing của chính histogram.

### 4.3.2. Khoảng cách Euclidean
''')
    add(equation('C4-02',r'd_2(a,b)=\sqrt{\sum_i(a_i-b_i)^2}','app/retrieval/similarity.py:euclidean_distance','GLCM/Gabor/Huz;Siloccupancy;HOGL2Hys; np.asarray(...float64) trước np.linalg.norm','hai vector từngdescriptor →scalar distance','scale của3descriptor lấy từ joblib; không áp χ² cho zâm'))
    add(r'''Euclidean nhạy thang từng chiều nên StandardScaler được áp cho các đại lượng số GLCM/Gabor/Hu trước. Silhouette chungdải[0,1], HOG đã chuẩn hóa cục bộ, giữ nguyên. Không lấy Euclidean trên vector3565Dghép duy nhất; không dùng cosine/số góc giữa một vector tổng. Số chiều2916củaHOG không tự tương đương trọng số lớn nhất, nhưng normthô của nó và tỉ lệ với các descriptor khác vẫn ảnh hưởng scorequa cách gộp.

### 4.3.3. Gộp khoảng cách descriptor thành ba nhóm
''')
    add(equation('C4-03',r'd_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3','app/retrieval/similarity.py:component_distances','joint_color=dGlobal; spatial_color=meanregionchi; color=dC','288+216hist từngảnh →dC','subweights từ Settings/.env: COLOR_JOINT_WEIGHT=.9,COLOR_SPATIAL_WEIGHT=.1'))
    add(equation('C4-04',r'd_T=0d_{LBP}+0.20d_{GLCM}+0.80d_{Gabor},\quad d_S=0.72d_{Sil}+0.10d_{Hu}+0.18d_{HOG}','app/retrieval/similarity.py:component_distances','texture/shape là scalar nhóm;rawdescriptor distances khôngphải điểm%','5L2 scalars +LBPoff →dT,dS','Settings/.env trọng số; noLBP0khôngtínhχ²LBP trongcomponent_distances'))
    add(r'''Trọng số trong mỗi bộ(group/subgroup)phải tổng1, được Settingsvalidate. Chúng là lựa chọn hiện dùng, không suy là optimum từ lầnminh họa. Color.4không đơn thuần làm mỗi thành phần Globalcó hệ số.36cuối: còn p95vàclipping, rồi quality-normalizedweights. Thayweightsvừa thayhàm distance vừa có thể làm scalequan hệ giữa nhóm khác trước; không đánh đồng thayweightsvới táiđịnhnghĩa đúngsai của query.

## 4.4. Chuẩn hóa khoảng cách và hợp nhất điểm

### 4.4.1. p95 không phải StandardScaler

Sau khi fit scaler/transform gallery, `fit_distance_scaling` lấy tối đa20000cặp ảnh khác nhau, không thứ tự, không lặp, rngseed42; Nnhỏ thì dùng số cặp khả dĩ nhỏ hơn. Dùng `np.percentile` lấy p5/p95cho mỗi dC,dT,dS. JSON lưu cảp5nhưng normalizehiện tại **không trừp5**. Mẫu không có query minh họa này; không dùng nhãn relevance để fitp95.
''')
    add(equation('C4-05',r'\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+10^{-10}},0,1\right),\quad g\in\{C,T,S\}','app/retrieval/similarity.py:DistanceRange.normalize','value=groupdistance; self.p95 từdistance_stats.json; p5chỉchẩn đoán','scalar nhóm≥0 →normalized[0,1]','p95ước lượng trên gallery profile hiện tại;EPSILON1e−10hằng'))
    add(table(['Nhóm','p5 lưu nhưng không trừ','p95 thật'],[(g,fmt(t['distance_scaling'][g]['p5'],10),fmt(t['distance_scaling'][g]['p95'],10)) for g in ['color','texture','shape']]))
    add(r'''[Lý thuyết] Chia mốc phân vịgiảm thống trị của nhóm có normthô lớn và ít nhạy với outliercực đoan hơn chia max. Đổi lại d≥p95bị bão hòa1, mất thôngtin phân biệt ở đuôi lớn; bảo toàn thứ tự chỉ trên phần chưa clip. Không gọi đây là biến đổi tuyến tính toàn miền hoặc “bảo toàn mọi rank tuyệt đối”. Trừp5rồiclip sẽ làm một vùng gần nhất thành0, nhưng implementation đã tránh thao tác đó. p95là thống kê khoảng cách cấpnhóm, còn scalercân từng chiều descriptor; hai công cụ không thay thế nhau. Có thể dùng robustscaler/metric khác, nhưng chưa có benchmark hiện tại để khẳng định tốt hơn.

### 4.4.2. Trọng số hiệu dụng theo chất lượng mask query
''')
    add(equation('C4-06',r'(W_C,W_T,W_S)=\frac{(0.4,0.3,0.3\operatorname{clip}(q,0,1))}{0.7+0.3\operatorname{clip}(q,0,1)}','app/retrieval/similarity.py:effective_weights','q=processed.quality.quality_score chỉ query; weights dict; chuẩn hóa tổng1','3baseweights+q →3Wfloat64','WEIGHT_COLOR=.4,TEXTURE=.3,SHAPE=.3 từ.env; q từvalidate_mask'))
    add(r'''qthấp giảmShapevà tái phân bố Color/Texture. [Lý thuyết] Đườngbao sai làm shape kém tin cậy, nhưng heuristicqkhông trực tiếp đánh giá đúngsai phân đoạn và không bảo đảm giảmShape là tối ưu. Fallback nếu tổngweight≤1e−10đặt đều1/3; với baseweightsđang dùng tổng≥.7nên không gặp. Các nhóm vẫn có thể chịuảnhhưởng masksai kể cảColor/Texture, không chỉShape.
''')
    add(equation('C4-07',r'D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1),\quad S_g=\operatorname{clip}(1-\widehat d_g,0,1)','app/retrieval/similarity.py:similarities','normalized=GroupDistances; final_distance=D;score[0]=S;score[1:]=groupS','normalized3groups +effectiveweights →4scores[0,1]','weights từC4-06; normalized từC4-05; không cóspeciesprior'))
    add(r'''UIhiển thị100S,100Sg. Tổngdistancecàng nhỏ similaritycàng lớn. Khi Wtổng1vàSgchưaphát sinhsaosố ngoài biên, S cũng bằngΣWgSg, nhưng không được cộng các thanh%khôngtrọngsố để suy rank. Mọi%là thang điểm thiết kế; không được gọi là accuracy, confidencecùngloàihoặc xác suất.

## 4.5. Tìm kiếm Top-5, API và giao diện

`BirdCBIRPipeline.rank` lặp toàn bộ1402candidate và tínhscorebằng các hàm ở trên, lưu `RankedFeature(candidate_index, similarity, color_similarity, texture_similarity, shape_similarity)`. Python `sort(key=similarity, reverse=True)` sắpgiảm và cắtmin(5,N). Với cùng vectorinput, đây là **tìm kiếm vét cạn chính xác theo hàm điểm đã định**, không phảilánggiềng gầnđúng. Độ phức tạp khoảng O(Nd)cho distancevàO(NlogN)cho sort, bộnhớO(Nd+N)do tải gallery+scores. dthực có chi phíkhác nhau giữaχ²/L2nên biểu thứcchỉ là tăng trưởngtiệm cận. Không dùng nhịphân/tamphân trên vector chưa có thứ tự, không clusterk-means, không huấn luyện classifier.

[Lý thuyết] Vét cạn dễ giải thích và kiểm chứng ởN1402, hỗ trợ mixedmetrics/p95/qweights; khi Nlớn, tải SQL+loopPythonkhó mở rộng. Vectorizedbatch, cachegallery/artefacts hoặc candidate-generationANNrồi rerank là hướng có thể cânnhắc, nhưng **chưa triển khai** trong bản CLEAN. Không có bằng chứng tốc độANN/recallANNđể ghi vào thành tíchhiện tại. Nếu dùngANN, mixedmetricsvàclippingyêu cầu kiểm tra candidate recall, không chỉ dựng indexL2trên concatvà gọi là cùng thuật toán.

API `/api/search` nhận image, top_k∈{5,10,20}, flip_horizontalbool; đáp ứng SearchResponsegồm previewURLs,mask_quality,results vàdebugnếu bật. Frontend `/` hiển thị form, `/search` render template; `results.html` hiển thị ảnh, tênfile/metadata, thứhạng,S và3thanhscore. `/api/images/{id}` đọc PNGđườngdẫn từDB;404nếu record/file thiếu. `/api/health` kết nối DB và kiểmfile artifacttồn tại, chưa xác minh modelảnhđúngmask; `/api/stats` countmetadata không phảikiểmđịnh taxonomy. Khi DB/gallery/artifactkhôngsẵn có,APItrả503cho loại lỗi đã bắt; webcó quy tắcbắt lỗiriêng, không được khẳng định mọi routecùngstatus.

## 4.6. Minh họa đầy đủ một truy vấn chạy thực tế

### 4.6.1. Nguồn truy vấn và điều kiện chạy
''')
    pre=t['preprocessing'];q=t['query'];top=t['top5'];tim=t['timing_ms']
    add(f'''Ảnh query là `image3.png` trích nguyên byte trong media của file Word người dùng cung cấp, ảnh chim đỏ đậu trên cành, đầu hướng trái. SHA-256: `{q['sha256']}`. Kích thước giải mã {pre['raw_shape']}, dtypeuint8BGRA; đưa BGR vào YOLO. Đã so SHA-256với nguồn DATA_SET và mọiPNGgallery: {len(q['byte_identical_gallery_or_source_matches'])}trùngbyte. Vì vậy không có selfmatchbyteđã biết. Tuy nhiên chưa làm kiểmtraphotogầntrùngsau crop/reencode; ảnh này từng có trong tài liệu/hội thoại thiết kế nên **không phải test độc lập chưa nhìn thấy**. Không dùng mộtqueryđể chọn lại weights.

Featureversion `{t['profile']['feature_version']}`, canvas224, HOG160,7positiveweightdescriptors3537D. Khôngflipthủcông. Gallery1402và tất cảvector giữ nguyên. Cả lệnhpipelinevàAPIsearchthật cùng trảTop5ID[478,487,493,483,1049]. Kết nối DB của script là transactionreadonly; querypreviewchỉ ghi vào thưmục báo cáo.

### 4.6.2. Kết quả YOLO, crop và chất lượng mask
''')
    eligible=[d for d in pre['candidates'] if d['eligible']]
    add(table(['Ứng viên','Class/name','Confidence','Diện tích tương đối','Scorechọn','Đượcchọn'],[(d['index'],f'{d["class_id"]}/{d["name"]}',fmt(d['confidence'],8),fmt(d['area_ratio'],8),fmt(d['selector_score'],8),d['selected']) for d in pre['candidates']]))
    add(f'''Số ứng viên birdđủngưỡng={len(eligible)}; predictorimgszthực={pre['predictor_imgsz']}. Maskchọn có {pre['original_selected_area']}pixel; sau morphology={pre['cleaned_area']}; tỷlệ={pre['quality']['object_ratio']:.9f}; component={pre['quality']['num_components']}; touches_border={pre['quality']['touches_border']}; q={pre['quality']['quality_score']:.12f}≈1. Bboxsạch={pre['bbox_clean']}; padbbox={pre['padded_bbox']}; cropshape={pre['crop_shape']}. Scale={pre['resize_scale']:.9f}, resized(w,h)={pre['resized_wh']}, offset(x,y)={pre['pad_xy']}; mask224cuối có {pre['output_mask_area']}pixel. Diện tích chất lượng đo ởmasknguồn, không lấy tỷlệmask224để tínhq. EXIFtại đây không suy ra đầu/đuôi; hướnggiữ theoảnh.

### 4.6.3. Vector và chuẩn hóa trung gian

Các bảng thực tế Chương3đã ghi pixelHSV,288weighted/smoothedbins trongCSV;10GLCM;18cặpMean/StdGabor;64occupancy;7Hu ở3tầng;9cellHOGvà36blockHOG. Không lặp toàn3537số trong thânbáo cáo; `QUERY_FEATURES.csv` có3537dòng, mỗi dòng descriptor/index/stored_group_index/ý nghĩa/raw/scalermean/scale/comparisonvalue. `QUERY_TRACE.json` lưu ma trậnGLCM,bộlọc,crop,normalizer,score; `evidence/query_arrays.npz` lưu nguyên pixel/mask/gradient/cellhist/vectors để tái lập mà không gọiYOLOlần nữa. `evidence/gallery_vectors.npz` giữ snapshotvectorcomparison1402ảnh theo đúng thứtựinputcủa lầnchạy. Các file này là artifactbáo cáo, không ghi lại DB.

LấyGLCMthành phần0thật làm ví dụStandardScaler: x={t['scalers']['glcm']['input'][0]:.9f}, μ={t['scalers']['glcm']['mean'][0]:.9f}, s={t['scalers']['glcm']['scale'][0]:.9f}, z=(x−μ)/s={t['scalers']['glcm']['transformed'][0]:.9f}. μ/scale không được tính từquery này; chúng được loadjoblibfit1402gallery. Công thức tính lạitrên toàn10+36+7chiều đượcasserttolfloat32, không đổiartifact.

### 4.6.4. Khoảng cách descriptor và chuẩn hóa nhóm choTop-5
''')
    add(table(['Rank/ID','dGlobalχ²','dSpatialmeanχ²','dGLCM','dGabor','dSil','dHu','dHOG'],[(f'{d["rank"]}/{d["image_id"]}',*[fmt(d['descriptor_distances'][k],7) for k in ['global_hsv','spatial_hsv','glcm','gabor','silhouette','hu','hog']]) for d in top]))
    add(table(['Rank/ID','dC','dT','dS','d̂C','d̂T','d̂S'],[(f'{d["rank"]}/{d["image_id"]}',*[fmt(d['group_distances'][k],8) for k in ['color','texture','shape']],*[fmt(d['normalized_distances'][k],8) for k in ['color','texture','shape']]) for d in top]))
    a=top[0];ds=a['descriptor_distances'];gd=a['group_distances'];nd=a['normalized_distances'];co=a['group_contributions']
    add(f'''Với ID{a['image_id']} ởrank1: dC=.9×{ds['global_hsv']:.9f}+.1×{ds['spatial_hsv']:.9f}={gd['color']:.9f}; dT=.2×{ds['glcm']:.9f}+.8×{ds['gabor']:.9f}={gd['texture']:.9f}; dS=.72×{ds['silhouette']:.9f}+.10×{ds['hu']:.9f}+.18×{ds['hog']:.9f}={gd['shape']:.9f}. Chia p95C/T/Srồi clipcho d̂=({fmt([nd[k] for k in ['color','texture','shape']],9)}). q≈1nên W=({fmt([t['weights'][k] for k in ['color','texture','shape']],9)}). ĐónggópD theoC/T/S=({fmt([co[k] for k in ['color','texture','shape']],9)}); D={sum(co.values()):.9f}; S=1−D={a['similarity']:.9f}={a['similarity']*100:.4f}%.

Không làm tròn từng bước trước khi rank; các bảng làmtròn để đọc, JSON/CSVgiữ floatđủđộ chínhxác. `TOP5_DISTANCE_BREAKDOWN.csv` lưuweights,p95,groupdist,normalizeddist,contribution,D,Scho cả5hàng. Khi cần giải thích “ảnhnàu vànghơnảnhđen màrankcao”, phải đọccác đónggóp này chứkhông chỉ so mắt hoặc chỉthanhColor; câu hỏi phụ thuộc queryvàweights, không nhãn.

### 4.6.5. Thứ tựTop-5, hình ảnh và cách đọc
''')
    add(table(['Rank','ImageID','Tênfile','Metadata (không lọc)','Color%','Texture%','Shape%','Overall%'],[(d['rank'],d['image_id'],d['file_name'],d['species'],*[f'{100*d["group_similarities"][k]:.4f}' for k in ['color','texture','shape']],f'{100*d["similarity"]:.4f}') for d in top]))
    add(r'''![Hình 4.3. Query vàTop-5thật; metadata được in để truy nguồn, không dùng để tính điểm.](figures/top5_actual.png)

[Quan sát minh họa, không phải qrels] Bốn ảnh đầu đều có tông đỏ/nâuđỏ, mỏmặt/mào và thânđuôi tương đối gần query; chúng khác gócthân và tưthếđuôi. Ảnh thứ5cũng có vùngđỏ/camvà cánh sẫm, nhưng không cùng tênmetadata với bốn ảnh đầu. Điều này phù hợp bảnchất CBIRkhông hardfilterloài. Không gán grade tựđộngtừ nhậnxét này, không biến4/5cùngmetadata thành Precisionthịgiác80%hoặc metrictoànbộ hệthống. Khácmetadata không đồng nghĩanonrelevantnếumục tiêu tươngđồng nội dung.

### 4.6.6. Kiểm chứng độc lập phép tính và thứ hạng
''')
    add(f'''Script báo cáo tính riêng χ²/L2/groupfusion/p95/qweight trên **toàn1402candidate** rồi sortcùngthứtựinput, không gọi `component_distances`để tạo kếtquảthamchiếu. Top5khớppipeline; sai sốgroupdistance lớnnhất={t['verification']['all_gallery_max_group_distance_error']:.3g}. Hu đa thức/GLCMcóma trận/HOGcell&blockcũngđược kiểmriêng; APIthật POSTmultiparttrả200và cùng5ID, điểmAPIđược lưu `evidence/api_response.json`. Lặp rank5lầntrên cùnginputđều cùngTop5. Sựlặp này không chứngminh tieSQLổnđịnh cho mọi lầnreload hoặc querymới.

## 4.7. Đánh giá kết quả đạt được và giới hạn

### 4.7.1. Kiểm thử chức năng và tính nhất quán

[Chạy thực tế] Chạy lại suite82testcủa CLEAN:82đạt,0lỗi/0thất bại; XMLtrong `evidence/pytest_results.xml`. Đây là unit/integrationtestcủa phầnmềm, không phải82queryđã chấmrelevance. Có cảnhbáodeprecation củaTestClient/httpxvàanyio, chưa làmtestfailnhưng cần theodõikhi nângdependency. BaPNGroundtripkhớpvectorDBchínhxác;1402PNGđúngsize;DBkhông cóorphan/missingfeature. Các requestkiểmthêmquarouterthật:
''')
    add(table(['Trường hợp','HTTP thực tế','HTTP mong đợi / kết quả','Đạt'],[(c['test'],c['status'],c.get('expected','200 hoặc404nhưendpoint'),c['passed']) for c in checks]))
    add(r'''Thiếuimage/corrupt/empty/top_k7bị422; wrongMIME415; quá15MiB413; tìmkiếm hợp lệ200; ảnhIDkhông có404. Chưa đo độ chínhxác mask, chưa chạyloadtestnhiềungười dùng, chưa cóbenchmarkảnhđađối tượnghoặcảnhloàimớilớn. Testgallerychỉ2candidate trả2không lặpảnhđểđủ5; thiếuartifact/galleryrỗngcó lỗi theo code/unit test, không môphỏngxóaartifactproductionđểthử. KhôngbirdthìserviceValueError; kếtquảHTTPtrênmọiảnhkhôngbirdchưa được benchmarktheotỷlệ.

### 4.7.2. Thời gian và phạm vi đo
''')
    add(table(['Khối','ms thực tế','Phạm vi'],[
        ['Decode',fmt(tim['decode'],8),'Decode/EXIF mộtảnh.'],['Load model',fmt(tim['model_load'],8),'Khởitạo YOLOlazyload, táchriêngkhỏi inference.'],
        ['Load scaler/p95',fmt(tim['artifact_load'],8),'Đọcjoblib/json mộtlần; cachehệđiềuhành cóthểđãấm.'],
        ['YOLO inference lầnđầu',fmt(tim['yolo_cold_first'],8),'Gồm predictorsetup, khônggồmloadmodelởhàngtrước.'],
        ['Crop/resize/pad',fmt(tim['crop_resize_pad'],8),'Gồmmorphology/quality, khônggồmYOLO.'],
        ['Trích toànfeaturequery',fmt(tim['extract_all'],8),'LBPoff;7descriptortrênảnhđãchuẩnhóa.'],
        ['Scaler transform',fmt(tim['scaler'],8),'Mộtlầnquery, khôngfit.'],
        ['SQLmaterialize1402rows',fmt(tim['sql_materialization'],8),'ĐọcORM+vector; khôngtạoconnectionengine/khôngdistance.'],
        ['Rank lầnđầu',fmt(tim['rank_first'],8),'Distance/fusion/sort; khôngSQL/extraction.'],
        ['Rankấm5lần—mean',fmt(statistics.mean(tim['rank_warm_5']),8),f'min={min(tim["rank_warm_5"]):.3f};max={max(tim["rank_warm_5"]):.3f};cùngquery/gallery.'],
        ['APIvalidTop5',fmt(next(c['elapsed_ms'] for c in checks if c['test']=='valid_top5'),8),'RequesttrongTestClient, gồmpipeline/DB/artifactsavevàkhởitạoYOLOtrongprocessđó.']]))
    add(r'''Không cộng các lần đo ở processkhácnhau để suy ralatenHTTPchuẩn; không gọi mean5ranklàp95latency hoặcThroughput. CPU/máy/phienban được lưu, nhưng không cốđịnhtảinền, không đođộcậpbộnhớ/GPU/đồngthời, nên cácmsnhỏkhácnhaukhông là cải thiệncóýnghĩa. KhôngthựcnghiệmsoANN/SQLvectorizedtronglượt này. KếtquảchỉphảnánhđườngcodevétcạnPythonhiện cóvàchỉsốđođãđặt.

### 4.7.3. Chất lượng truy xuất nội dung: điều gì có thể kết luận

Vòngnày xácminhthuậttoán/thứhạngvà trìnhbàymộtquerythật; chưa có relevancejudgmentđộc lậpcho profileDATA_SET224đểtínhPrecision@5,mAP@nDCGthịgiác. Không tựlấyspecieshoặckhoảngcáchfeaturelàmnhãnđúngđể“chứngminh”chínhhệ thống. Không có cơsởkếtluậnweightshiện tại là tối ưuhoặcbỏvĩnhviễnHu/HOG/Silhouettechỉ từdemo.

Thínghiệm lịch sử `D:/PROJECT/TEST CSDL/results/species_retrieval_ablation/summary.md` là **speciesretrieval**, galleryv8-hu7cũ1468vector, subset938ảnhnhãncónguồn/168tênnhóm;holdoutvalid504; baselineB1Global1Spatial0,GLCM1/3Gabor2/3vàscalersfitcalibration. B1nDCG@10=15.60%,mAP@10=8.44%,P@10=10.65%. Cấu hìnhno_silhouette3257Dđượcchọncalibrationvàxácnhậnkhông-thua-kémtrongmarginđãđịnh:ΔnDCG+.18pp,ΔmAP+.08pp, không phải tăngcóýnghĩathốngkê. Artifactđềxuất đókhôngtriểnkhaitrong CLEANhiệnđang7descriptor3537D. Không gắn cácmetriccũnàycho1402ảnh224mớivà không coi speciesrelevance bằng ngoại hình.

Vòngmanualpooledcũ `results/final_feature_combinations/report.md` có24queryđãthamgiatuningvàpoolchấmchưaphủđầyđủmọicấu hình; meantrêncohortkhácnhaukhôngso trực tiếp. AP/Recall/nDCGchỉđối với pool ứngviên, khôngtoàngallery. Những kếtquả này cungcấpbối cảnhkhảo sát đặc trưng, không bổsungmột“testđộc lập”cho báo cáo này. Nếu cầnkếtluận giữ/bỏtrongprofilemới, phải đánhgiáđộc lập cùngquery/gallery/poolvàđóngbăng quy tắc trước,khôngchọnweightsbằngảnhminhhọanày.

### 4.7.4. Đáp ứng yêu cầu và hạn chế còn lại
''')
    add(table(['Yêu cầu','Bằng chứng đạt','Giới hạn phải ghi'],[
        ['YC3trích7descriptor/quảntrịDB','Côngthức↔code,vectorCSV,schemaREAL[],3roundtrip','Không cóCRUD/migrationtổngquát;biênmaskvàparameterchưachứngminhtốiưu.'],
        ['YC4inputảnhmới→5ảnhgiốngnhất','API/pipeline/independentcalculationcùngTop5,ảnhhình4.3','“Giốngnhất”theohàmđiểmđãđịnh;khôngđảmbảohợpýngườixemởmọiquery.'],
        ['YC4a sơđồ/module/dataflow','3sơđồ+ERD+moduleI/O','ANN/classifierkhôngthực hiện,khôngđưavàosơđồproduction.'],
        ['YC4btrunggian','Full3537features,mask,cells,Hu,normalizers,distanceCSV','JSON/NPZbổsungthânbáocáo,không thay bằngsốgiả.'],
        ['YC4cđánhgiá','82test,APIcases,read-onlyaudit,timing,limitations','Chưacómetricrelevancethịgiáctestđộclậpprofilemới.'],
        ['YC5demo','CóđườngCLIservevàUIkết quả','Chưademotrựctiếptrướcgiảngviêntronglượtnày;khôngđồngnhấthìnhofflinevớilivestagedemo.']]))
    add(r'''Maskcắtchân/vânlông, posechụpchéo, khácmàudoánh sáng vànhậnnhầm EXIFvẫn cóthể làmfeaturekhác. Spatial/Silhouette/HOGnhạyvị trí;Hu/Gaborcóbất biến/multiscaleởmứcgiới hạn,khôngkhôiphụcchi tiếtđãmất. Chấtlượngdatasetđồngđềuvàtrain-independentgroundtruthquantrọnghơnsuyrằngnhiềuchiềuluôntốt. Servercầnđượcrestartkhiđổi.envvìget_settingscache;khôngđượcchỉsửa.env.examplevàrồikếtluậnweightskhôngcótácdụng.

DBarraykhôngindexvector;API đọcfullgallerymỗirequest,nênNcao/sqlpayloadvàloopdistancegâychi phí. Pathabsolutehạnchếdichuyểnmáy;thiếubướcverifyhashnội tạimỗirequest;error503hiệntrảstr(exception)cầnthậntrọngbảo mậttriểnkhai. Những điều này là hạn chế, khôngđượctựsửabusinesscodechỉđểbáocáođẹp. ThưviệnYOLOcótạoruntime-settingsphụtronglầnloadđầutiên;filemớinàyđãđượcdờivàothưmụcbáocáo,khôngsửacấuhìnhnghiệpvụ/model/scaler.

## 4.8. Kết luận Chương 4 và tái lập demo

HệthốngđãtriểnkhaiCBIRmàu–kếtcấu–hìnhhọc,end-to-endtừảnhmớiđếnTop5. Chươngnàyđãchỉrõcácđạilượngtừảnh/từDB/từartifact/từsettings,đưađượccácgiátrịtrunggianthậtvàkiểmchứngđộclậpđiểm/thứhạng. Thànhcôngchứcnăngvàtínhnhấtquánđượcxácnhận;chấtlượngtươngđồngthịgiáctổngquátvàđộ tốiưuparametervẫnchưađủbằngchứng.

Đểdemo, mởđúng `D:/PROJECT/BIRD_CBIR_CLEAN`,chọninterpreterđủdependency,kiểmtra`python -m app check --full`,chạy`python -m app serve --port 8001`,mở`http://127.0.0.1:8001`,uploadảnhgốc,chọnTop5vàkhôngbậtflipnếukhôngmuốnđảohướng. HiệnCLEANchưacó.venvriêng,cóthểdùnglệnhrõràngsau(chỉhướngdẫn,khôngtựkhởiservertrongbáocáo):

```powershell
cd "D:\PROJECT\BIRD_CBIR_CLEAN"
& "D:\PROJECT\TEST CSDL\.venv\Scripts\python.exe" -m app check --full
& "D:\PROJECT\TEST CSDL\.venv\Scripts\python.exe" -m app serve --port 8001
```

Khôngchạylệnhindexrebuild/restoretrênDBđãcódữliệuchỉđểdemo. Muốnmôitrườngđộclậpthìdùngsetup.ps1đãcủaprojectđểtạo.venv/càidependency;khôngcopythưmụcvenvbằngtay. FilegốccủaWord,sourcecode,.env,scalers,p95,weightsvàcảhai bảngDBđượcgiữnguyêntrongvòngkhảosát.

### Danh mục minh chứng kèm theo

`MAPPING_REPORT_CODE.md`:59Equationgốc+C3/C4formulas,đườngcodevàbiếntươngứng. `AUDIT_FINDINGS.md`:sailệch/hạnchế/cầnxácminh. `QUERY_TRACE.json`:toàn bộtruyvết. `QUERY_FEATURES.csv`:3537thànhphầnthật. `TOP5_DISTANCE_BREAKDOWN.csv`:chi tiếtfusionTop5. `evidence/source_index.json`:hash/function/lineno. `evidence/database_schema.json`:schema/count/index. `evidence/production_protection.json`:hashtrước/sauvàfingerprintDB. `source_word/equations.json`:OMMLgốcvàlinearization,khôngbỏquaEquation. `figures/`:hìnhvàsơđồcónguồndữliệuthật. `tools/`:scriptbáocáođộclập,khôngmoduleproduction.

Tài liệu gốc và nguồn kỹ thuật được dùng: (1) `btl-nhom-18 (1).docx`,phầnChương1–2và59OMML; (2)cácfilecodeCLEANtrongmapping/hashmanifest; (3)implementationscikit-image0.26.0càiđặttạimáy; (4)profile/joblib/p95runtimeCLEANv10-224-exif; (5)PostgreSQLschema/queriesread-only; (6)reportmigrationvàbáocáothínghiệmcũđãghirõđiềukiện. KhôngdùngcôngthứctrênInternetđểthaythếimplementationthựctế.
''')


def build_mapping(eqs,formulas,idx):
    # Defined below: all original equations retained; implementation grouping does not drop any ID.
    write_mapping(eqs,formulas,idx)


def build_audit(t,db,checks):
    write_audit(t,db,checks)


def build_chapter4(add,equation,t,db,checks,ref):
    generated=[]
    build_chapter4_evidence(generated.append,equation,t,db,checks,ref)
    doc=(OUT/'tools/chapter4.md.in').read_text(encoding='utf-8')
    replacements={}
    for s in generated:
        m=re.search(r'\((C4-\d+)\)',s)
        if m and '$$' in s:replacements[m[1]]=s
    tables=[s for s in generated if s.startswith('\n|')]
    names=['MODULES','P95','DESCRIPTOR_DISTANCES','GROUP_DISTANCES','TOP5_TABLE','API_CHECKS','TIMING','REQUIREMENTS']
    # YOLO candidates table precedes descriptor distances in the source stream.
    order=['MODULES','P95','YOLO_TABLE','DESCRIPTOR_DISTANCES','GROUP_DISTANCES','TOP5_TABLE','API_CHECKS','TIMING','REQUIREMENTS']
    assert len(tables)==len(order),(len(tables),len(order))
    replacements.update(zip(order,tables))
    replacements['MODULES']=table(['Module / entry','Đầu vào → đầu ra','Trách nhiệm / giới hạn'],[
        ['app/__main__.py → app.cli.main','argv → lệnh CLI','Điểm vào serve/index/check/search; serve không nhập lại dataset.'],
        ['app.main:app','Settings → FastAPI app/router/static','Khởi tạo ở cấp module; lifespan chỉ ensure_directories, không tạo DB.'],
        ['app.routes.api / web','HTTP bytes/form → JSON/HTML','Kiểm upload, gọi service, xử lý lỗi, mặc định Top-5.'],
        ['app.preprocessing.core / orientation','bytes/ndarray → ProcessedBird','EXIF, YOLO, mask/q, crop/pad 224, flip thủ công.'],
        ['app.features.* / extractor','BGR224 + mask → raw FeatureBundle','7 descriptor hoạt động; gallery còn lưu LBP28.'],
        ['app.features.normalization','raw bundle + joblib → bundle chuẩn hóa','Transform GLCM/Gabor/Hu, không fit query.'],
        ['app.models / database','ORM records ↔ PostgreSQL','Metadata, paths, REAL[], version, giao dịch.'],
        ['app.retrieval.similarity','query/candidate + artifact/weights → scores','Chi-square/L2, nhóm, p95, fusion theo q.'],
        ['app.pipeline.rank','query + gallery → Top-K','Quét và sort exact; candidate_index liên kết metadata.'],
        ['app.templates/results.html','SearchResponse → HTML','Ảnh và thanh điểm; metadata không phải relevance.'],
        ['app.datasets / CLI index/restore','nguồn/snapshot → PNG/DB/artifact','Quản trị gallery tách khỏi truy vấn online.']])
    tm=t['timing_ms']
    replacements['TIMING']=table(['Khối','ms thực tế','Phạm vi'],[
        ['Decode',fmt(tm['decode'],8),'Decode/EXIF một ảnh.'],['Load model',fmt(tm['model_load'],8),'Lazy load, chưa gồm inference.'],
        ['Load scaler/p95',fmt(tm['artifact_load'],8),'Đọc joblib/JSON, cache hệ điều hành có thể đã ấm.'],
        ['YOLO lần đầu',fmt(tm['yolo_cold_first'],8),'Gồm predictor setup, không gồm load model hàng trước.'],
        ['Morphology/crop/resize/pad',fmt(tm['crop_resize_pad'],8),'Không gồm YOLO.'],
        ['Trích feature query',fmt(tm['extract_all'],8),'7 descriptor; LBP tắt, chưa gồm scaler.'],
        ['Transform scaler',fmt(tm['scaler'],8),'Chỉ transform query, không fit.'],
        ['SQL materialization',fmt(tm['sql_materialization'],8),'Tải 1402 ORM/vector; không distance, không tạo engine.'],
        ['Rank lần đầu',fmt(tm['rank_first'],8),'Distance/fusion/sort; không SQL/extraction/I/O.'],
        ['Rank ấm 5 lần: mean',fmt(statistics.mean(tm['rank_warm_5']),8),f'Min {min(tm["rank_warm_5"]):.3f}; max {max(tm["rank_warm_5"]):.3f}; cùng query/gallery.'],
        ['API Top-5',fmt(next(c['elapsed_ms'] for c in checks if c['test']=='valid_top5'),8),'TestClient request gồm DB/pipeline/save preview và lần load YOLO của process đó.']])
    replacements['REQUIREMENTS']=table(['Yêu cầu','Bằng chứng đạt','Giới hạn'],[
        ['YC3: trích đặc trưng, quản trị DB','Mapping, CSV vector, schema REAL[], roundtrip 3 PNG','Chưa có CRUD/migration tổng quát; chưa chứng minh parameter tối ưu.'],
        ['YC4: ảnh mới → 5 ảnh tương đồng','API/pipeline/phép tính độc lập cùng Top-5','Giống nhất theo hàm điểm, không bảo đảm mọi người xem đồng ý.'],
        ['YC4a: sơ đồ/module/I/O','Ba sơ đồ và ERD dựa code','Không đưa ANN/classifier vào thành phần đã triển khai.'],
        ['YC4b: minh họa trung gian','3537 thành phần, ma trận, Hu/HOG, CSV fusion','Số liệu thật, không thay bằng ví dụ giả.'],
        ['YC4c: đánh giá','82 test, API, timing, audit/giới hạn','Chưa có metric relevance thị giác độc lập của profile mới.'],
        ['YC5: demo','Đã có CLI serve và UI kết quả','Chưa demo trực tiếp trước giảng viên; hình offline không thay live demo.']])
    replacements['API_CHECKS']=table(['Trường hợp','HTTP thực tế','Kết quả','Đạt'],[(c['test'],c['status'],'Top-5 khớp trace' if c['test']=='valid_top5' else 'Đúng trạng thái mong đợi',c['passed']) for c in checks])
    p=t['preprocessing'];q=t['query'];sc=t['scalers']['glcm'];top=t['top5'][0]
    replacements['QUERY_SOURCE']=f"Ảnh query là `image3.png` trích nguyên byte từ media trong file Word người dùng cung cấp. Kích thước giải mã {p['raw_shape']}, uint8 BGRA; BGR được đưa vào YOLO. SHA-256: `{q['sha256']}`. Đã so hash với tất cả nguồn DATA_SET và PNG gallery, tìm thấy {len(q['byte_identical_gallery_or_source_matches'])} ảnh trùng byte. Chưa kiểm tra ảnh gần trùng sau crop/re-encode nên không khẳng định đây là bức ảnh chưa từng xuất hiện dưới biến thể khác."
    replacements['PREPROCESS_VALUES']=f"Tham số imgsz mục tiêu của predictor = {p['predictor_imgsz']}, chưa xác minh shape tensor letterbox. Mask được chọn có {p['original_selected_area']} pixel; sau morphology còn {p['cleaned_area']}; object_ratio = {p['quality']['object_ratio']:.9f}, components = {p['quality']['num_components']}, touches_border = {p['quality']['touches_border']}, q = {p['quality']['quality_score']:.12f}. Bbox sạch = {p['bbox_clean']}; bbox đã padding = {p['padded_bbox']}; crop shape = {p['crop_shape']}. Scale = {p['resize_scale']:.9f}; resized (w,h) = {p['resized_wh']}; offset (x,y) = {p['pad_xy']}; mask 224 cuối có {p['output_mask_area']} pixel."
    replacements['SCALER_EXAMPLE']=f"Ví dụ GLCM thành phần 0: x = {sc['input'][0]:.9f}, μ = {sc['mean'][0]:.9f}, s = {sc['scale'][0]:.9f}; z = (x−μ)/s = {sc['transformed'][0]:.9f}. μ và s được load từ joblib đã fit trên 1402 ảnh gallery, không tính từ query này. Kiểm tra tính lại 10+36+7 chiều đều nằm trong sai số float32 cho phép."
    ds=top['descriptor_distances'];gd=top['group_distances'];nd=top['normalized_distances'];co=top['group_contributions']
    replacements['FIRST_DISTANCE_EXAMPLE']=f"Với ID {top['image_id']} ở rank 1: dC = .9×{ds['global_hsv']:.9f} + .1×{ds['spatial_hsv']:.9f} = {gd['color']:.9f}; dT = .2×{ds['glcm']:.9f} + .8×{ds['gabor']:.9f} = {gd['texture']:.9f}; dS = .72×{ds['silhouette']:.9f} + .10×{ds['hu']:.9f} + .18×{ds['hog']:.9f} = {gd['shape']:.9f}. Sau chia p95 và clip: d̂ = ({fmt([nd[k] for k in ['color','texture','shape']],9)}). q gần 1 nên W = ({fmt([t['weights'][k] for k in ['color','texture','shape']],9)}). Đóng góp vào D theo C/T/S là ({fmt([co[k] for k in ['color','texture','shape']],9)}); D = {sum(co.values()):.9f}; S = 1−D = {top['similarity']:.9f}, tức {top['similarity']*100:.4f}%."
    replacements['INDEPENDENT_CHECK']=f"Script độc lập tính χ², L2, group fusion, p95 và W(q) cho toàn 1402 candidate rồi sort cùng thứ tự đầu vào. Nó không dùng kết quả của `component_distances` để tạo tham chiếu. Top-5 khớp pipeline; sai số khoảng cách nhóm lớn nhất {t['verification']['all_gallery_max_group_distance_error']:.3g}. Công thức Hu, cell histogram và toàn HOG cũng được kiểm tra riêng. POST multipart qua API thật trả HTTP 200, cùng 5 ID; đáp ứng lưu trong `evidence/api_response.json`. Năm lần rank lặp lại trên cùng input đều cùng Top-5."
    for key,value in replacements.items():doc=doc.replace('@@'+key+'@@',value)
    assert '@@' not in doc,re.findall(r'@@.*?@@',doc)
    add(doc)


def write_mapping(eqs,formulas,idx):
    # IO and provenance are shared explicitly, then specialized for every equation.
    families=[
        (1,6,'2.1.1 Global HSV','app/features/color.py','_joint_hsv_histogram','HSV uint8 H∈0..179,S/V∈0..255 từ cv2.cvtColor(processed.image,BGR2HSV); maskbool224 foreground','Đếm có trọng số288 → Hue smooth288 → L1float32, Color[0:288]','Bins18×4×4, a=.10,b=.50, hai lân cận.25 trong code; minimum_pixels=1; không đọc a/b từ.env.'),
        (7,12,'2.1.2 Spatial HSV','app/features/color.py','extract_color_features','Cùng HSV/mask224; bbox từ mask_bbox(binary), boundarieslinspace4biênnguyên','3×72float32L1riêng, ghépColor[288:504]','3vùng,12×3×2bin,hằng;minimumpixels8; smoothinggọi _joint_hsv_histogram với12Hbins.'),
        (13,21,'2.2.1 GLCM','app/features/texture.py','extract_texture_features','grayuint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉcặphai maskTrue','4ma trận32×32 →4×5stats →mean/stdinterleave10, Texture[28:38]','32mức,offsets(0,1),(-1,1),(-1,0),(-1,-1);epscorr/entropy1e−12hardcoded;std ddof0.'),
        (22,30,'2.2.2 Gabor','app/features/gabor.py','extract_gabor_features','grayfloat32/255, fillnền=foregroundmean; AREAresize128; maskNEAREST128','18absresponse →Mean/Std36float32, Texture[38:74]','λ4/8/16,θkπ/6,σ.56λ,γ.5,ψ0;K15/27/55;BORDER_REFLECT,eps1e−8,co ellipse radiusλ/2;hằngmodule.'),
        (31,32,'2.3.1 BBox Silhouette','app/features/shape.py','_silhouette_grid','maskbool224; bboxcrop,squarepad,uint8AREAresize128>=.5','8×8occupancy row-major64float32[0,1], Shape[0:64]','size128,grid8,cell16×16,khôngL1/StandardScaler;hằngmodule.'),
        (33,48,'2.3.2 Hu Moments','app/features/hu.py','extract_hu_moments','mask224uint8binary;cv2.moments(binaryImage=True)','φ7float64 →ℓ7float32 →z7float32Shape[64:71]sau normalizers','threshold1e−30hardcoded;nan_to_numnan0/inf±30;mean_/scale_từmodels/dataset_v2_224/hu_scaler.joblib.'),
        (49,59,'2.3.3 HOG','app/features/hog.py','extract_hog_features','grayfloat32/255,masknền0,AREAresize160;skimage.sqrt sauresize','10×10×9cellhist →9×9×2×2×9normalizedblocks →2916float32,Shape[71:]','SIZE160,CELL16,BLOCK2,BINS9;unsigned;L2-Hys .2,eps1e−5từskimage0.26.0;biên0;hardbin,chia256.'),
    ]
    specs={
        1:('JOINT_DIM=int(np.prod(JOINT_BINS))=288;18,4,4 là hằng module.','Đúng chiều; phân biệt288Global với504Color.'),
        2:('h,s,v là chỉ số dọc ba trục histogramdd; histogram.ravel() mặc định C-order, nên16h+4s+v.','Khớp thứ tự, không phải flatten HSVpixel.'),
        3:('S(p)=pixels[:,1] lấy từ hsv[mask]; saturation_weights=.10+.90*S.float32/255. a=.10hardcoded; w là mảng trọng số pixel truyền vào weights=histogramdd.','Công thức tham số hóa; triển khai là trường hợp a=.10. a không là trọng số Color.'),
        4:('C=histogram trước smoothing; Ω=pixels=hsv[mask]; indicator là các bin của histogramdd với range(0,180),(0,256),(0,256).','Histogramdd tích lũy float64 sau đócastfloat32; không đếm theo nhãn.'),
        5:('Ctilde=histogram sau .50*hist+.25*np.roll(hist,1,axis0)+.25*np.roll(hist,-1,axis0);b=.50;Hb=18.','Hai hệ số láng giềng đều(1−b)/2=.25;modulo do np.roll;chỉlàmtrơnH.'),
        6:('f=histogram.ravel();total=float(sum);/=total nếu>0; minpixels<1trảzero288.','Bổ sung nhánh total0/minpixels;L1củaGlobal không của toànColor.'),
        7:('SPATIAL_DIM=SPATIAL_REGIONS*SPATIAL_REGION_DIM=3*72.','Đúng216, mỗi vùng72.'),
        8:('r=indexloop0..2;histogram.ravel Corder h,s,v;concatenate regions =>72r+6h+2s+v.','LocalSpatialoffset;vị trí lưuColorcộng288.'),
        9:('M_r=region_mask:zeros_like(binary),gán lát[y1:y2,boundaries[r]:boundaries[r+1]]=binary cùnglát.','Ranh giới np.linspace(x1,x2,4,dtype=int),không chia bỏcộtdư.'),
        10:('C_r từ _joint_hsv_histogram(hsv,region_mask,SPATIAL_BINS,minimum_pixels=8);pixelsr=hsv[M_r].','a=.1nhưGlobal, bins12/3/2;vùngítpixeltrảzero.'),
        11:('Ctilde_r cùng np.rollaxis0, nhưng Hueaxis12; b=.5cốđịnh/hailánggiềng.25.','Modulo12không phải18.'),
        12:('f_r=smoothedcounts/sumriêng;np.concatenate3vùng,không L1toànSpatial.','Tổng mỗi vùng1hoặc0, tổngSpatialtốiđa3.'),
        13:('5properties×(mean,std)=10;BASE_TEXTURE_DIM=LBP28+GLCM10=38.','Không gọi cả38Texturebase làGLCM.'),
        14:('Cδ tạo np.add.at(source,target) và np.add.at(target,source);matrix/=matrix.sum().','Cδ đãđốixứng,kểcảdiagonal tăng2;mỗicặphaimaskTrue;emptyPzero.'),
        15:('i,j=np.indices;delta=i−j;contrast=sum(matrix*delta**2).','i,j là mức lượngtử0..31,khôngtọađộảnh.'),
        16:('homogeneity=sum(matrix/(1+delta**2)).','Mẫu1+(i−j)^2,không1+abs(i−j).'),
        17:('energy=sqrt(sum(matrix**2)); ASM=sumP²không được xuất riêng.','ĐúngEnergy,sai nếu mô tả đây làASMkhôngcăn.'),
        18:('marginal_i/j=sumaxis;mean_i/j=sum(level*marginal);std=sqrt(sum((level−mean)²*marginal));numerator=sum((i−mean_i)*(j−mean_j)*P).','denominator<=1e−12thì1;Pemptythì0theohàm,chưathểhiệnởphânthứclýtưởng.'),
        19:('positive=matrix[matrix>0];entropy=−sum(positive*log2(positive+1e−12)).','Công thức entropy lýtưởngkhớpnguyênlý;codecóeps1e−12,vìvậy khôngkhớpsốthựctuyệtđốivớilog2P.'),
        20:('per_angle.shape=(4,5);per_angle.mean(axis0) với4hướng.','Meantrênhướng,chưa StandardScaler.'),
        21:('per_angle.std(axis0) ddof0;column_stack(mean,std).ravel interleaving.','Stdpopulationchứkhôngddof1;thứtự10thànhphầnrõtrongCSV.'),
        22:('GABOR_DIM=len(WAVELENGTHS)*len(ORIENTATIONS)*2=3*6*2.','Đúng36;18filter,mỗifilter2stats.'),
        23:('g=cv2.getGaborKernel((K,K),sigma,orientation,wavelength,gamma=.5,psi=0,CV32F).','Kernel thựcCosine,môhìnhOpenCVhữu hạn;khôngGaborphức.'),
        24:('x/y là tọa độ kernel centered;orientation=θ; tọa độxoay nằmtronggetGaborKernel.','Không có biến xprime/yprimePython vì OpenCVthựchiện;parameter/responseđãtruyvết.'),
        25:('sigma=.56*wavelength,gamma=.5,psi=0 trong_kernel;không.env.','KếtquảK=ceil(6sigma) nânglẻ15/27/55;khôngtham sốfit.'),
        26:('kernel-=float(mean);kernel/=float(sqrt(sum(kernel*kernel))+1e−8).','Epsilon ngoài căn,khácL2-Hyseps²trongcăn.'),
        27:('response=abs(cv2.filter2D(resized,CV32F,kernel,borderType=BORDER_REFLECT)).','filter2D là correlation;ψ0kernelđốixứng180đãkiểm,songcầnghirõhàmkhácđịnhnghĩaconvolutiontổngquát.'),
        28:('values=response[valid];float(values.mean()). valid=erodedmask hoặcmask128fallback.','Ω* không phải toànảnh/nền;MeanrawchưaStandardScaler.'),
        29:('float(values.std()) ddof0;statistics.extend((mean,std)).','Stdabsresponse,trướcz;không giữ bản đồ vịtrítrong36D.'),
        30:('N=len(values)=valid.sum();valid từ ellipse radiusmax(1,round(λ/2));emptyfallback.','Co2/4/8 không bằng nửaK;khôngclaimhoàntoànloạiảnhhưởngbiên.'),
        31:('SILHOUETTE_DIM=GRID_SIZE*GRID_SIZE=64;rrowsouter,cinnerlist.','8r+c đúngindexShape[0:64].'),
        32:('cell16×16boolean sau_bbox_normalized_mask;float(np.mean(cell)).','Mẫu256khớp128/8;resizeuint8cólàmtròn trước>=.5.'),
        33:('raw=cv2.HuMoments(cv2.moments(binary,binaryImage=True)).ravel();raw7float64.','Vectorφlýtưởngtrướcsignedlog không phải giátrịlưutrực tiếpDB.'),
        34:('raw=φ;result=ℓfloat32;normalizers.hu.transform result[64:71]thànhz.','Kýhiệuℓ/zriêng;hu_scaler.mean_/scale_fitgallery1402.'),
        35:('cv2.moments keysm00,m10,m01,m20,m11,m02,m30,m21,m12,m03;binaryImageTrue coi mọiforeground1.','m_pqtheoraster224,khôngintensityweighted.'),
        36:('xbar=m10/m00,ybar=m01/m00;OpenCV sửdụng nội bộ;reporttraceghiđủm.','Maskkhôngrỗngnênm00>0;centroidđãtínhminhhọa.'),
        37:('cv2.moments trảmu20,mu11,mu02,mu30,mu21,mu12,mu03 từcenteredcoordinates.','μmomentkhácmean_ củaStandardScaler.'),
        38:('OpenCVkeysnu20,nu11,nu02,nu30,nu21,nu12,nu03=η chuẩn hóa.','Khớpsốmũ1+(p+q)/2;khôngdùngrawmthaynu.'),
        39:('A=nu30+nu12;B=nu21+nu03;khôngtạobiếnA/Btrongproduction vìcv2.HuMomentsđónggói.','ScriptđộclậptáiđặtA/Bđểkiểmchứngphépđa thức.'),
        40:('C=nu30−3nu12;D=3nu21−nu03;thực hiệntrongOpenCV.','ScriptkiểmchứngC/Dtừmoments thật.'),
        41:('φ1=nu20+nu02;raw[0].','Đãđốichiếubằngtínhriêngtừnu.'),
        42:('φ2=(nu20−nu02)²+4nu11²;raw[1].','Không nhầmmu thànhnu.'),
        43:('φ3=C²+D²;raw[2].','C,D làtổhợpη,khôngcườngđộmàu.'),
        44:('φ4=A²+B²;raw[3].','A,Bđãđịnhnghĩatừν30/ν12/ν21/ν03.'),
        45:('φ5=C*A*(A²−3B²)+D*B*(3A²−B²);raw[4].','Cóthểâm;giữdấutrongℓ.'),
        46:('φ6=(nu20−nu02)*(A²−B²)+4*nu11*A*B;raw[5].','4η11AB lànhânA,B;không phải subscript11AB.'),
        47:('φ7=D*A*(A²−3B²)−C*B*(3A²−B²);raw[6].','Phảnchiếu cóthểđổidấuφ7;khôngkhẳngđịnhbấtbiếngương.'),
        48:('nonzero=abs(raw)>1e−30;result[nonzero]=−sign(raw)*log10(abs(raw));otherszero.','nan_to_numthaynan0/inf±30;khôngclipmọigiátrịhữuhạn.'),
        49:('HOG_DIM=HOG_BLOCKS_PER_AXIS²*HOG_REGION_DIM=9²*36.','9blocks/axis từ160/16−2+1,không224/16.'),
        50:('normalized_blocks.shape=(9,9,2,2,9);ravelCorder;indexi=((((9br+bc)*2+cr)*2+cc)*9+k).','StoredShapeoffset71;binpositionkhôngđồngnghĩapixel.'),
        51:('gray=imageBGR2GRAY.float32/255;gray[~mask]=0;resized=AREA160;hog(transform_sqrt=True).','sqrt sauresize;mask trướcresize;khôngsqrttrướcresize.'),
        52:('skimage _hog_channel_gradient:g_col[:,1:-1]=channel[:,2:]−channel[:,:-2];g_col[:,0/-1]=0.','Gxkhôngchia2;columnbiên0.'),
        53:('g_row[1:-1,:]=channel[2:,:]−channel[:-2,:];g_row[0/-1,:]=0.','Gy dươngtheoyảnhđixuống;rowbiên0.'),
        54:('mag=hypot(g_col,g_row) trongCython histogram;gradients castfloat64.','Tínhriêngmagnitude/cellhistđãkhớptrongsaisốfloat.'),
        55:('orientation=degrees(atan2(g_row,g_col)) modulo180 trong actualCython.','Unsigned0..180,không0..360.'),
        56:('orientation_histogram10×10×9;hardassignk=angle//20,cell sum magnitude/256;khôngangular interpolation.','Đãgọiextensioncàiđặtvàtínhlạiđủcellhist;khôngtựthêmnộisuyHOGkinhđiển.'),
        57:('_hog_normalize_block:L2-Hys first block/sqrt(sum(block²)+eps²).','eps1e−5tham sốdefaulttừinstalled _hog.py;khácdistanceeps.'),
        58:('out=np.minimum(out,.2) trong_hog_normalize_block.','Chỉclipởgiữa;vectorcuốicóthể>.2.'),
        59:('out/=sqrt(sum(out²)+eps²) lần2;normalized_blocks float32,ravel.','81blocknormalizeđộclập;khôngL2toàn2916.'),
    }
    overrides={14:'_masked_glcm',15:'_glcm_properties',16:'_glcm_properties',17:'_glcm_properties',18:'_glcm_properties',19:'_glcm_properties',23:'_kernel',24:'_kernel',25:'_kernel',26:'_kernel',32:'_silhouette_grid'}
    details=load('tools/mapping_details.json')
    specs={int(k):v for k,v in details.items() if k!='families'}
    families=[(*old[:5],*new) for old,new in zip(families,details['families'])]
    def link(file,name):
        name=name.rsplit('.',1)[-1]
        n=next((v for v in idx[file]['symbols'] if v['name']==name),None);line=n['line'] if n else 1
        return f'[{file}:{line}](<{ROOT/file}:{line}>) — `{name}`'
    def space(s):
        return s
    p=['# Mapping công thức báo cáo → code thực tế\n',
       'Phạm vi: BIRD_CBIR_CLEAN, profile v10-224-exif, ngày03/12/2026. 59Equation được đọc trực tiếp từ OMML trong file Word gốc. ID EQxxx là số thứ tự audit, không thay số mục/công thức của Word. Bxxxx là vị trí block trong document.xml; các mục thực tế đã xác định lại theo nội dung vì mục lục đầu Word không dùng như tiêu đề thân bài. Nguyên OMML nằm trong `source_word/equations.json`; nội dung bảng/text nằm `source_word/extracted.md`.\n',
       'Mỗi phương trình dưới có: công thức gốc, vị trí triển khai, biến/ký hiệu và nguồn, input/output, tham số, trạng thái và nội dung cần bổ sung. Khớp toán học không đồng nghĩa bit-exact ở mọi dtype; nơi có eps/nhánh thư viện/thuật toán ẩn được ghi “khớp về nguyên lý + chi tiết triển khai”.\n']
    for lo,hi,section,file,fn,inp,out,params in families:
        p.append(f'## {section} — EQ{lo:03d}..EQ{hi:03d}\n')
        p.append(table(['Hạng mục','Giá trị đã kiểm tra'],[['Nguồn input / dtype / miền',space(inp)],['Output / nơi dùng tiếp',space(out)],['Tham số và nguồn',space(params)],['Code chính',link(file,fn)],['Code xử lý tiếp',link('app/features/normalization.py','transform') if lo in [13,22,33] else link('app/retrieval/similarity.py','component_distances')]]))
        for no in range(lo,hi+1):
            e=eqs[no-1];symbols,note=specs[no];actualfn=overrides.get(no,fn)
            status='Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới' if no in [3,5,6,11,12,14,18,19,23,24,27,28,29,30,32,34,35,36,37,38,39,40,48,51,52,53,54,55,56,57,58,59] else 'Khớp công thức/cấu hình đã kiểm tra'
            location=link(file,actualfn)
            if no>=52:location+='; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).'
            if 35<=no<=47:location+='; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.'
            p.append(f'### {e["id"]} — {section}, block {e["block"]}\n\nCông thức gốc (linear hóa từ OMML): `{e["linear"].replace("`", "")}`\n')
            p.append(table(['Thuộc tính','Mapping'],[['File/hàm/dòng',location],['Ký hiệu ↔ biến / nguồn đại lượng',space(symbols)],['Input → output; nơi dùng',space(inp+' → '+out)],['Tham số và nguồn',space(params)],['Kết luận',status],['Cần trình bày/bổ sung',space(note)]]))
    p.append('## Công thức Chương 3–4 mới và nguồn giá trị\n\nCác ID C3/C4 khớp nguyên ID trong BAO_CAO_CHUONG_3_4.md. Đây là đặc tả triển khai, không âm thầm thay Chương2 gốc.\n')
    for e in formulas:
        p.append(f'### {e["id"]}\n\n$$\n{e["latex"]}\n$$\n')
        parts=[]
        for item in e['file'].split(';'):
            file,_,fn=item.partition(':')
            if file in idx:parts.append(link(file,fn.split(',')[0]))
            else:parts.append('`'+item+'` — thư viện thực tế / alias phạm vi.')
        p.append(table(['Hạng mục','Mapping'],[['File/hàm/dòng','; '.join(parts)],['Ký hiệu/biến',e['symbols']],['I/O',e['io']],['Nguồn tham số/số liệu',e['source']],['Trạng thái','Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.']]))
    p.append('## Đoạn code neo để đọc cạnh công thức\n\nCác đoạn trích dưới lấy nguyên từ source đã hash, không viết lại thành pseudo-code. Toàn bộ hàm/lineno nằm source_index.json. Nếu sửa code sau ngày audit, số dòng phải kiểm tra lại.\n')
    for file,fn in [('app/features/color.py','_joint_hsv_histogram'),('app/features/texture.py','_glcm_properties'),('app/features/gabor.py','_kernel'),('app/features/shape.py','_silhouette_grid'),('app/features/hu.py','extract_hu_moments'),('app/features/hog.py','extract_hog_features'),('app/features/normalization.py','transform'),('app/retrieval/similarity.py','effective_weights'),('app/retrieval/similarity.py','similarities')]:
        sy=next(v for v in idx[file]['symbols'] if v['name']==fn);src=(ROOT/file).read_text(encoding='utf-8-sig').splitlines();snippet='\n'.join(src[sy['line']-1:sy['end']])
        p.append(f'### {link(file,fn)}\n\n```python\n{snippet}\n```\n')
    p.append('## Điều cần cập nhật trong Chương1–2\n\n384×384 → 224×224 cho preprocessing; HOG vẫn160×160. Số ảnh1402thaycho con số1400xấp xỉ cũ; không tự gắn33metadata=33loài. Giữ7bộ3537D nhưng bổ sung layout lưu3565D/LBP28off. GLCMentropy thêm eps và correlationdegenerate; Gaborghi correlation/filter2D/BORDER_REFLECT/erodedmask; HOGghi actualhardbin/chia256/eps1e−5/zero-boundary; Hu phân biệtφ/ℓ/z. a=.10,b=.50là specializationhardcoded của công thức tham số, không phải trọng sốfusion trong.env. Sửa hằng cần quản lý version và đồng bộ vector, không chỉ sửa câu chữ. Không có bằng chứng phát hiện một trong59công thức phải thay bằng thuật toán phân loại.\n')
    mapping='\n\n'.join(p)
    mapping=re.sub(r'\bngày(?=\d)','ngày ',mapping)
    mapping=mapping.replace('59Equation','59 Equation')
    (OUT/'MAPPING_REPORT_CODE.md').write_text(clean_report(mapping),encoding='utf-8')


def write_audit(t,db,checks):
    findings=[
        ['A01','Cần cập nhật báo cáo','Word B0072 ghi384×384; .env/profile và1402PNGthật là224×224.','Dùng224trong Chương3–4;không sửaWordgốc.'],
        ['A02','Cần xác minh dữ liệu','Word nói khoảng200loài1400ảnh/nguồnCUB+NABirds;DATA_SET1407file,DB1402ảnh,32foldercấpđầu/33metadatagiátrị.','Không kếthừasốloài/nguồnchưa kiểmchứng;metadata0872chưacóánhxạ.'],
        ['A03','Khớp','7positiveweightdescriptors=3537D, HOG160=2916D.','Layoutlưu3565DgồmLBP28,queryLBPzeros.'],
        ['A04','Chi tiết triển khai','a=.10,b=.50hardcoded; reportthamsốhóa a,b khôngsai nhưngchưanêu specialization.','Táchpixelweight/Huesmoothing khỏi subweight/groupweight.'],
        ['A05','Chi tiết số học','GLCMentropylog2(P+1e−12);corrmẫunhỏtrả1;empty5zero.','Ghi đúngquyước,khôngcoiEntropynegativeepslàgiátrịâmthật.'],
        ['A06','Chi tiết thư viện','filter2D làcorrelation;ψ0kernelđốixứng180;BORDER_REFLECT.','Nêu khác biệt với*convolutiontổngquát,khôngbịaGaborkernelphức.'],
        ['A07','HOGđãđốichiếu','skimage0.26.0hard9bin/chia256;biêngradient0;eps1e−5clip.2.','Đãtínhlạifullcellhistvà2916vector,khôngthêmangular interpolation.'],
        ['A08','Chuẩnhóa','Currentjoblibfit1402productiongallery;không phảioldcalibrationholdout.','Khônggọiquerydemo làheldoutbenchmark;khôngfitlạiquerv/scaler.'],
        ['A09','DB/schema','REAL[]3cột,FKcascade,UNIQUEimage_id,path;khôngpgvector/ANN.','KhôngclaimdistanceSQL,cosine,vectorindexhoặcmigrationAlembic.'],
        ['A10','DBgiới hạn','KhôngCHECKlength/finite,trườngwidthheightkhôngCHECKpositive,FKkhôngđảmbảomỗiảnhcófeature.','Pipelinecheckápdụngtầngapp;live1402/1402khôngmissing/orphan.'],
        ['A11','Quảntrị','Appendfreeze,checkpoint/commit;restoreDBrỗng;khônggeneralCRUD/reextractinplaceworkflow.','KhôngclaimUIxóa/cậpnhậtđãtriểnkhai;file/DBkhôngatomicchung.'],
        ['A12','Maskquality','qheuristicởmaskgốc,khôngIoU/accuracy;openingmấtmảnh,coGaborchưabằngnửakernel.','Chưacógroundtruthmask,khôngđảmbảovânlôngtoànvẹn.'],
        ['A13','EXIF/hướng','EXIFappliedonce,orientationnone;manualflipmặcđịnhtắt.','Khôngtựphát hiệnđầu/mỏvàkhôngguaranteeđầutráicho1402ảnh.'],
        ['A14','Fusion','p95chia/clip,khôngtrừp5;Wshape=.3qrenorm;score1−D.','Khôngnhầmscalervớip95,score%vớispeciesprobability.'],
        ['A15','Xếphạng','SQLnoORDERBY;Pythonstabletheoinput;noautomaticselfexclude.','KhôngclaimIDtiebreak;querycheckbytekhôngtrùng,chưakiểmgầntrùng.'],
        ['A16','Đãchạythực','Top5API/pipeline/independentwholegallerykhớp;3PNGroundtrip0error;82testsđạt.','Đây là kỹthuật,khôngPrecision/mAP/nDCGchấtlượngthịgiác.'],
        ['A17','Đánhgiálịch sử','Speciesablation1468v8-hu7/384/subset938khácweights/scalers/current1402.','Khôngđưa15.60/8.44thànhmetriccurrent;no_silhouetteproposedkhôngtriểnkhai.'],
        ['A18','Môitrường','CLEANchưacó.venv;dùnginterpreterTESTđủdependenciesimportCLEAN.','Lệchprojectkhácvớilệchinterpreter;pinversions/testreproducibility.'],
        ['A19','Bảo mật','Khônglưumậtkhẩutrongartifact;503productiondùngstr(exception)làhạnchếcầnđánhgiátrướcpublic.','Lượt này khôngchỉnhcodevàkhôngcốgâylỗiDBlộsecret.'],
        ['A20','Runtimesideeffectđãcôlập','UltralyticsloadđầutạofileSettingsmớitạirootdoYOLO_CONFIG_DIRparentchưatồn tại.','Chỉfilemớinàyđượcdờinguyênvàotools/runtime/Ultralytics;scriptđãmkdirtrướcload;khôngxóadữliệungườidùng.'],
        ['A21','Chức năng lýthuyết','ANN/cache/vectorized/PCAclassifierkhôngởqueryproduction.','Chỉtrìnhbàytươnglai,khôngđiềuchỉnhthàntích.'],
        ['A22','Giới hạnnovelty','QuerytríchmediaWord,cótrongtài liệu/traođổitrướcđó.','Khôngtrùngbytegallerykhôngđồngnghĩaunseenheldout;khôngchọnparameterquaquerynày.'],
    ]
    p=['# Audit báo cáo – mã nguồn – DB\n\nNgày03/12/2026; project BIRD_CBIR_CLEAN; chỉ đọc production.\n',table(['ID','Loại','Phát hiện / bằng chứng','Hành động trong báo cáo / giới hạn'],findings),
       '## Bằng chứng bất biến\n\n`evidence/production_protection.json` lưu SHA-256 trước/sau của .env(chỉ hash, không nội dung), mã app, model, active artifacts, Wordgốc và mọiPNGgallery; fingerprint các hàng của cả2bảng. `transaction_read_only=on` ngăn writeSQL. Kiểm tra lại cuối quá trình trong `evidence/final_protection.json`. Không thay trọng số/scaler/p95/feature_version. Chỉ tạo script và outputs trong thư mục báo cáo. Runtime-settingsmới của thư viện đã được dời vào báo cáo để không để lại folderphụởroot.\n',
       '## Mức độ phủ các dữ liệu nguồn\n\nĐã đọc toàn bộ nội dungWord từ XML, giữ59OMMLnguyên vàlinearization,14bảng,13media;contactsheetđãxem. Đã lần theo entrypointCLI/route/service/pipeline,modulespreprocess,7extractor,normalization,similarity,ORM/datasets/restore/appendvàtemplate. `source_index.json` liệt kêhàm/dòng/hash;nguồnHOGthưviện được chụp riêng. Evaluationkhông nằm trong đườngproductionCLEAN; hai summary/reportlịch sửTESTđược đọc vớiđiềukiệnkhácprofile, khôngchạy lại đểnhậnvơmetricmới.\n',
       '## Nội dung chưa thể kết luận\n\nChưa xác minh taxonomy/nguyên nguồn mọi ảnh, mức IoU/phầnchimđúng của masks,độ phủđa dạng/khôngtrùnggần, metricrelevanceđộclậpcủaprofilemới, tính tốiưu bins/kernel/histweights/groupweights, tốcđộmultiuser/ANN/cache hoặcđộ chínhxác lớp. Khôngbiếtlýdolịchsửnhómchọnmộtparameterchỉtừcode;giải thíchđánđổi làlýthuyếtđãdánnhãn. Khônggánsaiđúngbằngfeaturemetrichoặcspecieschoobjectivevisual.\n',
       '## Việc nhóm nên làm trước bảo vệ\n\nCập nhật Chương1dataset/224cónguồn;chọnđúngenvironmentCLEAN;đọc bảndetailmappingđểphânbiệtφ/ℓ/z,scaler/p95,3565/3537D;trìnhbàyq100%khôngIoU;demoreuploadảnhgốc/Top5;khôngclaimmAPhiện tại. Nếu muốnbỏdescriptor/tinhchỉnh,thựchiệnvòngholdoutđúngprofilevàđượcthốngnhấtquytrìnhtrước;khôngchỉnh codechỉđểkhớpbáocáo.\n']
    (OUT/'AUDIT_FINDINGS.md').write_text((OUT/'tools/audit.md.in').read_text(encoding='utf-8'),encoding='utf-8')


if __name__=='__main__':main()
