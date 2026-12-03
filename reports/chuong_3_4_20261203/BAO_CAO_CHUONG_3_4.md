# CHƯƠNG 3. TRIỂN KHAI TRÍCH XUẤT VÀ QUẢN TRỊ CÁC BỘ ĐẶC TRƯNG TRONG CƠ SỞ DỮ LIỆU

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


|Thư viện|Phiên bản thực tế|Vai trò/hàm chính|
|---|---|---|
|numpy|2.5.3|Mảng float32/64; histogramdd, chuẩn hóa, norm, percentile; không dùng để train classifier.|
|opencv-python|5.0.0.93|imdecode/cvtColor/resize; morphologyEx, connectedComponents; getGaborKernel/filter2D; moments/HuMoments.|
|scikit-image|0.26.0|hog, local_binary_pattern (LBP chỉ lưu gallery); HOG được đối chiếu với implementation phiên bản này.|
|scikit-learn|1.9.1|StandardScaler cho GLCM/Gabor/Hu, không dùng SVM/classifier trong retrieval.|
|ultralytics|8.4.157|YOLO11l-seg đã huấn luyện để phân đoạn vùng bird; version package không phải số thế hệ model.|
|torch|2.14.0|Thực thi mạng phân đoạn qua Ultralytics.|
|sqlalchemy|2.0.54|ORM, SELECT/JOIN, giao dịch và ánh xạ REAL[]; psycopg là driver PostgreSQL.|
|psycopg|3.3.6|Kết nối PostgreSQL qua SQLAlchemy.|
|fastapi|0.141.1|UploadFile, Form, kiểm tra request, route JSON/HTML.|
|uvicorn|0.53.0|Máy chủ ASGI qua lệnh serve.|
|pydantic|2.13.5|Kiểm tra Settings/response; pydantic-settings đọc .env.|
|pydantic-settings|2.15.0|Nạp .env tương đối PROJECT_ROOT, kiểm tra tổng trọng số bằng 1.|
|pillow|12.3.0|Đọc metadata EXIF orientation, không thay OpenCV trong trích descriptor.|
|jinja2|3.1.6|Render trang upload và bảng Top-K.|
|joblib|1.6.0|Lưu/tải ba StandardScaler của gallery.|


Hệ điều hành: Windows-11-10.0.26300-SP0; Python 3.14.7; PostgreSQL 18.6. Các phiên bản được chụp trong `evidence/environment.json`; không suy rằng mọi máy cài `requirements.txt` không pin sẽ cho số giống tuyệt đối. HOG có thể khác cách gán bin ở implementation khác; OpenCV có khác biệt đọc EXIF giữa định dạng, làm tròn resize và xử lý biên. Vì vậy tái lập phải giữ model, phiên bản thư viện, tham số, scaler/p95 và vector cùng profile, không chỉ giữ tên thuật toán.

## 3.3. Tiền xử lý ảnh và xác định vùng chim

### 3.3.1. Đọc, kiểm tra và định hướng ảnh

`app/preprocessing/core.py:89` — `decode_image` nhận bytes upload; `app/preprocessing/core.py:100` — `load_image` đọc file theo đường dẫn Unicode bằng `np.fromfile`. Cả hai gọi `_decode_oriented`, dùng `cv2.imdecode(..., IMREAD_UNCHANGED)`. Đầu vào nén JPEG/PNG/WebP/BMP/TIFF được chuyển thành mảng ảnh, không phải vector đặc trưng. Ảnh màu có thứ tự BGR hoặc BGRA, ảnh xám là H×W; `bgr_and_alpha` đưa về BGR uint8 H×W×3 và alpha H×W nếu có. `_to_uint8` xử lý NaN/Inf, dải [0,1] và clip [0,255] cho trường hợp không phải uint8; ảnh uint8 giữ nguyên.

Pillow đọc tag EXIF 274; các mã 2–8 thực hiện phép lật/xoay tương ứng, mã 1 giữ nguyên. TIFF không áp dụng lần hai vì decoder OpenCV đã xử lý orientation. Metadata lỗi được log và bảo toàn pixels. Đây là tuân thủ hướng hiển thị, **không phải nhận diện đầu/đuôi**. `ORIENTATION_MODE=none`; mặc định `flip_horizontal=False`. Code không bảo đảm mọi chim đầu trái; trách nhiệm chuẩn hóa bố cục thuộc dataset và lựa chọn flip thủ công. Tự đoán đầu bằng hình dáng có thể sai với đuôi vểnh hoặc chim chụp chéo, nhưng hiện không có mô hình đo bộ phận giải phẫu để kiểm chứng hướng.

Bytes rỗng/không giải mã được gây ValueError; API từ chối MIME không bắt đầu `image/` với HTTP415, quá 15 MiB với413 và nội dung ảnh không hợp lệ với422. MIME chỉ là lớp kiểm tra đầu, không thay cho giải mã. Ảnh mới/gallery phải dùng cùng quy tắc EXIF và kích thước; nếu một bên lật còn bên kia không, Spatial/HOG/Silhouette sẽ so vị trí khác nhau.

### 3.3.2. Phân đoạn đối tượng chim

`app/preprocessing/core.py:279` — `YoloBirdSegmenter` lazy-load file `models/yolo11l-seg.pt`, tức YOLO11 **l-seg**, không phải yolo11n hoặc model classification. Input là BGR nguyên kích thước đã giải mã, chưa resize/pad224. `predict(source=image_bgr, conf=0.001, retina_masks=True, verbose=False)` sinh danh sách box/class/confidence/mask. Ngưỡng .001 là hằng trong lời gọi mô hình để lấy ứng viên; ngưỡng chấp nhận bird cuối cùng `.env` là `YOLO_CONFIDENCE=0.05`. Không được ghi hai ngưỡng này thành một.

Code tra tên class bằng `result.names`, chỉ giữ tên `bird` và confidence ≥.05. Box `xyxy` là phát hiện mô hình; bbox để crop cuối được tính lại từ mask đã làm sạch, không lấy nguyên box phát hiện. Mask float Hm×Wm được squeeze, nếu cần resize INTER_LINEAR về H×W gốc, rồi nhị phân `>0.5`. Nếu có nhiều bird, chọn theo confidence nhân căn diện tích tương đối, không chọn theo nhãn loài hoặc độ giống query:


(C3-01)

$$
j^*=\arg\max_j c_j\sqrt{\max(A_j/(HW),10^{-8})}
$$


Ở đây tập argmax chỉ gồm ứng viên bird vượt ngưỡng; nếu rỗng, ném lỗi, không trả toàn bộ khung làm chim. Bộ khóa `threading.Lock` bảo vệ predictor dùng chung do trạng thái inference có thể thay đổi. Tham số kích thước mục tiêu của predictor sau lần chạy được lưu trong `QUERY_TRACE.json/preprocessing/predictor_imgsz`. Đây chưa phải shape tensor sau letterbox; auto-rect có thể làm shape tensor khác cỡ mục tiêu. Chưa chụp tensor để khẳng định kích thước đó. Code không truyền `imgsz=224`. 224 chỉ thuộc normalize đầu ra.

[Lý thuyết] Mask giúp loại màu cây/cành/nền khỏi histogram và giảm gradient không thuộc chim. Nếu không có mask, màu nền có thể lấn át màu lông. Thay thế như threshold nền trắng rẻ hơn nhưng chỉ phù hợp ảnh đã tách nền; alpha có sẵn được dùng khi người gọi khai báo `already_preprocessed=True`. Với ảnh upload mới, code luôn phân đoạn bằng YOLO, kể cả file có alpha. Sai mask vẫn truyền tới mọi descriptor; confidence cao không bảo đảm giữ trọn mỏ/chân/đuôi.

### 3.3.3. Làm sạch mask và đánh giá tính sử dụng được

`clean_mask` chuyển mask thành uint8 0/1, tạo kernel ellipse 3×3 (cỡ chẵn được nâng thành lẻ), MORPH_OPEN rồi MORPH_CLOSE một lần. Opening loại đốm nhỏ nhưng có nguy cơ mất chân/mỏ mảnh; closing lấp lỗ nhỏ nhưng có thể nối vùng gần nhau. Đây là xử lý nhẹ, không phải đảm bảo biên phân đoạn đúng. Bỏ morphology có thể giữ nhiễu; tăng kernel quá mạnh có thể phá chi tiết. Chưa có benchmark IoU mask để chứng minh 3×3 là tối ưu.

`validate_mask` đo tỷ lệ A/(HW), bbox half-open `(x1,y1,x2,y2)`; hợp lệ nếu tỷ lệ ≥.01 và min(width, height)≥8. Connected components với liên thông 8 chỉ tính các vùng diện tích ≥max(4, floor(.001A)). Cờ touches_border bật khi tỷ lệ foreground lớn nhất trên một trong bốn cạnh >.35; đây không phải “chỉ cần một pixel chạm mép”. Nhiều component hoặc cờ biên làm giảm điểm, không tự động vô hiệu mask nếu hai tiêu chí diện tích/bbox vẫn đạt.


(C3-02)

$$
q=0.45q_A+0.25q_B+0.20q_C+0.10q_E
$$


Trong C3-02, q_A=min(1, ratio/(2×.01)); q_B=min(1, min_bbox_dim/(2×8)); q_C=1 nếu chỉ một component, ngược lại max(.25,1/max(1, n_components)); q_E=.65 nếu touches_border=True, ngược lại 1. Các ngưỡng .01/8/.35 lấy từ Settings; hệ số .45/.25/.20/.10 và .65/.25 là hằng trong validate_mask. Đầu ra MaskQuality chuyển sang normalize_bird rồi dùng q ở fusion. Mask không hợp lệ có q=0 và `normalize_bird` dừng bằng ValueError. q là heuristic “tính sử dụng được”, không phải phần trăm pixels phân đoạn đúng. Do đó UI hiện “Mask quality 100%” chỉ cho biết heuristic bão hòa, không phải IoU=1. q của query về sau giảm ảnh hưởng nhóm Shape; không dùng chất lượng mask từng ảnh gallery trong fusion.

### 3.3.4. Crop, resize giữ tỷ lệ, pad và ảnh đầu ra

`mask_bbox` lấy min/max tọa độ foreground, max cộng 1 để tạo khoảng half-open. `_padded_bbox` nới mỗi bên ceil(.10×w) và ceil(.10×h), chặn trong khung nguồn. Crop ảnh và mask cùng tọa độ; không crop riêng màu rồi resize mask tùy ý.


(C3-03)

$$
s=\min(224/w,224/h),\quad w^\prime=\max(1,\min(224,\operatorname{round}(sw))),\quad h^\prime=\max(1,\min(224,\operatorname{round}(sh)))
$$


Ảnh dùng INTER_AREA khi s<1, INTER_CUBIC khi phóng; mask luôn NEAREST để không trộn nhãn. Canvas BGR zeros 224×224, offset mỗi chiều floor((224−kích thước mới)/2); mask bool tương ứng. Cuối cùng đặt màu ngoài mask bằng 0, áp dụng flip thủ công nếu yêu cầu. `rgba_image` ghép alpha=255×mask thành BGRA khi ghi OpenCV PNG; trình đọc ảnh khác hiển thị RGBA.

[Lý thuyết] Resize/pad giữ tỷ lệ hình thể và đặt chim giữa ảnh, tốt hơn kéo giãn bbox độc lập hai chiều nếu muốn so hình học. Đổi kích thước 384→224 giảm chi phí/số pixel nhưng có thể mất vân nhỏ; HOG/Gabor lại có kích thước nội bộ160/128 nên không được coi chúng dùng nguyên 224. Việc giảm size đã được đồng bộ gallery/scaler/p95 qua profile, chưa có đánh giá relevance độc lập chứng minh224 tốt hơn 384.

![Hình 3.2. Dữ liệu thật từ ảnh Word: ảnh truy vấn, mask YOLO, mask sạch và canvas224.](figures/query_preprocessing.png)

## 3.4. Triển khai bảy bộ đặc trưng

Quy ước chung: input là `processed.image` BGR uint8 224×224×3, `processed.mask` bool 224×224. Pixel thuộc chim có mask=True; không diễn giải nền zero thành lông đen vì các phép histogram/moment đều sử dụng mask. Mỗi extractor kiểm tra hình dạng/mask không rỗng và xuất float32 hữu hạn. `BirdFeatureExtractor.extract` ghép descriptor thành ba nhóm, `FeatureBundle.validate` kiểm tra chiều và finite. Kích thước và hằng thuật toán nằm trong các module `app/features`, không phải mọi thứ đều chỉnh từ `.env`.

