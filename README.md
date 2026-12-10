# Bird CBIR Clean

## Mở rộng: độ tương đồng của từng bộ đặc trưng

Trang kết quả có mục **So sánh 7 đặc trưng** dưới mỗi ảnh: Global HSV, Spatial HSV,
GLCM, Gabor, BBox Silhouette, Hu Moments và HOG. Hiển thị %, khoảng cách và trọng số;
không đổi thứ hạng, DB hoặc artifacts. Khởi động lại web rồi truy vấn mới để xem.
Chi tiết cách chuẩn hóa và giới hạn: [So sánh từng đặc trưng](docs/SO_SANH_TUNG_DAC_TRUNG.md).

## Dataset đang chạy — DATA_SET, 224×224 (03/12/2026)

Project hiện dùng **DB riêng `bird_cbir_clean_v3_7features`**, chứa **1402 ảnh/vector**
từ `D:\PROJECT\DATA_SET`. Trong 1407 ảnh đầu vào, 5 ảnh không vượt được bước
phát hiện chim; danh sách lỗi được giữ trong báo cáo nhập, không ép dùng mask giả.

- Ảnh đã xử lý: `data/processed_dataset_v2_224/`, PNG RGBA **224×224**.
- Artifact: `models/dataset_v2_224/`, gồm scaler GLCM/Gabor/Hu và p95 đồng bộ.
- Version: `v11-224-exif-7f`; HOG nội bộ vẫn **160×160 / 2916D**.
- Bảy bộ đặc trưng, lưu và tìm kiếm đúng **3537D**: Color504 / Texture46 / Shape2987.
- Color/Texture/Shape = **0.40/0.30/0.30**; Global/Spatial HSV = **0.90/0.10**.
- Snapshot mới: `data/snapshots/gallery_v11_7features.jsonl.gz`.
- Audit và kiểm chứng: `runs/dataset_v2_224_20261203/`.

Đã sao chép ảnh/vector/artifact đúng cùng profile từ TEST CSDL và kiểm tra hash;
không dùng chung thư mục runtime, không fit lại scaler hoặc chạy lại YOLO.
Gallery/query của CLEAN dùng cùng preprocessing 224 và scaler/p95 của profile mới.
Lượt đồng bộ bảy bộ giữ nguyên từng giá trị và các tệp scaler/p95; DB
`bird_cbir_clean_v2` được bảo toàn. Mã hiện hành không đọc layout kết cấu cũ.
Chi tiết và khôi phục: [Bàn giao phiên bản bảy bộ](reports/chuong_3_4_final_20261203/BAN_GIAO_KY_THUAT.md).
DB cũ `bird_cbir_clean` với 1784 ảnh và toàn bộ PNG/artifact cũ được giữ nguyên
để quay lại khi cần, nhưng **không còn là DB mà `.env` hiện tại trỏ tới**.

Restart web server, kiểm tra `python -m app check --full`, rồi upload lại JPEG gốc.
Chi tiết: [Dataset V2 224×224](docs/DATASET_V2_224.md).

## Lịch sử — EXIF và trọng số trên gallery 384×384, 02/12/2026

Bộ đọc file/upload áp dụng EXIF đúng một lần; không tự suy hướng đầu từ mask.
Tại thời điểm này project dùng **bird_cbir_clean, 1784 ảnh, 384×384**.
Đây là profile cũ được bảo toàn, không phải cấu hình hoạt động sau ngày 03/12.
HOG nội bộ giữ 160×160, 2916D.

- Color/Texture/Shape = **0.40/0.30/0.30**.
- Global/Spatial HSV = **0.90/0.10**.
- LBP/GLCM/Gabor = **0/0.20/0.80**; Silhouette/Hu/HOG = **0.72/0.10/0.18**.
- Profile: `v8-hu7-exif`; p95: `models/distance_stats_exif_balanced_1784.json`.
- Scaler hiện có được giữ nguyên và dùng nhất quán cho gallery/query;
  p95 được tính lại trên 1784 vector của chính DB này, không dùng ảnh truy vấn.
