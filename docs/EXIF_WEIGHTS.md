# EXIF và trọng số — BIRD_CBIR_CLEAN

> Tài liệu lịch sử cho gallery 1784 ảnh/384×384 ngày 02/12/2026.
> Từ 03/12/2026, cấu hình hoạt động đã chuyển sang DATA_SET/224×224 và DB
> `bird_cbir_clean_v2`; xem [DATASET_V2_224.md](DATASET_V2_224.md).
> Không dùng các đường dẫn artifact hay hướng dẫn rollback cũ như cấu hình hiện tại.

Phạm vi: project D:/PROJECT/BIRD_CBIR_CLEAN; DB bird_cbir_clean.
Không sao chép DATA_SET hoặc DB bird_cbir_v2 của TEST CSDL.

## Triển khai

- app/preprocessing/core.py: decode_image và load_image dùng chung decoder.
  OpenCV giữ BGR/BGRA, độ sâu và alpha; áp dụng đủ 8 hướng EXIF.
  TIFF đã được OpenCV xử lý hướng nên không biến đổi lần hai.
- Ảnh PNG xuất ra chứa pixel đúng hướng, không giữ EXIF gây lật lại.
- Không tự dự đoán đầu/đuôi; flip_horizontal vẫn là tùy chọn thủ công riêng.
- app/config.py, .env và .env.example dùng cùng trọng số mới.
- app/cli.py restore mặc định snapshot mới có đúng version/artifact.

## Gallery và chuẩn hóa

Gallery giữ 1784 ảnh, pad 384×384; HOG vẫn 160×160 (2916D).
74 JPEG nguồn có EXIF=2. Áp dụng phản chiếu ngang lên PNG RGBA đã có, bao gồm
alpha mask, lưu sang data/processed/exif_20261202/ và trích lại descriptor.
Không chạy lại YOLO và không sửa ảnh nguồn hay PNG cũ. Vector mới của 74 ảnh
được transform bằng chính scaler cũ; các vector khác giữ nguyên giá trị.
Toàn bộ feature record dùng version v8-hu7-exif để phân biệt với snapshot cũ.

Scaler GLCM/Gabor/Hu không refit: đây là lựa chọn giữ phép biến đổi cố định,
không phải trộn hai hệ chuẩn hóa. Cùng scaler áp dụng cho gallery và query.
P95 được fit lại từ cặp gallery theo seed42, 20000 cặp, với trọng số mới và
các vector đã sửa. Không sử dụng nhãn loài, ảnh truy vấn hoặc đánh giá relevance.
Artifact mới: models/distance_stats_exif_balanced_1784.json.

Color/Texture/Shape = 0.40/0.30/0.30.
Global/Spatial HSV = 0.90/0.10.
LBP/GLCM/Gabor = 0/0.20/0.80.
Silhouette/Hu/HOG = 0.72/0.10/0.18.
Layout vẫn 3565D, 3537D có trọng số dương.

ID 694 không còn file nguồn: giữ PNG/vector cũ, không gán EXIF hoặc đoán hướng.
Với các PNG không còn metadata, không thể phục hồi ý định hướng trước khi EXIF
bị xóa. Không khẳng định đã chuẩn hóa đầu trái cho mọi ảnh trong gallery.

## Bảo toàn và khôi phục

runs/exif_weights_20261202/backup/ giữ mã/cấu hình cũ và DB dump đã kiểm tra TOC.
prepared.json khóa fingerprint DB, hash PNG/artifact và danh sách 74 thay đổi.
committed.json ghi trạng thái DB sau migration; verification.json ghi kiểm chứng.
Snapshot mới: data/snapshots/gallery_exif_balanced_1784.jsonl.gz.
Snapshot cũ gallery.jsonl.gz và scaler/p95 cũ vẫn giữ nguyên, nhưng không restore
snapshot cũ với version mới. Không chỉ đổi version/weights về cũ trong khi DB
vẫn chứa vector mới. Rollback cần khôi phục đồng bộ dump, .env và mã đã sao lưu.
Không chạy restore vào DB có dữ liệu; CLI vẫn yêu cầu DB trống.

## Kiểm chứng và chạy lại

Chạy từ D:/PROJECT/BIRD_CBIR_CLEAN bằng interpreter có dependencies:

    python -m pytest tests -q
    python -m app check --full
    python -m app serve --port 8001

Restart tiến trình web hiện có và upload lại JPEG gốc. PNG truy vấn cũ đã mất
EXIF không tự phục hồi. Kiểm thử EXIF đối chiếu đủ 8 hướng cho JPEG/PNG/WebP/TIFF,
alpha và việc PNG lưu ra không bị lật lần hai. API kiểm tra Top-5 và ảnh preview.
Đây là kiểm chứng kỹ thuật, không phải benchmark độ chính xác hay bằng chứng
trọng số tối ưu. Mask quality và điểm similarity không phải xác suất đúng loài.
