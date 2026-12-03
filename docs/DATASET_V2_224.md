# DATA_SET / 224×224 — BIRD_CBIR_CLEAN

> Hồ sơ lịch sử của profile v10. Hệ đang dùng `bird_cbir_clean_v3_7features`,
> version `v11-224-exif-7f`, layout 504/46/2987. Ảnh và scaler/p95 không đổi.
> Chi tiết hiện hành: `FEATURES.md` và tài liệu bàn giao trong
> `reports/chuong_3_4_final_20261203/BAN_GIAO_KY_THUAT.md`.

Ngày chuyển cấu hình: 03/12/2026 (Asia/Saigon).

## Cấu hình hoạt động

| Thành phần | Giá trị |
|---|---|
| Dataset nguồn | `D:/PROJECT/DATA_SET` |
| DB riêng | `bird_cbir_clean_v2` |
| Ảnh/vector hợp lệ | 1402 |
| Ảnh nguồn đã kiểm kê | 1407, có 5 ảnh lỗi phát hiện chim |
| Tiền xử lý | EXIF → YOLO11l-seg → mask/crop/resize giữ tỷ lệ/pad 224×224 |
| PNG trong project | `data/processed_dataset_v2_224/` |
| Scaler/p95 | `models/dataset_v2_224/` |
| Version | `v10-224-exif` |
| HOG nội bộ | 160×160, 2916D |
| Vector lưu / trọng số dương | 3565D / 3537D |
| Snapshot portable | `data/snapshots/gallery_dataset_v2_224.jsonl.gz` |

Color/Texture/Shape = 0.40/0.30/0.30; Global/Spatial HSV = 0.90/0.10.
LBP/GLCM/Gabor = 0/0.20/0.80; Silhouette/Hu/HOG = 0.72/0.10/0.18.
Không có classifier, predicted-species filter hoặc ANN trong đường truy xuất.

## Vì sao không trích xuất toàn bộ lần nữa?

TEST CSDL đã có gallery 224 đã sửa EXIF và vector được transform bằng scaler
fit trên cùng gallery. Vì CLEAN dùng cùng công thức trích xuất và cùng file
YOLO, đợt này sao chép nguyên bộ PNG + vector + scaler + p95, không nối vector
mới với scaler 384 cũ. Hash artifact/PNG được so sánh; 8 ảnh được trích lại bằng
code CLEAN để kiểm tra vector khớp hoàn toàn. Không fit lại hoặc chạy YOLO lần
nữa trên toàn dataset; truy vấn mới vẫn thực hiện đầy đủ pipeline production.

Mọi PNG và artifact runtime được sao chép vào CLEAN, không phải symlink hoặc
đường dẫn runtime trỏ về TEST CSDL. `file_path` giữ đường dẫn nguồn DATA_SET
cho mục đích provenance; frontend đọc ảnh gallery từ `processed_path` nội bộ.

## Ranh giới bảo toàn

- Không xóa/cập nhật DB cũ `bird_cbir_clean` (1784 ảnh).
- Không thay DB, `.env`, ảnh hoặc artifact của TEST CSDL.
- PNG 384, model/scaler cũ và snapshot cũ của CLEAN được giữ nguyên.
- File gốc trong DATA_SET không bị ghi đè.
- Backup cấu hình/mã trước khi đổi nằm trong
  `runs/dataset_v2_224_20261203/backup/`.

Muốn quay lại gallery 384 phải phục hồi đồng bộ cấu hình/version/path và
entry point tương ứng từ backup; không chỉ đổi TARGET_SIZE rồi dùng lẫn vector.
DB cũ vẫn tồn tại nên không cần xóa DB mới để quay lại. Không tự DROP database.

## Kiểm chứng và giới hạn

`prepared.json` lưu fingerprint DB nguồn/DB cũ, hash PNG/artifact, snapshot và
số ảnh lỗi. `restored.json` ghi việc tạo DB mới và INSERT vào hai bảng rỗng.
`verification.json` kiểm tra vector, ảnh, API Top-5 và các DB được bảo toàn.
`tests_final.xml` và `test_summary.json` ghi kết quả bộ kiểm thử.

Các nhóm metadata trong folder không tự được coi là loài đã xác minh. Lỗi YOLO
không bị ép thành mask giả để tăng số lượng ảnh. Kiểm tra self-match và Top-5
chỉ chứng minh nhất quán kỹ thuật, không phải benchmark độ chính xác thị giác.

## Chạy project

Từ `D:/PROJECT/BIRD_CBIR_CLEAN`, dùng Python đã cài dependencies:

```powershell
python -m app check --full
python -m app serve --port 8001
```

Dừng tiến trình web cũ rồi khởi động lại để nạp `.env` mới. UI hiển thị kích
thước xử lý từ cấu hình thực tế. Upload ảnh gốc thay vì xem lại PNG query cũ.

Khi cần phục hồi vào một DB trống mới:

```powershell
python -m app init-db
python -m app restore
```

`restore` từ chối chạy nếu DB đã có dữ liệu; không dùng lệnh này để ghi đè
gallery đang vận hành. Nếu đổi vị trí project, DB đã restore lưu đường dẫn
PNG tuyệt đối, cần điều chỉnh có kiểm soát hoặc restore sang DB trống mới.
