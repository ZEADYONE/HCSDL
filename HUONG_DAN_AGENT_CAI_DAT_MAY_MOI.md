# Hướng dẫn agent thiết lập Bird CBIR trên máy khác

Ngày đối chiếu máy nguồn: 07/12/2026, múi giờ Asia/Saigon.

## 1. Nhiệm vụ dành cho agent nhận bàn giao

Bạn là agent kỹ thuật làm việc trên **máy đích**, trong thư mục gốc **BIRD_CBIR_CLEAN**. Hãy thiết lập môi trường, khôi phục dữ liệu và kiểm chứng hệ thống chạy được, không chỉ đưa ra hướng dẫn chung.

Mục tiêu là tái lập hệ thống hiện tại: **tiền xử lý → trích xuất bảy bộ đặc trưng → chuẩn hóa → lưu PostgreSQL → truy xuất Top-5**. Ưu tiên khôi phục các vector đã lưu, **không chạy lại YOLO trên toàn dataset, không trích xuất lại và không fit lại scaler/p95** khi snapshot còn đầy đủ.

Phạm vi an toàn:

- Chỉ cài đặt/cấu hình môi trường trên máy đích và dùng một DB đích riêng.
- Không kết nối để sửa máy nguồn. Không tự DROP/TRUNCATE database hoặc ghi đè dữ liệu có sẵn trên máy đích.
- Không thay công thức, trọng số, kích thước ảnh hay layout vector để vượt qua lỗi cài đặt.
- Không sao chép `.venv` từ máy cũ. Không công khai `.env`, mật khẩu hoặc chuỗi kết nối đầy đủ.
- Nếu thiếu mã nguồn, model, ảnh, snapshot hoặc thông tin đăng nhập, chỉ rõ thứ còn thiếu và yêu cầu người dùng cung cấp. Không tạo dữ liệu giả hoặc thay snapshot bằng một gallery khác.
- Nếu bắt buộc thay phiên bản thư viện, phải giải thích, kiểm chứng tính tương thích và báo cáo sai lệch; không âm thầm nâng/hạ cấp toàn bộ.

Hãy đọc hết tài liệu trước khi thực hiện. Các đường dẫn `D:\PROJECT\...` dưới đây mô tả máy nguồn, **không bắt buộc tồn tại trên máy đích**.

## 2. Trạng thái đã xác minh trên máy nguồn

| Thành phần | Giá trị |
|---|---|
| Project đang dùng | `D:\PROJECT\BIRD_CBIR_CLEAN`, không phải `TEST CSDL` |
| Hệ điều hành/môi trường tham chiếu | Windows x64; Python **3.14.7** |
| PostgreSQL | **18.6**, cài trực tiếp trên Windows, không dùng Docker cho DB này |
| Dịch vụ PostgreSQL trên máy nguồn | `postgresql-x64-18` |
| Địa chỉ DB | `localhost:5432` |
| Tên DB nguồn hiện hành | `bird_cbir_clean_v3_7features` |
| Dữ liệu DB | **1402** bản ghi `images`, **1402** bản ghi `image_features` |
| Danh mục dataset | **33 loài**, có **19 ảnh Setophaga tigrina** |
| Phiên bản vector | `v11-224-exif-7f` |
| Tiền xử lý | EXIF đúng một lần → YOLO11l-seg → làm sạch mask → crop/pad giữ tỷ lệ **224×224** |
| Hướng ảnh | `ORIENTATION_MODE=none`, không tự đoán/lật đầu–đuôi |
| HOG riêng | **160×160**, 2916 chiều; không nhầm với kích thước ảnh tiền xử lý |
| Tổng vector | **3537 chiều** = Color **504** + Texture **46** + Shape **2987** |
| PostgreSQL lưu vector | Mảng `REAL[]` gốc; **không cần extension pgvector** cho cài đặt hiện tại |
| Tìm kiếm | Python đọc ứng viên từ PostgreSQL, tính khoảng cách và xếp hạng; không có classifier/hard filter theo loài hoặc ANN |
| Web mặc định | `http://127.0.0.1:8001` |

Python dùng để kiểm chứng trên máy nguồn có thể nằm trong môi trường của project cũ. Máy đích phải tạo `.venv` riêng trong CLEAN, **không dùng đường dẫn interpreter của TEST CSDL**.

