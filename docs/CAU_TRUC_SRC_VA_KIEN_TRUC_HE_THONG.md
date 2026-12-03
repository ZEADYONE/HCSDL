# Cấu trúc mã nguồn và kiến trúc hệ thống Bird CBIR

> Cập nhật hoạt động 03/12/2026: `bird_cbir_clean_v3_7features`, 1402 ảnh, PNG 224×224,
> version `v11-224-exif-7f`, artifact `models/dataset_v2_224/`, ảnh
> `data/processed_dataset_v2_224/`, snapshot `gallery_v11_7features.jsonl.gz`.
> Layout hiện hành: Color504, Texture46, Shape2987, tổng3537. DB và tệp tham số
> gốc được giữ nguyên. Xem tài liệu bàn giao trong `reports/chuong_3_4_final_20261203/`.
> HOG160 và công thức các descriptor không đổi. Các mô tả 384/1784 bên dưới
> ghi lại profile bàn giao cũ; xem [DATASET_V2_224.md](DATASET_V2_224.md) cho
> cấu hình runtime hiện tại và ranh giới bảo toàn DB cũ.

Project: `D:\PROJECT\BIRD_CBIR_CLEAN`  
Phiên bản ban đầu khi lập tài liệu: `v8-hu7-exif` (02/12/2026); phiên bản hiện hành được ghi ở đầu tài liệu.  
Ngày lập tài liệu: 24/10/2026

## 1. Mục tiêu và phạm vi

Hệ thống lưu trữ và tìm kiếm ảnh chim dựa trên nội dung ảnh (Content-Based Image Retrieval — CBIR). Đầu vào là một ảnh chim; đầu ra mặc định là **5 ảnh có điểm tương đồng cao nhất**, kèm điểm Color, Texture, Shape và ảnh trung gian của truy vấn.

Hệ thống sử dụng YOLO11l-seg để phân đoạn chim, sau đó trích xuất các đặc trưng thủ công về màu sắc, kết cấu và hình học. YOLO không dự đoán loài để lọc kết quả. Trường `species` trong DB chỉ là metadata hiển thị; mã thư mục chưa được xác minh không tự động được coi là tên loài.

Đây là kiến trúc **ứng dụng nguyên khối chia module**: giao diện, API, xử lý ảnh và truy xuất chạy trong cùng ứng dụng Python; PostgreSQL là dịch vụ lưu trữ riêng. Các thư mục bên dưới không phải các microservice độc lập.

## 2. Cây thư mục mã nguồn

