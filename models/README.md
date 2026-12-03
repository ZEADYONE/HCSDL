# Runtime artifacts

YOLO11l-seg, các StandardScaler GLCM/Gabor/Hu và distance_stats được sao chép
nguyên byte từ cấu hình production tại lúc export. Không chép các artifact
classifier/PCA/kNN thử nghiệm. Hash ở`docs/export_audit.json` và header snapshot.

Không đổi scaler mà giữ nguyên vector đã chuẩn hóa trong DB. Khi đổi cách
trích xuất cần version/layout và reindex đồng bộ, không chỉ đổi file model.