Các phiên bản thư viện quan trọng quan sát được: SQLAlchemy 2.0.54, psycopg 3.3.6, NumPy 2.5.3, OpenCV 5.0.0.93, Scikit-image 0.26.0, Scikit-learn 1.9.1, PyTorch 2.14.0, Ultralytics 8.4.157. Danh sách đầy đủ nằm trong `requirements.lock.txt`; đây là môi trường tham chiếu, không phải cam kết mọi index hoặc nền tảng đều cung cấp đủ wheel tương ứng.

## 3. Những gì phải nhận từ máy nguồn

**File Markdown này không chứa mã nguồn, ảnh, model hoặc vector. Nhận mỗi tài liệu này sẽ chưa đủ triển khai.**

### 3.1. Bộ tối thiểu để chạy đúng gallery hiện tại

Giữ cấu trúc tương đối sau trong project trên máy đích:

```text
BIRD_CBIR_CLEAN/
├── app/                              # Toàn bộ, gồm templates/ và static/
├── .env.example
├── requirements.txt
├── requirements.lock.txt
├── requirements-dev.txt
├── pyproject.toml
├── setup.ps1
├── start.ps1
├── models/
│   ├── yolo11l-seg.pt
│   └── dataset_v2_224/
│       ├── glcm_scaler.joblib
│       ├── gabor_scaler.joblib
│       ├── hu_scaler.joblib
│       ├── distance_stats.json
│       └── profile.json
└── data/
    ├── processed_dataset_v2_224/       # Đủ 1402 PNG; giữ nguyên mọi đường dẫn con
    └── snapshots/
        └── gallery_v11_7features.jsonl.gz
```

Nên chuyển thêm `tests/` **gồm cả `tests/fixtures/`** và toàn bộ các tệp nhỏ trong `models/` nếu muốn chạy đầy đủ kiểm thử, vì kiểm thử parity lịch sử còn dùng scaler ở gốc `models/`. Các model/scaler cũ không được chọn làm cấu hình chạy mới.

Không cần chuyển `.venv/`, cache, lịch sử truy vấn `data/queries/`, `data/debug/`, các đợt thí nghiệm hoặc báo cáo lớn để chạy ứng dụng. Không cần cài những thư viện dựng báo cáo Word nếu chỉ chạy CBIR.

### 3.2. Cảnh báo Git và file ZIP

`.gitignore` đang bỏ qua ít nhất:

- `data/processed_dataset_v2_224/`;
- `data/snapshots/*.gz`;
- `models/*.pt`, các scaler `.joblib`;
- `.env`, `.venv/` và `runs/`.

Vì vậy, **clone repository hoặc nhận source ZIP từ Git chưa chắc có dữ liệu/model**. Phải nhận các tài nguyên bị bỏ qua bằng một gói tệp riêng và kiểm tra lại.

Máy nguồn hiện có `data.zip`: kiểm tra danh sách trong ZIP cho thấy có `data/processed_dataset_v2_224/` với 1402 PNG và snapshot v11. ZIP cũng chứa dữ liệu lịch sử khác. Nếu được cung cấp ZIP này, giải nén vào thư mục kiểm tra mới rồi chỉ chọn các đường dẫn đúng; không ghi đè một project đang có dữ liệu. Sự có mặt trong ZIP chưa thay thế bước kiểm tra hash ở mục 6. ZIP dữ liệu không thay cho model và scaler trong `models/`.

### 3.3. Dataset ngoài project là tùy chọn cho khôi phục

Trên máy nguồn hiện có:

| Thư mục | Nội dung |
|---|---|
| `D:\PROJECT\DATA_SET` | 1402 PNG RGBA đã chuẩn hóa 224×224, tổ chức theo 33 loài |
| `D:\PROJECT\DATA_SET_GOC_20261207` | 1407 ảnh JPEG gốc và các tệp phụ trợ trước chuẩn hóa |
| `D:\PROJECT\DATA_SET_MASK_224_20261207` | 1402 mask PNG tương ứng |

Năm ảnh gốc không tạo được mask đủ tin cậy không thuộc gallery 1402 vector; không tự thêm bằng mask toàn ảnh. Nếu cần chuyển cả dataset để nghiên cứu/bổ sung dữ liệu, nhận thêm các thư mục này. **Không cần chúng để khôi phục và phục vụ gallery từ snapshot** nếu đủ PNG nội bộ của project.