- 74 PNG được lật ngang cùng alpha mask theo EXIF nguồn rồi trích lại vector.
  PNG cũ và snapshot cũ được giữ nguyên. Không cần chạy lại YOLO cho các mask này.
- 1 nguồn cũ (ID 694) không còn trên đĩa: giữ PNG/vector hiện có, không đoán hướng.
- Chi tiết: [EXIF và trọng số](docs/EXIF_WEIGHTS.md).

Restart server rồi upload lại ảnh gốc. Đây là đồng bộ kỹ thuật và cấu hình được
chọn để thử, không phải bằng chứng đã tối ưu độ chính xác trên mọi truy vấn.


Project độc lập: **tiền xử lý → trích xuất đặc trưng → chuẩn hóa → PostgreSQL → truy xuất**.
Mã nguồn được tách từ pipeline production đang dùng, không mang các script dò
trọng số, classifier, thí nghiệm ablation, thư mục kết quả cũ hoặc cache sang đây.

## 1. Bắt đầu làm việc

Mở **chính thư mục này** trong IDE: `D:\PROJECT\BIRD_CBIR_CLEAN`.

```powershell
cd "D:\PROJECT\BIRD_CBIR_CLEAN"
.\setup.ps1
.\.venv\Scripts\Activate.ps1
python -m app check --full
python -m app serve --port 8001
```

Truy cập http://127.0.0.1:8001; Swagger: http://127.0.0.1:8001/docs.
Cổng8001 giúp không xung đột web cũ trên8000. `start.ps1` cũng chạy web bằng
môi trường `.venv` của project mới.

`setup.ps1` tạo môi trường Python3.14 riêng và cài dependencies theo lock đã
kiểm chứng. Bước cài package cần Internet, đặc biệt PyTorch. Không sao chép
`.venv` cũ. Nếu đã chọn một interpreter có đủ dependencies, có thể chạy trực
tiếp `python -m app ...` bằng interpreter đó. `requirements.txt` là dependency
runtime; `requirements-dev.txt` dành cho test; `requirements.lock.txt` ghi
phiên bản đầy đủ của môi trường Windows/Python3.14 đã dùng kiểm chứng.

## 2. Dữ liệu và DB riêng

- DB mặc định trong `.env`: **bird_cbir_clean_v2**; DB 1784 ảnh cũ giữ riêng.
- Model YOLO11l-seg ở `models/`, scaler/p95 mới ở `models/dataset_v2_224/`.
- Ảnh xử lý ở `data/processed_dataset_v2_224/`, không đọc từ TEST CSDL lúc chạy.
- Snapshot đang dùng: `data/snapshots/gallery_dataset_v2_224.jsonl.gz`.
- `.env` là cấu hình riêng trên máy bạn, có thông tin kết nối; không commit
  file này. `.env.example` không chứa mật khẩu thật.

Nếu DB mới chưa có dữ liệu:

```powershell
python -m app init-db
python -m app restore
python -m app check --full
```

Restore chỉ chạy khi **cả hai bảng rỗng**. Nó khôi phục ID, vector và đường dẫn
ảnh trỏ vào project mới, kiểm tra hash artifact/PNG và cập nhật sequence.
Không gọi YOLO/trích lại dataset, không fit lại scaler. Không chạy restore lần
nữa khi DB đã có dữ liệu. Muốn đổi vị trí project sau khi đã restore, cần cập
nhật đường dẫn processed trong DB riêng hoặc restore sang DB rỗng mới; snapshot
và ảnh đóng gói dùng đường dẫn tương đối nhưng DB vận hành lưu đường dẫn tuyệt đối.

Các mã số folder là metadata, không tự suy đoán thành tên loài. Source path
trong DB là thông tin nguồn gốc; truy xuất ảnh dùng bản processed trong project
này nên không cần source code/thư mục processed của project cũ.

## 3. Chỉ có một CLI