### 3.4.1. Global HSV Histogram — 288D

Module `app.features.color`, hàm `extract_color_features` gọi `cv2.cvtColor(image, COLOR_BGR2HSV)`. HSV OpenCV uint8 có H∈[0,179], S, V∈[0,255]; không dùng H theo độ 0..360. `_joint_hsv_histogram` lấy `pixels=hsv[mask]`, giữ từ một pixel trở lên cho Global. 18×4×4 bin phủ các khoảng [0,180),[0,256),[0,256); H bước 10, S/V bước 64. `histogramdd` thực hiện đếm chung H/S/V, không ghép ba histogram biên độc lập.


(C3-04)

$$
w(p)=a+(1-a)\frac{S(p)}{255},\quad C_{hsv}=\sum_{p\in\Omega}w(p)\,\mathbf{1}[p\mapsto(h,s,v)]
$$


(C3-05)

$$
\widetilde C_{hsv}=bC_{hsv}+\frac{1-b}{2}C_{(h-1)\bmod H_b,s,v}+\frac{1-b}{2}C_{(h+1)\bmod H_b,s,v},\quad f_i=\frac{\widetilde C_i}{\sum_j\widetilde C_j}
$$


Trọng số Saturation là của **pixel**, không phải trọng số nhóm Color. Pixel S≈0 có Hue thiếu ổn định nhưng vẫn giữ w≥.1 để không xóa hoàn toàn thông tin sáng/tối. Làm trơn vòng nối bin đỏ gần0 và179, không làm trơn theo S hoặc V trong implementation này. Nó giảm nhạy với Hue gần ranh nhưng làm giảm sắc nét phân biệt các bin kề. Thay thế đếm đều hoặc kernel rộng hơn là phương án hợp lý cần ablation; chưa có bằng chứng18bin, a=.1, b=.5 tối ưu trên dataset mới.

Kết quả cuối là phân bố không âm, tổng≈1 nếu đủ pixels, flatten C-order `i=16h+4s+v`; đưa vào Color[0:288], về sau dùng chi-square. Không phải 288 kênh ảnh hay288 màu định danh. Nhánh quá ít pixels trả vector 0; trường hợp mask hoàn toàn rỗng bị chặn sớm. Bỏ L1 làm histogram phụ thuộc diện tích chim, gây khoảng cách phản ánh số pixel thay vì phân bố.


[Chạy thực tế] Pixel `(x,y)=(58,123)`, mask=True, BGR=(49, 43, 199), HSV=(179, 200, 199). Bin Global=(17, 3, 3), index 287. w=.10+.90×200/255=0.80588239. Histogram tại bin này **sau khi cộng mọi pixel**: C=298.53881836; sau làm trơn=329.98764038; tổng sau smoothing=6391.39284179; sau L1=0.05163000. Giá trị histogram không phải riêng đóng góp của pixel ví dụ. Toàn bộ các giai đoạn của288bin được lưu trong QUERY_FEATURES.csv.

![Hình 3.3. Weighted counts, Hue smoothing và histogram ba vùng của truy vấn thật.](figures/color_stages.png)

### 3.4.2. Spatial HSV Histogram — 216D

Spatial dùng cùng HSV/mask, bbox **của mask đầu ra224** không phải bbox YOLO gốc. `boundaries=np.linspace(x1,x2,4,dtype=int)` chia chiều ngang thành 3khoảng half-open; khi không chia hết, biên nguyên do linspace quyết định, không vứt các cột dư. Mỗi region_mask chỉ giữ foreground trong vùng `(y1:y2, boundaries[r]:boundaries[r+1])`. Có ít hơn 8pixels thì72số 0; ngược lại histogram 12×3×2, saturation-weight, smoothing Hue modulo12 và L1 riêng như C3-04/05. Dải S dùng3bin [0,256), nên biên 85⅓ và170⅔, không đơn giản S//85. V dùng2bin bước 128.

Ghép r=0,1,2 tạo 216D; local index `72r+6h+2s+v`, vị trí trong Color cộng 288. Mỗi vùng hợp lệ tổng 1; Spatial tổng tối đa3, Color 504 tổng tối đa4, **không phải toàn vector Color được L1 một lần**. Khoảng cách Spatial về sau lấy trung bình ba chi-square, không cộng ba phân bố thành Global.

Ba vùng biểu diễn màu ở trái/giữa/phải, không chứng minh mỗi vùng đúng là đầu/thân/đuôi. [Lý thuyết] Bố cục chim ngang nhất quán giúp lưu vị trí màu với ít chiều hơn lưới 2D; chia 2vùng thô hơn, chia 4/lưới nhiều ô chi tiết hơn nhưng nhạy dịch chuyển/tư thế và ít pixel mỗi vùng. Bins Spatial thô hơn Global có thể giảm độ thưa trong vùng nhỏ. Không có thí nghiệm hiện tại chứng minh các lựa chọn này là tối ưu hoặc đây chắc chắn là ý định lịch sử của tác giả.

[Chạy thực tế] Bbox cuối: [21, 29, 224, 206]; biên 3 vùng: [21, 88, 156, 224]. Số pixel foreground từng vùng: 4283, 3954, 1413. Các vùng đều đạt điều kiện 8pixels trong ví dụ này. Vector gửi tới chi-square từng vùng; chưa StandardScaler.

### 3.4.3. GLCM — 10D

`extract_texture_features` chuyển BGR thành ảnh xám uint8 bằng COLOR_BGR2GRAY. Lượng tử hóa `min(gray.astype(uint16)*32//256,31)` tạo q∈0..31; dùng uint16 để tránh tràn tích 32. Offset `(dy,dx)` lần lượt `(0,1),(-1,1),(-1,0),(-1,-1)`. Ngang/dọc có độ dài1pixel, chéo√2pixel; không khẳng định bốn offset cùng khoảng cách Euclidean 1. `_masked_glcm` cắt các lát nguồn/đích cùng kích thước, chỉ đếm khi cả hai mask=True. Mỗi cặp tăng C(i, j) và C(j, i), kể cả i=j tăng hai lần; sau đó chia tổng để P đối xứng tổng 1. Không dùng nền và không gọi graycomatrix trên toàn ảnh.

[Lý thuyết] 32 mức giảm bảng từ65536ô xuống1024ô và giảm độ thưa khi mask nhỏ; đổi lại mất chênh sáng dưới8mức. Bốn hướng mô tả quan hệ lân cận theo các trục/cạnh chéo; chưa kiểm chứng32 hoặc4 hướng tối ưu. GLCM mô tả thống kê cặp mức xám, không đo trực tiếp “loài chim” hay vị trí chính xác vân lông.

Ví dụ **lý thuyết**, không phải dữ liệu ảnh truy vấn: ma trận q nhỏ2×2 `[[0,1],[1,1]]`, mask toàn 1, offset(0,1) có hai cặp(0,1),(1,1). Sau đối xứng C=[[0,1],[1,2]], tổng 4; P=[[0,.25],[.25,.5]]. Contrast=.5; ASM=.375; Energy=sqrt(.375)=.612372; Homogeneity=.75; Correlation=−1/3; Entropy≈1.5. Ví dụ này chỉ giải thích nguyên lý đếm, không thay cho GLCM 32×32 thật dưới đây.


(C3-06)

$$
\operatorname{Contrast}=\sum_{i,j}(i-j)^2P_{ij},\quad \operatorname{Energy}=\sqrt{\sum_{i,j}P_{ij}^2},\quad \operatorname{Homogeneity}=\sum_{i,j}\frac{P_{ij}}{1+(i-j)^2}
$$


(C3-07)

$$
\operatorname{Corr}=\frac{\sum_{i,j}(i-\mu_i)(j-\mu_j)P_{ij}}{\sigma_i\sigma_j},\quad \operatorname{Entropy}=-\sum_{P_{ij}>0}P_{ij}\log_2(P_{ij}+10^{-12})
$$


Trong C3-06/07, i, j là hai mức xám lượng tử; P là ma trận xác suất của một offset. Marginal p_i=sum_j(P_ij), p_j=sum_i(P_ij); μ_i=sum_i(i×p_i), μ_j tương tự; σ_i=sqrt(sum_i((i−μ_i)²p_i)), σ_j tương tự. Các thống kê là scalar float64 trước khi tổng hợp Mean/Std thành float32. Ma trận không có cặp trả năm 0; Correlation nếu tích std≤1e−12 trả1 theo quy ước code, không phải phép chia 0. Entropy dùng eps trong log; với phân bố tất định có thể âm rất nhỏ do ổn định số học, không phải entropy vật lý âm đáng kể. Energy là căn ASM; báo cáo không đổi hai tên cho nhau.

Bốn vector 5 stats được gom theo từng cột: Mean và Std population(ddof=0), không phải standard error. `column_stack((mean,std)).ravel()` trả thứ tự ContrastMean/Std, EnergyMean/Std, HomogeneityMean/Std, CorrelationMean/Std, EntropyMean/Std. [Lý thuyết] Mean giảm nhạy hướng, Std giữ độ khác nhau giữa hướng với10 thay vì20D; đổi lại mất thông tin hướng nào có cực trị. GLCM 10 nằm ở Texture[28:38], sau đó StandardScaler trước khi L2. 28 slot đầu thuộc LBP, không phải GLCM.

![Hình 3.4. Bốn GLCM thật, chỉ đếm cặp foreground.](figures/glcm_matrices.png)


|Thành phần|Giá trị thô query|Mean scaler|Scale scaler|Giá trị so sánh z|
|---|---|---|---|---|
|Contrast Mean|5.05553|10.3109|7.04479|-0.745997|
|Contrast Std|1.8611|3.00018|1.95324|-0.583173|
|Energy Mean|0.116215|0.114413|0.0437318|0.0412056|
|Energy Std|0.0101886|0.00683727|0.00276977|1.20996|
|Homogeneity Mean|0.534301|0.515646|0.0920558|0.202657|
|Homogeneity Std|0.0548054|0.0406354|0.0137581|1.02995|
|Correlation Mean|0.844295|0.869688|0.0853354|-0.297558|
|Correlation Std|0.058644|0.0384699|0.0258055|0.781778|
|Entropy Mean|6.84494|7.4088|0.678686|-0.830802|
|Entropy Std|0.24649|0.19469|0.0611891|0.846545|


Cặp thật offset(0,1): nguồn `(y,x)=(123,51)`, đích [123, 52], gray=[66, 78] → mức q=[8, 9]. Cả hai là foreground nên tăng hai ô đối xứng. Khi gộp mọi cặp, P hướng này tổng=1.00000000,5 stats lần lượt=2.99238, 0.132389, 0.617195, 0.908379, 6.46389. QUERY_TRACE.json giữ đủ 4ma trận32×32, có thể tính lại từng thống kê; đây không phải ma trận minh họa2×2 ở trên.

### 3.4.4. Gabor — 36D

Module `app.features.gabor` dùng ảnh gray/255 float32; đặt nền ngoài mask bằng **trung bình gray của foreground**, không bằng 0 như HOG. Resize ảnh về128×128 bằng INTER_AREA; mask 128 dùng NEAREST. Nền trung bình giảm bước nhảy nhân tạo ở viền nhưng không loại hết tác động contour. Các thông số hằng: λ=(4,8,16), θ=kπ/6 với k=0..5; σ=.56λ, γ=.5, ψ=0. Có18 kernel thực, Mean/Std cho mỗi kernel tạo 36D.


(C3-08)

$$
x^\prime=x\cos\theta+y\sin\theta,\quad y^\prime=-x\sin\theta+y\cos\theta,\quad g(x,y)=\exp\left(-\frac{x^{\prime2}+\gamma^2y^{\prime2}}{2\sigma^2}\right)\cos\left(\frac{2\pi x^\prime}{\lambda}+\psi\right)
$$


(C3-09)

$$
K=\operatorname{oddceil}(6\sigma),\quad \widehat g=\frac{g-\overline g}{\sqrt{\sum(g-\overline g)^2}+10^{-8}},\quad Q=|\operatorname{filter2D}(I_{128},\widehat g)|
$$