Không thay `data/processed_dataset_v2_224/` bằng `DATA_SET` chỉ vì hai nơi cùng có 1402 ảnh: đường dẫn tương đối dùng bởi snapshot chưa giống hoàn toàn với danh mục dataset đã đổi tên. Giữ PNG gallery nguyên trạng để restore kiểm tra đúng hash và tìm thấy mọi ảnh.

## 4. Tạo môi trường Python mới

Ưu tiên Windows x64 để gần môi trường tham chiếu. Nếu máy đích là Linux/macOS, phải chuyển cú pháp shell và kiểm tra dependency; không áp nguyên lock Windows một cách máy móc.

Ví dụ thư mục mới là `C:\PROJECT\BIRD_CBIR_CLEAN`. Thay bằng vị trí thực tế do người dùng cung cấp:

```powershell
$projectRoot = 'C:\PROJECT\BIRD_CBIR_CLEAN'
Set-Location -LiteralPath $projectRoot
py -0p
py -3.14 -m venv .venv
$projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
& $projectPython --version
& $projectPython -m pip install -r requirements.lock.txt
& $projectPython -m pip check
```

Chỉ tiếp tục khi từng lệnh thành công. Không cần activate môi trường; dùng đường dẫn interpreter tường minh như trên sẽ tránh lỗi `ModuleNotFoundError: sqlalchemy` do chạy nhầm Python.

Nếu lock không cài được vì thiếu wheel/phiên bản trên nguồn package:

1. Giữ log lỗi, xác nhận Python x64 và nguồn package đang dùng; không giả định cài thành công.
2. Kiểm tra nguồn chính thức và môi trường có thể tái lập được. Không tự tải wheel không rõ nguồn.
3. Nếu phải dùng `requirements.txt`/`requirements-dev.txt` để giải dependency khác, giải thích thay đổi trước; lưu `pip freeze` của môi trường mới và chạy lại các kiểm tra parity. Không ghi đè lock gốc như thể nó đã được tái lập nguyên bản.
4. Scaler `.joblib` phụ thuộc môi trường Scikit-learn; không bỏ qua cảnh báo không tương thích. Chỉ nạp artifact tin cậy từ gói bàn giao đã kiểm tra.

Không mặc định phải có GPU. Trước tiên thiết lập bản chạy được trên CPU; chỉ cấu hình GPU nếu máy đích có driver và wheel PyTorch tương thích, không đổi thuật toán vì thiếu GPU.

`setup.ps1` có thể tự tạo venv/cài dependencies, nhưng nếu `.env` đã tồn tại nó còn gọi `init-db`. Vì vậy ưu tiên các bước tường minh trong tài liệu này để kiểm tra đúng DB đích trước. Nếu chạy `.ps1` bị chặn, dùng `powershell.exe -NoProfile -ExecutionPolicy Bypass -File ...` cho riêng lần chạy; không tự đổi chính sách bảo mật toàn máy.

## 5. PostgreSQL và cấu hình `.env`

### 5.1. PostgreSQL chạy ở đâu?

Máy nguồn dùng PostgreSQL **cài trực tiếp trên Windows**, thư mục chương trình `C:\Program Files\PostgreSQL\18`, dữ liệu ở `C:\Program Files\PostgreSQL\18\data`. **Không chép thư mục data này sang máy khác** để di trú ứng dụng.

Trên máy đích, kiểm tra có dịch vụ phù hợp trước:

```powershell
Get-Service '*postgres*' -ErrorAction SilentlyContinue
Get-NetTCPConnection -LocalPort 5432 -State Listen -ErrorAction SilentlyContinue
```

Nếu chưa có PostgreSQL, cài từ nguồn chính thức bằng quy trình được người dùng cho phép; PostgreSQL 18.x gần môi trường tham chiếu. Nếu máy đã có server đang dùng, không gỡ, dừng hoặc chiếm cổng của nó. Có thể dùng một database riêng trên server phù hợp hoặc xin lựa chọn cổng/instance khác. Không tự đưa DB vào Docker nếu chưa có nhu cầu đó.

pgAdmin chỉ là công cụ quản trị tùy chọn. Không cần pgAdmin hoặc Docker để ứng dụng kết nối PostgreSQL native. Không mở cổng DB ra Internet để thực hiện việc chuyển máy.

### 5.2. Tạo cấu hình cục bộ

Chỉ copy ví dụ khi chưa có `.env`; nếu có, sao lưu và kiểm tra trước khi chỉnh:

```powershell
if (-not (Test-Path -LiteralPath '.env')) {
    Copy-Item -LiteralPath '.env.example' -Destination '.env'
}
```

Sửa `.env` bằng trình soạn thảo. Không gõ dòng `DATABASE_URL=...` như một lệnh PowerShell. Dùng tài khoản/mật khẩu **của máy đích**; không mang mật khẩu máy nguồn sang mặc định.

```ini
DATABASE_URL="postgresql+psycopg://postgres:YOUR_URL_ENCODED_PASSWORD@localhost:5432/bird_cbir_clean_v3_7features"
YOLO_MODEL=models/yolo11l-seg.pt
SCALER_DIR=models/dataset_v2_224
DISTANCE_STATS_PATH=models/dataset_v2_224/distance_stats.json
PROCESSED_DIR=data/processed_dataset_v2_224
QUERY_DIR=data/queries
DEBUG_DIR=data/debug
TARGET_SIZE=224
MASK_MIN_RATIO=0.01
MASK_MIN_DIMENSION=8
MASK_BORDER_FRACTION=0.35
BBOX_PADDING=0.10
MORPHOLOGY_KERNEL=3
YOLO_CONFIDENCE=0.05
ORIENTATION_MODE=none
DEBUG_FEATURES=false
FEATURE_VERSION=v11-224-exif-7f
COLOR_JOINT_WEIGHT=0.90
COLOR_SPATIAL_WEIGHT=0.10
TEXTURE_GLCM_WEIGHT=0.20
TEXTURE_GABOR_WEIGHT=0.80
SHAPE_SILHOUETTE_WEIGHT=0.72
SHAPE_HU_WEIGHT=0.10
SHAPE_HOG_WEIGHT=0.18
WEIGHT_COLOR=0.40
WEIGHT_TEXTURE=0.30
WEIGHT_SHAPE=0.30
MAX_UPLOAD_MB=15
RANDOM_SEED=42
DISTANCE_SAMPLE_PAIRS=20000
```

Nếu mật khẩu có `@`, `:`, `/`, `#`, `%` hoặc ký tự đặc biệt khác, URL-encode thành phần mật khẩu đúng cách hoặc tạo URL bằng thư viện; không thêm dấu gạch chéo tùy ý. Không in URL có mật khẩu ra log. Các đường dẫn tương đối được `app/config.py` giải quyết theo thư mục project, không theo ổ D của máy nguồn.

Nếu tên database trên máy đích đã tồn tại và có dữ liệu, chọn tên DB mới được người dùng chấp nhận. Không xóa database đó để dùng lại tên mặc định.

**Lưu ý tài liệu lịch sử:** README có các phần cũ nói về 384×384, 1784 ảnh, v8/v10 hoặc Texture74. `models/dataset_v2_224/profile.json` cũng lưu thông tin provenance v10/Texture74 nhưng được bảo toàn trong bộ artifact. Đừng sửa file này để làm đẹp thông tin, vì snapshot kiểm tra hash. Cấu hình chạy hiện hành là **v11, 224×224, layout 504/46/2987**, được xác nhận bởi code, `.env` và header snapshot. Không khôi phục slot LBP hoặc đổi `FEATURE_VERSION` về v10 dựa vào provenance.

## 6. Kiểm tra gói tài nguyên và khôi phục DB

### 6.1. Hash tham chiếu

Trên máy nguồn đã kiểm tra snapshot và mọi ảnh/artifact của nó; 1402 ID, vector và nhãn trong snapshot khớp DB đang dùng. Khi chuyển máy, đối chiếu ít nhất:

| Tệp | SHA-256 |
|---|---|
| `data/snapshots/gallery_v11_7features.jsonl.gz` | `7f4afbb55f364331a0f6f4810cd81960452949542a831c5de2e250f652b99904` |
| `models/yolo11l-seg.pt` | `cabe90049795dfc9a370b7934d6dec7f6b9e44a20e573b0ff81b7e205512c872` |
| `models/dataset_v2_224/glcm_scaler.joblib` | `52de414e08e310f845269b68850ca8cfd25e2143471681f18644ac99dd0c4e8c` |
| `models/dataset_v2_224/gabor_scaler.joblib` | `ec8c8d9d26a191d6762c8141f5bf72a4d076c20fb97d939b5e374fd1b317b862` |
| `models/dataset_v2_224/hu_scaler.joblib` | `f58f9961edb47f5e546f351310f9ca602187923221e66cbcb4c8f399f6d55fd1` |
| `models/dataset_v2_224/distance_stats.json` | `144d1a75c9ab83f78a3e98ee3455ac0fa68571576b9470f2220c8704f5b52cd8` |
| `models/dataset_v2_224/profile.json` | `bd7d8070f0ef07fa394c7e396d6b496f0e0db5c94002cba9b523f3cf458046fa` |