```text
BIRD_CBIR_CLEAN/
├── app/                              # Toàn bộ mã nguồn chạy hệ thống
│   ├── __init__.py
│   ├── __main__.py                    # Điểm vào: python -m app
│   ├── cli.py                         # Các lệnh quản trị và chạy pipeline
│   ├── main.py                        # Khởi tạo FastAPI, router, static mounts
│   ├── config.py                      # Đọc .env, kiểm tra cấu hình/trọng số
│   ├── database.py                    # Engine, Session, Base, tạo DB/bảng
│   ├── pipeline.py                    # Điều phối xử lý → feature → ranking
│   │
│   ├── preprocessing/                 # Tiền xử lý ảnh
│   │   ├── core.py                    # Đọc ảnh, YOLO, mask, crop, resize/pad
│   │   ├── orientation.py             # Lật ngang ảnh và mask khi được yêu cầu
│   │   └── visualization.py           # Xuất ảnh minh họa/debug đặc trưng
│   │
│   ├── features/                      # Các bộ trích xuất đặc trưng
│   │   ├── color.py                   # Global HSV + Spatial HSV
│   │   ├── texture.py                 # GLCM 10 chiều
│   │   ├── gabor.py                   # Gabor đa tỉ lệ, đa hướng
│   │   ├── shape.py                   # BBox Silhouette Grid
│   │   ├── hu.py                      # Hu Moments và signed-log
│   │   ├── hog.py                     # Histogram of Oriented Gradients
│   │   ├── extractor.py               # Ghép thành FeatureBundle, kiểm tra vector
│   │   └── normalization.py           # Fit/load/transform scaler GLCM/Gabor/Hu
│   │
│   ├── datasets/                      # Quản lý dữ liệu gallery
│   │   ├── rebuild.py                 # Lập gallery ban đầu, fit artifact
│   │   ├── incremental.py             # Chuẩn bị batch và bổ sung ảnh an toàn
│   │   └── snapshot.py                # Khôi phục snapshot vào DB rỗng
│   │
│   ├── retrieval/                     # Tính khoảng cách và tìm ảnh tương đồng
│   │   ├── similarity.py             # Distance, p95, trọng số, similarity
│   │   └── search.py                 # Luồng upload → query DB → Top-K
│   │
│   ├── models/                        # SQLAlchemy ORM: cấu trúc bảng DB
│   │   ├── image.py                   # ImageRecord → bảng images
│   │   └── feature.py                 # ImageFeature → bảng image_features
│   ├── schemas/                       # Kiểu dữ liệu HTTP/Pydantic
│   │   ├── image.py
│   │   └── search.py                  # SearchResponse, SearchResult, SearchDebug
│   ├── routes/                        # Các HTTP endpoint
│   │   ├── web.py                     # Trang chủ và trang kết quả HTML
│   │   └── api.py                     # API tìm kiếm, ảnh, health, stats
│   ├── templates/                     # HTML kết xuất bằng Jinja2
│   │   ├── index.html
│   │   └── results.html
│   └── static/                        # Tài nguyên giao diện, không chứa gallery
│       ├── css/style.css
│       ├── js/app.js
│       └── favicon.svg
│
├── data/                              # Dữ liệu ảnh và snapshot
│   ├── processed/                     # PNG gallery đã tiền xử lý
│   ├── queries/                       # Original/processed/mask của truy vấn
│   ├── debug/                         # Ảnh debug khi bật DEBUG_FEATURES
│   └── snapshots/gallery_exif_balanced_1784.jsonl.gz     # Metadata + vector + hash dùng khôi phục
├── models/                            # Artifact xử lý ảnh, KHÁC app/models/
│   ├── yolo11l-seg.pt
│   ├── glcm_scaler.joblib
│   ├── gabor_scaler.joblib
│   ├── hu_scaler.joblib
│   └── distance_stats_exif_balanced_1784.json
├── tests/                             # Kiểm thử các module và hồi quy
│   └── fixtures/                      # Mẫu feature/Top-5 đối chiếu với bản cũ
├── docs/                              # Kiến trúc, đặc trưng, migration, audit
├── runs/                              # Manifest, staged vectors, kết quả kiểm thử
├── .vscode/                           # Cấu hình interpreter/debug của IDE
├── .env                               # Cấu hình riêng, có bí mật kết nối
├── .env.example                       # Mẫu cấu hình, không có mật khẩu thật
├── .gitignore
├── pyproject.toml                     # Cấu hình kiểm thử/công cụ
├── requirements.txt                   # Thư viện runtime
├── requirements-dev.txt               # Thư viện kiểm thử
├── requirements.lock.txt              # Phiên bản dependency môi trường bàn giao
├── setup.ps1                          # Tạo .venv riêng, cài thư viện, kiểm tra DB
├── start.ps1                          # Chạy web bằng .venv riêng
└── README.md                          # Hướng dẫn sử dụng
```

Các package Python có `__init__.py`; cây trên chỉ ghi một số file này để tránh lặp. `.venv/` được tạo khi chạy setup, không được sao chép từ project cũ. Các thư mục cache không thuộc cấu trúc nghiệp vụ.

Phân biệt hai thư mục dễ nhầm:

- `app/models/`: **mã Python** mô tả bảng PostgreSQL.
- `models/`: **file artifact** YOLO, scaler và thống kê khoảng cách.

## 3. Kiến trúc tổng thể