Trong C3-08/09, x, y là tọa độ kernel centered từ −(K−1)/2 đến +(K−1)/2, x′/y′ là tọa độ sau xoay; g là kernel thực trước trừ mean; ḡ là mean mọi phần tử; ĝ là kernel sau chuẩn hóa. I128 là ảnh đã fill nền và resize; Q là abs-response. oddceil nghĩa là ceil(6σ) rồi tăng 1 nếu chẵn. Các K tương ứng15,27,55. Gaussian giới hạn vùng hỗ trợ và cân bằng đóng góp theo vị trí; cosin dò biến thiên có chu kỳ/hướng. θ là hướng trục x′ theo đó pha thay đổi; đường vân cosin hằng pha thường vuông góc trục này, không đồng nhất “góc filter” với “góc sợi lông”. Bộ lọc nhiều λ/θ khảo sát thang và hướng khác nhau nhưng tăng chi phí; chưa đo lựa chọn 18 filter tối ưu trên dataset mới.

OpenCV `filter2D` thực hiện **tương quan**, không lật kernel như định nghĩa convolution. Với ψ=0 và kernel lẻ centered đối xứng qua gốc ở đây, kernel lật180° khớp trong kiểm chứng số, nên đáp ứng convolution lý tưởng tương ứng; trong báo cáo vẫn ghi đúng hàm, dtype, BORDER_REFLECT. Không phải Gabor phức: `abs(real response)` tránh triệt tiêu giữa dấu âm/dương khi lấy mean, nhưng còn nhạy pha hơn magnitude sqrt(real²+imag²) của cặp phức; không tự bổ sung phần imaginary vào mô tả code.

Co mask trước thống kê bằng ellipse bán kính max(1, round(λ/2))→2,4,8; kernel co5,9,17. Đây không phải bán kính toàn kernel Gabor 15/27/55: co mask chỉ giảm, không bảo đảm hoàn toàn không nhận ảnh hưởng viền. Mask co rỗng thì quay về mask 128 chưa co. Lấy response[valid].mean/std(ddof=0); λ outer, θ inner, Mean rồi Std. Gabor thô36 nằm Texture[38:74]; sau StandardScaler được L2. Mean biểu diễn đáp ứng trung bình; Std mức phân tán, không phải tọa độ vân hoặc tần số đã nhận dạng chính xác.

![Hình 3.5. Ba kernel/abs-response thật, không phải Gabor phức.](figures/gabor_kernels_responses.png)


|λ|θ độ|K|N pixel hợp lệ|Mean thô|Std thô|
|---|---|---|---|---|---|
|4.0|0|15|2401|0.0274824|0.0286266|
|4.0|30|15|2401|0.0294491|0.0338734|
|4.0|60|15|2401|0.0348947|0.0335174|
|4.0|90|15|2401|0.0624537|0.0662541|
|4.0|120|15|2401|0.0645833|0.0717582|
|4.0|150|15|2401|0.0402653|0.040658|
|8.0|0|27|1851|0.0726264|0.0728929|
|8.0|30|27|1851|0.0646525|0.0636333|
|8.0|60|27|1851|0.0960216|0.0866388|
|8.0|90|27|1851|0.146754|0.154237|
|8.0|120|27|1851|0.126687|0.124846|
|8.0|150|27|1851|0.0817045|0.0851045|
|16.0|0|55|1047|0.156331|0.165398|
|16.0|30|55|1047|0.138655|0.0921604|
|16.0|60|55|1047|0.185028|0.139777|
|16.0|90|55|1047|0.183879|0.13117|
|16.0|120|55|1047|0.52288|0.323991|
|16.0|150|55|1047|0.18253|0.137885|


Trong query thật, giá trị nền dùng để fill=0.37146890; số filter phải fallback mask=0. Toàn bộ36 giá trị chuẩn hóa kèm μ/scale được ghi QUERY_FEATURES.csv; bảng trên là36 giá trị **trước StandardScaler**, không lẫn với vector đã lưu/so sánh.

### 3.4.5. BBox Silhouette Grid — 64D

`app.features.shape._bbox_normalized_mask` lấy bbox foreground từ mask 224, crop bỏ phần pad ngoài bbox, đệm zeros thành hình vuông cạnh max(h, w), đặt giữa bằng chia nguyên 2. Sau đó `cv2.resize(...,128×128,INTER_AREA)>=.5`. Cần lưu ý resize input uint8(0, 1) trả uint8 trước so≥.5, nên có làm tròn số nguyên; không diễn giải là giữ ma trận coverage float liên tục. Mask128 bool được tách8hàng×8cột, mỗi ô16×16; `_silhouette_grid` lấy mean từng ô, flatten row-major.


(C3-10)

$$
f_{8r+c}=\frac{1}{256}\sum_{y=16r}^{16r+15}\sum_{x=16c}^{16c+15}M_{128}(y,x),\quad 0\leq r,c<8
$$


Mỗi giá trị cho biết phần chim chiếm trong vùng tương đối, không phải diện tích vật lý hoặc nhãn bộ phận. Tổng64 giá trị không bị ép bằng 1; không StandardScaler/L1 riêng. Output nằm Shape[0:64], đi tới L2. Đệm vuông bảo toàn tỷ lệ bbox, còn kéo giãn trực tiếp bbox thành 128vuông làm chim thon và chim tròn giống nhau hơn. Lưới8×8 là cân bằng phân giải/chống nhiễu: lưới thô mất vị trí, lưới dày hơn tăng nhạy pose/biên. Chưa có xác nhận lưới 8 tối ưu trên dữ liệu mới; đuôi vểnh và crop sai vẫn ảnh hưởng mạnh.

![Hình 3.6. Mask bbox-normalized có lưới và64occupancy của query thật.](figures/silhouette_grid.png)


|r / c|0|1|2|3|4|5|6|7|
|---|---|---|---|---|---|---|---|---|
|0|0.000000|0.160156|0.000000|0.000000|0.000000|0.000000|0.000000|0.000000|
|1|0.199219|0.742188|0.000000|0.000000|0.000000|0.000000|0.000000|0.000000|
|2|0.679688|0.992188|0.285156|0.000000|0.000000|0.000000|0.000000|0.000000|
|3|0.195312|1.000000|0.988281|0.746094|0.437500|0.046875|0.000000|0.000000|
|4|0.000000|0.695312|1.000000|1.000000|1.000000|0.902344|0.101562|0.000000|
|5|0.000000|0.031250|0.656250|0.765625|0.613281|0.601562|0.242188|0.000000|
|6|0.000000|0.000000|0.050781|0.000000|0.000000|0.000000|0.335938|0.203125|
|7|0.000000|0.000000|0.000000|0.000000|0.000000|0.000000|0.000000|0.292969|


Ô thật (r, c)=(3,3) có 191 pixel chim trong 256pixel, occupancy=191/256=0.74609375; index=8×3+3=27. Đây là occupancy của mask sau bbox normalization128, không chia cho tổng diện tích chim.

### 3.4.6. Hu Moments — 7D

`app.features.hu.extract_hu_moments` dùng mask 224uint8(0, 1), gọi `cv2.moments(binary,binaryImage=True)` rồi `cv2.HuMoments(moments).ravel()`. Không dùng intensities hoặc contour duy nhất. Chuỗi đại lượng phải phân biệt: m→trọng tâm→μ→η→φ→ℓ→z. Ký hiệu μ của moment khác μ của StandardScaler; khi cần dùng μ^(data) để tránh nhầm.


(C3-11)

$$
m_{pq}=\sum_{x,y}x^py^qM(x,y),\quad \bar x=m_{10}/m_{00},\quad \bar y=m_{01}/m_{00}
$$


(C3-12)

$$
\mu_{pq}=\sum_{x,y}(x-\bar x)^p(y-\bar y)^qM(x,y),\quad \eta_{pq}=\frac{\mu_{pq}}{m_{00}^{1+(p+q)/2}}
$$


Moment thô thay đổi khi dịch tọa độ; trừ trọng tâm bỏ dịch chuyển. Chia lũy thừa diện tích giảm ảnh hưởng scale; bảy tổ hợp đa thức Hu của η đã nêu đầy đủ ở EQ041–EQ047 Chương 2. Hu biểu diễn hình học toàn thể, không được gọi φ1là chiều dài mỏ hoặc φ2là rộng thân. Tính bất biến xoay/scale là lý tưởng liên tục; raster/resize/mask sai làm giá trị thay đổi; φ7đổi dấu dưới phản chiếu nên EXIF/flip vẫn quan trọng. Bỏ Hu có thể mất tóm tắt hình học7D, nhưng chưa thể kết luận mức đóng góp hiện tại chỉ từ tên “bất biến”.


(C3-13)

$$
\ell_i=\begin{cases}-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\0,&\text{otherwise},\end{cases}\quad z_i=\frac{\ell_i-\mu_i^{(data)}}{s_i^{(data)}}
$$


Signed-log nén dải nhiều bậc độ lớn và giữ dấu; không phải log tự nhiên hoặc log chung mọi descriptor. Code không clip mọi giá trị hữu hạn vào[−30,30]; chỉ thay Inf và gán 0khi quá nhỏ. StandardScaler tiếp theo đưa từng ℓ về thang thống kê của gallery, không biến Hu thành phân bố xác suất. Nếu chỉ lấy log|φ| sẽ mất dấu; nếu bỏ log thì các moment rất nhỏ/khác dải khó so Euclidean cân bằng; nếu fit lại riêng query thì không cùng hệ tọa độ DB.


[Chạy thực tế] m00=diện tích mask=9650; trọng tâm (x̄, ȳ)=(101.90953368,119.69316062). Dưới đây giữ riêng mọi tầng cần thiết.


|pq|m_pq|μ_pq (nếu OpenCV xuất)|η_pq (nu)|
|---|---|---|---|
|00|9650|—|—|
|10|983427|—|—|
|01|1155039|—|—|
|20|119832679|19612092.02|0.2106052997|
|11|128682940|10973454.13|0.1178389125|
|02|149233409|10983140.45|0.1179429295|
|30|1.668655544e+10|477144693.6|0.05215930728|
|21|1.680409763e+10|224346346.4|0.0245245314|
|12|1.786748283e+10|32280892.19|0.003528801635|
|03|2.042089703e+10|-70534950.26|-0.007710562842|


|i|φ_i gốc|ℓ_i signed-log|μ_i dữ liệu|s_i dữ liệu|z_i so sánh|
|---|---|---|---|---|---|
|1|0.3285482292|0.483400881|0.573696|0.079493|-1.13588691|
|2|0.06413035206|1.19293642|1.67171|0.408164|-1.17299104|
|3|0.008335420397|2.07907248|2.35313|0.51157|-0.535727739|
|4|0.003383875013|2.47058558|3.41229|0.771247|-1.22101128|
|5|1.754483537e-05|4.75585079|2.1729|6.32002|0.408694178|
|6|0.000702513067|3.15334558|1.17331|4.49654|0.440346211|
|7|3.892929348e-06|5.40972328|-0.103038|6.85718|0.803940177|


Công thức7Hu được tính lại độc lập từ các nu của mask, sai số lớn nhất 8.47e-22. Điều này kiểm chứng mapping đa thức cho ảnh này, không chứng minh bất biến tuyệt đối với mọi pose hay chất lượng retrieval.

### 3.4.7. HOG — 2916D

`app.features.hog.extract_hog_features` chuyển BGR→gray, float32/255, gán ngoài mask bằng 0, AREA resize 160×160. Sau đó `skimage.feature.hog` với orientations=9, pixels_per_cell=(16,16), cells_per_block=(2,2), block_norm=L2-Hys, transform_sqrt=True, feature_vector=True. Kích thước160 là **ảnh nội bộ riêng của HOG**, không mâu thuẫn canvas 224. Không còn HOG 224/6084D hoặc HOG 384trong profile đang xét.

Đã đọc `_hog.py` cài thực tế của scikit-image0.26.0 và gọi đúng extension `_hoghistogram.hog_histograms`; tính lại cell hist và toàn vector để kiểm chứng quy tắc. Không chỉ lấy công thức HOG tổng quát từ tài liệu khác.


(C3-14)

$$
J=\sqrt{\operatorname{Resize}_{160}(M I_{gray}/255)},\quad G_x(y,x)=J(y,x+1)-J(y,x-1),\quad G_y(y,x)=J(y+1,x)-J(y-1,x)
$$


(C3-15)