Ví dụ lệnh kiểm tra:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'data\snapshots\gallery_v11_7features.jsonl.gz'
Get-FileHash -Algorithm SHA256 -LiteralPath 'models\yolo11l-seg.pt'
```

Đọc và kiểm tra **đủ 1402 PNG cùng artifact** bằng hàm sẵn có, chưa ghi DB:

```powershell
@'
from pathlib import Path
from app.config import get_settings
from app.datasets.snapshot import read_snapshot

settings = get_settings()
header, rows = read_snapshot(
    Path('data/snapshots/gallery_v11_7features.jsonl.gz'), settings
)
assert header['feature_version'] == 'v11-224-exif-7f'
assert header['dimensions'] == {'color': 504, 'texture': 46, 'shape': 2987}
assert len(rows) == 1402
assert len({row['folder_metadata'] for row in rows}) == 33
print('Snapshot, vector layout, normalization artifacts and 1402 PNG hashes: OK')
'@ | & $projectPython -
```

Nếu thiếu PNG hoặc hash khác, dừng và yêu cầu đúng gói ảnh/artifact. Không sửa kiểm tra hash hoặc tự sinh vector thay thế.

### 6.2. Tạo DB và restore

Kiểm tra chắc `DATABASE_URL` trỏ DB riêng trên máy đích rồi chạy:

```powershell
& $projectPython -m app init-db
& $projectPython -m app restore --snapshot 'data\snapshots\gallery_v11_7features.jsonl.gz'
& $projectPython -m app check --full
```

- `init-db` tạo DB nếu chưa có và tạo bảng/index; tài khoản cần quyền phù hợp. Nếu không có quyền tạo DB, nhờ quản trị viên tạo DB/trao quyền, không tự sửa chính sách hệ thống.
- `restore` chỉ cho phép **cả hai bảng rỗng**. Nếu báo không rỗng, kiểm tra đã restore thành công chưa; không lặp bằng cách xóa dữ liệu.
- Snapshot tự có ID, metadata, vector, version, đường dẫn ảnh tương đối và hash. Restore cập nhật sequence, giữ vector/scaler, không chạy YOLO hoặc fit lại.
- `processed_path` được dựng lại theo `PROCESSED_DIR` trên máy mới. Vì thế project có thể ở ổ/thư mục khác máy nguồn.
- `file_path` nguồn được giữ như provenance, **không tự viết lại** về dataset trên máy mới. Ứng dụng hiển thị ảnh gallery từ `processed_path`.

Đầu ra `check --full` cần đạt:

```text
images: 1402
features: 1402
feature_version: v11-224-exif-7f
target_size: 224
stored_dimensions: 3537
active_dimensions: 3537
missing_artifacts: []
incompatible_ids: []
```

`check --full` kiểm tra cấu trúc/vector và sự hiện diện artifact, không thay thế kiểm tra hash toàn ảnh ở trên.

## 7. Metadata tên loài và đường dẫn nguồn

Danh mục người dùng xác nhận gồm **33 loài**, trong đó **Setophaga tigrina có 19 ảnh**. Dataset chuẩn hóa bên ngoài đã dùng tên này. Tuy nhiên, máy nguồn chưa đồng bộ tên/đường dẫn vào DB: **19 bản ghi ID 106–124 trong snapshot còn nhãn nguồn cũ**, và đường dẫn JPEG nguồn vẫn theo vị trí trước khi chuẩn hóa.

Quy trình mặc định để tránh làm sai vector:

1. Restore nguyên snapshot và xác nhận chạy đúng trước. Không coi tên hiển thị cũ là lỗi vector và không phân đoạn/trích lại vì đổi tên thư mục.
2. Giữ đường dẫn PNG gallery bên trong project đúng như snapshot, kể cả các đường dẫn con lịch sử.
3. Nếu cần đồng bộ tên hiển thị `Setophaga tigrina` trên **DB máy đích**, đối chiếu chính 19 ID với tên tệp trong snapshot và thư mục loài người dùng cung cấp; lưu bản trước sửa và xin xác nhận bước sửa metadata. Không UPDATE theo tên loài cũ một cách suy đoán, không sửa toàn bộ bản ghi loài khác.
4. Nếu cần đồng bộ `file_path`/`file_name` sang PNG ở dataset mới, đây là thao tác metadata riêng cần kiểm tra ánh xạ và ràng buộc đường dẫn duy nhất; không dùng thay chuỗi ổ đĩa toàn DB một cách mù quáng.
5. Sau sửa metadata, xác nhận số bản ghi, toàn bộ vector, scaler/p95 và thứ hạng không bị thay đổi ngoài nội dung nhãn hiển thị; không ghi đè snapshot nguồn. Ghi rõ thay đổi trong kết quả triển khai.

Chưa cần sửa metadata nguồn để web tìm kiếm và hiển thị các PNG nội bộ, miễn `processed_path` hợp lệ. Nhãn loài không được dùng làm điều kiện lọc retrieval.

## 8. Kiểm thử và chạy web

### 8.1. Kiểm thử code

Nếu có đủ tests/fixtures và các artifact tham chiếu, chạy kiểm thử trong thư mục tạm mới:

```powershell
$testRun = Join-Path 'runs' ('pytest_may_moi_' + [guid]::NewGuid().ToString('N'))
& $projectPython -m pytest --basetemp $testRun
```

Không hạ tiêu chí hoặc sửa expected vector chỉ để test qua. Một số fixture 384×384 kiểm tra tương thích lịch sử, không phải cấu hình gallery hiện hành; không tự đổi `TARGET_SIZE` sang 384 vì thấy fixture đó. Nếu gói tối thiểu thiếu artifact lịch sử, báo riêng thiếu tài nguyên test và vẫn chạy nhóm phù hợp với profile 224; không tuyên bố toàn bộ suite đạt khi chưa chạy.

### 8.2. Khởi chạy

```powershell
& $projectPython -m app serve --host 127.0.0.1 --port 8001
```

Lệnh này giữ terminal phục vụ web; dùng terminal thứ hai cho các kiểm tra tiếp theo. Nếu cổng đã bị chiếm, không kill tiến trình khác; chọn cổng trống và cập nhật URL nhất quán. Nếu cần chạy nền, sử dụng cơ chế phù hợp của máy đích, không mở cửa sổ lạ hoặc thay dịch vụ hệ thống ngoài yêu cầu.

- Web: `http://127.0.0.1:8001/`
- Swagger: `http://127.0.0.1:8001/docs`
- Health: `http://127.0.0.1:8001/api/health`
- Stats: `http://127.0.0.1:8001/api/stats`