```text
                   Người dùng / Người quản trị
                          │              │
                 Trình duyệt / API       CLI: python -m app
                          │              │
                  routes/web, api        cli.py
                          │              │
                  retrieval/search       datasets hoặc pipeline
                          └──────┬───────┘
                                 │
                      BirdCBIRPipeline
                                 │
             ┌───────────────────┼───────────────────┐
             ▼                   ▼                   ▼
      preprocessing         features            retrieval
      YOLO + mask           descriptor          distance + fusion
      crop/resize/pad       normalization       ranking Top-K
             │                   │                   │
             └───────────────────┼───────────────────┘
                                 │
                    SQLAlchemy + PostgreSQL
                    metadata + vector gallery

       File system: models/ (artifact), data/ (ảnh), runs/ (batch/audit)
```

Sơ đồ thể hiện các phụ thuộc nghiệp vụ, không có nghĩa mọi endpoint đều chạy toàn bộ pipeline. Ví dụ `/api/stats` chỉ đọc DB; lệnh `preprocess` chỉ xử lý ảnh và ghi file, không ghi DB.

### Các lớp trách nhiệm

| Lớp | Thành phần | Trách nhiệm |
|---|---|---|
| Giao tiếp | `routes/`, `templates/`, `static/`, `cli.py` | Nhận yêu cầu, kiểm tra tham số, hiển thị/định dạng đầu ra. |
| Điều phối | `pipeline.py`, `retrieval/search.py`, `datasets/` | Quy định thứ tự công việc, kết nối thuật toán với DB và file. |
| Thuật toán | `preprocessing/`, `features/`, `retrieval/similarity.py` | Xử lý ảnh, biểu diễn nội dung, đo khoảng cách và xếp hạng. |
| Lưu trữ và cấu hình | `database.py`, `app/models/`, `config.py` | Kết nối DB, schema, transaction và tham số vận hành. |

Module đặc trưng không truy vấn DB hoặc gọi YOLO. Công thức khoảng cách không nằm trong HTML/router. CLI và web dùng chung `BirdCBIRPipeline`, tránh duy trì hai phiên bản thuật toán khác nhau.

## 4. Chức năng và dữ liệu vào/ra của từng module

| Module | Hàm/lớp chính | Đầu vào | Đầu ra / tác dụng |
|---|---|---|---|
| `config.py` | `Settings`, `get_settings()` | `.env`, biến môi trường, giá trị mặc định | Cấu hình được kiểm tra; đường dẫn tương đối được gắn với root project. |
| `database.py` | `SessionLocal`, `get_db()`, `create_tables()` | Cấu hình PostgreSQL | SQLAlchemy Session, schema và vòng đời kết nối. |
| `preprocessing/core.py` | `YoloBirdSegmenter`, `preprocess_array()`, `normalize_bird()` | Ảnh BGR/BGRA, cờ nguồn và cấu hình | `ProcessedBird`: ảnh chuẩn hóa, mask, chất lượng mask, thông tin crop. |
| `preprocessing/orientation.py` | `normalize_orientation()` | Ảnh, mask, cờ lật ngang | Ảnh và mask cùng hướng sau thao tác được yêu cầu. |
| `preprocessing/visualization.py` | `save_debug_outputs()` | Ảnh/mask đã xử lý | File minh họa trung gian phục vụ debug. |
| `features/extractor.py` | `BirdFeatureExtractor.extract()` | Ảnh chuẩn hóa và mask | `FeatureBundle(color, texture, shape)` thô. |
| `features/normalization.py` | `FeatureNormalizers.fit/load/transform()` | Bundle và scaler | Bundle đã chuẩn hóa số; không đổi chiều/layout. |
| `pipeline.py` | `BirdCBIRPipeline` | Ảnh hoặc vector, cấu hình, artifact | Điều phối `process()`, `normalize()`, `fit_dataset()`, `rank()`. |
| `retrieval/similarity.py` | `component_distances()`, `effective_weights()`, `similarities()` | Hai bundle, stats p95, chất lượng mask | Khoảng cách nhóm, trọng số hiệu dụng, điểm tổng và điểm nhóm. |
| `retrieval/search.py` | `search_similar_images()` | Bytes ảnh upload, DB Session, Top-K | `SearchResponse`, đồng thời lưu ảnh truy vấn trung gian. |
| `datasets/rebuild.py` | `collect_images()`, `index_dataset()` | Folder ảnh gallery ban đầu | Ảnh chuẩn hóa, vector DB, scaler và p95 được fit. CLI chỉ cho chạy rebuild khi DB rỗng. |
| `datasets/incremental.py` | `prepare()`, `commit_prepared()` | Folder ảnh mới, gallery/artifact hiện có | Batch có hash, PNG và vector; sau kiểm tra mới INSERT vào DB. |
| `datasets/snapshot.py` | `read_snapshot()`, `restore_snapshot()` | Snapshot, ảnh và artifact tương ứng | Khôi phục metadata/vector vào DB rỗng; không trích xuất hay fit lại. |
| `app/models/` | `ImageRecord`, `ImageFeature` | Metadata và ba vector | Bản ghi hai bảng liên kết 1–1. |
| `schemas/search.py` | `SearchResult`, `SearchResponse` | Dữ liệu kết quả nghiệp vụ | Kiểu JSON được kiểm tra bằng Pydantic. |
| `routes/web.py` | `index()`, `search_page()` | HTTP GET/POST | Trang HTML của ứng dụng. |
| `routes/api.py` | `search_api()`, `image_file()`, `health()`, `stats()` | HTTP upload/ID | JSON, file PNG, tình trạng kết nối và thống kê. |
| `cli.py` | `parser()`, `run()`, `main()` | Tham số dòng lệnh | Thực thi nghiệp vụ, JSON/manifest và mã thoát. |