$$
m=\sqrt{G_x^2+G_y^2},\quad \theta=(\operatorname{atan2}(G_y,G_x)180/\pi)\bmod180,\quad H_{rck}=\frac{1}{256}\sum_{p\in cell(r,c)}m(p)\mathbf1[20k\leq\theta(p)<20(k+1)]
$$


Gradient mô tả thay đổi cường độ, nên nhấn đường bao và cấu trúc lông hơn màu tuyệt đối; ảnh xám giảm số kênh nhưng mất màu (đã có HSV bổ sung). Sqrt giảm ảnh hưởng tương phản mạnh của vùng sáng; unsigned gộp hai gradient đối hướng, giảm nhạy đảo sáng/tối nhưng mất dấu. Gradient thường vuông góc đường biên, không phải hướng kéo dài đường nét. Việc hard-bin khác biến thể HOG có nội suy hai bin; phải giữ đúng phiên bản khi tái lập.

160/16=10 cell mỗi chiều; block 2×2trượt bước 1cell nên9×9=81 block, mỗi block 36 giá trị. Một cell có thể tham gia4 block (nội vùng), được chuẩn hóa theo lân cận khác nhau nên cùng histogram cell tạo nhiều giá trị cuối khác nhau. Block chồng lấn bổ sung chuẩn hóa cục bộ nhưng tăng số chiều và chi phí; cell/lưới mịn hơn nhạy pose và dịch vị trí, không tự động giúp truy xuất tốt hơn.


(C3-16)

$$
u=\frac{v}{\sqrt{\sum_i v_i^2+\epsilon^2}},\quad c_i=\min(u_i,0.2),\quad z=\frac{c}{\sqrt{\sum_i c_i^2+\epsilon^2}},\quad\epsilon=10^{-5}
$$


Clip giới hạn thành phần trội sau L2 lần đầu, rồi renorm để đưa block về độ lớn gần1. Sau renorm có thể có thành phần >.2, nên không ghi “mọi phần tử HOG≤.2”. So với chỉ L2, Hys giảm sự thống trị gradient mạnh, đổi lại phi tuyến và mất một phần tương phản. Chưa có ablation mới chứng minh Hys tốt hơn mọi biến thể cho gallery này. HOG không StandardScaler hoặc L1 toàn vector ở bước sau.


(C3-17)

$$
i=((((9b_r+b_c)2+c_r)2+c_c)9+k),\quad D=9\cdot9\cdot2\cdot2\cdot9=2916
$$


Đảo index bằng chia/lấy dư liên tiếp theo9,2,2,9 sẽ ra k, c_c, c_r, b_c, b_r. Cell tuyệt đối=(b_r+c_r, b_c+c_c), bin k=[20k,20(k+1))độ. Chỉ số trong `shape_vector`=71+i, không phải i đơn độc. Mỗi thành phần là lượng gradient của một bin trong một cell **đã được chuẩn hóa theo block cụ thể**, không tương ứng một pixel duy nhất.

![Hình 3.7. Ảnh sqrt160, magnitude và HOG visualization từ thư viện đang cài.](figures/hog_pipeline.png)

![Hình 3.8. Histogram9bin của cell và các bước L2-Hys block thật.](figures/hog_cell_block.png)


Pixel thật `(y,x)=(62,20)`: Jtrái=0.000000000, Jphải=0.864256203, Jtrên=0.854758620, Jdưới=0.000000000. Gx=0.864256203; Gy=-0.854758620; magnitude=1.215545591; θ=135.316557°; bin=6. Gy dương theo chiều y ảnh đi xuống, không phải hệ tọa độ y hướng lên.

Cell (3,1)9 giá trị trước chuẩn hóa block: 0.00884951837, 0.013110742, 0.0460231155, 0.0175504945, 0.0240698662, 0.0274749529, 0.0347365066, 0.0181533247, 0.00894102547. Block (3,1) có index vector HOG bắt đầu 1008; bảng36 giá trị cho thấy các bước không bị gộp. Sai số lớn nhất histogram tính độc lập=1.56e-08; sai số HOG 2916=2.85e-08, phù hợp float accumulator/cast float32.


|j trong block|Cell r, c; bin|v trước norm|u L2|c sau clip|z L2-Hys cuối|
|---|---|---|---|---|---|
|0|0,0;0|0.00884951837|0.0894218167|0.0894218167|0.131859705|
|1|0,0;1|0.013110742|0.132480245|0.132480245|0.195352843|
|2|0,0;2|0.0460231155|0.465050235|0.2|0.294916185|
|3|0,0;3|0.0175504945|0.177342657|0.177342657|0.261506099|
|4|0,0;4|0.0240698662|0.243219017|0.2|0.294916185|
|5|0,0;5|0.0274749529|0.277626431|0.2|0.294916185|
|6|0,0;6|0.0347365066|0.351002325|0.2|0.294916185|
|7|0,0;7|0.0181533247|0.183434082|0.183434082|0.270488397|
|8|0,0;8|0.00894102547|0.0903464694|0.0903464694|0.13322318|
|9|0,1;0|0.00675517228|0.0682590567|0.0682590567|0.100653503|
|10|0,1;1|0.00809848029|0.0818327947|0.0818327947|0.120669078|
|11|0,1;2|0.00395622943|0.039976551|0.039976551|0.0589486595|
|12|0,1;3|0.00444988022|0.0449647491|0.0449647491|0.0663041612|
|13|0,1;4|0.00564736687|0.0570650044|0.0570650044|0.0841469668|
|14|0,1;5|0.00511527434|0.0516883637|0.0516883637|0.0762186751|
|15|0,1;6|0.00660449406|0.0667364971|0.0667364971|0.0984083655|
|16|0,1;7|0.00938321184|0.0948146344|0.0948146344|0.139811851|
|17|0,1;8|0.00816617068|0.0825167864|0.0825167864|0.121677679|
|18|1,0;0|0.0225140229|0.227497672|0.2|0.294916185|
|19|1,0;1|0.00121889776|0.0123166083|0.0123166083|0.0181618357|
|20|1,0;2|0.00255939458|0.0258619399|0.0258619399|0.0381355233|
|21|1,0;3|0.00182999426|0.0184915613|0.0184915613|0.0272673035|
|22|1,0;4|0.00253734551|0.0256391405|0.0256391405|0.0378069875|
|23|1,0;5|0.000242713228|0.00245254677|0.00245254677|0.00361647869|
|24|1,0;6|0.0302516874|0.305684528|0.2|0.294916185|
|25|1,0;7|0.0441689044|0.44631397|0.2|0.294916185|
|26|1,0;8|0.0102587016|0.103661205|0.103661205|0.152856835|
|27|1,1;0|0.00449497532|0.045420422|0.045420422|0.0669760878|
|28|1,1;1|0.00707520498|0.0714928944|0.0714928944|0.105422058|
|29|1,1;2|0.00516765099|0.0522176146|0.0522176146|0.0769990983|
|30|1,1;3|0.00344999717|0.0348612208|0.0348612208|0.0514056912|
|31|1,1;4|0.00509583717|0.0514919568|0.0514919568|0.0759290571|
|32|1,1;5|0.00495950039|0.0501143132|0.0501143132|0.0738976102|
|33|1,1;6|0.00802504644|0.0810907669|0.0810907669|0.119574898|
|34|1,1;7|0.00460143201|0.046496136|0.046496136|0.0685623151|
|35|1,1;8|0.00479369797|0.0484389277|0.0484389277|0.0714271188|


## 3.5. Chuẩn hóa và tổ chức các bộ đặc trưng

### 3.5.1. Những phép biến đổi khác mục tiêu

L1 của histogram biến đếm thành tỷ lệ; signed-log Hu nén độ lớn và giữ dấu; L2-Hys HOG chuẩn hóa 36chiều trong từng block; StandardScaler cân từng chiều số học theo dataset; chia p95 đưa **khoảng cách nhóm** về thang dùng fusion. Không thể thay tất cả bằng một câu “vector đã chuẩn hóa về[0,1]”: z có thể âm hoặc >1, HOG nhiều block không có L2 toàn vector=1, Silhouette có tổng thay đổi.


(C3-18)

$$
\mu_j^{(data)}=\frac{1}{N}\sum_{n=1}^N x_{nj},\quad v_j^{(data)}=\frac{1}{N}\sum_{n=1}^N(x_{nj}-\mu_j^{(data)})^2,\quad z_j=\frac{x_j-\mu_j^{(data)}}{s_j^{(data)}}
$$


Trong C3-18, N=1402 ảnh dùng fit theo profile; x_nj là giá trị thô của chiều j tại ảnh n (riêng Hu là signed-log). μ^(data), v^(data), s^(data) tương ứng mean_, var_, scale_ trong joblib; var dùng mẫu số N. Thông thường scale=sqrt(var); chiều phương sai bằng 0 hoặc được sklearn xem là gần hằng dùng scale=1 để tránh chia 0. Query chỉ cung cấp x_j, không tính lại các thống kê. Toàn bộ mean/scale/input/output của query được lưu trong QUERY_TRACE.json/scalers.

### 3.5.2. Nguồn scaler và tính tương thích

`FeatureNormalizers.fit` stack các descriptor theo ảnh, tạo ba StandardScaler độc lập. `transform` copy texture/shape, thay Texture[28:38], Texture[38:74], Shape[64:71], giữ Color/Silhouette/HOG nguyên. Mảng đầu ra float32 và validate. Mean/var/scale được lưu bằng joblib thành `glcm_scaler.joblib`, `gabor_scaler.joblib`, `hu_scaler.joblib`. Lần khảo sát chỉ load các file này, không gọi fit_dataset. Fit ảnh query riêng lẻ thường làm chiều có variance 0và z≈0, đồng thời đổi hệ tọa độ so DB; đó không phải cách truy xuất hợp lệ.

Profile hiện tại ghi `images_fit=1402`, `fit_scope=New production gallery, not a holdout evaluation`; ba scaler đều có n_samples_seen tương ứng. Vector/scaler/p95 được sao đồng bộ từ profile 224đã sửa EXIF, không dùng artifacts 1784ảnh 384còn trong models gốc. Đây là fit production trên toàn gallery, **không gọi là train/calibration độc lập**. Khi cần đánh giá tổng quát hóa, phải fit trên tập quy định trước và giữ holdout riêng; báo cáo truy vết kỹ thuật này không tối ưu tham số bằng query minh họa.

Version `v10-224-exif` là nhãn tương thích do dự án quy định, không phải phiên bản thuật toán toán học và không tự chứa hash toàn bộ scaler/code/weights. Chỉ kiểm tra version giống nhau chưa chứng minh scalers đồng bộ. Lượt khảo sát đối chiếu profile/hash/migration, đọc chiều mọi vector và tái trích trực tiếp 3PNG để kiểm chứng mạnh hơn. Lần chuyển profile trước có kiểm tra8ảnh; kết quả đó là bằng chứng lịch sử của migration, không cộng thành 11ảnh test độc lập.


|Đối tượng|Global|Spatial|LBP|GLCM|Gabor|Silhouette|Hu|HOG|Tổng|
|---|---|---|---|---|---|---|---|---|---|
|Chương 2 / score hiện tại|288|216|0|10|36|64|7|2916|3537|
|Gallery: trích và lưu|288|216|28|10|36|64|7|2916|3565|
|Query: giá trị thực sự tính|288|216|0 (28 slot zeros)|10|36|64|7|2916|3537 tính +28 slot|
|Tham gia khoảng cách với weight>0|288|216|0|10|36|64|7|2916|3537|


### 3.5.3. Bố trí vector và hệ quả thay đổi tham số

Color[0:288]=Global, [288:504]=Spatial ba vùng. Texture[0:28]=LBP, [28:38]=GLCM, [38:74]=Gabor. Shape[0:64]=Silhouette, [64:71]=Hu sau signed-log/scaler, [71:2987]=HOG. Tắt weight không bảo đảm không trích: gallery vẫn giữ LBP; query skip LBP khi0; một số descriptor khác vẫn tính dù weight0. Vì vậy giảm chiều hoạt động khác giảm storage hoặc latency extraction.