```powershell
Invoke-RestMethod 'http://127.0.0.1:8001/api/health'
Invoke-RestMethod 'http://127.0.0.1:8001/api/stats'
```

Kỳ vọng `database=connected`, `search_artifacts_ready=true`; stats có 1402 ảnh, 33 giá trị nhãn và dimensions 504/46/2987. Health chỉ là kiểm tra sức khỏe tối thiểu, chưa chứng minh toàn bộ pipeline YOLO hoạt động.

### 8.3. Smoke test ảnh thật

- Chọn **một JPEG gốc** do người dùng cung cấp, chẳng hạn từ bản sao dataset gốc; không cần lấy ảnh mới trên Internet.
- Upload qua web, chọn Top-K=5, để lật ngang tắt; xác nhận có ảnh truy vấn, ảnh đã tách nền, mask và 5 ảnh kết quả giảm dần theo điểm.
- Thử mở ảnh kết quả: `GET /api/images/{id}` phải đọc được PNG từ project mới, không dựa vào ổ D hay project TEST CSDL của máy nguồn.
- Kiểm tra lỗi console/log và API. Không khẳng định chất lượng truy xuất được giữ tuyệt đối chỉ vì health xanh.
- Nếu dùng CLI với PNG đã tách nền, dùng `--already-preprocessed`; với JPEG gốc không thêm cờ đó. Web hiện coi upload là ảnh mới và vẫn phân đoạn, không có tùy chọn `already-preprocessed`.
- Khi có cùng JPEG gốc và kết quả tham chiếu máy nguồn, đối chiếu Top-5/điểm; không bịa kết quả so sánh nếu chưa nhận ảnh/tham chiếu.

Ví dụ với một PNG thực sự có trên máy đích:

```powershell
& $projectPython -m app search 'C:\du_lieu\chim_da_tach_nen.png' --already-preprocessed --top-k 5
```

Không append toàn bộ `DATA_SET` chuẩn hóa vào DB vừa restore: đó là cùng các ảnh dưới tên/đường dẫn mới, có nguy cơ tạo bản ghi trùng. `index --mode rebuild` không thuộc quy trình di trú này; lệnh đó fit lại scaler trên DB rỗng và không giữ nguyên trạng thái tham chiếu.

## 9. Các lỗi thường gặp

| Lỗi | Cách kiểm tra/xử lý |
|---|---|
| `No module named sqlalchemy` | Đang dùng sai interpreter hoặc cài dependency chưa xong; dùng `.venv\Scripts\python.exe` tường minh. |
| Không tìm thấy `.venv\Scripts\python.exe` | Venv chưa được tạo tại project đích; không copy đường dẫn interpreter máy nguồn. |
| `connection refused` | Kiểm tra dịch vụ PostgreSQL, host/cổng và server nào đang giữ cổng; chưa phải lỗi thiếu database. |
| `database ... does not exist` | Tạo đúng DB bằng `init-db` hoặc nhờ quản trị viên; kiểm tra tên trong `.env`. |
| `password authentication failed` | Dùng tài khoản/mật khẩu máy đích và URL-encode đúng; không in mật khẩu để chẩn đoán. |
| Restore báo sai version/dimensions | Phải dùng snapshot **v11** với layout **504/46/2987**; không dùng snapshot v8/v10. |
| Restore báo sai hash/thiếu PNG | Nhận lại đúng bộ artifact và PNG nội bộ. Không bỏ assert/check hash. |
| `YOLO model not found` | Kiểm tra `models/yolo11l-seg.pt`, cấu hình tương đối và hash, không đổi sang YOLO khác. |
| Restore báo bảng không rỗng | Có thể đã restore hoặc đang trỏ nhầm DB; kiểm tra trước, không tự xóa. |
| Ảnh gallery HTTP 404 | Kiểm tra `processed_path`, thư mục giải nén có bị lồng `data/data` và PNG đúng đường dẫn con không. |
| InconsistentVersionWarning của scaler | Kiểm tra Scikit-learn/joblib và môi trường tham chiếu; không tự fit lại scaler để hết cảnh báo. |
| Chạy được máy cũ nhưng máy mới thiếu asset | Kiểm tra `.gitignore`; clone source không kèm model/snapshot/ảnh. |

## 10. Điều kiện hoàn thành và kết quả agent phải trả

Chỉ xác nhận triển khai hoàn tất khi đã kiểm tra thực tế:

- [ ] Có đúng source CLEAN và đủ model, artifact, snapshot, PNG.
- [ ] Venv riêng hoạt động; ghi lại Python, dependency và sai lệch so lock nếu có.
- [ ] PostgreSQL máy đích hoạt động; ghi rõ native/service hay container thực tế, host/cổng và DB đích, không đưa mật khẩu vào báo cáo.
- [ ] Restore 1402 ảnh/1402 bộ vector, đúng v11 và 3537 chiều; scaler/p95 giữ nguyên.
- [ ] Hash snapshot/artifact/PNG hợp lệ; đường dẫn processed dùng đúng máy mới.
- [ ] Báo số test thật đã chạy, đạt/lỗi/bỏ qua; không dùng lại kết quả kiểm thử máy nguồn làm kết quả máy đích.
- [ ] Health/stats, mở ảnh gallery và smoke test upload JPEG qua web thành công.
- [ ] Không còn phụ thuộc runtime vào TEST CSDL hoặc đường dẫn processed của máy nguồn.
- [ ] Tên loài/đường dẫn nguồn chưa đồng bộ được nêu minh bạch hoặc sửa có kiểm chứng, không trộn với bước thay vector.

Khi kết thúc, gửi cho người dùng: đường dẫn project/interpreter, vị trí PostgreSQL và tên DB, các lệnh khởi động chính xác, URL web/API, số lượng ảnh/vector, kết quả kiểm tra và các việc còn thiếu. Nếu chưa đạt, nêu blocker cụ thể thay vì báo đã xong.

Không cần sửa code ứng dụng nếu quy trình này chạy đúng. Nếu phát hiện lỗi portability thật sự, giải thích nguyên nhân và phạm vi thay đổi trước; bảo toàn dữ liệu và kết quả tham chiếu.
