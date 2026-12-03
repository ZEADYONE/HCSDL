# Pipeline và trách nhiệm module

## Hai luồng dùng chung thuật toán

```text
Index: input → preprocess → extract raw → fit/transform → DB
Append: input → preprocess → extract raw → transform bằng scaler có sẵn → INSERT
Search: input → preprocess → extract raw → transform → distances → p95 → fusion → Top-K
```

| Module | Input | Output |
|---|---|---|
| preprocessing/core | ảnh BGR/BGRA và cờ nguồn | ảnh224, mask, quality, crop |
| features/extractor | ảnh chuẩn hóa + mask | FeatureBundle(color504, texture46, shape2987) |
| features/normalization | raw bundle + scaler đã fit | normalized bundle cùng layout |
| retrieval/similarity | query/gallery normalized | khoảng cách nhóm, similarity và điểm từng nhóm |
| pipeline | cấu hình + các stage | dữ liệu đã trích/chuẩn hóa/ranking |
| datasets/rebuild | toàn bộ gallery ban đầu | vectors, scalers vàp95 mới; chỉ DB rỗng |
| datasets/incremental | phần ảnh mới và artifact cũ | batch có hash, rồi INSERT trong transaction |
| datasets/snapshot | snapshot + PNG + artifact | clone gallery trong DB riêng rỗng |
| retrieval/search | upload và DB session | Top-K, URL ảnh trung gian, breakdown điểm |

`app/features` không truy vấn DB hoặc gọi YOLO. `app/preprocessing` không biết
nhãn loài hoặc ranking. `app/models` chỉ định nghĩa bảng. `app/routes` không
chứa công thức feature. CLI và web sử dụng cùng pipeline.

## Artifact và dữ liệu sinh ra

- `models/`: YOLO11l-seg, StandardScaler và distance_stats; tránh đổi từng file
  riêng lẻ khi vector chưa được cập nhật tương thích.
- `data/processed_dataset_v2_224/`: PNG224 gallery, được DB riêng tham chiếu.
- `data/queries/`: ảnh gốc/processed/mask của truy vấn; phục vụ qua`/queries`.
- `data/snapshots/`: snapshot portable, chứa vector đã chuẩn hóa và đường dẫn tương đối.
- `runs/`: manifest/staged vectors/audit cho các lần append.

DB gồm`images` và`image_features`. Vector dùng PostgreSQL REAL[]. Các giá trị
`species`/folder chỉ là metadata hiển thị, không hard-filter kết quả truy xuất.