Đổi a, b/bins/HOG_SIZE/quy tắc mask tạo **vector khác**, cần quản lý version và tái đồng bộ gallery/scaler/p95 thay vì chỉ đổi query. Đổi trọng số không nhất thiết cần chạy lại YOLO, nhưng thay phân bố khoảng cách nhóm nên p95 phải được kiểm tra/refit theo quy trình có kiểm soát; không tự dùng p95 cũ như thể score còn cùng ý nghĩa. Chỉ đổi scaler rồi giữ vector DB cũ là so khác hệ tọa độ. Không có di trú nào được thực hiện trong vòng làm báo cáo này.

## 3.6. Thiết kế cơ sở dữ liệu quản trị ảnh và đặc trưng

### 3.6.1. Lựa chọn PostgreSQL và ranh giới trách nhiệm

PostgreSQL lưu metadata quan hệ, khóa/ràng buộc, mảng REAL[] và giao dịch; ảnh PNG nằm ngoài DB, DB giữ đường dẫn. [Lý thuyết] So với CSV/JSON, quan hệ FK/UNIQUE và transaction hỗ trợ nhất quán/quản trị khi thêm batch; so với NumPy, truy vấn metadata và giao dịch thuận lợi hơn. File NPZ vẫn phù hợp snapshot/thí nghiệm nhanh; PostgreSQL không mặc nhiên tính khoảng cách nhanh hơn mọi vector engine. So với BLOB, lưu file giảm payload DB và thuận hiển thị nhưng cần backup file và DB đồng bộ. Không có ràng buộc SQL tự kiểm tra file trên đĩa tồn tại.

Hệ đang dùng SQLAlchemy 2và psycopg 3, không có pgvector, HNSW/IVFFlat hay cosine SQL. Chỉ mục B-tree lọc ID/path/version, không là chỉ mục tìm láng giềng trong không gian đặc trưng. Quét khoảng cách thực hiện bên Python sau SELECT.

### 3.6.2. Lược đồ thực tế, ràng buộc và ERD

![Hình 3.9. ERD đúng với ORM và schema PostgreSQL được kiểm tra.](figures/erd.png)

`images` lưu một hàng mỗi ảnh, `image_features` lưu một bộ ba vector cho ảnh đó. FK NOTNULL `image_id` → images.id, ON DELETE CASCADE; unique index trên image_id khiến quan hệ một ảnh có tối đa một feature(1→0..1), không tự bắt buộc mọi ảnh phải có feature. Trong DB hiện tại mọi ảnh đều có. ORM `uselist=False` và `cascade=all,delete-orphan` tương ứng quản lý đối tượng nhưng không thay thế kiểm tra đầy đủ ở tầng DB.


|Bảng.trường|Kiểu thực tế|NULL?|Default|Ý nghĩa / nguồn|
|---|---|---|---|---|
|image_features.id|integer|NO|nextval('image_features_id_seq'::regclass)|PK/sequence của bản ghi feature.|
|image_features.image_id|integer|NO|—|FK NOTNULL, UNIQUE index; ảnh liên kết.|
|image_features.color_vector|REAL[]|NO|—|504REAL: Global 288+Spatial 216, histogram L1theo phần.|
|image_features.texture_vector|REAL[]|NO|—|74REAL: LBP 28+GLCM 10z+Gabor 36z.|
|image_features.shape_vector|REAL[]|NO|—|2987REAL: Sil 64+Hu 7z+HOG 2916.|
|image_features.feature_version|character varying(32)|NO|—|Settings.feature_version tại indexing/restore.|
|image_features.created_at|timestamp with time zone|NO|now()|Thời gian lưu feature; now() hoặc snapshot.|
|images.id|integer|NO|nextval('images_id_seq'::regclass)|ID sequence/PK do DB cấp hoặc restore snapshot bảo toàn.|
|images.file_name|character varying(512)|NO|—|Tên file nguồn từ Path.name.|
|images.file_path|character varying(2048)|NO|—|Đường dẫn tuyệt đối nguồn từ source.resolve(); unique B-tree.|
|images.processed_path|character varying(2048)|NO|—|Đường dẫn PNG RGBA dùng hiển thị; không phải BLOB.|
|images.species|character varying(255)|YES|—|Tên parent folder nếu có; nullable; không phải classifier dự đoán.|
|images.width|integer|NO|—|Chiều rộng ảnh gốc sau giải mã/EXIF, không nhất thiết224.|
|images.height|integer|NO|—|Chiều cao ảnh gốc sau giải mã/EXIF.|
|images.created_at|timestamp with time zone|NO|now()|Thời điểm ghi; server_default now(), hoặc khôi phục từ snapshot.|


|Bảng|Tên chỉ mục|Phạm vi|
|---|---|---|
|images|images_pkey|btree (id)|
|images|ix_images_species|btree (species)|
|images|ix_images_file_path|btree (file_path)|
|image_features|image_features_pkey|btree (id)|
|image_features|ix_image_features_feature_version|btree (feature_version)|
|image_features|ix_image_features_image_id|btree (image_id)|


Các cột có NOTNULL trừ species. Không có CHECK cardinality504/74/2987hoặc finite trong schema; các điều kiện này do `FeatureBundle.validate`/lệnh check thực thi. Không có CHECKwidth>0tại DB trong schema được xem. Không có bộ migration Alembic được triển khai; `Base.metadata.create_all` tạo các bảng chưa tồn tại, không tự di trú schema tùy ý. Không mô tả “đã triển khai phiên bản/migration đầy đủ” chỉ từ một cột feature_version.

### 3.6.3. Quy trình ghi và minh chứng bản ghi thật

Đối với rebuild, `PendingImage` giữ path/species/originalsize/processedpath/rawfeatures. Pipeline fit/transform, `session.scalars(select(ImageRecord).where(file_path.in_(...)))` tra hàng cũ trong hàm nội bộ, nếu thiếu tạo ImageRecord. Tạo feature quan hệ nếu chưa có; các mảng `.astype(float).tolist()` chuyển NumPy thành Python list số thực trước psycopg/REAL[] làm tròn về float4. Đặt feature_version, `session.commit()` sau vòng ghi. Hàm có khả năng upsert nội bộ nhưng CLI chặn rebuild khi DB có dữ liệu; không được hướng dẫn người dùng gọi nó để cập nhật production tùy tiện.

Append chuẩn bị độc lập và đóng băng scaler; commit kiểm hash dữ liệu/mã/artifacts và fingerprint DB, kiểm đường dẫn/hash tránh ghi trùng, dùng advisory transaction lock rồi INSERT trong một transaction. Rollback bảo vệ hàng DB nếu giao dịch lỗi, nhưng filesystem/scaler không thuộc cùng transaction SQL: rebuild ghi PNG/artifact trước commit, có thể còn file dở nếu fail. Snapshot/restore và checkpoint là cơ chế hỗ trợ, không phải atomic transaction xuyên DB/file tự động.


[Chạy thực tế] Bản ghi `images.id=1`, file `train_00949.jpg`. Đọc PNG 224 RGBA, lấy BGR và alpha>0, gọi extractor trực tiếp(include_lbp=True), rồi load đúng scaler để transform. Không normalize/crop PNG một lần nữa vì cần đối chiếu đúng ảnh đã lưu. GLCM[0] thô=7.181280613, sau StandardScaler=-0.444249004, đọc DB Texture[28]=-0.444249004. Huℓ1=0.524629235, DB Shape[64]=-0.617245674; không so Hu thô với DB z.


|ID tái trích PNG|max abs ΔColor |max abs ΔTexture |max abs ΔShape |
|---|---|---|---|
|1|0.0|0.0|0.0|
|676|0.0|0.0|0.0|
|1402|0.0|0.0|0.0|


Ba bản ghi đều khớp float32chính xác, gồm28 LBP lưu và toàn HOG; chứng minh chuỗi extractor→scaler→DB phù hợp trên các ảnh đã kiểm, không suy rộng thành đã tái trích toàn bộ1402 ảnh trong lượt này. `evidence/stored_vector_roundtrip.json` lưu các số cần truy vết; migration log ghi kiểm hash toàngallery/artifact ở thời điểm chuyển profile.

### 3.6.4. Thao tác quản trị và đọc vector khi tìm kiếm


|Thao tác|Đã có ở đâu|Giới hạn|
|---|---|---|
|Thêm gallery ban đầu|CLI index --mode rebuild|Chỉ DB rỗng, fit scaler/p95.|
|Bổ sung batch|index --mode append; commit|Freeze artifacts; không thay dữ liệu cũ.|
|Đọc metadata/vector|ORM SELECT/JOIN; API stats/images|Stats species_count là số giá trị metadata, chưa xác minh taxonomy.|
|Kiểm tra tương thích|check --full|Kiểm model/artifact/version/dimension; không đo relevance.|
|Snapshot/restore|app.datasets.snapshot; CLI restore|Restore cần cả 2 bảng rỗng, kiểm hash, đặt lại sequence.|
|Cập nhật/xóa một ảnh|Không có CLI/API CRUD tổng quát|ORM/cascade có cơ chế nền; không gọi là UI đã triển khai.|
|Trích lại tại chỗ|Chưa có workflow di trú tổng quát an toàn|Tạo profile/DB rỗng mới và đồng bộ artifacts; cần phê duyệt.|
|Nhiều version một ảnh|Không hỗ trợ đồng thời bởi unique image_id|feature_version lọc tương thích, không là lịch sử nhiều feature rows/ảnh.|


Ví dụ truy vấn chỉ đọc phản ánh hành vi hiện tại:

```sql
SELECT i.id, i.file_name, i.species, i.processed_path,
       f.color_vector, f.texture_vector, f.shape_vector
FROM images AS i
JOIN image_features AS f ON f.image_id = i.id
WHERE f.feature_version = 'v10-224-exif';
```

Đây là dạng SQL tương đương về dữ liệu chọn, không sao chép nguyên chuỗi SQLAlchemy tự sinh. Code thật `search_similar_images` dùng select(ImageRecord), joinedload(feature), join(ImageFeature), where(version==config.feature_version). Chỉ lọc version, không `WHERE species=...`. `joinedload` tránh truy vấnN+1cho từng vector. Không có ORDER BY trong đường search; khi điểm hòa, sort Python stable giữ thứ tự đầu vàoSQL nhưng SQL không cam kết thứ tự đó ổn định giữa các lần; đây là giới hạn tái lập, không tự thêm ID tie-break trong báo cáo.

Từ list REAL[], Python tạo float32FeatureBundle rồi validate; pipeline lặp từng candidate, tính khoảng cách, gom3nhóm và sắp xếp. Không tính khoảng cách trong PostgreSQL, không tìm nhị phân/tam phân/k-means, không KD-tree/FAISS. File PNG chỉ được đọc để hiển thị kết quả, không cần chạy YOLOlại toàngallery mỗi query. Các lệnh SQL kiểmschema/hash/size trong vòng khảo sát dùng kết nối `default_transaction_read_only=on`; không INSERT/UPDATE/DELETE/DDL.

### 3.6.5. Dung lượng vector và số đo DB


(C3-19)

$$
B_{vector}=N\cdot(504+74+2987)\cdot4=1402\cdot3565\cdot4=19992520\;\mathrm{bytes}
$$


Mỗi ảnh 14260byte payload float4; cả gallery 19,992,520byte≈19.066MiB. Nếu chỉ đếm3537chiều score sẽ thiếu28 slot đang lưu, không đúng dung lượng thực. Số đo `pg_total_relation_size` tại khảo sát: images=598,016byte; image_features=13,000,704byte; `pg_database_size`=22,025,919byte. Tổng `pg_column_size` ba cột vector=10,895,234byte, có thể thấp hơn payload giải nén do array/TOAST compression; `attstorage=x` cho phép lưu extended. Không coi số bảng nhỏ hơn payload là mất chiều. Kích thước DB còn gồm catalog/metadata/index/overhead; không cộng payload vào sizebảng lần hai. File ảnh và model ngoài DB phải tính riêng khi ước lượng backup toàn hệ thống.

## 3.7. Kết luận Chương 3

Đã xác nhận7 descriptor3537D tham gia score, layout3565D duy trìLBP 0; nguyên lý/công thức Chương 2 phù hợp với triển khai hiện tại khi bổ sung hằng/ngoại lệ số học, quy tắc biên và nguồn artifact. Chuỗi xử lý có7 bộ mô tả ngoại hình thủ công; YOLO là thành phần AIphân đoạn, không suy ra “toàn hệ thống không dùng AI”. DB quan hệ quản lý ảnh/path/vector/version; cơ chế append giữ chuẩn thống kê có sẵn.