## 5. Bốn luồng vận hành

### 5.1. Xây dựng gallery ban đầu

```text
Folder ảnh
  → collect_images
  → tiền xử lý từng ảnh
  → trích đặc trưng thô
  → fit scaler GLCM/Gabor/Hu trên gallery ban đầu
  → transform vector
  → fit thống kê p95 từ các cặp gallery
  → lưu artifact + PNG + metadata/vector DB
```

Lệnh `index --mode rebuild` là chế độ khởi tạo, không phải cách bổ sung ảnh vào DB đang có dữ liệu. Việc fit làm thay đổi hệ quy chiếu của vector, vì vậy không dùng scaler mới với vector cũ chưa được chuyển đổi đồng bộ.

### 5.2. Bổ sung ảnh mới vào gallery hiện có

```text
Folder ảnh mới
  → prepare: kiểm tra trùng đường dẫn/nội dung file
  → tiền xử lý và trích đặc trưng
  → transform bằng scaler hiện có
  → lưu PNG, vector batch, manifest và hash
  → commit_prepared: xác minh batch/artifact/gallery không đổi
  → INSERT trong transaction, giữ nguyên các vector cũ
```

Append không fit lại scaler hoặc p95. `--prepare-only` cho phép dừng trước bước ghi DB. Chống trùng nội dung file không đồng nghĩa phát hiện được mọi ảnh gần trùng về thị giác.

### 5.3. Truy xuất ảnh mới

```text
Upload ảnh
  → kiểm tra định dạng/kích thước upload và giải mã
  → YOLO-seg, làm sạch/kiểm tra mask
  → crop, resize giữ tỉ lệ, đặt giữa canvas 384×384
  → trích raw FeatureBundle
  → transform bằng scaler đã lưu
  → đọc toàn bộ vector DB có feature_version tương thích
  → tính distance Color / Texture / Shape
  → chuẩn hóa distance theo p95
  → fusion với trọng số và chất lượng mask
  → sắp giảm dần similarity, lấy Top-5
  → lưu original/processed/mask của query
  → trả HTML hoặc JSON + URL ảnh
```

Truy vấn **không fit lại scaler, không chèn ảnh vào gallery và không sửa vector DB**. Nó có ghi ảnh xem trước vào `data/queries/`.

Kết quả được tìm bằng so sánh đầy đủ trên gallery tương thích trong Python. Bản hiện tại không dùng pgvector/ANN và không thực hiện phép tìm nearest-neighbor bên trong PostgreSQL.

Runtime không tự loại ảnh giống hệt query nếu ảnh đó đã có trong gallery; ảnh này có thể đạt similarity bằng 1. Việc loại chính ảnh truy vấn là quy tắc riêng cần áp dụng trong thí nghiệm đánh giá, không phải hành vi mặc định của demo.