| Lệnh | Chức năng |
|---|---|
| `python -m app preprocess` | Tách nền/chuẩn hóa ảnh, không ghi DB |
| `python -m app index --mode rebuild` | Lập gallery ban đầu và fit scaler; chỉ cho DB rỗng |
| `python -m app index --mode append` | Bổ sung ảnh, dùng scaler hiện có, không sửa vector cũ |
| `python -m app commit --report ...` | Ghi batch đã chuẩn bị vào DB |
| `python -m app search` | Chạy toàn pipeline và trả Top-K JSON |
| `python -m app check --full` | Kiểm tra DB, model, version và chiều vector |
| `python -m app serve` | Chạy web/API |

Xem tham số: `python -m app --help` hoặc `python -m app index --help`.

### Tiền xử lý một folder, chưa ghi DB

```powershell
python -m app preprocess --input "D:\du-lieu\anh-goc" --output "data\preprocessed\batch_moi"
```

Đầu ra PNG RGBA224×224 theo cấu hình hiện tại, giữ tỉ lệ hình thể và cấu trúc folder; có manifest lỗi.
Chỉ dùng `--already-preprocessed` cho nguồn đã có alpha/nền hằng đã xác nhận.
Không tự suy luận hướng đầu/đuôi; `--flip-horizontal` là thao tác chủ động.

### Bổ sung ảnh vào gallery hiện có

```powershell
python -m app index --dataset "D:\du-lieu\anh-moi" --mode append
```

Pipeline tự chạy YOLO, chuẩn hóa, trích feature, transform bằng scaler cũ,
kiểm tra và INSERT. Ảnh mới và báo cáo nằm trong folder import riêng dưới
`data/processed/` và `runs/`. Muốn xem trước, thêm `--prepare-only`, sau đó:

```powershell
python -m app commit --report "runs\import_TEN_BATCH"
```

Chống trùng theo đường dẫn/nội dung file; không khẳng định loại mọi ảnh gần
trùng thị giác. Không đưa cùng ảnh vào DB lần nữa qua cả nguồn raw và bản
preprocessed nếu chưa đối chiếu nguồn.

### Truy xuất dòng lệnh

```powershell
python -m app search "D:\du-lieu\chim.jpg" --top-k 5
```

Với PNG đã tách nền thêm `--already-preprocessed`. Web và CLI cùng gọi
`BirdCBIRPipeline`, không có hai bản thuật toán độc lập.

## 4. Đọc code theo thứ tự này

```text
app/cli.py                       lệnh người dùng
app/pipeline.py                  thứ tự toàn bộ pipeline
app/preprocessing/core.py        YOLO, mask, crop, resize, pad
app/features/extractor.py        ghép các descriptor và kiểm tra chiều
app/features/normalization.py    scaler GLCM/Gabor/Hu
app/retrieval/similarity.py      metric, p95, trọng số, similarity
app/retrieval/search.py          truy vấn DB và trả kết quả
app/datasets/                    restore, index mới, append an toàn
app/models/                      schema PostgreSQL
app/routes/                      HTTP endpoints
```

Không có thư mục`services` gom mọi thứ hoặc hàng chục script thí nghiệm.
`docs/ARCHITECTURE.md` mô tả dữ liệu vào/ra; `docs/FEATURES.md` mapping công thức.

## 5. Đặc trưng giữ nguyên

Color504D; Texture46D; Shape2987D; tổng3537 giá trị lưu trữ và tìm kiếm.
Không có slot dự phòng; Shape Scalar5D không được sử dụng.
Global/Spatial HSV, GLCM, Gabor, Silhouette, Hu signed-log, HOG160 và các scaler
giữ cùng phép tính với code gốc. Snapshot `.env` giữ trọng số thực tế tại lúc
tách project, không thay bằng các đề xuất/thí nghiệm cũ.

Đổi trọng số trong `.env` cần restart server và thống kê khoảng cách phù hợp.
Đổi công thức/số chiều cần version và vector/scaler đồng bộ; không chỉ sửa query.
Similarity là điểm thiết kế, không phải xác suất cùng loài.

## 6. Kiểm thử

```powershell
python -m pytest
```

Test gồm descriptor, preprocessing, normalization, ranking, web và parity
raw/normalized với tám mẫu sinh bằng code gốc. `docs/export_audit.json` lưu hash
snapshot, assets, model, source mapping và phiên bản package, không lưu URL DB.