Các vấn đề chưa giải quyết gồm chất lượng mask chưa có groundtruth, taxonomy metadata chưa xác minh, thiếu CHECKvector tại DB và di trú/CRUDđầy đủ, ràng buộc file/DB chưa atomic, cùng yêu cầu cập nhật Chương 1từ384về224và từ số liệu bộ cũ sang1402 ảnh hiện có. Bảng mapping59Equation và những lưu ý cụ thể nằm trong MAPPING_REPORT_CODE.md; không âm thầm sửa Wordgốc.


# CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG TÌM KIẾM ẢNH CHIM TƯƠNG ĐỒNG

## 4.1. Phát biểu bài toán và nguyên tắc truy xuất

Đầu vào là ảnh về một con chim, có thể cùng hoặc khác nhóm metadata đang lưu. Đầu ra mặc định là 5 ảnh gallery xếp giảm dần theo điểm tương đồng nội dung của hệ thống. Query được đưa về cùng biểu diễn và cùng hệ thống chuẩn hóa với gallery; không yêu cầu biết trước tên loài. Ảnh khác loài có thể đứng cao nếu gần nhau về màu sắc, kết cấu và hình thể. Ngược lại, cùng loài nhưng khác giới tính, tuổi, ánh sáng hoặc tư thế có thể có điểm thấp. Nhãn loài không tham gia lọc hoặc xếp hạng.

Điểm 75% là giá trị của hàm similarity thiết kế, không phải xác suất 75% đúng loài hoặc phần trăm pixel giống nhau. Không có classifier được huấn luyện trong đường truy vấn hiện tại. YOLO vẫn là thành phần học sâu đã huấn luyện trước, nhưng chỉ dùng xác định vùng chim; các vector truy xuất là đặc trưng thủ công.

Một ảnh trong gallery truy vấn chính nó có thể đứng đầu với S gần 1. Production chưa có cơ chế tự loại self-match bằng hash. Vì vậy, minh họa dưới đây dùng ảnh ngoài đường dẫn gallery và kiểm tra trùng byte, không lấy self-match làm bằng chứng độ chính xác.

## 4.2. Kiến trúc, module và luồng thực thi

### 4.2.1. Kiến trúc tổng thể

![Hình 4.1. Kiến trúc hệ thống theo chuỗi gọi hàm thực tế.](figures/architecture.png)

Trình duyệt gửi multipart gồm image, top_k và flip_horizontal. FastAPI kiểm tra request rồi gọi `search_similar_images`; dịch vụ giải mã ảnh, tải artifact qua `BirdCBIRPipeline.from_saved_artifacts`, tiền xử lý, trích xuất và chuẩn hóa query, đọc vector gallery, xếp hạng rồi tạo `SearchResponse`. Giao diện hiển thị kết quả mà không tính lại thứ hạng. Đường CLI search cũng gọi dịch vụ này nên có thể minh họa không cần trình duyệt.


|Module / entry|Đầu vào → đầu ra|Trách nhiệm / giới hạn|
|---|---|---|
|app/__main__.py → app.cli.main|argv → lệnh CLI|Điểm vào serve/index/check/search; serve không nhập lại dataset.|
|app.main:app|Settings → FastAPI app/router/static|Khởi tạo ở cấp module; lifespan chỉ ensure_directories, không tạo DB.|
|app.routes.api / web|HTTP bytes/form → JSON/HTML|Kiểm upload, gọi service, xử lý lỗi, mặc định Top-5.|
|app.preprocessing.core / orientation|bytes/ndarray → ProcessedBird|EXIF, YOLO, mask/q, crop/pad 224, flip thủ công.|
|app.features.* / extractor|BGR224 + mask → raw FeatureBundle|7 descriptor hoạt động; gallery còn lưu LBP 28.|
|app.features.normalization|raw bundle + joblib → bundle chuẩn hóa|Transform GLCM/Gabor/Hu, không fit query.|
|app.models / database|ORM records ↔ PostgreSQL|Metadata, paths, REAL[], version, giao dịch.|
|app.retrieval.similarity|query/candidate + artifact/weights → scores|Chi-square/L2, nhóm, p95, fusion theo q.|
|app.pipeline.rank|query + gallery → Top-K|Quét và sort exact; candidate_index liên kết metadata.|
|app.templates/results.html|SearchResponse → HTML|Ảnh và thanh điểm; metadata không phải relevance.|
|app.datasets / CLI index/restore|nguồn/snapshot → PNG/DB/artifact|Quản trị gallery tách khỏi truy vấn online.|


### 4.2.2. Hai quy trình tách biệt

Gallery được chuẩn bị theo Hình 3.1: decode → preprocess → extract → fit/load artifact → transform → ghi DB. Khi tạo gallery ban đầu, p95 được fit sau khi transform vector. Khi append, scaler và p95 được giữ nguyên. Không gọi quy trình index từ một request tìm kiếm.

![Hình 4.2. Luồng truy vấn ảnh mới, các module và dữ liệu vào/ra.](figures/query_flow.png)

Ở luồng online, ORM trả các bản ghi ảnh kèm quan hệ feature. Service chuyển ba list REAL[] thành float32 `FeatureBundle`, kiểm tra chiều và tính hữu hạn rồi gọi `pipeline.rank`. Kết quả chứa `candidate_index` để tra lại metadata của ảnh tương ứng. Các URL `/api/images/{id}` liên kết file ảnh hiển thị; chúng không phải đầu vào tính khoảng cách.

`_save_query_artifacts` lưu ảnh gốc, ảnh đã xử lý và mask trong thư mục UUID, nhưng không INSERT query vào gallery. Trong vòng khảo sát, chỉ đường dẫn xuất preview trong đối tượng Settings ở bộ nhớ được chuyển sang `reports/.../evidence/http_queries`. Thuật toán, trọng số, scaler, p95 và version giữ nguyên; `.env` không bị sửa.

## 4.3. Tính khoảng cách từ các vector

### 4.3.1. Khoảng cách histogram


(C4-01)

$$
d_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+10^{-10}}
$$


Trong công thức, a và b là hai histogram tương ứng của query và candidate. Chúng có cùng số chiều, không âm, được chuyển sang float64 trước phép tính; epsilon 10⁻¹⁰ là hằng `EPSILON` trong module similarity, không phải giá trị fit từ dữ liệu. Đầu ra là một số không âm dùng khi gộp nhóm Color. Global dùng 288 bin; Spatial tính riêng ba histogram 72D rồi lấy trung bình khoảng cách. Không coi toàn Spatial 216D là một histogram tổng bằng 1.

[Lý thuyết] Chi-square đo chênh lệch tương đối theo khối lượng bin, phù hợp với histogram không âm sau L1. Epsilon tránh 0/0 ở bin cả hai bằng 0, không phải bước thêm pseudo-count vào histogram. Euclidean hoặc cosine trên histogram là phương án thay thế có thể khảo sát, nhưng không phải phép đo hiện tại và chưa có bằng chứng chúng tốt hơn trong profile này.

### 4.3.2. Khoảng cách Euclidean


(C4-02)

$$
d_2(a,b)=\sqrt{\sum_i(a_i-b_i)^2}
$$


a và b lần lượt là vector query và gallery của cùng descriptor. GLCM, Gabor và Hu sử dụng giá trị sau StandardScaler; Silhouette sử dụng occupancy; HOG sử dụng các block L2-Hys đã flatten. Hàm `euclidean_distance` chuyển hai mảng sang float64 rồi gọi `np.linalg.norm`. Không áp dụng chi-square cho các z có thể âm.

[Lý thuyết] Euclidean nhạy thang từng chiều, nên các đại lượng số GLCM/Gabor/Hu được cân bằng theo thống kê gallery trước. Silhouette vốn có dải chung [0,1], HOG đã có chuẩn hóa cục bộ. Code không tính Euclidean trên một vector ghép 3565D duy nhất, cũng không dùng góc cosine của vector tổng. HOG nhiều chiều không tự động là descriptor quan trọng nhất, nhưng độ lớn norm của nó vẫn ảnh hưởng khoảng cách nhóm cùng với trọng số và các descriptor khác.

### 4.3.3. Gộp khoảng cách descriptor thành ba nhóm


(C4-03)

$$
d_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3
$$



(C4-04)

$$
d_T=0d_{LBP}+0.20d_{GLCM}+0.80d_{Gabor},\quad d_S=0.72d_{Sil}+0.10d_{Hu}+0.18d_{HOG}
$$


Các d ở vế phải lấy từ hai phép đo vừa trình bày. Các hệ số lấy từ Settings, được nạp từ `.env`: Global/Spatial = 0.90/0.10; LBP/GLCM/Gabor = 0/0.20/0.80; Silhouette/Hu/HOG = 0.72/0.10/0.18. LBP bằng 0 nên code không tính khoảng cách LBP. Đầu ra là ba scalar `GroupDistances(color, texture, shape)`, chưa phải điểm phần trăm.

Settings kiểm tra tổng trọng số trong mỗi nhóm và giữa các nhóm bằng 1. Đây là cấu hình đang vận hành, không phải cấu hình tối ưu đã chứng minh. Color = 0.4 không có nghĩa mỗi thành phần Global nhận hệ số cuối cùng đơn giản 0.4×0.9, vì còn p95, clipping và trọng số hiệu dụng phụ thuộc q. Thay trọng số thay hàm khoảng cách và phân bố khoảng cách nhóm; phải kiểm tra tính tương thích của p95, không chỉ sửa con số trong báo cáo.

## 4.4. Chuẩn hóa khoảng cách và hợp nhất điểm

### 4.4.1. p95 không phải StandardScaler

Sau khi fit scaler và transform gallery, `fit_distance_scaling` chọn tối đa 20000 cặp ảnh khác nhau, không lặp và không có thứ tự, với seed 42. Nếu số cặp khả dĩ nhỏ hơn thì dùng số cặp đó. `np.percentile` lấy p5 và p95 của dC, dT, dS; JSON lưu cả hai mốc, nhưng hàm normalize hiện tại **không trừ p5**. Không dùng nhãn relevance hoặc query minh họa này để fit các mốc.


(C4-05)

$$
\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+10^{-10}},0,1\right),\quad g\in\{C,T,S\}
$$


Trong đó d_g là khoảng cách nhóm của một candidate, p95_g lấy từ artifact đang hoạt động, epsilon 10⁻¹⁰ là hằng code. Đầu ra trong [0,1] được dùng để hợp nhất nhóm.


|Nhóm|p5 lưu nhưng không trừ|p95 thật|
|---|---|---|
|color|0.284646392|0.9143783071|
|texture|3.674098689|11.47843705|
|shape|2.665412008|4.956060974|


[Lý thuyết] Chia theo phân vị giảm sự thống trị của nhóm có norm thô lớn và ít nhạy outlier cực đoan hơn chia max. Đổi lại, khoảng cách từ p95 trở lên bị bão hòa ở 1, nên mất phân biệt ở vùng đuôi lớn. Chỉ phần chưa clip mới bảo toàn thứ tự nội nhóm; không được khẳng định bảo toàn mọi thứ hạng. Nếu trừ p5 rồi clip, nhiều cặp gần nhất có thể cùng về 0; implementation hiện tại tránh thao tác đó.

StandardScaler cân từng chiều của descriptor, còn p95 cân khoảng cách cấp nhóm sau khi gộp. Chúng giải quyết hai vấn đề khác nhau. Các phương án robust scaling hoặc metric khác có thể được so sánh sau này; không có benchmark trong lượt này để tuyên bố tốt hơn.

### 4.4.2. Trọng số hiệu dụng theo chất lượng mask query


(C4-06)

$$
(W_C,W_T,W_S)=\frac{(0.4,0.3,0.3\operatorname{clip}(q,0,1))}{0.7+0.3\operatorname{clip}(q,0,1)}
$$


q lấy từ `processed.quality.quality_score` của query, không phải mask quality từng candidate. Các hệ số 0.4/0.3/0.3 lấy từ `.env`; `effective_weights` nhân hệ số Shape với q đã clip rồi chia lại tổng. q thấp làm Shape giảm và Color/Texture tăng tương đối. Fallback tổng trọng số ≤10⁻¹⁰ thì chia đều 1/3; với cấu hình đang dùng, tổng ít nhất 0.7 nên không gặp nhánh này.