### 5.4. Khôi phục dữ liệu đóng gói

`restore` kiểm tra version, layout vector, hash scaler/stats và ảnh, rồi khôi phục ID, metadata, vector cùng đường dẫn processed của project mới. Chỉ chấp nhận khi cả hai bảng rỗng. Đây là sao chép dữ liệu đã trích xuất, không phải chạy lại YOLO trên 1.784 ảnh.

## 6. Tiền xử lý và cấu trúc đặc trưng

### 6.1. Tiền xử lý

- Với ảnh gốc: YOLO11l-seg tạo mask chim; sau đó làm sạch và kiểm tra mask.
- Với nguồn đã tiền xử lý được khai báo qua CLI: dùng alpha hoặc suy mask từ nền hằng theo nhánh riêng; không mặc định mọi ảnh đều đã tách nền.
- Crop theo đối tượng có padding, resize giữ tỉ lệ, đặt giữa canvas vuông. Kích thước cấu hình bàn giao là 384×384.
- Hướng đầu/đuôi không được suy đoán tự động. `ORIENTATION_MODE=none` giữ hướng đầu vào; thao tác lật ngang là lựa chọn chủ động, áp dụng đồng thời lên ảnh và mask.
- Mỗi descriptor có thể dùng ảnh nội bộ khác kích thước canvas; ví dụ HOG dùng 160×160. Điều đó không thay đổi PNG gallery 384×384.

### 6.2. Layout vector

Các khoảng chỉ số bên dưới theo cú pháp Python `[start:end]`, không bao gồm `end`.

| Nhóm | Descriptor | Số chiều | Vị trí trong vector nhóm | Giá trị thông tin |
|---|---|---:|---|---|
| Color | Global HSV | 288 | `color[0:288]` | Phân bố màu toàn chim. |
| Color | Spatial HSV | 216 | `color[288:504]` | Phân bố màu theo ba vùng trái/giữa/phải của bbox. |
| Texture | GLCM | 10 | `texture[0:10]` | Thống kê quan hệ cặp mức xám. |
| Texture | Gabor | 36 | `texture[10:46]` | Đáp ứng kết cấu theo hướng và tỉ lệ. |
| Shape | BBox Silhouette | 64 | `shape[0:64]` | Occupancy hình thể có vị trí trên lưới 8×8. |
| Shape | Hu Moments | 7 | `shape[64:71]` | Moment hình học tổng thể, biến đổi signed-log. |
| Shape | HOG | 2916 | `shape[71:2987]` | Phân bố gradient cục bộ có vị trí, cả đường bao và cấu trúc bên trong. |

Tổng layout hiện hành: **504 + 46 + 2987 = 3537 chiều**, không có vị trí dự phòng. Indexing, append, restore và truy vấn dùng cùng cấu trúc. Phiên bản kiểm soát sự tương thích; các gói dữ liệu cũ phải được chuyển đổi và kiểm chứng riêng, không nạp thẳng vào hệ hiện hành.

### 6.3. Các bước chuẩn hóa khác nhau

1. Histogram HSV được chuẩn hóa L1 ngay trong bộ trích xuất tương ứng.
2. GLCM, Gabor và Hu được transform bằng các StandardScaler đã fit: `z=(x−μ_fit)/s_fit`.
3. HOG có chuẩn hóa block L2-Hys; Silhouette biểu diễn occupancy của mask.
4. Khoảng cách nhóm sau khi kết hợp descriptor tiếp tục được chuẩn hóa theo p95 trước khi fusion.

Không nên gọi tất cả các bước này là “chuẩn hóa toàn vector về [0,1]”: vector sau StandardScaler có thể chứa giá trị âm, còn bước clip [0,1] được áp dụng cho khoảng cách nhóm.

## 7. Đo khoảng cách và kết hợp điểm

Mã tương ứng: `app/retrieval/similarity.py`.

