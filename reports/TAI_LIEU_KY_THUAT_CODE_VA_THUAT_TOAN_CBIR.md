# Tài liệu Kỹ thuật: Giải thích Mã nguồn & Thuật toán Hệ thống Tìm kiếm Ảnh Chim (Bird CBIR)

Tài liệu đối chiếu trực tiếp mã nguồn tại `D:\PROJECT\BIRD_CBIR_CLEAN`, bao gồm phần mở rộng hiển thị độ tương đồng của từng đặc trưng.

Cấu hình được đọc tại thời điểm đối chiếu:

- Phiên bản đặc trưng: `v11-224-exif-7f`.
- Ảnh sau tiền xử lý: `224×224`.
- Bảy bộ đặc trưng, tổng cộng **3.537 chiều**.
- Ba vector lưu trữ: Color `504D`, Texture `46D`, Shape `2987D`.
- Không sử dụng LBP, Shape Scalar, PCA, SVM hoặc predicted-species filtering trong pipeline runtime hiện tại.

Các ký hiệu toán học trong tài liệu dùng để diễn giải thuật toán. Khi phép tính được thư viện thực hiện bên trong, bảng ánh xạ ghi rõ điều đó, không coi ký hiệu toán học là một biến Python có sẵn.

**Nguyên tắc đối chiếu:** mã nguồn thực tế là căn cứ xác định hệ thống đang làm gì. Các sai khác với đặc tả tham chiếu được trình bày tại Phần 6; tài liệu không tự sửa code để khớp đặc tả.

---

## 1. Kiến trúc tổng thể & Luồng hoạt động của mã nguồn

### 1.1. Mục tiêu hệ thống

Hệ thống thực hiện Content-Based Image Retrieval — tìm kiếm ảnh dựa trên nội dung.

Đầu vào là ảnh một con chim. Đầu ra là danh sách Top-K ảnh trong gallery, xếp giảm dần theo điểm tương đồng được tính từ:

1. Màu sắc.
2. Kết cấu.
3. Hình dạng và cấu trúc gradient.

Hệ thống không yêu cầu ảnh kết quả phải cùng loài với ảnh truy vấn. Nhãn `species` được dùng làm metadata và hiển thị, không tham gia công thức tính khoảng cách.

YOLO được sử dụng để phân đoạn đối tượng thuộc lớp `"bird"`, không phải để dự đoán tên loài chim cụ thể.

### 1.2. Sơ đồ khối hai luồng chính

```mermaid
flowchart TD
    subgraph OFF["Offline — khởi tạo gallery"]
        A["Thư mục ảnh"] --> B["collect_images / load_image"]
        B --> C["EXIF → YOLO hoặc mask có sẵn"]
        C --> D["Clean mask → validate_mask"]
        D --> E["Crop bbox có đệm → resize/pad 224×224"]
        E --> F["Trích xuất 7 descriptor"]
        F --> G["Fit StandardScaler: GLCM, Gabor, Hu"]
        G --> H["Transform vector gallery"]
        H --> I["Fit p5/p95 của 3 khoảng cách nhóm"]
        H --> J["PostgreSQL: metadata + REAL[]"]
        E --> K["PNG đã xử lý trên filesystem"]
        G --> L["Các file scaler .joblib"]
        I --> M["distance_stats.json"]
    end

    subgraph ON["Online — truy vấn ảnh"]
        N["Upload ảnh"] --> O["Kiểm tra upload → decode EXIF"]
        O --> P["YOLO → clean mask → kiểm tra mask"]
        P --> Q["Crop → resize/pad 224×224"]
        Q --> R["Trích xuất cùng 7 descriptor"]
        R --> S["Transform bằng scaler đã lưu"]
        J --> T["Nạp gallery đúng FEATURE_VERSION"]
        S --> U["Tính khoảng cách đến mọi candidate"]
        T --> U
        M --> V["Chuẩn hóa khoảng cách nhóm bằng p95"]
        U --> V
        V --> W["Fusion theo trọng số và chất lượng mask"]
        W --> X["Sort giảm dần → Top-K"]
        X --> Y["Giải thích điểm riêng của 7 descriptor"]
        Y --> Z["JSON API hoặc trang HTML"]
    end
```

Đối với **append vào gallery đã tồn tại**, luồng không fit lại scaler hoặc p95. Các ảnh mới được transform bằng artifacts đang chạy rồi thêm vào DB sau bước kiểm chứng.

Đối với **restore snapshot**, hệ thống khôi phục vector đã chuẩn hóa và đường dẫn ảnh tương ứng; không chạy lại YOLO, không trích xuất lại descriptor.

### 1.3. Các lớp dữ liệu truyền giữa module

| Cấu trúc | File khai báo | Nội dung chính |
|---|---|---|
| `MaskQuality` | `app/preprocessing/core.py` | `valid`, `object_ratio`, `num_components`, `touches_border`, `quality_score` |
| `ProcessedBird` | `app/preprocessing/core.py` | Ảnh nguồn, ảnh chuẩn hóa, mask, chất lượng mask, ảnh crop và mask crop |
| `FeatureBundle` | `app/features/extractor.py` | Ba mảng NumPy: `color`, `texture`, `shape` |
| `ExtractedBird` | `app/pipeline.py` | `processed: ProcessedBird` và `features: FeatureBundle` |
| `DescriptorDistances` | `app/retrieval/similarity.py` | Bảy khoảng cách descriptor chưa nhân trọng số |
| `GroupDistances` | `app/retrieval/similarity.py` | Ba khoảng cách nhóm: Color, Texture, Shape |
| `DistanceRange` | `app/retrieval/similarity.py` | `p5`, `p95` của một nhóm |
| `DistanceScaling` | `app/retrieval/similarity.py` | Ba `DistanceRange` tương ứng ba nhóm |
| `RankedFeature` | `app/pipeline.py` | Vị trí candidate và bốn điểm: Overall/Color/Texture/Shape |
| `SearchResult` | `app/schemas/search.py` | Metadata, URL ảnh, điểm tương đồng và chi tiết từng descriptor |
| `SearchResponse` | `app/schemas/search.py` | URL ảnh truy vấn, mask quality, danh sách kết quả và thông tin giải thích |

`FeatureBundle` không tự cho biết vector đang ở trạng thái raw hay đã chuẩn hóa. Trạng thái đó phụ thuộc vào vị trí của nó trong pipeline.

Ví dụ:

- `pipeline.process(...).features`: descriptor vừa trích xuất.
- `pipeline.normalize(...)`: descriptor đã áp dụng scaler.
- Vector đọc từ DB: được kỳ vọng đã chuẩn hóa bằng scaler tương ứng.

### 1.4. Bảng vai trò các file/module

| File/module | Vai trò | Input | Output |
|---|---|---|---|
| `app/__main__.py` | Điểm vào `python -m app` | Tham số dòng lệnh | Gọi `cli.main()` |
| `app/cli.py` | Điều phối preprocess/index/commit/restore/search/check/serve | CLI arguments | File, DB records, JSON hoặc web server |
| `app/config.py` | Đọc cấu hình, kiểm tra trọng số, phân giải đường dẫn | `.env`, environment, giá trị mặc định | `Settings` |
| `app/pipeline.py` | Pipeline dùng chung giữa indexing và query | Ảnh, descriptor, gallery | `ExtractedBird`, vector chuẩn hóa, Top-K |
| `app/preprocessing/core.py` | Decode, YOLO, mask, crop, resize/pad, lưu ảnh | Bytes hoặc NumPy image | `ProcessedBird`, PNG |
| `app/preprocessing/orientation.py` | Lật ngang khi có yêu cầu rõ ràng | Ảnh, mask, `flip_horizontal` | Ảnh và mask cùng hướng |
| `app/preprocessing/visualization.py` | Xuất ảnh debug trung gian | `ProcessedBird` | Ảnh nguồn, mask, crop, grid, vùng màu |
| `app/features/color.py` | Global HSV và Spatial HSV | BGR image, mask | `504D` |
| `app/features/texture.py` | Mask-aware GLCM | BGR image, mask | `10D` |
| `app/features/gabor.py` | Gabor đa tỉ lệ, đa hướng | BGR image, mask | `36D` |
| `app/features/shape.py` | BBox Silhouette Grid | Mask | `64D` |
| `app/features/hu.py` | Hu Moments signed-log | Mask | `7D` |
| `app/features/hog.py` | HOG nhiều block cục bộ | BGR image, mask | `2916D` |
| `app/features/extractor.py` | Ghép và kiểm tra ba vector | Ảnh, mask | `FeatureBundle` |
| `app/features/normalization.py` | Fit/load/transform ba scaler | Raw bundles hoặc scaler files | Bundle chuẩn hóa |
| `app/datasets/rebuild.py` | Khởi tạo bộ vector và fit artifacts | Thư mục ảnh | PNG, vectors, scalers, p95, DB |
| `app/datasets/incremental.py` | Chuẩn bị và commit ảnh bổ sung | Gallery hiện có và ảnh mới | Batch được kiểm chứng, các bản ghi mới |
| `app/datasets/snapshot.py` | Kiểm tra và restore snapshot | Snapshot, PNG, artifacts | Gallery trong DB rỗng |
| `app/database.py` | Engine, session, tạo DB/bảng khi được gọi | `DATABASE_URL` | Kết nối và SQLAlchemy sessions |
| `app/models/image.py` | Mô hình bảng `images` | Metadata ảnh | ORM record |
| `app/models/feature.py` | Mô hình bảng `image_features` | Ba vector và version | ORM feature record |
| `app/retrieval/similarity.py` | Khoảng cách, p95, trọng số, fusion | Hai bundles và artifacts | Khoảng cách và similarity |
| `app/retrieval/search.py` | Dịch vụ truy vấn cho web/API | Session, bytes ảnh, Top-K | `SearchResponse` |
| `app/retrieval/explanation.py` | Điểm giải thích của bảy descriptor | Query, candidate, gallery | `FeatureComparison` |
| `app/schemas/search.py` | Schema kiểm tra response | Dữ liệu kết quả | Pydantic models |
| `app/schemas/image.py` | Định nghĩa `ImageResponse` | Metadata ảnh | Schema ảnh; chưa được route hiện tại sử dụng làm response model |
| `app/routes/web.py` | Trang chủ và trang kết quả | HTTP request/form | HTML Jinja2 |
| `app/routes/api.py` | Search JSON, ảnh, health, stats | HTTP request | JSON hoặc file ảnh |
| `app/main.py` | Tạo FastAPI app, mount static/query files | Cấu hình và routers | ASGI application |
| `app/templates/index.html` | Form tải ảnh | Settings, thống kê, lỗi | Trang chủ |
| `app/templates/results.html` | Hiển thị kết quả và các mức điểm | `SearchResponse` | Trang kết quả |
| `app/static/js/app.js` | Preview ảnh trước khi gửi | File người dùng chọn | Ảnh preview trong trình duyệt |
| `app/static/css/style.css` | Bố cục và responsive UI | HTML classes | Giao diện hiển thị |

Các file `__init__.py` chủ yếu đánh dấu package hoặc xuất lại tên lớp; không chứa thuật toán trích xuất riêng.

---

## 2. Phân tích chi tiết từng giai đoạn: Code ↔ Thuật toán

### 2.1. Tiền xử lý ảnh và mặt nạ

#### 2.1.1. Mã nguồn thực hiện gì?

Các hàm chính nằm trong `app/preprocessing/core.py`.

**Bước 1 — Đọc và giải mã ảnh**

Hai đường vào dùng cùng bộ giải mã:

- Upload: `decode_image(data)`.
- Đường dẫn filesystem: `load_image(path)`.

Cả hai gọi `_decode_oriented(data)`.

Ảnh được giải mã bằng:

```python
cv2.imdecode(..., cv2.IMREAD_UNCHANGED)
```

Mảng có thể có dạng:

- Grayscale: `(H, W)`.
- BGR: `(H, W, 3)`.
- BGRA: `(H, W, 4)`.

`_to_uint8()` chuyển dữ liệu về `uint8`, xử lý NaN/Inf và giới hạn giá trị trong `[0,255]`. Với dữ liệu không phải `uint8` có giá trị lớn nhất không vượt 1, code nhân 255 trước khi chuyển kiểu.

Đây không phải một phép min–max normalization tổng quát.

**Bước 2 — Xử lý EXIF**

Pillow đọc EXIF tag `274`. `_decode_oriented()` áp dụng phép transpose/rotate/flip tương ứng cho orientation 2–8.

Đối với TIFF, code coi decoder OpenCV đã xử lý orientation và không áp dụng lần thứ hai.

Cần phân biệt:

- EXIF correction: đưa ảnh về hướng hiển thị được metadata quy định.
- Manual horizontal flip: thao tác riêng do người dùng yêu cầu.
- Tự suy đoán đầu chim: không có trong code.

**Bước 3 — Chọn nguồn mask**

`preprocess_array()` gọi `bgr_and_alpha()` để lấy:

- `bgr`: `(H,W,3)`.
- `alpha`: `(H,W)` nếu có.

Nếu `already_preprocessed=False`, hệ thống gọi YOLO.

Nếu `already_preprocessed=True`:

- Có alpha: `mask = alpha > 0`.
- Không có alpha: dùng `infer_foreground_mask()` để phân biệt foreground với nền gần đồng nhất dựa trên màu ở các góc ảnh.

Nhánh suy mask từ màu góc chỉ dành cho ảnh được khai báo đã tiền xử lý; không thay thế YOLO cho upload thông thường.

**Bước 4 — YOLO segmentation**

`YoloBirdSegmenter.segment()` gọi:

```python
self._load().predict(
    source=image_bgr,
    conf=0.001,
    retina_masks=True,
    verbose=False,
)[0]
```

Code:

1. Đọc class, confidence và mask của từng instance.
2. Chỉ giữ class có tên `"bird"`.
3. Loại instance có confidence nhỏ hơn `YOLO_CONFIDENCE`, hiện là `0.05`.
4. Resize mask về `(H,W)` nếu cần.
5. Nhị phân hóa bằng `mask > 0.5`.
6. Chọn instance có điểm `confidence * sqrt(area_ratio)` lớn nhất.

Model được tải lười và tái sử dụng. `threading.Lock` bảo vệ phần gọi predictor dùng chung.

**Bước 5 — Làm sạch, kiểm tra và tính chất lượng mask**

`normalize_bird()` gọi:

```text
clean_mask → validate_mask → mask_bbox → _padded_bbox
```

`clean_mask()` sử dụng Opening rồi Closing với kernel ellipse `3×3`, mỗi phép một lần theo cấu hình hiện tại.

`validate_mask()` tính chất lượng trên mask đã làm sạch, trước khi crop và resize.

**Bước 6 — Crop và chuẩn hóa kích thước**

Ảnh và mask được crop theo bbox đã thêm đệm. Sau đó:

- Ảnh crop được resize giữ tỉ lệ.
- Mask resize bằng nearest-neighbor.
- Cả hai đặt giữa canvas `224×224`.
- Pixel ngoài mask trong ảnh BGR được gán 0.
- Nếu có yêu cầu manual flip, cả ảnh lẫn mask được lật cùng nhau.

Đầu ra:

| Thành phần | Shape | Kiểu dữ liệu |
|---|---|---|
| `ProcessedBird.image` | `(224,224,3)` | `uint8`, BGR |
| `ProcessedBird.mask` | `(224,224)` | `bool` |
| `cropped_image` | `(h_c,w_c,3)` | `uint8` |
| `cropped_mask` | `(h_c,w_c)` | `bool` |
| `quality` | Dataclass | Các đại lượng chất lượng |

Khi ghi PNG, `rgba_image()` tạo mảng BGRA `(224,224,4)` theo quy ước OpenCV. Tệp PNG kết quả có alpha thể hiện vùng foreground.

#### 2.1.2. Thuật toán & Cơ sở toán học

**a. Chọn instance YOLO**

Với instance $j$:

- Confidence: $c_j$.
- Mask nhị phân: $M_j$.
- Diện tích foreground: $A_j$.
- Diện tích ảnh nguồn: $HW$.

Code thực tế sử dụng:

$$
r_j=\frac{A_j}{HW},
$$

$$
s_j=c_j\sqrt{\max(r_j,10^{-8})},
$$

$$
j^*=\arg\max_{j:\,\operatorname{class}(j)=\text{bird},\,c_j\ge0.05}s_j.
$$

Đây là công thức đang chạy, khác với công thức nhân trực tiếp $c_jr_j$ trong đặc tả tham chiếu.

**b. Làm sạch mask**

Với phần tử cấu trúc $B$:

$$
M_{\mathrm{open}}=M\circ B,
$$

$$
M_{\mathrm{clean}}=M_{\mathrm{open}}\bullet B.
$$

Trong đó $\circ$ là Opening, $\bullet$ là Closing.

**c. Điều kiện hợp lệ**

Đặt:

$$
A=\sum_{x,y}M_{\mathrm{clean}}(x,y),
\qquad
\rho=\frac{A}{HW}.
$$

Với bbox có chiều rộng $w_b$, chiều cao $h_b$:

$$
b=\min(w_b,h_b).
$$

Mask hợp lệ khi:

$$
A>0,\qquad \rho\ge0.01,\qquad b\ge8.
$$

Code không bắt buộc mask chỉ có đúng một thành phần liên thông.

Một thành phần được tính là đáng kể nếu diện tích của nó đạt:

$$
A_k\ge \max(4,\lfloor0.001A\rfloor).
$$

Đây là ngưỡng **diện tích thành phần**, không phải ngưỡng yêu cầu đối với số lượng thành phần.

**d. Điểm chất lượng mask**

Với cấu hình hiện tại:

$$
q_A=\min\left(1,\frac{\rho}{0.02}\right),
$$

$$
q_B=\min\left(1,\frac{b}{16}\right).
$$

Gọi $n$ là số thành phần liên thông đáng kể:

$$
q_C=
\begin{cases}
1,&n=1,\\
\max\left(0.25,\dfrac{1}{\max(1,n)}\right),&n\ne1.
\end{cases}
$$

Code đo mức foreground phủ trên từng cạnh ảnh:

$$
e=
\max\left(
\operatorname{mean}(M_{0,:}),
\operatorname{mean}(M_{H-1,:}),
\operatorname{mean}(M_{:,0}),
\operatorname{mean}(M_{:,W-1})
\right).
$$

Sau đó:

$$
q_E=
\begin{cases}
0.65,&e>0.35,\\
1,&e\le0.35.
\end{cases}
$$

Điểm:

$$
q=
\operatorname{clip}
\left(
0.45q_A+0.25q_B+0.20q_C+0.10q_E,\ 0,\ 1
\right).
$$

Nếu mask không hợp lệ, `quality_score` được trả về bằng 0 và pipeline tiền xử lý từ chối ảnh.

$q$ là chỉ số heuristic về mask, không phải IoU đo với ground truth, không phải confidence của YOLO và không phải xác suất phân đoạn đúng.

**e. Crop, padding và resize**

Với bbox half-open $(x_1,y_1,x_2,y_2)$:

$$
p_x=\lceil0.10(x_2-x_1)\rceil,
\qquad
p_y=\lceil0.10(y_2-y_1)\rceil.
$$

Đệm được thêm vào mỗi phía rồi giới hạn trong biên ảnh.

Với kích thước crop $(h_c,w_c)$ và $T=224$:

$$
s=\min\left(\frac{T}{w_c},\frac{T}{h_c}\right).
$$

$$
w'=\operatorname{round}(sw_c),
\qquad
h'=\operatorname{round}(sh_c).
$$

Code còn giới hạn $w',h'$ vào `[1,T]`.

Vị trí đặt ảnh:

$$
o_x=\left\lfloor\frac{T-w'}{2}\right\rfloor,
\qquad
o_y=\left\lfloor\frac{T-h'}{2}\right\rfloor.
$$

#### 2.1.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng/bước | Code thực tế | Thư viện |
|---|---|---|
| EXIF orientation | `_decode_oriented()`, `orientation`, tag `274` | Pillow, OpenCV |
| Chuẩn hóa kiểu ảnh | `_to_uint8()` | NumPy |
| Tách alpha | `bgr_and_alpha()` | NumPy, OpenCV |
| YOLO inference | `YoloBirdSegmenter.segment()`, `.predict()` | Ultralytics |
| $c_j$ | `confidence` | Tensor → CPU → NumPy |
| $M_j$ | `binary = mask > 0.5` | NumPy |
| $r_j$ | `area_ratio = float(binary.mean())` | NumPy |
| $s_j$ | `confidence * np.sqrt(max(area_ratio, 1e-8))` | NumPy |
| Chọn $j^*$ | `max(candidates, key=lambda item: item[0])` | Python |
| Opening/Closing | `clean_mask()` | `cv2.morphologyEx` |
| Kernel ellipse | `cv2.getStructuringElement(cv2.MORPH_ELLIPSE, ...)` | OpenCV |
| $\rho$ | `object_ratio` | NumPy/Python |
| Thành phần liên thông | `component_stats`, `num_components` | `cv2.connectedComponentsWithStats` |
| $q_A,q_B,q_C,q_E$ | `area_score`, `bbox_score`, `component_score`, `border_score` | Python/NumPy |
| $q$ | `quality_score` | `np.clip` |
| Bbox half-open | `mask_bbox()` | `np.nonzero` |
| Padding | `_padded_bbox()` | `np.ceil` |
| Resize giữ tỉ lệ | `normalize_bird()`, `scale`, `new_width`, `new_height` | `cv2.resize` |
| Nội suy ảnh | `INTER_AREA` khi thu nhỏ, `INTER_CUBIC` khi phóng | OpenCV |
| Nội suy mask | `INTER_NEAREST` | OpenCV |
| Lật thủ công | `normalize_orientation()` | `cv2.flip` |

#### 2.1.4. Tại sao lại cài đặt như vậy?

- Áp dụng EXIF một lần giúp gallery và query không lệch hướng do cách đọc ảnh.
- Không đoán đầu/đuôi từ silhouette vì hình thể đơn thuần không đủ tin cậy.
- Mask làm giảm ảnh hưởng của nền trong các descriptor.
- Opening/Closing xử lý một phần nhiễu nhỏ và khe hở; không bảo đảm mask hoàn hảo.
- Crop và giữ tỉ lệ hạn chế biến dạng hình thể do kéo ảnh trực tiếp thành hình vuông.
- Mask resize bằng nearest-neighbor để không tạo mức alpha trung gian.
- $q$ cho phép giảm ảnh hưởng nhóm Shape khi mask query có chất lượng thấp.
- Dùng căn bậc hai của diện tích trong điểm chọn instance vẫn ưu tiên chim lớn hơn nhưng làm ảnh hưởng của diện tích nhẹ hơn phép nhân trực tiếp.

---

### 2.2. Global HSV — 288 chiều

#### 2.2.1. Mã nguồn thực hiện gì?

`extract_color_features()` trong `app/features/color.py`:

1. Kiểm tra image và mask cùng kích thước, mask không rỗng.
2. Chuyển BGR sang HSV.
3. Gọi `_joint_hsv_histogram(hsv, binary, JOINT_BINS)`.
4. Chỉ lấy pixel nằm trong mask.
5. Tính histogram HSV ba chiều có trọng số theo saturation.
6. Làm trơn tuần hoàn theo trục Hue.
7. Flatten và chuẩn hóa tổng bằng 1.

Các shape:

```text
BGR image                 (224,224,3)
HSV image                 (224,224,3)
pixels trong mask         (A,3)
histogram                 (18,4,4)
Global HSV flattened      (288,)
```

#### 2.2.2. Thuật toán & Cơ sở toán học

OpenCV HSV trên ảnh `uint8` có:

- Hue: 0–179.
- Saturation: 0–255.
- Value: 0–255.

`np.histogramdd()` sử dụng miền:

```python
range=((0,180),(0,256),(0,256))
```

Số bins:

$$
B_H=18,\quad B_S=4,\quad B_V=4.
$$

Tổng số chiều:

$$
D_{\mathrm{Global}}=18\cdot4\cdot4=288.
$$

Trọng số pixel:

$$
w(p)=0.10+0.90\frac{S(p)}{255}.
$$

Histogram có trọng số:

$$
C_{h,s,v}
=
\sum_{p:M(p)=1}
w(p)\,
\mathbf{1}
\left[
\operatorname{bin}(H(p),S(p),V(p))=(h,s,v)
\right].
$$

Làm trơn Hue tuần hoàn:

$$
\widetilde C_{h,s,v}
=
0.50C_{h,s,v}
+
0.25C_{(h-1)\bmod18,s,v}
+
0.25C_{(h+1)\bmod18,s,v}.
$$

Chuẩn hóa L1:

$$
f_{h,s,v}
=
\frac{\widetilde C_{h,s,v}}
{\sum_{h,s,v}\widetilde C_{h,s,v}}
$$

khi tổng dương.

Code không cộng epsilon trong bước chia histogram này; nó kiểm tra `total > 0` trước khi chia.

Thứ tự flatten:

$$
k=(h\cdot4+s)\cdot4+v.
$$

#### 2.2.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| HSV image | `hsv` | `cv2.cvtColor(..., cv2.COLOR_BGR2HSV)` |
| Pixel thuộc chim | `pixels = hsv[mask.astype(bool)]` | NumPy |
| $B_H,B_S,B_V$ | `JOINT_BINS = (18,4,4)` | Python |
| $w(p)$ | `saturation_weights` | NumPy |
| $C$ | `histogram` trước làm trơn | `np.histogramdd` |
| Hai Hue lân cận | `np.roll(histogram, 1/-1, axis=0)` | NumPy |
| $\widetilde C$ | `histogram` sau tổng ba thành phần | NumPy |
| Tổng L1 | `total = float(histogram.sum())` | NumPy |
| Vector 288D | `global_histogram` | `ravel()` |

#### 2.2.4. Tại sao lại cài đặt như vậy?

- Histogram trên mask tránh đếm màu nền.
- Hue của pixel gần xám kém ổn định; trọng số saturation giảm ảnh hưởng của Hue đó nhưng không loại hoàn toàn pixel đen/trắng/xám.
- Làm trơn vòng Hue xử lý tính tuần hoàn của màu đỏ ở hai đầu miền Hue.
- L1 chuyển số đếm thành phân bố tương đối, giảm phụ thuộc số pixel chim.
- Bộ này mô tả lượng màu toàn chim, nhưng không giữ vị trí của màu.

Các hệ số `0.10/0.90` và `0.50/0.25/0.25` là tham số trích xuất đang viết trực tiếp trong code; chúng không phải các trọng số fusion nhóm trong `.env`.

---

### 2.3. Spatial HSV — 216 chiều

#### 2.3.1. Mã nguồn thực hiện gì?

Trong `extract_color_features()`:

1. Lấy bbox chặt của mask.
2. Tạo bốn ranh giới bằng `np.linspace(x1,x2,4,dtype=int)`.
3. Chia bbox thành ba dải dọc trái–giữa–phải.
4. Mỗi dải chỉ giữ pixel thuộc mask.
5. Tính histogram `12×3×2` bằng cùng `_joint_hsv_histogram()`.
6. Vùng có dưới 8 pixel foreground trả vector 0.
7. Ghép ba vector 72D.

```text
Mỗi region_mask            (224,224)
Mỗi histogram              (12,3,2)
Mỗi vector vùng            (72,)
Ba vùng ghép lại           (216,)
Global + Spatial           (504,)
```

Ba vùng là vùng tọa độ, không phải các bộ phận đầu/thân/đuôi được detector xác định.

#### 2.3.2. Thuật toán & Cơ sở toán học

Gọi $\Omega_r$ là tập pixel foreground trong dải $r$, với $r\in\{0,1,2\}$.

$$
C_{r,h,s,v}
=
\sum_{p\in\Omega_r}
w(p)\,
\mathbf{1}[\operatorname{bin}(p)=(h,s,v)].
$$

Làm trơn vòng Hue:

$$
\widetilde C_{r,h,s,v}
=
0.50C_{r,h,s,v}
+
0.25C_{r,(h-1)\bmod12,s,v}
+
0.25C_{r,(h+1)\bmod12,s,v}.
$$

Mỗi vùng đủ pixel được chuẩn hóa L1 riêng:

$$
f^{(r)}
=
\frac{\operatorname{vec}(\widetilde C_r)}
{\sum\widetilde C_r}.
$$

Nếu $\lvert\Omega_r\rvert<8$:

$$
f^{(r)}=\mathbf{0}_{72}.
$$

Vector:

$$
f_{\mathrm{Spatial}}
=
[f^{(0)},f^{(1)},f^{(2)}].
$$

Số chiều:

$$
D_{\mathrm{Spatial}}
=
3\cdot12\cdot3\cdot2
=
216.
$$

Tổng các phần tử của cả vector Spatial không được chuẩn hóa về 1. Nếu cả ba vùng hợp lệ, tổng bằng khoảng 3.

#### 2.3.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Bbox foreground | `bbox`, `x1,y1,x2,y2` | `mask_bbox()` |
| Ranh giới vùng | `boundaries` | `np.linspace` |
| $\Omega_r$ | `region_mask` | NumPy slicing |
| Số vùng | `SPATIAL_REGIONS = 3` | Python |
| Bins mỗi vùng | `SPATIAL_BINS = (12,3,2)` | Python |
| Điều kiện đủ pixel | `minimum_pixels=8` | `_joint_hsv_histogram()` |
| Histogram mỗi vùng | `regions[index]` | NumPy |
| Ghép Global và Spatial | `np.concatenate((global_histogram,*regions))` | NumPy |

#### 2.3.4. Tại sao lại cài đặt như vậy?

- Spatial HSV bổ sung thông tin màu xuất hiện ở khu vực nào.
- Chia theo bbox giảm ảnh hưởng của phần padding ngoài chim.
- L1 riêng từng vùng tránh để vùng có diện tích lớn hoàn toàn áp đảo vùng nhỏ.
- Ngưỡng 8 pixel tránh suy luận histogram từ một vùng quá ít dữ liệu.
- Bộ này nhạy với hướng ảnh và tư thế: vùng trái chỉ tương ứng đầu chim khi dữ liệu thực sự có hướng đầu trái.

---

### 2.4. GLCM — 10 chiều

#### 2.4.1. Mã nguồn thực hiện gì?

`extract_texture_features()` trong `app/features/texture.py`:

1. Chuyển ảnh BGR sang grayscale.
2. Lượng tử hóa về 32 mức.
3. Xây dựng bốn ma trận GLCM theo bốn offset.
4. Chỉ đếm cặp mà cả hai pixel thuộc mask.
5. Đối xứng hóa và chuẩn hóa mỗi ma trận.
6. Tính năm thống kê mỗi hướng.
7. Lấy mean/std qua bốn hướng.

```text
Ảnh BGR                     (224,224,3)
gray                        (224,224)
quantized                   (224,224), giá trị 0–31
Mỗi GLCM                    (32,32)
per_angle                   (4,5)
column_stack(mean,std)      (5,2)
vector cuối                 (10,)
```

GLCM được tự xây dựng bằng NumPy, không gọi `skimage.feature.graycomatrix()`.

#### 2.4.2. Thuật toán & Cơ sở toán học

**a. Lượng tử hóa**

$$
Q(p)
=
\min\left(
\left\lfloor\frac{32I_{\mathrm{gray}}(p)}{256}\right\rfloor,
31
\right).
$$

Code chuyển sang `uint16` trước phép nhân để tránh tràn `uint8`.

**b. Các độ dời**

Các offset dùng thứ tự $(\Delta y,\Delta x)$:

$$
\Delta\in
\{(0,1),(-1,1),(-1,0),(-1,-1)\}.
$$

Với một offset, đếm:

$$
N_\Delta(i,j)
=
\sum_p
\mathbf{1}
[
Q(p)=i,\ Q(p+\Delta)=j,\
M(p)=1,\ M(p+\Delta)=1
].
$$

Đối xứng hóa và chuẩn hóa:

$$
P_\Delta(i,j)
=
\frac{N_\Delta(i,j)+N_\Delta(j,i)}
{\sum_{u,v}[N_\Delta(u,v)+N_\Delta(v,u)]}.
$$

Nếu không có cặp hợp lệ, ma trận là 0.

**c. Năm thống kê**

Contrast:

$$
\operatorname{Contrast}
=
\sum_{i,j}(i-j)^2P(i,j).
$$

Energy:

$$
\operatorname{Energy}
=
\sqrt{\sum_{i,j}P(i,j)^2}.
$$

Đây là căn bậc hai của ASM, không phải ASM.

Homogeneity:

$$
\operatorname{Homogeneity}
=
\sum_{i,j}\frac{P(i,j)}{1+(i-j)^2}.
$$

Các marginal:

$$
p_i=\sum_jP(i,j),
\qquad
p_j=\sum_iP(i,j).
$$

Mean và độ lệch chuẩn marginal:

$$
\mu_i=\sum_i i\,p_i,
\qquad
\sigma_i=\sqrt{\sum_i(i-\mu_i)^2p_i},
$$

và tương tự với $j$.

Correlation:

$$
\operatorname{Correlation}
=
\frac{
\sum_{i,j}(i-\mu_i)(j-\mu_j)P(i,j)
}{
\sigma_i\sigma_j
}
$$

khi $\sigma_i\sigma_j>10^{-12}$.

Nếu mẫu số không vượt ngưỡng, code trả correlation bằng 1. Nếu toàn bộ ma trận bằng 0, cả năm thống kê được trả bằng 0 ngay từ đầu.

Entropy:

$$
\operatorname{Entropy}
=
-\sum_{P(i,j)>0}
P(i,j)\log_2(P(i,j)+10^{-12}).
$$

**d. Pooling qua hướng**

Với thống kê $t$, lấy bốn giá trị $t_1,\ldots,t_4$:

$$
\bar t=\frac14\sum_{a=1}^4t_a,
$$

$$
\sigma_t
=
\sqrt{\frac14\sum_{a=1}^4(t_a-\bar t)^2}.
$$

`np.std()` sử dụng `ddof=0`.

Thứ tự vector:

```text
Contrast mean, Contrast std,
Energy mean, Energy std,
Homogeneity mean, Homogeneity std,
Correlation mean, Correlation std,
Entropy mean, Entropy std
```

#### 2.4.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Grayscale | `gray` | `cv2.cvtColor(..., COLOR_BGR2GRAY)` |
| $Q$ | `quantized` | NumPy |
| 32 mức xám | `GRAY_LEVELS = 32` | Python |
| Các offset | `offsets` | Python tuple |
| Cặp cùng thuộc chim | `valid` trong `_masked_glcm()` | Boolean NumPy |
| $N_\Delta$ và đối xứng | Hai lệnh `np.add.at()` | NumPy |
| $P_\Delta$ | `matrix` sau chia `total` | NumPy |
| Năm thống kê | `_glcm_properties()` | NumPy |
| Ma trận thống kê bốn hướng | `per_angle` | NumPy |
| Mean/std | `per_angle.mean(axis=0)`, `.std(axis=0)` | NumPy |
| Ghép mean/std xen kẽ | `np.column_stack(...).ravel()` | NumPy |

#### 2.4.4. Tại sao lại cài đặt như vậy?

- Chỉ xét cặp foreground tránh để nền và biên nền thống trị đồng xuất hiện.
- 32 mức làm ma trận ít thưa và nhỏ hơn ma trận 256 mức.
- Đối xứng hóa giảm phụ thuộc thứ tự hai pixel trong cặp.
- Mean/std qua hướng mô tả mức kết cấu trung bình và mức biến thiên giữa hướng.
- Việc pooling làm mất một phần thông tin hướng cụ thể; GLCM hiện tại không giữ riêng 20 giá trị của bốn hướng.
- GLCM mô tả quan hệ sáng tối, không nhận biết một đường vân cụ thể thuộc vùng cánh hay vùng ngực.

---

### 2.5. Gabor đa tỉ lệ, đa hướng — 36 chiều

#### 2.5.1. Mã nguồn thực hiện gì?

`extract_gabor_features()` trong `app/features/gabor.py`:

1. Chuyển sang grayscale `float32`, chia 255.
2. Tính mean mức xám foreground.
3. Điền nền bằng foreground mean.
4. Resize ảnh xuống `128×128`.
5. Resize mask bằng nearest-neighbor.
6. Áp dụng 18 kernel Gabor.
7. Co mask theo từng wavelength để chọn vùng thống kê.
8. Tính mean/std của trị tuyệt đối đáp ứng.
9. Ghép thành 36 giá trị.

```text
gray                        (224,224), float32
resized                     (128,128)
resized_mask                (128,128)
Mỗi response                (128,128)
values trong mask hợp lệ    (A_valid,)
statistics                  36 số
```

Nếu mask sau erosion rỗng, code dùng lại mask resize chưa co.

#### 2.5.2. Thuật toán & Cơ sở toán học

**a. Bộ tham số**

$$
\lambda\in\{4,8,16\},
$$

$$
\theta_k=k\frac{\pi}{6},
\qquad k=0,\ldots,5.
$$

$$
\sigma=0.56\lambda,\qquad
\gamma=0.5,\qquad
\psi=0.
$$

Có:

$$
3\text{ tỉ lệ}\times6\text{ hướng}=18\text{ bộ lọc}.
$$

**b. Kernel Gabor thực**

Với hệ tọa độ quay:

$$
x'=x\cos\theta+y\sin\theta,
$$

$$
y'=-x\sin\theta+y\cos\theta,
$$

kernel cơ sở:

$$
g(x,y)
=
\exp\left(
-\frac{x'^2+\gamma^2y'^2}{2\sigma^2}
\right)
\cos\left(
\frac{2\pi x'}{\lambda}+\psi
\right).
$$

Code dùng `cv2.getGaborKernel()` để tạo kernel.

Kích thước được lấy từ $\lceil6\sigma\rceil$, rồi tăng thêm 1 nếu chẵn. Ba kích thước hiện tại là:

- $\lambda=4$: `15×15`.
- $\lambda=8$: `27×27`.
- $\lambda=16$: `55×55`.

Sau đó:

$$
g_0=g-\operatorname{mean}(g),
$$

$$
K=
\frac{g_0}{
\sqrt{\sum g_0^2}+10^{-8}
}.
$$

**c. Xử lý nền**

Đặt $\mu_F$ là mean mức xám trong foreground:

$$
I_F(p)=
\begin{cases}
I_{\mathrm{gray}}(p)/255,&M(p)=1,\\
\mu_F,&M(p)=0.
\end{cases}
$$

Điền nền bằng mean foreground giúp giảm cạnh tương phản giả giữa nền đen và chim.

**d. Đáp ứng và vùng thống kê**

Code sử dụng `cv2.filter2D()`, tức phép tương quan với kernel theo quy ước OpenCV, kèm `BORDER_REFLECT`.

Lấy trị tuyệt đối:

$$
R_{\lambda,\theta}
=
\left|
\operatorname{filter2D}(I_F,K_{\lambda,\theta})
\right|.
$$

Đây là trị tuyệt đối của đáp ứng **thực**, không phải biên độ của một bộ Gabor phức hai pha.

Bán kính erosion:

$$
r_\lambda
=
\max(1,\operatorname{round}(\lambda/2)).
$$

Kernel erosion ellipse có kích thước:

$$
(2r_\lambda+1)\times(2r_\lambda+1).
$$

Tương ứng ba wavelength là `5×5`, `9×9`, `17×17`.

Với vùng hợp lệ $\Omega_{\lambda}$:

$$
\mu_{\lambda,\theta}
=
\frac1{\lvert\Omega_\lambda\rvert}
\sum_{p\in\Omega_\lambda}R_{\lambda,\theta}(p),
$$

$$
\sigma_{\lambda,\theta}
=
\sqrt{
\frac1{\lvert\Omega_\lambda\rvert}
\sum_{p\in\Omega_\lambda}
(R_{\lambda,\theta}(p)-\mu_{\lambda,\theta})^2
}.
$$

Vector có:

$$
D_{\mathrm{Gabor}}=18\cdot2=36.
$$

Thứ tự: wavelength ngoài, orientation trong, rồi mean/std.

#### 2.5.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Kích thước ảnh Gabor | `GABOR_SIZE = 128` | OpenCV resize |
| $\lambda$ | `GABOR_WAVELENGTHS` | Python tuple |
| $\theta$ | `GABOR_ORIENTATIONS` | NumPy/Python |
| $\sigma$ | `sigma = 0.56 * wavelength` trong `_kernel()` | Python |
| Kernel cơ sở | `kernel` | `cv2.getGaborKernel` |
| Trừ mean, L2 kernel | `kernel -= ...`, `kernel /= ...` | NumPy |
| Các kernel đã tạo | `GABOR_KERNELS` | Python tuple |
| $\mu_F$ | `foreground_mean` | NumPy |
| Erosion | `valid`, `support`, `erosion_radius` | `cv2.erode` |
| $R_{\lambda,\theta}$ | `response` | `cv2.filter2D`, `np.abs` |
| Các đáp ứng được chọn | `values = response[valid]` | NumPy |
| Mean/std | `values.mean()`, `values.std()` | NumPy |
| Vector 36D | `statistics`, `vector` | NumPy |

#### 2.5.4. Tại sao lại cài đặt như vậy?

- Nhiều wavelength mô tả các mức độ thô–mịn khác nhau.
- Nhiều orientation mô tả đáp ứng cấu trúc theo hướng.
- Kernel trừ mean giảm đáp ứng với thành phần hằng.
- Chuẩn hóa L2 kernel giảm khác biệt biên độ đơn thuần do kích thước kernel.
- Erosion giảm ảnh hưởng vùng sát biên, nhưng không bảo đảm mọi cửa sổ lọc nằm hoàn toàn trong foreground.
- Mean/std tạo descriptor ngắn, đổi lại mất vị trí cụ thể của hoa văn.
- Bộ này mô tả kết cấu theo tần số/hướng; không phải mô hình nhận biết từng sợi lông.

---

### 2.6. BBox Silhouette Grid — 64 chiều

#### 2.6.1. Mã nguồn thực hiện gì?

Trong `app/features/shape.py`:

1. `_bbox_normalized_mask()` lấy bbox chặt của mask.
2. Crop bỏ vùng nền ngoài bbox.
3. Đệm crop vào hình vuông có cạnh bằng cạnh lớn nhất.
4. Resize hình vuông về `128×128`.
5. Chuyển kết quả về mask nhị phân.
6. `_silhouette_grid()` chia thành lưới `8×8`.
7. Tính mean mỗi ô.

```text
Mask đầu vào                (224,224)
Mask crop                   (h_b,w_b)
Canvas vuông                (L,L)
Mask chuẩn hóa              (128,128)
Mỗi ô                       (16,16)
Vector                      (64,)
```

#### 2.6.2. Thuật toán & Cơ sở toán học

Với bbox có kích thước $h_b,w_b$:

$$
L=\max(h_b,w_b).
$$

Crop được đặt giữa canvas $L\times L$ rồi resize.

Gọi mask chuẩn hóa là $\widehat M$. Giá trị ô hàng $r$, cột $c$:

$$
f_{\mathrm{Sil}}[8r+c]
=
\frac1{256}
\sum_{y=16r}^{16r+15}
\sum_{x=16c}^{16c+15}
\widehat M(y,x).
$$

Với $r,c=0,\ldots,7$:

$$
D_{\mathrm{Sil}}=8\cdot8=64.
$$

Mỗi phần tử nằm trong `[0,1]`.

Lưu ý triển khai: canvas trước resize là `uint8` 0/1. Code dùng `INTER_AREA` rồi so sánh `>=0.5` trên kết quả mà OpenCV đã biểu diễn theo kiểu dữ liệu đó; không giữ một ảnh occupancy `float32` liên tục trước ngưỡng.

#### 2.6.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Bbox mask | `mask_bbox(binary)` | NumPy |
| $L$ | `side = max(crop.shape)` | Python |
| Đệm giữa hình vuông | `canvas`, `offset_x`, `offset_y` | NumPy |
| $\widehat M$ | Kết quả `_bbox_normalized_mask()` | `cv2.resize` |
| Lưới `8×8` | `GRID_SIZE = 8` | Python |
| Mỗi ô | `rows`, `cell` | `np.array_split` |
| Occupancy | `float(np.mean(cell))` | NumPy |
| Thứ tự hàng trước, cột sau | Hai vòng lặp trong `_silhouette_grid()` | Python |

#### 2.6.4. Tại sao lại cài đặt như vậy?

- Chuẩn hóa theo bbox làm giảm ảnh hưởng của vị trí chim và lượng padding trong ảnh.
- Đệm vuông trước resize giúp giữ tỉ lệ hình thể.
- Grid giữ được vị trí tương đối của thân, đầu, chân, đuôi.
- Bộ này không trực tiếp đo diện tích chim so với ảnh nguồn ban đầu, vì ảnh đã crop và chuẩn hóa theo bbox.
- Silhouette vẫn nhạy với tư thế, đuôi vểnh, chân, cánh và lỗi segmentation; không có bất biến quay tự động.

---

### 2.7. Hu Moments — 7 chiều

#### 2.7.1. Mã nguồn thực hiện gì?

`extract_hu_moments()` trong `app/features/hu.py`:

```python
raw = cv2.HuMoments(
    cv2.moments(binary, binaryImage=True)
).ravel()
```

Sau đó:

1. Tạo vector 7D bằng 0.
2. Chỉ signed-log các giá trị có độ lớn vượt `1e-30`.
3. Xử lý NaN/Inf.
4. Trả `float32`.

```text
Mask trong pipeline         (224,224)
cv2.moments                 Dictionary các moment
cv2.HuMoments               (7,1)
raw                         (7,)
result signed-log           (7,)
```

Hàm không tự ép mọi đầu vào về `224×224`; kích thước này do pipeline tiền xử lý bảo đảm.

#### 2.7.2. Thuật toán & Cơ sở toán học

Moment:

$$
m_{pq}
=
\sum_{x,y}x^py^qM(x,y).
$$

Trọng tâm:

$$
\bar x=\frac{m_{10}}{m_{00}},
\qquad
\bar y=\frac{m_{01}}{m_{00}}.
$$

Central moment:

$$
\mu_{pq}
=
\sum_{x,y}
(x-\bar x)^p(y-\bar y)^qM(x,y).
$$

Normalized central moment:

$$
\eta_{pq}
=
\frac{\mu_{pq}}
{\mu_{00}^{\,1+(p+q)/2}}.
$$

Để viết gọn bảy công thức, đặt:

$$
a=\eta_{30}-3\eta_{12},
\qquad
b=3\eta_{21}-\eta_{03},
$$

$$
c=\eta_{30}+\eta_{12},
\qquad
d=\eta_{21}+\eta_{03}.
$$

Bảy Hu Moments:

$$
\phi_1=\eta_{20}+\eta_{02},
$$

$$
\phi_2=(\eta_{20}-\eta_{02})^2+4\eta_{11}^2,
$$

$$
\phi_3=a^2+b^2,
$$

$$
\phi_4=c^2+d^2,
$$

$$
\phi_5=ac(c^2-3d^2)+bd(3c^2-d^2),
$$

$$
\phi_6=(\eta_{20}-\eta_{02})(c^2-d^2)+4\eta_{11}cd,
$$

$$
\phi_7=bc(c^2-3d^2)-ad(3c^2-d^2).
$$

OpenCV thực hiện các phép tính này bên trong. Các biến $a,b,c,d$ chỉ là ký hiệu rút gọn của tài liệu, không phải biến được khai báo trong `hu.py`.

Signed-log đúng với code:

$$
\ell_i=
\begin{cases}
-\operatorname{sign}(\phi_i)\log_{10}\lvert\phi_i\rvert,
&\lvert\phi_i\rvert>10^{-30},\\
0,&\text{ngược lại}.
\end{cases}
$$

Đây không phải công thức cộng epsilon vào mọi giá trị trước logarithm.

#### 2.7.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| $M$ | `binary` | NumPy |
| $m_{pq},\mu_{pq},\eta_{pq}$ | Tính bên trong `cv2.moments()` | OpenCV |
| $\phi_i$ | `raw[i]` | `cv2.HuMoments` |
| Điều kiện signed-log | `nonzero = np.abs(raw) > 1e-30` | NumPy |
| Dấu $\phi_i$ | `np.sign(raw[nonzero])` | NumPy |
| $\log_{10}\lvert\phi_i\rvert$ | `np.log10(np.abs(...))` | NumPy |
| $\ell_i$ | `result[i]` | NumPy |
| StandardScaler Hu | `FeatureNormalizers.hu` ở giai đoạn sau | Scikit-learn |

#### 2.7.4. Tại sao lại cài đặt như vậy?

- Central moment giảm ảnh hưởng tịnh tiến.
- Normalized central moment giảm ảnh hưởng thay đổi kích thước.
- Hu Moments được thiết kế bất biến với phép quay trong mô hình liên tục; trên ảnh raster và mask resize chỉ nên kỳ vọng gần bất biến.
- Moment thứ bảy có thể đổi dấu khi phản chiếu; không nên coi Hu là hoàn toàn bất biến lật gương.
- Signed-log nén miền giá trị có thể chênh lệch rất lớn giữa các moment.
- Hu mô tả hình thể toàn cục, không giữ bản đồ vị trí chi tiết như Silhouette Grid.

---

### 2.8. HOG — 2.916 chiều

#### 2.8.1. Mã nguồn thực hiện gì?

`extract_hog_features()` trong `app/features/hog.py`:

1. Chuyển BGR sang grayscale `float32`.
2. Chia 255.
3. Gán pixel ngoài mask bằng 0.
4. Resize về `160×160`.
5. Gọi `skimage.feature.hog()` với tham số tường minh.
6. Chuyển kết quả về `float32`.

```python
hog(
    resized,
    orientations=9,
    pixels_per_cell=(16,16),
    cells_per_block=(2,2),
    block_norm="L2-Hys",
    transform_sqrt=True,
    feature_vector=True,
)
```

Các shape:

```text
Ảnh sau tiền xử lý          (224,224,3)
Grayscale masked            (224,224)
resized                     (160,160)
Lưới cell                   (10,10)
Histogram mỗi cell          9 bins
Lưới block                  (9,9)
Tensor HOG trước flatten    (9,9,2,2,9)
Vector cuối                 (2916,)
```

#### 2.8.2. Thuật toán & Cơ sở toán học

**a. Nén cường độ**

Vì `transform_sqrt=True`, thư viện áp dụng:

$$
J=\sqrt{I_{\mathrm{resized}}}.
$$

**b. Gradient**

Trong phiên bản thư viện đã kiểm tra, gradient ở pixel nội vùng được tính bằng sai phân trung tâm:

$$
g_x(y,x)=J(y,x+1)-J(y,x-1),
$$

$$
g_y(y,x)=J(y+1,x)-J(y-1,x).
$$

Thành phần gradient ở hai biên tương ứng được gán 0.

Độ lớn:

$$
m(y,x)=\sqrt{g_x(y,x)^2+g_y(y,x)^2}.
$$

Hướng unsigned:

$$
\theta(y,x)
=
\operatorname{atan2}(g_y,g_x)\bmod\pi.
$$

Chín bins chia miền $[0^\circ,180^\circ)$, mỗi bin rộng $20^\circ$.

**c. Histogram cell**

Mỗi cell có `16×16` pixel. Các độ lớn gradient được tích lũy theo bin hướng.

Có thể biểu diễn histogram cell của implementation đang dùng dưới dạng:

$$
h_{c,o}
=
\frac1{16\cdot16}
\sum_{p\in c}
m(p)\,\mathbf{1}[\theta(p)\in B_o].
$$

Việc tính histogram được thực hiện bên trong `_hoghistogram.hog_histograms()` của Scikit-image, không phải một vòng lặp do `app/features/hog.py` tự viết.

**d. Chuẩn hóa block L2-Hys**

Mỗi block chứa `2×2` cell:

$$
v\in\mathbb{R}^{2\cdot2\cdot9}
=
\mathbb{R}^{36}.
$$

Trong thư viện đã kiểm tra, với $\epsilon_H=10^{-5}$:

$$
v^{(1)}
=
\frac{v}{\sqrt{\sum_i v_i^2+\epsilon_H^2}},
$$

$$
v_i^{(2)}=\min(v_i^{(1)},0.2),
$$

$$
v^{(3)}
=
\frac{v^{(2)}}{\sqrt{\sum_i(v_i^{(2)})^2+\epsilon_H^2}}.
$$

Ngưỡng 0.2 là bước clipping trung gian. Sau chuẩn hóa lần hai, giá trị cuối có thể lớn hơn 0.2.

**e. Số chiều**

$$
N_{\mathrm{cell/axis}}=\frac{160}{16}=10.
$$

Block trượt một cell:

$$
N_{\mathrm{block/axis}}=10-2+1=9.
$$

$$
D_{\mathrm{HOG}}
=
9\cdot9\cdot2\cdot2\cdot9
=
2916.
$$

**f. Ý nghĩa một phần tử HOG**

Một phần tử được xác định bởi:

1. Hàng/cột block: $b_r,b_c$.
2. Hàng/cột cell bên trong block: $c_r,c_c$.
3. Bin hướng: $o$.
4. Giá trị histogram sau L2-Hys của block đó.

Chỉ số flatten:

$$
k
=
(9b_r+b_c)\cdot36
+
(2c_r+c_c)\cdot9
+
o.
$$

Trong đó:

- $b_r,b_c\in\{0,\ldots,8\}$.
- $c_r,c_c\in\{0,1\}$.
- $o\in\{0,\ldots,8\}$.

Một cell có thể thuộc nhiều block; giá trị của nó được chuẩn hóa trong các ngữ cảnh block khác nhau.

#### 2.8.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Ảnh HOG | `resized` | `cv2.resize(..., INTER_AREA)` |
| Kích thước | `HOG_SIZE = 160` | Python |
| Số bins | `HOG_BINS = 9` | Python |
| Kích thước cell | `HOG_CELL_SIZE = 16` | Python |
| Cell/block | `HOG_BLOCK_CELLS = 2` | Python |
| Căn cường độ | `transform_sqrt=True` | Scikit-image |
| Gradient | `_hog_channel_gradient()` bên trong thư viện | NumPy/Scikit-image |
| Histogram hướng | `_hoghistogram.hog_histograms()` bên trong thư viện | Scikit-image |
| L2-Hys | `_hog_normalize_block()` bên trong thư viện | Scikit-image |
| Số block | `HOG_BLOCKS_PER_AXIS` | Python |
| 36D/block | `HOG_REGION_DIM` | Python |
| Tổng 2916D | `HOG_DIM` | Python |
| Flatten | `feature_vector=True` | Scikit-image |

#### 2.8.4. Tại sao lại cài đặt như vậy?

- HOG giữ cấu trúc gradient có vị trí, gồm cả đường bao và chi tiết bên trong chim.
- Nền được gán 0 để màu nền gốc không ảnh hưởng gradient; cạnh giữa chim và nền vẫn tạo gradient và đóng góp thông tin hình dáng.
- Cell và block giúp mô tả cấu trúc cục bộ thay vì chỉ một histogram cho toàn ảnh.
- L2-Hys giảm ảnh hưởng thay đổi độ tương phản cục bộ, không làm HOG bất biến hoàn toàn với tư thế.
- `160×160` là độ phân giải riêng cho HOG, không thay thế kích thước tiền xử lý chung `224×224`.
- Code hiện tại không chia HOG thành các bộ phận đầu/cánh/đuôi độc lập. Cụm “multi-region” trong docstring tương ứng với các block chồng lấn.

---

### 2.9. Chuẩn hóa đặc trưng bằng StandardScaler

#### 2.9.1. Mã nguồn thực hiện gì?

`FeatureNormalizers` trong `app/features/normalization.py` có ba scaler độc lập:

```python
glcm: StandardScaler
gabor: StandardScaler
hu: StandardScaler
```

Khi fit gallery:

| Dữ liệu | Shape |
|---|---|
| Ma trận GLCM | `(N,10)` |
| Ma trận Gabor | `(N,36)` |
| Ma trận Hu signed-log | `(N,7)` |

`fit()` học thống kê theo từng cột.

`transform()` chỉ thay đổi:

- `texture[:10]`: GLCM.
- `texture[10:]`: Gabor.
- `shape[64:71]`: Hu.

Những phần còn lại được giữ nguyên.

Các scaler được lưu bằng Joblib:

- `glcm_scaler.joblib`.
- `gabor_scaler.joblib`.
- `hu_scaler.joblib`.

#### 2.9.2. Thuật toán & Cơ sở toán học

Với chiều $j$ trên gallery gồm $N$ ảnh:

$$
\mu_j=\frac1N\sum_{n=1}^Nx_{n,j},
$$

$$
\sigma_j^2
=
\frac1N\sum_{n=1}^N(x_{n,j}-\mu_j)^2.
$$

Scikit-learn lưu hệ số chia thực tế trong `scale_`, ký hiệu $s_j$:

$$
z_j=\frac{x_j-\mu_j}{s_j}.
$$

Với chiều có phương sai bằng 0, scaler xử lý hệ số chia để tránh chia 0; không nên viết rằng code tự cộng epsilon vào mọi $\sigma_j$.

Cho query:

$$
z^{(q)}_j
=
\frac{x^{(q)}_j-\mu^{(\mathrm{gallery})}_j}
{s^{(\mathrm{gallery})}_j}.
$$

Không fit lại mean/std trên riêng query.

Ví dụ minh họa:

$$
\mu_j=20,\quad s_j=5,\quad x_j=30
\Rightarrow z_j=2.
$$

Vector sau StandardScaler không bị giới hạn trong `[0,1]`.

#### 2.9.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Ma trận gallery | `np.stack(...)` trong `FeatureNormalizers.fit()` | NumPy |
| $\mu_j$ | Thuộc tính `mean_` của scaler | Scikit-learn |
| $s_j$ | Thuộc tính `scale_` của scaler | Scikit-learn |
| Fit GLCM | `StandardScaler().fit(...)` trên `texture[:GLCM_DIM]` | Scikit-learn |
| Fit Gabor | `.fit(...)` trên `texture[GLCM_DIM:]` | Scikit-learn |
| Fit Hu | `.fit(...)` trên `shape[64:71]` | Scikit-learn |
| $z_j$ | Kết quả `.transform()` | Scikit-learn |
| Lưu/nạp artifacts | `save()`, `load()` | Joblib |
| Điều phối fit | `BirdCBIRPipeline.fit_dataset()` | Code dự án |
| Điều phối query transform | `BirdCBIRPipeline.normalize()` | Code dự án |

#### 2.9.4. Tại sao lại cài đặt như vậy?

- Contrast, Entropy, đáp ứng Gabor và Hu signed-log có thang đo khác nhau.
- StandardScaler giảm việc chiều có độ lớn số học lớn áp đảo Euclidean chỉ vì đơn vị.
- HSV đã là histogram L1; Silhouette đã là occupancy; HOG đã được chuẩn hóa block. Code không StandardScaler các phần này.
- Cùng một scaler phải được dùng cho gallery và query.
- Append dùng scaler đóng băng để vector mới cùng hệ tọa độ với vector cũ.
- Khởi tạo gallery bằng `fit_dataset()` và transform query là hai thao tác khác nhau; không gọi chung là “fit ảnh truy vấn”.

---

### 2.10. Lưu trữ ảnh và vector trong PostgreSQL

#### 2.10.1. Mã nguồn thực hiện gì?

Các thành phần chính:

- `app/database.py`.
- `app/models/image.py`.
- `app/models/feature.py`.
- `app/datasets/rebuild.py`.
- `app/datasets/incremental.py`.
- `app/datasets/snapshot.py`.

`database.py` tạo:

```python
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(...)
```

DB lưu metadata và vector; PNG đã xử lý được lưu trên filesystem.

Khi ghi vector:

```python
bundle.color.astype(float).tolist()
```

và tương tự Texture/Shape.

SQLAlchemy chuyển các danh sách số sang PostgreSQL `REAL[]`.

`REAL` là số thực độ chính xác đơn. Khi đọc lại, service đưa các vector về `np.float32`, kiểm tra shape và tính hữu hạn.

#### 2.10.2. Thuật toán & Cơ sở toán học

Với ảnh $I_n$:

$$
I_n
\longmapsto
\left(
f_C^{(n)}\in\mathbb R^{504},
f_T^{(n)}\in\mathbb R^{46},
f_S^{(n)}\in\mathbb R^{2987}
\right).
$$

Lưu dưới ba mảng riêng:

$$
504+46+2987=3537.
$$

Ba nhóm không được nối thành một vector rồi đo Euclidean chung trong runtime.

Đây là tổ chức biểu diễn và quản trị dữ liệu, không phải một thuật toán phân cụm hay phân loại.

#### 2.10.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Thành phần | Code thực tế | Thư viện/công cụ |
|---|---|---|
| Kết nối DB | `engine`, `SessionLocal`, `get_db()` | SQLAlchemy, Psycopg |
| Metadata ảnh | `ImageRecord` | SQLAlchemy ORM |
| Ba vector | `ImageFeature` | SQLAlchemy ORM |
| Vector Color | `color_vector = mapped_column(ARRAY(REAL), ...)` | PostgreSQL |
| Vector Texture | `texture_vector` | PostgreSQL |
| Vector Shape | `shape_vector` | PostgreSQL |
| Ghi gallery khởi tạo | `index_dataset()` | SQLAlchemy |
| Append an toàn | `prepare()`, `commit_prepared()` | NumPy, hash, SQLAlchemy |
| Restore | `read_snapshot()`, `restore_snapshot()` | Gzip/JSON, hash, SQLAlchemy |
| Chuyển record thành bundle | `bundle_for()` hoặc logic trong `search_similar_images()` | NumPy |

#### 2.10.4. Tại sao lại cài đặt như vậy?

- Metadata và feature được quản trị tập trung.
- Ảnh lưu ngoài DB thuận tiện phục vụ file, snapshot và kiểm tra hash.
- Ba vector riêng giúp dùng khoảng cách và trọng số riêng từng nhóm.
- Version giúp lọc vector thuộc layout đang chạy.
- Append kiểm tra hash, phiên bản và gallery cũ trước commit để tránh trộn artifacts.
- Restore yêu cầu bảng rỗng, tránh ghi đè gallery đang dùng.
- DB không tự thực hiện tìm láng giềng bằng `pgvector`; phép so sánh hiện nằm trong Python.

---

### 2.11. Khoảng cách, chuẩn hóa p95, fusion và xếp hạng

#### 2.11.1. Mã nguồn thực hiện gì?

Hai file chính:

- `app/retrieval/similarity.py`.
- `app/pipeline.py`.

`BirdCBIRPipeline.rank()`:

1. Tính trọng số nhóm hiệu dụng từ chất lượng mask query.
2. Duyệt mọi candidate.
3. Tính bảy khoảng cách descriptor.
4. Ghép thành ba khoảng cách nhóm.
5. Chuẩn hóa khoảng cách nhóm bằng p95 đã lưu.
6. Tính điểm Overall và ba điểm nhóm.
7. Sort giảm dần.
8. Trả tối đa Top-K kết quả.

Các cấu trúc:

```text
Query                       FeatureBundle
Candidate                   FeatureBundle
DescriptorDistances         7 số
GroupDistances              3 số
Normalized GroupDistances   3 số trong [0,1]
Similarity tuple            Overall, Color, Texture, Shape
Ranked list                 min(K,N) phần tử
```

Đây là exhaustive search — so sánh đầy đủ với gallery.

#### 2.11.2. Thuật toán & Cơ sở toán học

**a. Chi-square cho histogram**

$$
d_{\chi^2}(a,b)
=
\frac12
\sum_i
\frac{(a_i-b_i)^2}{a_i+b_i+10^{-10}}.
$$

Áp dụng riêng cho Global HSV.

Với Spatial HSV:

$$
d_{\mathrm{Spatial}}
=
\frac13
\sum_{r=0}^2
d_{\chi^2}(f^{(r)}_q,f^{(r)}_c).
$$

Không lấy tổng ba vùng mà bỏ hệ số $1/3$.

**b. Euclidean cho năm descriptor còn lại**

$$
d_2(a,b)
=
\sqrt{\sum_i(a_i-b_i)^2}.
$$

Áp dụng cho:

- GLCM sau StandardScaler.
- Gabor sau StandardScaler.
- BBox Silhouette.
- Hu signed-log sau StandardScaler.
- HOG sau chuẩn hóa block.

Code không chia các khoảng cách Euclidean cho số chiều descriptor.

**c. Khoảng cách nhóm**

Với cấu hình hiện tại:

$$
d_C
=
0.90d_{\mathrm{Global}}
+
0.10d_{\mathrm{Spatial}},
$$

$$
d_T
=
0.20d_{\mathrm{GLCM}}
+
0.80d_{\mathrm{Gabor}},
$$

$$
d_S
=
0.72d_{\mathrm{Silhouette}}
+
0.10d_{\mathrm{Hu}}
+
0.18d_{\mathrm{HOG}}.
$$

Các hệ số này được lấy từ `Settings`, không viết cố định trong hàm tính khoảng cách.

**d. Fit p95 trên gallery**

Với $N$ bundles:

$$
P
=
\min\left(
20000,\frac{N(N-1)}2
\right).
$$

`fit_distance_scaling()` lấy các cặp khác nhau, không lấy cặp một ảnh với chính nó, bằng `np.random.default_rng(seed=42)` theo cấu hình hiện tại.

Với mỗi nhóm $g$:

$$
p_{95,g}
=
\operatorname{percentile}_{95}
\{d_g(i,j)\}.
$$

Code còn lưu $p_{5,g}$ nhưng không dùng nó để trừ khỏi khoảng cách khi retrieval.

**e. Chuẩn hóa khoảng cách nhóm**

$$
\widetilde d_g
=
\operatorname{clip}
\left(
\frac{d_g}{p_{95,g}+10^{-10}},
0,1
\right).
$$

Đây không phải:

$$
\frac{d_g-p_{5,g}}{p_{95,g}-p_{5,g}}.
$$

Mục tiêu của cách đang dùng là giữ khoảng cách 0 đúng nghĩa và không làm mọi khoảng cách nhỏ hơn p5 cùng bị ép về 0.

**f. Trọng số nhóm theo chất lượng mask query**

Với $q$ đã clip về `[0,1]`:

$$
(W_C,W_T,W_S)
=
\frac{(0.40,0.30,0.30q)}{0.70+0.30q}.
$$

Tổng:

$$
W_C+W_T+W_S=1.
$$

Với $q=1$:

$$
(W_C,W_T,W_S)=(0.40,0.30,0.30).
$$

Với $q=0.5$:

$$
(W_C,W_T,W_S)
\approx
(0.4706,0.3529,0.1765).
$$

Code có nhánh dự phòng trả ba trọng số bằng nhau nếu tổng trọng số trước chuẩn hóa không vượt epsilon.

**g. Khoảng cách và điểm cuối**

$$
D
=
W_C\widetilde d_C
+
W_T\widetilde d_T
+
W_S\widetilde d_S.
$$

$$
S=\operatorname{clip}(1-D,0,1).
$$

Điểm nhóm:

$$
S_C=1-\widetilde d_C,\quad
S_T=1-\widetilde d_T,\quad
S_S=1-\widetilde d_S.
$$

Vì các điểm nhóm đã giới hạn, điểm Overall cũng bằng tổ hợp trọng số hiệu dụng của ba điểm nhóm:

$$
S=W_CS_C+W_TS_T+W_SS_S.
$$

Điều này không có nghĩa có thể lấy trung bình trực tiếp bảy phần trăm descriptor ở phần giải thích.

**h. Ví dụ minh họa**

Giả sử:

$$
\widetilde d_C=0.2,\quad
\widetilde d_T=0.4,\quad
\widetilde d_S=0.6,\quad
q=0.5.
$$

Khi đó:

$$
D
\approx
0.4706(0.2)+0.3529(0.4)+0.1765(0.6)
\approx0.3412.
$$

$$
S\approx0.6588=65.88\%.
$$

Đây là ví dụ tự đặt để giải thích công thức, không phải kết quả đo trên ảnh cụ thể.

**i. Xếp hạng**

$$
\operatorname{TopK}(q)
=
\operatorname{argsort}_{c}
S(q,c)
\quad\text{theo thứ tự giảm dần}.
$$

Phép tính $S$ quyết định mức tương đồng; bước sort quyết định vị trí hiển thị.

#### 2.11.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| $d_{\chi^2}$ | `chi_square_distance()` | NumPy |
| $d_2$ | `euclidean_distance()` | `np.linalg.norm` |
| Bảy khoảng cách | `descriptor_distances()`, `DescriptorDistances` | Code dự án |
| $d_C,d_T,d_S$ | `component_distances()`, `GroupDistances` | Code dự án |
| Sample pairs | `fit_distance_scaling()`, `pairs`, `rng` | NumPy/Python |
| p5/p95 | `DistanceRange.p5`, `.p95` | `np.percentile` |
| $\widetilde d_g$ | `DistanceRange.normalize()` | `np.clip` |
| Chuẩn hóa ba nhóm | `DistanceScaling.normalize()` | Code dự án |
| $W_C,W_T,W_S$ | `effective_weights()` | NumPy |
| $D$ | `final_distance` trong `similarities()` | Python |
| $S,S_C,S_T,S_S$ | Tuple trả về từ `similarities()` | NumPy |
| Danh sách xếp hạng | `ranked` | Python |
| Sort giảm dần | `ranked.sort(key=lambda item: item.similarity, reverse=True)` | Python |
| Lấy Top-K | `ranked[:min(top_k,len(ranked))]` | Python |

#### 2.11.4. Tại sao lại cài đặt như vậy?

- Histogram L1 phù hợp với Chi-square để so phân bố.
- Euclidean đo khác biệt của các vector số học sau chuẩn hóa phù hợp.
- p95 đưa ba khoảng cách nhóm về thang chung trước fusion.
- Clipping hạn chế một nhóm có khoảng cách ngoại lai quá lớn chi phối vô hạn điểm cuối.
- Đổi lại, các khoảng cách vượt p95 sẽ cùng nhận giá trị chuẩn hóa 1 và mất khả năng phân biệt trong phần bị cắt.
- Mask chất lượng thấp làm giảm Shape, không trực tiếp giảm mọi điểm descriptor.
- Tìm kiếm đầy đủ đơn giản, giải thích được; chi phí tăng theo kích thước gallery.

Với tổng số chiều $d=3537$ và $N$ candidate:

- Tính khoảng cách có độ phức tạp xấp xỉ $O(Nd)$.
- Sort toàn bộ có độ phức tạp $O(N\log N)$.
- Không có binary search, k-means, HNSW hoặc chỉ mục ANN trong đường retrieval này.

---

### 2.12. Phần mở rộng: điểm tương đồng của từng descriptor

#### 2.12.1. Mã nguồn thực hiện gì?

`app/retrieval/explanation.py` được gọi trong `search_similar_images()` sau khi đã xếp hạng và lấy Top-K.

Phần mở rộng:

1. Lấy vector gallery đã lưu, theo thứ tự ID tăng dần cho việc ước lượng tham chiếu.
2. Tính p95 riêng cho từng descriptor từ các cặp gallery.
3. Cache tham chiếu trong RAM.
4. Tính bảy khoảng cách query–candidate cho mỗi kết quả.
5. Chuyển thành bảy điểm similarity để hiển thị.

Các trường chính:

```text
key
name
group
dimensions
distance
reference_p95
similarity
within_group_weight
effective_group_weight
active
```

#### 2.12.2. Thuật toán & Cơ sở toán học

Với descriptor $f$:

$$
p_{95,f}^{\mathrm{diag}}
=
\operatorname{percentile}_{95}
\{d_f(i,j): (i,j)\text{ là cặp gallery}\}.
$$

Khi thang tham chiếu hợp lệ:

$$
S_f^{\mathrm{diag}}
=
1-
\operatorname{clip}
\left(
\frac{d_f(q,c)}{p_{95,f}^{\mathrm{diag}}+10^{-10}},
0,1
\right).
$$

UI hiển thị:

$$
100S_f^{\mathrm{diag}}\%.
$$

Đây là p95 từng descriptor, khác p95 ba nhóm dùng trong ranking.

Trường hợp suy biến:

- Gallery dưới hai ảnh: similarity riêng là `None`.
- p95 không vượt epsilon và khoảng cách cũng không vượt epsilon: trả 1.
- p95 không vượt epsilon nhưng khoảng cách khác 0: trả `None`.

Không tự tạo một thang chuẩn hóa giả.

#### 2.12.3. Bảng ánh xạ trực tiếp: Công thức ↔ Code

| Đại lượng | Code thực tế | Thư viện |
|---|---|---|
| Mô tả bảy bộ | `DESCRIPTORS` | Python tuple |
| Chọn cặp gallery | `_sample_pairs()` | NumPy |
| Tính khoảng cách theo batch | `_pair_distances()` | NumPy |
| p95 riêng | `DescriptorReference.p95` | `np.percentile` |
| Nạp/cache tham chiếu | `gallery_descriptor_reference()` | Hashlib, OrderedDict, RLock |
| Điểm riêng | `compare_descriptors()` | NumPy |
| Response từng bộ | `FeatureComparison` | Pydantic |
| Render | `feature_comparisons` trong `results.html` | Jinja2 |

#### 2.12.4. Tại sao lại cài đặt như vậy?

- Người dùng có thể thấy một kết quả giống về màu nhưng kém về hình dạng, hoặc ngược lại.
- Tham chiếu chỉ dùng gallery, không fit theo ảnh query.
- Cache tối đa hai tham chiếu theo nội dung vector, version, seed và số cặp giúp tránh tính lại toàn bộ mỗi query.
- Điểm descriptor bị tắt trọng số vẫn có thể hiển thị, nhưng được đánh dấu không tham gia điểm.
- Phần mở rộng không làm thay đổi Overall hoặc thứ hạng.
- Các phần trăm này không phải xác suất cùng loài, độ chính xác hay tỉ lệ pixel giống nhau.

---

## 3. Bản đồ tổ chức Vector 3.537 chiều & Lược đồ CSDL

### 3.1. Ba vector thực sự được lưu

```text
color_vector   504D = Global HSV 288 + Spatial HSV 216
texture_vector  46D = GLCM 10 + Gabor 36
shape_vector  2987D = Silhouette 64 + Hu 7 + HOG 2916
---------------------------------------------------
Tổng          3537D
```

Một vector nối 3537D có thể được dùng để minh họa:

$$
F=[f_C,f_T,f_S].
$$

Nhưng runtime lưu ba mảng riêng và không tính một Euclidean duy nhất trên $F$.

### 3.2. Bảng ánh xạ chỉ số đầy đủ

Các slice Python có đầu cuối phải loại trừ.

Các chỉ số PostgreSQL trong bảng là chỉ số mặc định bắt đầu từ 1 khi mảng được tạo từ danh sách Python thông thường.

| Descriptor | Vector DB | Slice Python | Chỉ số trong vector nối minh họa | Chỉ số PostgreSQL trong mảng tương ứng |
|---|---|---|---|---|
| Global HSV | `color_vector` | `[0:288]` | `0–287` | `[1:288]` |
| Spatial trái | `color_vector` | `[288:360]` | `288–359` | `[289:360]` |
| Spatial giữa | `color_vector` | `[360:432]` | `360–431` | `[361:432]` |
| Spatial phải | `color_vector` | `[432:504]` | `432–503` | `[433:504]` |
| GLCM | `texture_vector` | `[0:10]` | `504–513` | `[1:10]` |
| Gabor | `texture_vector` | `[10:46]` | `514–549` | `[11:46]` |
| BBox Silhouette | `shape_vector` | `[0:64]` | `550–613` | `[1:64]` |
| Hu | `shape_vector` | `[64:71]` | `614–620` | `[65:71]` |
| HOG | `shape_vector` | `[71:2987]` | `621–3536` | `[72:2987]` |

PostgreSQL cho phép mảng có lower bound khác 1 nếu được tạo đặc biệt. Ràng buộc hiện tại không khóa lower bound; bảng trên mô tả cách ghi thông thường của ứng dụng.

### 3.3. Thứ tự bên trong từng descriptor

**Global HSV**

$$
k=(h\cdot4+s)\cdot4+v.
$$

Value biến thiên nhanh nhất, sau đó Saturation, rồi Hue.

**Spatial HSV**

Với vùng $r$:

$$
k_{\mathrm{Spatial}}=72r+(h\cdot3+s)\cdot2+v.
$$

Trong `color_vector`:

$$
k_C=288+k_{\mathrm{Spatial}}.
$$

**GLCM**

| Chỉ số Texture | Nội dung |
|---:|---|
| 0 | Mean Contrast |
| 1 | Std Contrast |
| 2 | Mean Energy |
| 3 | Std Energy |
| 4 | Mean Homogeneity |
| 5 | Std Homogeneity |
| 6 | Mean Correlation |
| 7 | Std Correlation |
| 8 | Mean Entropy |
| 9 | Std Entropy |

Các giá trị lưu trong DB là kết quả sau scaler GLCM.

**Gabor**

Với chỉ số wavelength $a\in\{0,1,2\}$, orientation $b\in\{0,\ldots,5\}$ và thống kê $u\in\{0,1\}$:

$$
k_{\mathrm{Gabor}}=2(6a+b)+u.
$$

- $u=0$: mean.
- $u=1$: std.

Trong Texture:

$$
k_T=10+k_{\mathrm{Gabor}}.
$$

**Silhouette**

$$
k_{\mathrm{Sil}}=8r+c.
$$

Duyệt ô theo hàng từ trên xuống, mỗi hàng từ trái sang phải.

**Hu**

```text
shape[64] → Hu thứ nhất sau signed-log và StandardScaler
...
shape[70] → Hu thứ bảy sau signed-log và StandardScaler
```

**HOG**

$$
k_H=(9b_r+b_c)\cdot36+(2c_r+c_c)\cdot9+o.
$$

Trong Shape:

$$
k_S=71+k_H.
$$

Ví dụ:

$$
b_r=2,\ b_c=3,\ c_r=1,\ c_c=0,\ o=4
$$

cho:

$$
k_H=778.
$$

Phần tử đó nằm tại:

- Python HOG: `[778]`.
- Python Shape: `[849]`.
- PostgreSQL `shape_vector[850]`.
- Vector nối minh họa: `[1399]`.

### 3.4. Lược đồ quan hệ

```mermaid
erDiagram
    images ||--o| image_features : "có tối đa một feature record"

    images {
        integer id PK
        varchar file_name
        varchar file_path UK
        varchar processed_path
        varchar species
        integer width
        integer height
        timestamptz created_at
    }

    image_features {
        integer id PK
        integer image_id FK,UK
        real_array color_vector
        real_array texture_vector
        real_array shape_vector
        varchar feature_version
        timestamptz created_at
    }
```

Quan hệ thực tế theo ràng buộc:

- Một feature record bắt buộc thuộc một image.
- Một image có tối đa một feature record.
- DB không bắt buộc mọi image phải có feature record.
- Query retrieval dùng inner join nên chỉ lấy image có feature phù hợp.

### 3.5. Bảng `images`

Định nghĩa bởi `ImageRecord` trong `app/models/image.py`.

| Cột | Vai trò |
|---|---|
| `id` | Primary key |
| `file_name` | Tên file |
| `file_path` | Đường dẫn ảnh nguồn, `UNIQUE`, có index |
| `processed_path` | Đường dẫn PNG đã xử lý |
| `species` | Metadata từ dữ liệu/folder, có thể null |
| `width`, `height` | Metadata kích thước; trong luồng index là kích thước ảnh nguồn đã decode |
| `created_at` | Thời điểm tạo bản ghi |

Không nên suy rằng `width` và `height` của mọi record luôn bằng 224 chỉ vì PNG xử lý có kích thước `224×224`.

### 3.6. Bảng `image_features`

Định nghĩa bởi `ImageFeature` trong `app/models/feature.py`.

| Cột | Vai trò |
|---|---|
| `id` | Primary key |
| `image_id` | Foreign key tới `images.id`, `UNIQUE`, `NOT NULL` |
| `color_vector` | `REAL[]`, 504 phần tử |
| `texture_vector` | `REAL[]`, 46 phần tử |
| `shape_vector` | `REAL[]`, 2987 phần tử |
| `feature_version` | Phiên bản vector, có index |
| `created_at` | Thời điểm tạo feature record |

Ví dụ ràng buộc Color theo model:

```sql
CHECK (
    array_ndims(color_vector) = 1
    AND cardinality(color_vector) = 504
)
```

Hai nhóm còn lại có ràng buộc tương tự với 46 và 2987 phần tử.

Các CHECK này kiểm tra số chiều mảng và số phần tử; chúng không thay thế kiểm tra NumPy về NaN/Inf.

### 3.7. Ý nghĩa các ràng buộc và cascade

- `UNIQUE(images.file_path)`: không có hai record cùng source path.
- `UNIQUE(image_features.image_id)`: không có hai feature record cho một image.
- `FOREIGN KEY(image_id)`: không có feature record tham chiếu image không tồn tại.
- `ON DELETE CASCADE`: xóa parent trong DB kéo theo feature record.
- `cascade="all, delete-orphan"`: chính sách quản lý object liên quan ở tầng SQLAlchemy ORM.

Hai cơ chế cascade nằm ở hai tầng khác nhau.

Code không tự xóa file PNG chỉ vì record DB bị xóa.

### 3.8. Truy vấn SQL minh họa chỉ đọc

```sql
SELECT
    image_id,
    cardinality(color_vector)   AS color_dimensions,
    cardinality(texture_vector) AS texture_dimensions,
    cardinality(shape_vector)   AS shape_dimensions,
    feature_version
FROM image_features
LIMIT 5;
```

Ví dụ xem bảy Hu đã chuẩn hóa:

```sql
SELECT
    image_id,
    shape_vector[65:71] AS hu_standardized
FROM image_features
LIMIT 5;
```

Đây là Hu sau signed-log và scaler, không phải bảy Hu raw do `cv2.HuMoments()` trả trực tiếp.

---

## 4. Tầng API & Giao diện Web — FastAPI / Jinja2

### 4.1. Các endpoint hiện có

| Endpoint | Hàm | Chức năng |
|---|---|---|
| `GET /` | `web.index()` | Form upload và thống kê |
| `POST /search` | `web.search_page()` | Tìm kiếm và trả HTML |
| `POST /api/search` | `api.search_api()` | Tìm kiếm và trả JSON |
| `GET /api/images/{image_id}` | `api.image_file()` | Phục vụ PNG đã xử lý |
| `GET /api/health` | `api.health()` | Kiểm tra kết nối DB và sự hiện diện artifacts |
| `GET /api/stats` | `api.stats()` | Thống kê record, metadata và số chiều |
| `GET /favicon.ico` | `main.favicon()` | Icon |
| `/static/...` | StaticFiles | CSS/JS/icon |
| `/queries/...` | StaticFiles | Ảnh trung gian của query |

FastAPI cũng cung cấp trang tài liệu API mặc định, chẳng hạn `/docs`.

### 4.2. Request tìm kiếm

Form gửi:

```text
image             UploadFile, bắt buộc
top_k             mặc định 5
flip_horizontal   mặc định False
```

Web và JSON API chỉ chấp nhận:

$$
K\in\{5,10,20\}.
$$

CLI `search` cho phép số nguyên dương khác, vì nó chỉ kiểm tra `top_k > 0`.

### 4.3. Kiểm tra tệp tải lên

`_read_upload()` trong `app/routes/api.py`:

1. Nếu có MIME type và MIME không bắt đầu bằng `"image/"`, ném lỗi 415.
2. Đọc tối đa `MAX_UPLOAD_MB × 1024 × 1024 + 1` byte.
3. Nếu vượt giới hạn, ném lỗi 413.
4. Trả bytes.

Giới hạn hiện tại tương ứng:

$$
15\cdot1024\cdot1024\ \text{byte}.
$$

Sau đó `decode_image()` kiểm tra dữ liệu thực sự giải mã được.

MIME type không được coi là bằng chứng đủ rằng nội dung là ảnh hợp lệ.

### 4.4. Luồng `POST /search`

```text
UploadFile
   ↓
web.search_page()
   ↓
_read_upload()
   ↓
search_similar_images()
   ↓
decode_image()
   ↓
BirdCBIRPipeline.from_saved_artifacts()
   ↓
process(..., already_preprocessed=False)
   ↓
normalize()
   ↓
SELECT gallery đúng feature_version
   ↓
rank()
   ↓
thêm feature_comparisons
   ↓
lưu original / processed / mask của query
   ↓
SearchResponse
   ↓
templates/results.html
```

Web upload hiện tại luôn đi qua nhánh `already_preprocessed=False`, kể cả khi người dùng upload PNG có alpha. Không có checkbox web để bỏ qua YOLO bằng `already_preprocessed=True`.

### 4.5. Nạp gallery

`search_similar_images()` truy vấn:

```python
select(ImageRecord)
    .options(joinedload(ImageRecord.feature))
    .join(ImageFeature)
    .where(ImageFeature.feature_version == config.feature_version)
```

Ý nghĩa:

- Chỉ lấy ảnh có feature record.
- Chỉ lấy vector cùng version.
- Nạp quan hệ feature cùng record để hạn chế truy vấn bổ sung.
- Không lọc theo `species`.
- Không gọi hàm SQL để tính khoảng cách vector.

Các mảng được đổi thành NumPy `float32` rồi gọi `FeatureBundle.validate()`.

### 4.6. Các file trung gian của query

`_save_query_artifacts()` tạo thư mục theo UUID:

```text
data/queries/<token>/
├── original.png
├── processed.png
└── mask.png
```

Response chứa URL tương ứng.

Nếu `DEBUG_FEATURES=true`, `save_debug_outputs()` còn xuất:

- Ảnh nguồn.
- Mask.
- Ảnh crop.
- Ảnh chuẩn hóa.
- Hình minh họa grid.
- Hình minh họa ba vùng màu.

Hình debug `05_silhouette_grid.png` vẽ lưới lên mask chuẩn hóa chung; không nên coi nó là bản xuất chính xác của mask bbox-normalized `128×128` bên trong `shape.py`.

### 4.7. Các trường điểm trả về

Mỗi `SearchResult` có:

| Trường | Nội dung |
|---|---|
| `similarity` | Overall |
| `color_similarity` | $1-\widetilde d_C$ |
| `texture_similarity` | $1-\widetilde d_T$ |
| `shape_similarity` | $1-\widetilde d_S$ |
| `feature_comparisons` | Bảy điểm giải thích chuẩn hóa riêng |
| `species` | Metadata, không phải prediction |
| `image_url` | URL ảnh kết quả |

Các điểm trong JSON nằm ở `[0,1]`; template nhân 100 khi hiển thị.

### 4.8. Render giao diện

`results.html` thực hiện:

- Vòng lặp qua `search.results`.
- Hiển thị rank, PNG, metadata.
- Hiển thị Overall và ba thanh nhóm.
- Dùng `<details>` để mở “So sánh 7 đặc trưng”.
- Hiển thị điểm riêng, khoảng cách, p95, số chiều, trọng số.
- Hiển thị dấu `—` khi không có thang tham chiếu hợp lệ.

`app.js` chỉ tạo preview bằng `URL.createObjectURL(file)`; không tính đặc trưng hoặc độ tương đồng trong trình duyệt.

### 4.9. Xử lý ngoại lệ

Hai route có cách trả lỗi khác nhau.

| Tình huống | JSON API | Web HTML |
|---|---|---|
| Top-K sai | 422 | Trang chủ kèm lỗi, 422 |
| `ValueError` do ảnh/mask | 422 | Trang chủ kèm lỗi, 422 |
| Không có gallery/artifact thiếu/SQLAlchemy error | 503 cho các lớp lỗi được bắt | Trang chủ kèm lỗi, 422 |
| MIME không hợp lệ | `_read_upload()` ném 415 | Bị `except Exception` của web bắt và chuyển thành 422 |
| Upload quá lớn | `_read_upload()` ném 413 | Bị `except Exception` của web bắt và chuyển thành 422 |
| Thiếu trường upload bắt buộc | FastAPI validation, thường 422 | FastAPI validation, thường 422 |

Không nên mô tả rằng cả hai route giữ nguyên mọi HTTP status giống nhau.

### 4.10. Giới hạn liên quan API và tìm kiếm

- Query mới không tự được INSERT vào gallery.
- Endpoint tìm kiếm vẫn ghi các PNG trung gian lên filesystem.
- Runtime không nhận query ID để tự loại chính record của query.
- Nếu upload lại đúng một ảnh đã có trong gallery, ảnh đó có thể xuất hiện với điểm gần hoặc bằng 100%.
- Thống kê `species_count` là số giá trị metadata khác nhau, không tự chứng minh số loài sinh học đã được chuyên gia xác nhận.
- Health check kiểm tra kết nối và sự hiện diện một số artifacts, không kiểm chứng đầy đủ chất lượng segmentation hoặc provenance của toàn gallery.

---

## 5. Bảng tổng hợp đối chiếu Toàn hệ thống — Cheat-sheet bảo vệ đồ án

| Thành phần / Bước xử lý | Công thức / Tham số | File & Hàm triển khai | Thư viện lõi |
|---|---|---|---|
| Cấu hình | `TARGET_SIZE=224`, version và weights từ Settings | `app/config.py::Settings`, `get_settings()` | Pydantic Settings |
| Đọc ảnh upload | Bytes → NumPy image | `app/preprocessing/core.py::decode_image()` | OpenCV |
| Đọc ảnh từ đường dẫn | Unicode path → bytes → ảnh | `core.py::load_image()` | NumPy, OpenCV |
| EXIF | Tag 274, áp orientation một lần | `core.py::_decode_oriented()` | Pillow, OpenCV |
| Tách alpha | BGR và alpha | `core.py::bgr_and_alpha()` | NumPy, OpenCV |
| Mask có sẵn | Alpha `>0` hoặc nền màu góc | `core.py::preprocess_array()`, `infer_foreground_mask()` | NumPy |
| YOLO inference | `conf=0.001`, `retina_masks=True` | `core.py::YoloBirdSegmenter.segment()` | Ultralytics |
| Lọc instance | Class `"bird"`, confidence `>=0.05` | `YoloBirdSegmenter.segment()` | Python/NumPy |
| Nhị phân hóa YOLO mask | `mask > 0.5` | `YoloBirdSegmenter.segment()` | NumPy |
| Chọn chim | $c_j\sqrt{\max(A_j/(HW),10^{-8})}$ lớn nhất | `YoloBirdSegmenter.segment()` | NumPy |
| Làm sạch mask | Opening rồi Closing, ellipse `3×3` | `core.py::clean_mask()` | OpenCV |
| Mask hợp lệ | $A>0$, $\rho\ge0.01$, cạnh nhỏ bbox `>=8` | `core.py::validate_mask()` | OpenCV, NumPy |
| Chất lượng mask | $q=0.45q_A+0.25q_B+0.20q_C+0.10q_E$ | `core.py::validate_mask()` | NumPy |
| Crop bbox | Bbox half-open, đệm 10% mỗi phía | `mask_bbox()`, `_padded_bbox()` | NumPy |
| Chuẩn hóa ảnh | Resize giữ tỉ lệ, pad giữa `224×224` | `core.py::normalize_bird()` | OpenCV |
| Lật thủ công | Chỉ khi `flip_horizontal=True` | `orientation.py::normalize_orientation()` | OpenCV |
| Global HSV | `18×4×4=288D` | `color.py::extract_color_features()` | OpenCV, NumPy |
| Trọng số pixel màu | $0.10+0.90S/255$ | `color.py::_joint_hsv_histogram()` | NumPy |
| Làm trơn Hue | `0.25/0.50/0.25`, vòng theo Hue | `_joint_hsv_histogram()` | `np.roll` |
| Chuẩn hóa histogram | L1 từng histogram | `_joint_hsv_histogram()` | NumPy |
| Spatial HSV | Ba dải bbox, `3×72=216D` | `color.py::extract_color_features()` | NumPy |
| Lượng tử GLCM | $\lfloor32I/256\rfloor$ | `texture.py::extract_texture_features()` | NumPy |
| Mask-aware GLCM | Cả hai pixel thuộc mask; đối xứng, L1 | `texture.py::_masked_glcm()` | NumPy |
| Thống kê GLCM | Contrast, Energy, Homogeneity, Correlation, Entropy | `texture.py::_glcm_properties()` | NumPy |
| Vector GLCM | Mean/std qua bốn hướng, `10D` | `extract_texture_features()` | NumPy |
| Bộ lọc Gabor | 3 wavelength × 6 hướng | `gabor.py::_kernel()`, `GABOR_KERNELS` | OpenCV |
| Vector Gabor | Mean/std trị tuyệt đối đáp ứng, `36D` | `gabor.py::extract_gabor_features()` | OpenCV, NumPy |
| Silhouette | Bbox → vuông → `128×128` → occupancy `8×8` | `shape.py::_bbox_normalized_mask()`, `_silhouette_grid()` | OpenCV, NumPy |
| Hu Moments | Bảy tổ hợp normalized central moments | `hu.py::extract_hu_moments()` | OpenCV |
| Hu signed-log | $-\operatorname{sign}(\phi)\log_{10}\lvert\phi\rvert$, ngưỡng `1e-30` | `extract_hu_moments()` | NumPy |
| HOG | `160×160`, cell16, block2, bin9 | `hog.py::extract_hog_features()` | Scikit-image |
| HOG L2-Hys | L2 → clip0.2 → L2 | `skimage.feature.hog()` gọi từ `hog.py` | Scikit-image |
| Ghép vector | `504/46/2987` | `extractor.py::BirdFeatureExtractor.extract()` | NumPy |
| Kiểm tra vector | Đúng shape và hữu hạn | `extractor.py::FeatureBundle.validate()` | NumPy |
| Fit scaler | GLCM10/Gabor36/Hu7, theo gallery | `normalization.py::FeatureNormalizers.fit()` | Scikit-learn |
| Transform query | $(x-\mu)/s$, tái dùng scaler | `FeatureNormalizers.transform()` | Scikit-learn |
| Lưu scaler | Ba file `.joblib` | `FeatureNormalizers.save()/load()` | Joblib |
| Khởi tạo gallery | Extract → fit → transform → DB | `datasets/rebuild.py::index_dataset()` | Pipeline, SQLAlchemy |
| Append | Frozen scalers/p95, prepare rồi commit | `datasets/incremental.py::prepare()`, `commit_prepared()` | Hashlib, NumPy, SQLAlchemy |
| Restore snapshot | Kiểm tra hash/layout, DB rỗng | `datasets/snapshot.py::read_snapshot()`, `restore_snapshot()` | Gzip, JSON, SQLAlchemy |
| Kết nối DB | Engine và session | `database.py` | SQLAlchemy, Psycopg |
| Metadata | Bảng `images` | `models/image.py::ImageRecord` | SQLAlchemy |
| Vector DB | `REAL[504]`, `REAL[46]`, `REAL[2987]` theo CHECK | `models/feature.py::ImageFeature` | PostgreSQL |
| Chi-square | $\frac12\sum(a-b)^2/(a+b+10^{-10})$ | `similarity.py::chi_square_distance()` | NumPy |
| Euclidean | $\sqrt{\sum(a-b)^2}$ | `similarity.py::euclidean_distance()` | NumPy |
| Bảy khoảng cách | Chưa nhân subweights | `similarity.py::descriptor_distances()` | NumPy |
| Khoảng cách nhóm | `0.9/0.1`, `0.2/0.8`, `0.72/0.1/0.18` | `similarity.py::component_distances()` | Python |
| Fit p95 nhóm | Tối đa 20.000 cặp, seed42 | `similarity.py::fit_distance_scaling()` | NumPy |
| Chuẩn hóa khoảng cách | $\operatorname{clip}(d/(p95+10^{-10}),0,1)$ | `DistanceRange.normalize()` | NumPy |
| Trọng số nhóm | Chuẩn hóa `(0.4,0.3,0.3q)` | `similarity.py::effective_weights()` | NumPy |
| Fusion | $D=\sum W_g\widetilde d_g$ | `similarity.py::similarities()` | NumPy/Python |
| Overall | $S=\operatorname{clip}(1-D,0,1)$ | `similarity.py::similarities()` | NumPy |
| Top-K | Exhaustive comparison, sort giảm dần | `pipeline.py::BirdCBIRPipeline.rank()` | Python |
| Query service | Decode → process → normalize → rank | `retrieval/search.py::search_similar_images()` | Pipeline, SQLAlchemy |
| Giải thích từng bộ | p95 descriptor chỉ để hiển thị | `retrieval/explanation.py` | NumPy, cache |
| API JSON | `POST /api/search` | `routes/api.py::search_api()` | FastAPI, Pydantic |
| Web search | `POST /search` | `routes/web.py::search_page()` | FastAPI, Jinja2 |
| Giao diện kết quả | Overall, ba nhóm, bảy descriptor | `templates/results.html` | Jinja2, HTML |
| Preview upload | Không trích xuất feature | `static/js/app.js` | Browser JavaScript |

---

## 6. Ghi chú sai khác và giới hạn phát hiện trong code thực tế

### 6.1. Sai khác trực tiếp quan trọng: điểm chọn instance YOLO

Đặc tả tham chiếu ghi:

$$
s_j=c_j\max\left(\frac{A_j}{HW},10^{-8}\right).
$$

Code thực tế:

```python
score = float(confidence) * np.sqrt(max(area_ratio, 1e-8))
```

Vì vậy công thức đúng khi mô tả code hiện tại là:

$$
s_j=c_j\sqrt{\max\left(\frac{A_j}{HW},10^{-8}\right)}.
$$

Hai công thức có thể chọn instance khác nhau khi ảnh có nhiều chim với confidence và diện tích khác nhau. Không được coi đây là khác biệt chỉ về cách viết.

### 6.2. Cần phân biệt điều kiện hợp lệ mask và điểm chất lượng mask

Điều kiện hợp lệ chỉ kiểm tra:

- Diện tích dương.
- Tỉ lệ diện tích tối thiểu.
- Kích thước cạnh nhỏ bbox tối thiểu.

Số thành phần liên thông và mức chạm biên tham gia điểm chất lượng, không trực tiếp bắt buộc mask có một thành phần duy nhất hoặc không chạm biên.

Ngưỡng `max(4, floor(0.001A))` áp dụng cho diện tích từng thành phần để đếm thành phần đáng kể.

### 6.3. Kích thước 224 không phải mọi độ phân giải trong hệ thống

| Công đoạn | Kích thước hiện tại |
|---|---|
| Ảnh chuẩn hóa chung | `224×224` |
| GLCM | Dùng ảnh chuẩn hóa chung |
| Hu | Dùng mask chuẩn hóa chung trong pipeline |
| Gabor | `128×128` |
| Silhouette bbox-normalized | `128×128` |
| HOG | `160×160` |

YOLO được gọi trước bước chuẩn hóa `224×224`. Code không truyền `imgsz=224` vào `.predict()`, do đó không được khẳng định kích thước suy luận nội bộ của YOLO là 224 chỉ từ `TARGET_SIZE`.

### 6.4. HOG “multi-region” không phải nhiều mô hình HOG theo bộ phận

Code trích HOG trên một ảnh masked grayscale `160×160`, gồm 81 block chồng lấn.

Không có:

- Bộ HOG riêng cho đầu.
- Bộ HOG riêng cho cánh.
- Bộ HOG riêng cho đuôi.
- Ghép thêm các pyramid HOG nhiều độ phân giải.

Số 2916 xuất phát từ cấu hình cell/block/bin hiện tại, không phải từ kích thước ảnh chung 224.

### 6.5. Gabor không dùng biên độ Gabor phức

Code lấy:

```python
np.abs(cv2.filter2D(...))
```

với một kernel thực có `psi=0`.

Không tính hai pha thực/ảo rồi lấy:

$$
\sqrt{R_{\mathrm{real}}^2+R_{\mathrm{imag}}^2}.
$$

Vì vậy thuật ngữ chính xác là trị tuyệt đối đáp ứng Gabor thực.

### 6.6. Silhouette không phải diện tích chim trong ảnh nguồn

Bộ này crop theo bbox rồi chuẩn hóa, nên chủ yếu mô tả phân bố occupancy trong hệ tọa độ hình thể đã chuẩn hóa.

Tỉ lệ diện tích chim trong ảnh nguồn nằm ở `MaskQuality.object_ratio`, không phải một scalar độc lập được ghép thêm vào Shape hiện tại.

### 6.7. Có ba lớp chuẩn hóa khác nhau

| Lớp | Áp dụng cho | Mục đích |
|---|---|---|
| Chuẩn hóa nội tại descriptor | Histogram L1, occupancy, HOG L2-Hys, Hu signed-log | Tạo biểu diễn phù hợp |
| StandardScaler | GLCM, Gabor, Hu | Chuẩn hóa từng chiều số học |
| Chuẩn hóa khoảng cách p95 | Ba khoảng cách nhóm | Đưa các nhóm về thang chung để fusion |

Không được viết “toàn bộ vector được chuẩn hóa về `[0,1]`”.

Chỉ các khoảng cách nhóm sau `DistanceRange.normalize()` được clip về `[0,1]`; StandardScaler không có miền hữu hạn cố định.

### 6.8. p5 được lưu nhưng không dùng để dịch khoảng cách

`distance_stats.json` chứa cả p5 và p95.

`DistanceRange.normalize()` chỉ chia cho p95, không trừ p5.

Trong file artifacts được đọc khi đối chiếu, p95 ba nhóm là:

| Nhóm | p95 trong file |
|---|---:|
| Color | `0.9143783070890242` |
| Texture | `11.478437054727332` |
| Shape | `4.956060974387541` |

Đây là giá trị đọc từ artifact tại thời điểm đối chiếu, không phải hằng số toán học và không phải một lượt fit mới trong quá trình viết tài liệu.

Bản thân JSON chỉ chứa p5/p95, không lưu đầy đủ seed, số cặp và trọng số đã dùng để tạo file. Muốn kiểm chứng lịch sử fit phải đối chiếu audit tương ứng, không suy ra chỉ từ JSON.

### 6.9. p95 từng descriptor không phải p95 nhóm

Phần mở rộng `explanation.py` tính bảy thang tham chiếu riêng trong RAM.

Chúng chỉ phục vụ giải thích:

```text
Global HSV / Spatial HSV / GLCM / Gabor / Silhouette / Hu / HOG
```

Ranking vẫn dùng ba p95 nhóm từ artifact production.

Không lấy trung bình bảy phần trăm trên giao diện để tái dựng Overall.

### 6.10. Fit ban đầu, append và restore là ba quy trình khác nhau

- `index --mode rebuild`: CLI yêu cầu gallery ảnh rỗng; chạy trích xuất và fit artifacts.
- `index --mode append`: dùng artifacts hiện có, chuẩn bị batch và thêm record sau kiểm chứng.
- `restore`: yêu cầu cả hai bảng rỗng; khôi phục vector đã có, không fit lại.

`index_dataset()` bên trong có logic cập nhật record hiện có theo source path. Tuy nhiên đường CLI `--mode rebuild` hiện chặn DB đã có image record. Không nên dùng riêng hàm này để kết luận mọi lệnh index đều refit toàn DB.

### 6.11. Trọng số và tham số trích xuất không phải cùng một loại

Các tham số như:

- Bins HSV.
- Trọng số saturation.
- Kernel làm trơn Hue.
- Số mức GLCM.
- Wavelength Gabor.
- HOG size/cell/block.

quy định **vector được trích xuất như thế nào**.

Các tham số như:

- `COLOR_JOINT_WEIGHT`.
- `TEXTURE_GABOR_WEIGHT`.
- `SHAPE_HOG_WEIGHT`.
- `WEIGHT_COLOR`.

quy định **các khoảng cách được kết hợp như thế nào**.

Đổi tham số trích xuất thường đòi hỏi trích lại vector và đồng bộ artifacts/version.

Đổi trọng số không nhất thiết đổi vector, nhưng có thể làm thang khoảng cách nhóm cũ không còn phù hợp; phải xét lại p95 tương ứng.

### 6.12. Version không tự kiểm chứng toàn bộ tính đồng bộ

Filter `feature_version` loại các record khác version.

Nó không tự chứng minh:

- Scaler file đang dùng đúng scaler đã tạo ra vector DB.
- p95 được fit với đúng trọng số đang chạy.
- Model hoặc tiền xử lý không bị thay mà vẫn giữ nguyên version.

Các luồng snapshot và incremental có kiểm tra hash để hỗ trợ tính đồng bộ. Online search không tự thực hiện đầy đủ mọi kiểm chứng provenance đó ở mỗi request.

### 6.13. Không có nhãn loài trong công thức tìm kiếm

Nhãn từ folder hoặc metadata được lưu trong `species`.

Trong runtime:

- Không dùng nhãn để huấn luyện classifier.
- Không dùng predicted species làm hard filter.
- Không thưởng điểm vì hai ảnh cùng `species`.
- Không yêu cầu Top-K có cùng nhãn.

Ảnh khác loài nhưng có descriptor gần vẫn có thể đứng cao. Điều này phù hợp với cơ chế retrieval hiện tại, dù chưa chắc tương ứng hoàn toàn với đánh giá thị giác của con người.

### 6.14. Query trùng gallery chưa tự bị loại

`search_similar_images()` nhận bytes ảnh, không nhận ID của record query trong gallery.

`rank()` không kiểm tra để loại record trùng ảnh đầu vào.

Vì vậy khi thử bằng chính ảnh gallery, kết quả có thể chứa ảnh đó. Nếu triển khai đánh giá leave-one-out, việc loại self-match phải được thực hiện ở chương trình đánh giá riêng.

### 6.15. Tie-breaking không được bảo đảm theo ID trên web

Python sort là stable: các candidate hòa điểm giữ thứ tự đầu vào.

Tuy nhiên truy vấn gallery trong web service không có `ORDER BY`.

Việc sắp theo ID trong `search.py` chỉ áp dụng cho mẫu tham chiếu của phần giải thích, không thay đổi thứ tự candidate đưa vào ranking.

Do đó không được khẳng định mọi tie trên web luôn ưu tiên ID nhỏ hơn.

### 6.16. CHECK và kiểm tra NumPy có phạm vi khác nhau

Ràng buộc DB kiểm tra:

- Mảng một chiều.
- Đúng cardinality.
- Quan hệ khóa và tính duy nhất.

`FeatureBundle.validate()` kiểm tra:

- Shape NumPy đúng.
- Không có NaN/Inf.

Không nên gọi một CHECK cardinality là kiểm chứng đầy đủ mọi giá trị descriptor.

### 6.17. Những giới hạn không thể suy ra chỉ từ mã nguồn

Mã nguồn cho biết hệ thống tính toán như thế nào, nhưng tự nó không chứng minh:

- Từng mask chính xác về mặt hình học.
- Từng tên loài trong metadata đúng về sinh học.
- Trọng số hiện tại là tối ưu.
- Thêm một descriptor chắc chắn cải thiện chất lượng retrieval.
- Số chiều cao hơn luôn tốt hơn.
- Một điểm similarity 80% là xác suất hai ảnh cùng loài 80%.

Các kết luận về chất lượng cần thí nghiệm và ground truth phù hợp với mục tiêu đánh giá.

### 6.18. Kết luận đối chiếu

Hệ thống hiện tại là một pipeline CBIR handcrafted:

$$
\text{Ảnh}
\rightarrow
\text{EXIF và segmentation}
\rightarrow
\text{chuẩn hóa hình học}
\rightarrow
\text{7 descriptor}
\rightarrow
\text{StandardScaler chọn lọc}
\rightarrow
\text{khoảng cách descriptor}
\rightarrow
\text{fusion theo nhóm}
\rightarrow
\text{p95}
\rightarrow
\text{điểm tương đồng}
\rightarrow
\text{Top-K}.
$$

Phần lớn tham số trong đặc tả tham chiếu khớp với code đã đọc. Sai khác công thức trực tiếp đáng chú ý nhất là **điểm chọn instance YOLO có căn bậc hai của tỉ lệ diện tích**.

Ba ý cần trình bày nhất quán khi bảo vệ:

1. **Trích xuất:** mỗi descriptor đo một khía cạnh ngoại hình, có cách chuẩn hóa nội tại riêng.
2. **So sánh:** dùng Chi-square cho histogram và Euclidean cho năm descriptor còn lại, sau đó chuẩn hóa khoảng cách nhóm bằng p95.
3. **Quyết định kết quả:** điểm Overall được tính bằng fusion có trọng số; Python sort giảm dần để chọn Top-K. Nhãn loài không quyết định thứ hạng.