[Lý thuyết] Đường bao sai có thể làm Shape kém tin cậy; giảm ảnh hưởng của nhóm này là một heuristic hợp lý để khảo sát. Tuy nhiên q không đo IoU hoặc tính đúng giải phẫu. Sai mask còn ảnh hưởng Color/Texture, nên không thể khẳng định cơ chế này luôn sửa được lỗi phân đoạn hoặc trọng số hiện tại là tối ưu.


(C4-07)

$$
D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1),\quad S_g=\operatorname{clip}(1-\widehat d_g,0,1)
$$


`similarities` nhận ba khoảng cách chuẩn hóa và dict trọng số hiệu dụng, trả điểm tổng S cùng ba điểm S_g trong [0,1]. UI hiển thị 100S và 100S_g. D càng nhỏ thì S càng lớn. Khi tổng W bằng 1, S cũng tương ứng tổng có trọng số của ba điểm nhóm, trừ sai số/clipping số học; không cộng các thanh phần trăm không trọng số để giải thích thứ hạng.

## 4.5. Tìm kiếm Top-5, API và giao diện

`BirdCBIRPipeline.rank` lặp qua tất cả 1402 candidate, tính khoảng cách và điểm, lưu `RankedFeature(candidate_index, similarity, color_similarity, texture_similarity, shape_similarity)`. Python `sort(key=similarity, reverse=True)` sắp giảm rồi lấy `min(top_k,N)`. Với cùng vector đầu vào, đây là **tìm kiếm vét cạn chính xác theo hàm điểm đã định**, không phải tìm láng giềng gần đúng.

Độ phức tạp xấp xỉ O(Nd) cho khoảng cách và O(N log N) cho sort; bộ nhớ O(Nd+N) do tải gallery và scores. Chi phí thực của chi-square và L2 không hoàn toàn như nhau, nên đây là mô tả tăng trưởng, không phải số phép tính CPU chính xác. Không sử dụng tìm kiếm nhị phân/tam phân, k-means, KD-tree, FAISS hoặc classifier trong pipeline production.

[Lý thuyết] Vét cạn dễ giải thích và kiểm chứng khi N = 1402, đồng thời giữ mixed metrics, clipping và W(q). Khi gallery lớn, tải SQL và loop Python là giới hạn. Vector hóa, cache gallery/artifact hoặc ANN tạo ứng viên rồi rerank là hướng nâng cấp **chưa triển khai**. Nếu dùng ANN, phải đo candidate recall theo hàm điểm cuối; dựng một index L2 trên vector concat không tự động tương đương thuật toán hiện tại. Không có số đo ANN/throughput để đưa vào thành tích.

API `/api/search` nhận image, top_k thuộc {5,10,20}, flip_horizontal kiểu bool. `SearchResponse` gồm ba preview URL, mask_quality, results và debug nếu bật. Frontend `/` là form; `/search` render `results.html`, hiển thị ảnh, tên file/metadata, thứ hạng và điểm tổng/nhóm. `/api/images/{id}` đọc PNG theo đường dẫn DB và trả 404 nếu record hoặc file thiếu.

`/api/health` kiểm kết nối DB và sự tồn tại artifact, không chứng minh model phân đoạn đúng. `/api/stats` đếm giá trị metadata, không xác minh taxonomy. Một số lỗi thiếu gallery/artifact/SQL được API bắt và trả 503; web có quy tắc bắt lỗi riêng, không khẳng định mọi route trả cùng mã trong mọi trường hợp. Khi điểm hòa, Python stable theo thứ tự đầu vào nhưng SQL search không ORDER BY; chưa bảo đảm tie-break ổn định theo ID giữa các lần tải.

## 4.6. Minh họa đầy đủ một truy vấn chạy thực tế

### 4.6.1. Nguồn truy vấn và điều kiện chạy

Ảnh query là `image3.png` trích nguyên byte từ media trong file Word người dùng cung cấp. Kích thước giải mã [322, 492, 4], uint8 BGRA; BGR được đưa vào YOLO. SHA-256: `a2ac1e9b1d30f4b4e864a3c5211735a1169c1e1a65b77efe6527ea867f126a0d`. Đã so hash với tất cả nguồn DATA_SET và PNG gallery, tìm thấy 0 ảnh trùng byte. Chưa kiểm tra ảnh gần trùng sau crop/re-encode nên không khẳng định đây là bức ảnh chưa từng xuất hiện dưới biến thể khác.

Ảnh query từng có trong tài liệu và trao đổi thiết kế; đây **không phải test độc lập chưa nhìn thấy**. Không dùng một query để chọn lại trọng số. Feature version là `v10-224-exif`, canvas 224, HOG nội bộ 160; 7 descriptor trọng số dương, 3537D. Không flip thủ công. Gallery và vector không thay đổi.

Lệnh pipeline và API thật cùng trả Top-5 ID [478,487,493,483,1049]. Kết nối DB của script ở chế độ read-only; preview được ghi trong thư mục báo cáo. Bộ dữ liệu trung gian chụp lại giúp kiểm chứng mà không chạy YOLO lần nữa.

### 4.6.2. YOLO, crop và chất lượng mask


|Ứng viên|Class/name|Confidence|Diện tích tương đối|Scorechọn|Đượcchọn|
|---|---|---|---|---|---|
|0|14/bird|0.95686877|0.17282735|0.39779435|True|
|1|56/chair|0.0040877378|0.029048629|0.00069670006|False|
|2|45/bowl|0.003989405|0.02908019|0.00068030983|False|
|3|58/potted plant|0.0029743791|0.028145988|0.00049900463|False|


Tham số imgsz mục tiêu của predictor = [640, 640], chưa xác minh shape tensor letterbox. Mask được chọn có 27380 pixel; sau morphology còn 27376; object_ratio = 0.172802101, components = 1, touches_border = False, q = 1.000000000000. Bbox sạch = [150, 21, 492, 319]; bbox đã padding = [115, 0, 492, 322]; crop shape = [322, 377, 3]. Scale = 0.594164456; resized (w, h) = [224, 191]; offset (x, y) = [0, 16]; mask 224 cuối có 9650 pixel.

Diện tích dùng tính q là diện tích mask sạch ở kích thước nguồn, không lấy tỷ lệ mask 224 để tính q. Bbox crop cũng xuất phát từ mask sạch, không lấy box phát hiện của YOLO làm bbox cuối. q gần 1 chỉ có nghĩa heuristic đạt mức cao; mask vẫn có thể mất một phần chân/đuôi. EXIF và thao tác giữ hướng không suy ra vị trí đầu/đuôi bằng giải phẫu.

### 4.6.3. Vector và chuẩn hóa trung gian

Chương 3 đã trình bày số liệu thật của pixel HSV, 10 GLCM, 18 cặp Mean/Std Gabor, 64 occupancy, 7 Hu ở ba tầng, 9 giá trị histogram cell HOG và 36 thành phần một block. Không lặp toàn bộ 3537 số trong thân chương. `QUERY_FEATURES.csv` có 3537 dòng, gồm descriptor/index/stored_group_index/ý nghĩa/raw/mean/scale/comparison_value.

`QUERY_TRACE.json` lưu crop, ứng viên YOLO, ma trận GLCM, thông số filter, scaler, p95 và điểm; `evidence/query_arrays.npz` giữ pixel/mask/gradient/cell histogram cùng các vector. `evidence/gallery_vectors.npz` giữ snapshot vector 1402 ảnh đúng thứ tự đầu vào của lần chạy. Đây là bản sao phục vụ báo cáo, không ghi lại DB.

Ví dụ GLCM thành phần 0: x = 5.055533409, μ = 10.310919580, s = 7.044785807; z = (x−μ)/s = -0.745996594. μ và s được load từ joblib đã fit trên 1402 ảnh gallery, không tính từ query này. Kiểm tra tính lại 10+36+7 chiều đều nằm trong sai số float32 cho phép.

### 4.6.4. Khoảng cách và hợp nhất điểm của Top-5


|Rank/ID|dGlobalχ²|dSpatialmeanχ²|dGLCM|dGabor|dSil|dHu|dHOG|
|---|---|---|---|---|---|---|---|
|1/478|0.1099042|0.2151816|1.970733|2.237398|1.451223|1.226224|6.191738|
|2/487|0.1776694|0.1888689|1.739812|2.116829|1.438715|2.386449|6.503998|
|3/493|0.1584685|0.1961878|1.89402|2.158316|1.846384|1.86747|6.381486|
|4/483|0.1596778|0.1962332|2.269897|2.844528|1.550343|1.773361|6.973322|
|5/1049|0.2603248|0.1353858|1.232293|2.620802|1.460504|1.351033|5.951011|



|Rank/ID|dC|dT|dS|d̂C|d̂T|d̂S|
|---|---|---|---|---|---|---|
|1/478|0.12043191|2.1840648|2.282016|0.13170906|0.19027545|0.46044953|
|2/487|0.17878931|2.041426|2.4452392|0.19553101|0.17784878|0.49338359|
|3/493|0.16224043|2.1054569|2.6648109|0.1774325|0.18342714|0.53768727|
|4/483|0.16333337|2.7296017|2.5487812|0.17862778|0.23780256|0.5142756|
|5/1049|0.24783092|2.3431002|2.2578482|0.27103762|0.2041306|0.45557312|


Với ID 478 ở rank 1: dC = .9×0.109904166 + .1×0.215181620 = 0.120431912; dT = .2×1.970733302 + .8×2.237397700 = 2.184064820; dS = .72×1.451223134 + .10×1.226224127 + .18×6.191738329 = 2.282015968. Sau chia p95 và clip: d̂ = (0.131709065, 0.190275454, 0.460449534). q gần 1 nên W = (0.4, 0.3, 0.3). Đóng góp vào D theo C/T/S là (0.0526836259, 0.0570826362, 0.13813486); D = 0.247901122; S = 1−D = 0.752098878, tức 75.2099%.

Các bảng chỉ làm tròn để đọc. Chương trình không làm tròn điểm trước khi sort. `TOP5_DISTANCE_BREAKDOWN.csv` lưu p95, trọng số, khoảng cách nhóm, khoảng cách chuẩn hóa, đóng góp vào D và điểm S của cả 5 hàng. Để giải thích một ảnh màu khác vẫn đứng cao, cần xem các đóng góp này thay vì chỉ so một thanh Color hoặc tên loài.

### 4.6.5. Hình ảnh, thứ hạng và cách đọc


|Rank|ImageID|Tênfile|Metadata (không lọc)|Color%|Texture%|Shape%|Overall%|
|---|---|---|---|---|---|---|---|
|1|478|084b1bd9eaed496eb21bdfd944fd1c05.jpg|Cardinalis cardinalis|86.8291|80.9725|53.9550|75.2099|
|2|487|69623d32c26344ff8857696bc05d298e.jpg|Cardinalis cardinalis|80.4469|82.2151|50.6616|72.0418|
|3|493|c70e620ad3184c0b9730122e9527c93d.jpg|Cardinalis cardinalis|82.2568|81.6573|46.2313|71.2693|
|4|483|3c1f8dfb99df41cfac207dc26609d4ad.jpg|Cardinalis cardinalis|82.1372|76.2197|48.5724|70.2925|
|5|1049|4c0c3c37480044bd8743fdc9dfaddcd9.jpg|Pyrocephalus rubinus|72.8962|79.5869|54.4427|69.3674|


![Hình 4.3. Query và Top-5 thật; metadata chỉ được in để truy nguồn.](figures/top5_actual.png)

[Quan sát minh họa, không phải qrels] Bốn ảnh đầu có tông đỏ/nâu đỏ, vùng mặt sẫm, mào và thân/đuôi tương đối gần query; chúng khác góc thân và tư thế đuôi. Ảnh thứ năm có vùng đỏ/cam và cánh sẫm, nhưng mang tên metadata khác bốn ảnh đầu. Điều này phù hợp CBIR không hard filter theo loài. Không gán grade từ nhận xét này, không biến “4/5 cùng metadata” thành Precision thị giác 80% hoặc metric của toàn hệ thống. Khác metadata không đồng nghĩa không relevant đối với mục tiêu tương đồng nội dung.

### 4.6.6. Kiểm chứng độc lập phép tính và thứ hạng