- HSV: half chi-square, `0.5 × Σ((x−y)²/(x+y+ε))`.
- Spatial HSV: trung bình khoảng cách của ba vùng.
- GLCM, Gabor, Silhouette, Hu và HOG: Euclidean trên biểu diễn tương ứng.
- Trong mỗi nhóm, cộng các khoảng cách descriptor theo subweights trong cấu hình.
- Chuẩn hóa mỗi khoảng cách nhóm: `d_norm = clip(d_group/(p95_group+ε), 0, 1)`. Không trừ p5.
- Trọng số nhóm hiệu dụng được chuẩn hóa từ `(WEIGHT_COLOR, WEIGHT_TEXTURE, WEIGHT_SHAPE × mask_quality)`.
- Điểm tổng: `similarity = 1 − Σ(W_effective_group × d_norm_group)`.

Điểm Color/Texture/Shape hiển thị là `1−d_norm` của từng nhóm, không phải phần trăm đóng góp tuyệt đối vào điểm tổng. Similarity là thang điểm thiết kế, không phải xác suất cùng loài.

`get_settings()` có cache. Khi sửa `.env`, cần khởi động lại tiến trình. Đổi subweights có thể làm thay đổi phân bố khoảng cách nhóm, do đó phải xem xét lại stats p95 tương ứng; không tự dùng artifact thí nghiệm với scaler/vector production khác hệ quy chiếu.

## 8. Kiến trúc lưu trữ

### 8.1. PostgreSQL

DB đang dùng là `bird_cbir_clean_v3_7features`. Các vector được lưu bằng PostgreSQL `REAL[]`, không phải file ảnh nhị phân và không phải kiểu vector của extension pgvector. Các DB của profile trước được giữ riêng để khôi phục.

```text
images                         image_features
-------------------------      -------------------------
id (PK)                 1 ── 1 image_id (FK, UNIQUE)
file_name                      id (PK)
file_path (UNIQUE)             color_vector: REAL[]
processed_path                 texture_vector: REAL[]
species (nullable)             shape_vector: REAL[]
width, height                  feature_version
created_at                     created_at
```

| Dữ liệu | Nơi lưu | Ghi chú |
|---|---|---|
| Metadata, đường dẫn và version | PostgreSQL | Hai model ORM trong `app/models/`. |
| Ba nhóm vector đã chuẩn hóa | PostgreSQL | Quan hệ 1–1 qua `image_id`; FK có `ON DELETE CASCADE`. |
| PNG gallery | `data/processed/` | DB tham chiếu bằng `processed_path`; kích thước PNG không nên suy từ metadata kích thước ảnh nguồn. |
| Ảnh gốc/processed/mask của query | `data/queries/<token>/` | Phục vụ qua static mount `/queries`. |
| YOLO, scaler và stats | `models/` | Phải đồng bộ với công thức/version/vector. |
| Snapshot portable | `data/snapshots/gallery_exif_balanced_1784.jsonl.gz` | Metadata/vector và hash; các PNG được đóng gói riêng trong `data/processed/`. |
| Batch append và manifest | `runs/` | Dùng kiểm tra, commit và truy vết lỗi. |

`file_path` giữ thông tin nguồn gốc ảnh; truy xuất ảnh hiển thị dùng `processed_path`. Bản sao đã khôi phục có processed path trỏ vào project mới, không dùng PNG từ thư mục project cũ.

### 8.2. Tính tương thích

Giữ đồng bộ ba phần: **công thức/layout vector — scaler/stats — FEATURE_VERSION**. Nếu đổi số chiều hoặc cách trích xuất, không chỉ sửa query rồi so với vector gallery cũ. Cần kế hoạch cập nhật artifact và vector tương ứng.

## 9. Giao diện HTTP và dòng lệnh

### 9.1. Endpoint chính

| Method | Đường dẫn | Chức năng |
|---|---|---|
| GET | `/` | Trang chủ upload ảnh. |
| POST | `/search` | Trả trang HTML kết quả. |
| POST | `/api/search` | Nhận multipart upload `image`, `top_k`, `flip_horizontal`; trả JSON. |
| GET | `/api/images/{image_id}` | Đọc PNG gallery từ processed path. |
| GET | `/api/health` | Kiểm tra kết nối DB và sự hiện diện artifact tìm kiếm. |
| GET | `/api/stats` | Số ảnh, số giá trị metadata và kích thước vector. |
| GET | `/queries/...` | Ảnh trung gian của truy vấn. |
| GET | `/static/...` | CSS, JavaScript và tài nguyên giao diện. |
| GET | `/docs` | Swagger UI của FastAPI. |

