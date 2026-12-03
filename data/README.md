# Data folders

- `processed/`:1784 PNG RGBA được sao chép cho gallery; DB mới tham chiếu ở đây.
- `snapshots/gallery.jsonl.gz`: ảnh metadata/vector đã chuẩn hóa, dùng restore DB rỗng.
- `queries/`: kết quả trung gian của upload mới, không phải dữ liệu huấn luyện.
- `debug/`: hình chẩn đoán nếu bật DEBUG_FEATURES.

Các dữ liệu lớn và query sinh ra không được git-track mặc định. Folder nguồn
raw bên ngoài chỉ là provenance trong DB, không cần để phục vụ gallery hiện có.