Script độc lập tính χ², L2, group fusion, p95 và W(q) cho toàn 1402 candidate rồi sort cùng thứ tự đầu vào. Nó không dùng kết quả của `component_distances` để tạo tham chiếu. Top-5 khớp pipeline; sai số khoảng cách nhóm lớn nhất 3.55e-15. Công thức Hu, cell histogram và toàn HOG cũng được kiểm tra riêng. POST multipart qua API thật trả HTTP 200, cùng 5 ID; đáp ứng lưu trong `evidence/api_response.json`. Năm lần rank lặp lại trên cùng input đều cùng Top-5.

Kiểm chứng này phát hiện sai công thức hoặc sai nối dữ liệu; không chứng minh người xem đồng ý mọi thứ hạng. Lặp rank trên cùng input cũng không bảo đảm thứ tự hòa điểm ổn định giữa những lần SQL tải lại.

## 4.7. Đánh giá kết quả đạt được và giới hạn

### 4.7.1. Chức năng và tính nhất quán

[Chạy thực tế] Chạy lại suite CLEAN: **82 test đạt, 0 lỗi, 0 thất bại**, XML tại `evidence/pytest_results.xml`. Đây là unit/integration test phần mềm, không phải 82 query đã chấm relevance. Có cảnh báo deprecation của TestClient/httpx và anyio, chưa làm test thất bại nhưng cần theo dõi khi nâng dependency.

Ba PNG tái trích đối chiếu DB cho sai số float32 bằng 0; 1402 PNG đúng kích thước; DB không có feature mồ côi hoặc ảnh thiếu feature. Các request kiểm thêm qua router thật có kết quả:


|Trường hợp|HTTP thực tế|Kết quả|Đạt|
|---|---|---|---|
|missing_image|422|Đúng trạng thái mong đợi|True|
|wrong_mime|415|Đúng trạng thái mong đợi|True|
|empty|422|Đúng trạng thái mong đợi|True|
|corrupt|422|Đúng trạng thái mong đợi|True|
|invalid_top_k|422|Đúng trạng thái mong đợi|True|
|too_large|413|Đúng trạng thái mong đợi|True|
|valid_top5|200|Top-5 khớp trace|True|
|/api/health|200|Đúng trạng thái mong đợi|True|
|/api/stats|200|Đúng trạng thái mong đợi|True|
|/api/images/478|200|Đúng trạng thái mong đợi|True|
|/api/images/-1|404|Đúng trạng thái mong đợi|True|


Gallery chỉ có 2 candidate trong kiểm thử bộ nhớ trả 2 kết quả, không nhân bản để đủ 5. Thiếu artifact/gallery rỗng được xử lý theo code và unit test; không xóa artifact production để tạo lỗi. Ảnh không có bird có thể gây ValueError khi phân đoạn, nhưng chưa có benchmark tỷ lệ lỗi trên một tập ảnh không có chim. Chưa đo IoU mask, chưa load test nhiều người dùng và chưa đánh giá tập lớn ảnh đa đối tượng/loài mới.

### 4.7.2. Thời gian và phạm vi đo


|Khối|ms thực tế|Phạm vi|
|---|---|---|
|Decode|11.2115|Decode/EXIF một ảnh.|
|Load model|1993.2755|Lazy load, chưa gồm inference.|
|Load scaler/p95|1.2674|Đọc joblib/JSON, cache hệ điều hành có thể đã ấm.|
|YOLO lần đầu|2666.0303|Gồm predictor setup, không gồm load model hàng trước.|
|Morphology/crop/resize/pad|18.5145|Không gồm YOLO.|
|Trích feature query|20.3818|7 descriptor; LBP tắt, chưa gồm scaler.|
|Transform scaler|9.843|Chỉ transform query, không fit.|
|SQL materialization|870.5532|Tải 1402 ORM/vector; không distance, không tạo engine.|
|Rank lần đầu|184.6315|Distance/fusion/sort; không SQL/extraction/I/O.|
|Rank ấm 5 lần: mean|92.49222|Min 90.878; max 93.893; cùng query/gallery.|
|API Top-5|7262.6717|TestClient request gồm DB/pipeline/save preview và lần load YOLO của process đó.|


Không cộng các phép đo từ process khác nhau để suy ra latency HTTP chuẩn; không gọi trung bình 5 lần rank là p95 latency hoặc throughput. Môi trường và phiên bản được lưu, nhưng tải nền, cache hệ điều hành và đồng thời không bị cố định. Vì vậy các chênh lệch vài ms không tự là cải thiện có ý nghĩa. Vòng này không so tốc độ ANN hoặc một implementation vector hóa khác.

### 4.7.3. Chất lượng truy xuất nội dung: kết luận được và chưa được

Vòng này xác minh thuật toán/thứ hạng và minh họa một query thật. Chưa có relevance judgment độc lập cho profile DATA_SET 224 hiện tại để tính Precision@5, mAP hoặc nDCG thị giác. Không lấy khoảng cách đặc trưng làm nhãn đúng cho chính hệ thống, cũng không tự thay relevance thị giác bằng nhãn loài. Không đủ cơ sở kết luận trọng số hiện tại tối ưu hoặc loại vĩnh viễn Hu/HOG/Silhouette từ demo này.

[Lịch sử] `D:/PROJECT/TEST CSDL/results/species_retrieval_ablation/summary.md` đánh giá retrieval theo nhãn loài trên gallery v8-hu7 cũ 1468 vector, subset có nguồn nhãn 938 ảnh/168 tên nhóm, holdout hợp lệ 504 query. Baseline B1 dùng Global = 1, Spatial = 0, GLCM/Gabor = 1/3 và 2/3, scaler fit trên calibration. B1 đạt nDCG@10 = 15.60%, mAP@10 = 8.44%, P@10 = 10.65%. Cấu hình no_silhouette 3257D được chọn bằng calibration rồi xác nhận không-thua-kém theo margin khai báo: ΔnDCG = +0.18 pp, ΔmAP = +0.08 pp; không phải tăng có ý nghĩa thống kê. Cấu hình đó chưa triển khai trong CLEAN đang dùng 7 descriptor/3537D.

Không gán các metric cũ này cho 1402 ảnh 224 mới; chúng dùng trọng số, chuẩn hóa và relevance khác. Vòng manual pooled cũ `results/final_feature_combinations/report.md` có 24 query từng tham gia tuning, pool chấm chưa đủ mọi cấu hình; mean trên cohort khác nhau không so trực tiếp. AP/Recall/nDCG chỉ áp dụng pool, không toàn gallery. Hai nguồn lịch sử cung cấp bối cảnh, không tạo thêm test độc lập cho báo cáo này.

Nếu muốn chốt giữ/bỏ trên profile mới, cần protocol độc lập, cùng query/gallery/pool và quy tắc quyết định khóa trước; không chọn tham số sau khi nhìn kết quả minh họa. Phân tích lý thuyết về giá trị thông tin không thay thế ablation và đánh giá relevance phù hợp mục tiêu.

### 4.7.4. Đáp ứng yêu cầu và các hạn chế


|Yêu cầu|Bằng chứng đạt|Giới hạn|
|---|---|---|
|YC3: trích đặc trưng, quản trị DB|Mapping, CSV vector, schema REAL[], roundtrip 3 PNG|Chưa có CRUD/migration tổng quát; chưa chứng minh parameter tối ưu.|
|YC4: ảnh mới → 5 ảnh tương đồng|API/pipeline/phép tính độc lập cùng Top-5|Giống nhất theo hàm điểm, không bảo đảm mọi người xem đồng ý.|
|YC4a: sơ đồ/module/I/O|Ba sơ đồ và ERD dựa code|Không đưa ANN/classifier vào thành phần đã triển khai.|
|YC4b: minh họa trung gian|3537 thành phần, ma trận, Hu/HOG, CSV fusion|Số liệu thật, không thay bằng ví dụ giả.|
|YC4c: đánh giá|82 test, API, timing, audit/giới hạn|Chưa có metric relevance thị giác độc lập của profile mới.|
|YC5: demo|Đã có CLI serve và UI kết quả|Chưa demo trực tiếp trước giảng viên; hình offline không thay live demo.|


Mask cắt chân/vân lông, ảnh chụp chéo, đuôi vểnh, khác ánh sáng và lỗi orientation đều có thể làm vector khác. Spatial, Silhouette và HOG nhạy vị trí; các tính bất biến của Hu hoặc đa thang Gabor có giới hạn, không khôi phục chi tiết đã mất. Dataset đồng đều và đánh giá độc lập quan trọng hơn lập luận “nhiều chiều luôn tốt”.

API tải full gallery mỗi request; REAL[] không có chỉ mục vector, loop Python hạn chế khi N tăng. Đường dẫn tuyệt đối hạn chế di chuyển máy. `feature_version` không tự thay kiểm hash scaler, code và weights. Settings được cache nên cần restart khi đổi `.env`; sửa `.env.example` không làm đổi cấu hình chạy. API 503 hiện trả `str(exception)`, cần đánh giá nguy cơ lộ chi tiết nội bộ trước khi public; lượt này không cố gây lỗi DB và không sửa nghiệp vụ.

Ultralytics đã tạo một file runtime-settings mới ở root khi parent của YOLO_CONFIG_DIR chưa tồn tại. Chỉ file mới đó đã được dời nguyên vào thư mục báo cáo và script được bổ sung tạo parent trước khi load. Không sửa model, scaler, p95 hoặc cấu hình nghiệp vụ; không xóa dữ liệu người dùng. Việc này được công khai trong audit thay vì khẳng định thực thi hoàn toàn không có side effect phụ.

## 4.8. Kết luận Chương 4 và tái lập demo

Hệ thống đã triển khai CBIR màu–kết cấu–hình học từ ảnh mới đến Top-5. Chương này chỉ rõ các đại lượng từ ảnh, DB, artifact và Settings, cung cấp giá trị trung gian thật và kiểm chứng độc lập điểm/thứ hạng. Chức năng và tính nhất quán được xác nhận; chất lượng thị giác tổng quát và tính tối ưu của tham số chưa đủ bằng chứng.

Để demo, mở đúng `D:/PROJECT/BIRD_CBIR_CLEAN`, chọn interpreter có đủ dependency, chạy kiểm tra rồi serve cổng 8001. Hiện CLEAN chưa có `.venv` riêng nên có thể dùng interpreter đã kiểm chứng dưới đây. Đây là hướng dẫn, không tự khởi động server nền trong vòng làm báo cáo:

```powershell
cd "D:\PROJECT\BIRD_CBIR_CLEAN"
& "D:\PROJECT\TEST CSDL\.venv\Scripts\python.exe" -m app check --full
& "D:\PROJECT\TEST CSDL\.venv\Scripts\python.exe" -m app serve --port 8001
```

Mở `http://127.0.0.1:8001`, upload ảnh gốc, chọn Top-5 và không bật flip nếu không muốn đảo hướng. Không chạy index rebuild hoặc restore trên DB đang có dữ liệu chỉ để demo. Nếu muốn môi trường riêng, dùng `setup.ps1` của project để tạo `.venv` và cài dependency, không copy venv bằng tay. File Word gốc, mã nghiệp vụ, `.env`, scaler, p95 và dữ liệu DB được giữ nguyên.

### Danh mục minh chứng và nguồn kỹ thuật

`MAPPING_REPORT_CODE.md` đối chiếu 59 Equation gốc và các công thức C3/C4 với code/dòng/biến. `AUDIT_FINDINGS.md` ghi sai lệch, giới hạn và việc cần xác minh. `QUERY_TRACE.json`, `QUERY_FEATURES.csv`, `TOP5_DISTANCE_BREAKDOWN.csv` cung cấp số liệu thực tế. `evidence/source_index.json` giữ hash/hàm/dòng; `database_schema.json` giữ schema/count/index; `production_protection.json` và `final_protection.json` ghi hash/fingerprint trước–sau. `source_word/equations.json` giữ OMML nguyên bản; `figures/` giữ sơ đồ và ảnh có nguồn dữ liệu thật; `tools/` là script báo cáo độc lập.

Nguồn sử dụng: (1) Word `btl-nhom-18 (1).docx`, Chương 1–2 và 59 OMML; (2) mã nguồn CLEAN trong mapping/hash manifest; (3) implementation scikit-image 0.26.0 đang cài; (4) profile/joblib/p95 CLEAN v10-224-exif; (5) PostgreSQL schema và truy vấn read-only; (6) báo cáo migration và các thí nghiệm cũ với điều kiện ghi riêng. Không dùng công thức Internet để thay thế implementation thực tế.