Web/API mặc định Top-5 và chấp nhận các mức 5, 10, 20. CLI nhận Top-K nguyên dương. `species_count` của API là số giá trị metadata khác nhau, không phải số loài đã được chuyên gia xác minh.

### 9.2. Lệnh vận hành

```powershell
# Chạy từ D:\PROJECT\BIRD_CBIR_CLEAN
.\setup.ps1
.\start.ps1

# Sau khi kích hoạt .venv riêng, hoặc dùng interpreter có đủ dependencies
python -m app --help
python -m app check --full
python -m app preprocess --input "D:\du-lieu\anh-goc" --output "data\preprocessed\batch_moi"
python -m app index --dataset "D:\du-lieu\anh-moi" --mode append
python -m app search "D:\du-lieu\chim.jpg" --top-k 5
python -m pytest
```

`setup.ps1` tạo môi trường Python riêng và cài dependency; bước cài cần Internet. Web mặc định chạy tại `http://127.0.0.1:8001`. Không chạy restore lại khi DB đã có gallery.

## 10. Kiểm thử và giới hạn của bản hiện tại

Theo biên bản `docs/verification.json` ngày 24/10/2026:

- Đã sao chép 1.784 ảnh và 1.784 bộ vector sang DB riêng.
- Vector sao chép khớp snapshot, hash 1.784 PNG được kiểm tra.
- 36 bài kiểm thử đạt; raw/normalized feature của 8 mẫu khớp bản gốc.
- Top-5 và điểm của 8 truy vấn vector đối chiếu khớp chính xác bản gốc.
- Đã chạy HTTP search bằng YOLO thực, nhận 5 kết quả và ảnh trung gian.
- DB nguồn, mã nguồn, cấu hình và artifact gốc không thay đổi.

Đây là kiểm thử tính đúng đắn khi tách project, **không phải chứng minh độ chính xác truy xuất trên mọi ảnh**. Thời gian HTTP còn bao gồm xử lý ảnh, đọc DB, trích feature và I/O; không đồng nhất với thời gian ranking vector đã nạp sẵn.

Các giới hạn quan trọng:

- Tìm kiếm toàn gallery trong Python sẽ tăng chi phí khi số ảnh lớn.
- Chất lượng mask, tư thế, độ phân giải, ánh sáng và vị trí bộ phận vẫn ảnh hưởng descriptor.
- Không tự xác định hướng đầu/đuôi và không bảo đảm các ảnh đầu ra đều cùng loài.
- Không có classifier dự đoán loài/hard filter trong pipeline này.
- Chưa mô tả cơ chế xác thực/phân quyền cho triển khai công khai; cấu hình chạy mặc định phục vụ demo cục bộ.
- Phải bảo vệ `.env`; không đưa mật khẩu DB vào báo cáo hoặc commit Git.

## 11. Thứ tự đọc code được khuyến nghị

1. `app/cli.py` và `app/main.py`: hệ thống được khởi động và gọi như thế nào.
2. `app/pipeline.py`: thứ tự xử lý chung cho indexing và retrieval.
3. `app/preprocessing/core.py`: ảnh/mask được tạo và chuẩn hóa ra sao.
4. `app/features/extractor.py`, rồi từng descriptor: nội dung vector.
5. `app/features/normalization.py`: cách đồng bộ hệ quy chiếu query/gallery.
6. `app/retrieval/similarity.py`: khoảng cách, p95 và điểm cuối.
7. `app/retrieval/search.py`: nối pipeline với gallery và kết quả HTTP.
8. `app/datasets/`, `app/models/`, `app/database.py`: quản trị dữ liệu.
9. `app/routes/`, `app/templates/`, `app/static/`: lớp giao diện.

Tài liệu bổ sung: [mapping đặc trưng](FEATURES.md), [ghi chú chuyển project](MIGRATION.md), [biên bản kiểm chứng](verification.json), [hướng dẫn sử dụng](../README.md).
