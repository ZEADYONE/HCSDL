# Đã tách những gì từ project cũ?

Ghi chú cập nhật 02/12/2026: mô tả bên dưới ghi lại lần tách ban đầu.
Profile hiện tại là `v8-hu7-exif`; đọc [EXIF_WEIGHTS.md](EXIF_WEIGHTS.md)
cho thay đổi EXIF, 74 vector sửa hướng, p95 và trọng số mới. Scaler cũ giữ nguyên.


| Vị trí cũ | Vị trí mới |
|---|---|
| app/services/preprocessing.py | app/preprocessing/core.py |
| app/services/orientation.py | app/preprocessing/orientation.py |
| app/services/*_features.py | app/features/color.py, texture.py, gabor.py, shape.py, hu.py, hog.py |
| app/services/feature_extractor.py | app/features/extractor.py |
| app/services/normalization.py | app/features/normalization.py |
| app/services/pipeline.py | app/pipeline.py |
| app/services/similarity.py | app/retrieval/similarity.py |
| app/services/search_service.py | app/retrieval/search.py |
| app/services/indexing.py | app/datasets/rebuild.py; chỉ index ban đầu trên DB rỗng |
| scripts/append_dataset.py | app/datasets/incremental.py; gọi qua CLI chung |
| scripts/init_db.py, index_dataset.py, run_cbir_pipeline.py | python -m app ... |

Được giữ: phép tính descriptor, normalization, distance/fusion, YOLO11l-seg,
mask/crop/pad384, versionv8-hu7, metadata/ID/vector và các artifact đang dùng.

Được loại khỏi bản mới: script nghiên cứu/ablation, classifier/PCA/kNN theo
loài, bản báo cáo thử nghiệm cũ, helper Shape Scalar không dùng, ảnh query/cache
cũ, .venv cũ. LBP28 slot vẫn tồn tại để tương thích dữ liệu, score vẫn tắt.

Được sửa ở lớp điều phối/UI: thư mục dữ liệu không lẫn trong static source,
chống rebuild trên DB có dữ liệu, DB riêng, snapshot portable, CLI chung,
Top-K mặc định5, nhãn UI đúng3537 chiều hoạt động và không gọi mọi mã metadata
là loài đã xác nhận. Các thay đổi này không thay công thức/ranking dưới cùng
input/vector/weights.

Không chuyển các hệ số về mặc định cũ: `.env` mới sao chép giá trị thực tế
trong `.env` nguồn tại lúc export. Không tự đổi tỉ lệ GLCM/Gabor, Color/Texture/
Shape hoặc fit lại scaler/p95 vì việc tách project.

DB nguồn chỉ SELECT. DB đích`bird_cbir_clean` độc lập; chỉnh/index/delete trong
DB đích không sửa DB nguồn. Model và ảnh processed cũng là bản sao, không symlink.

Kết quả kiểm tra phiên bản bàn giao được ghi ở `verification.json` sau khi
restore/test; các test được chạy bằng môi trường Python đã có trên máy.
Môi trường `.venv` riêng được tạo bằng `setup.ps1` để tránh chép venv không portable.
