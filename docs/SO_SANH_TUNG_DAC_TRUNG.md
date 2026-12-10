# Hiển thị độ tương đồng của 7 bộ đặc trưng

Phần mở rộng của **BIRD_CBIR_CLEAN**, trên trang kết quả `/search` và JSON
`POST /api/search`. Không đổi DB, `.env`, vector, scaler, p95 nhóm hoặc thứ hạng.
CLI `python -m app search` vẫn giữ đầu ra ba nhóm hiện có.

## 1. Sử dụng

Khởi động lại tiến trình web của BIRD_CBIR_CLEAN và tải lên ảnh truy vấn mới.
Dưới mỗi ảnh kết quả, mở **So sánh 7 đặc trưng**. Mỗi dòng có điểm %, số chiều,
khoảng cách `d`, p95 tham chiếu và trọng số trong nhóm. Trọng số nhóm thực tế
được hiển thị ở đầu nhóm; Shape đã tính ảnh hưởng của chất lượng mask.
Descriptor có trọng số bằng 0 vẫn được so sánh để giải thích nhưng được ghi rõ
**Không tham gia điểm**; không tự bật lại đặc trưng đã tắt, không thêm LBP.

| Bộ | Chiều | Khoảng cách trên vector hiện có |
|---|---:|---|
| Global HSV | 288 | Half chi-square |
| Spatial HSV | 216 | Trung bình half chi-square của 3 vùng, mỗi vùng 72D |
| GLCM | 10 | Euclidean, sau scaler GLCM hiện có |
| Gabor | 36 | Euclidean, sau scaler Gabor hiện có |
| BBox Silhouette | 64 | Euclidean trên occupancy grid |
| Hu Moments | 7 | Euclidean trên signed-log Hu sau scaler hiện có |
| HOG | 2916 | Euclidean trên HOG L2-Hys hiện có |

## 2. Ý nghĩa phần trăm

Với từng descriptor `f`:

```text
p95_f = percentile_95({d_f(g_i, g_j): các cặp gallery được lấy mẫu})
S_f = 100 × (1 − clip(d_f(query, candidate) / (p95_f + 1e-10), 0, 1))
```

Ví dụ `d_HOG = 3`, `p95_HOG = 10` thì điểm HOG xấp xỉ `70%`.
Đây là điểm khoảng cách tương đối theo từng descriptor, **không phải xác suất
cùng loài, độ chính xác hay phần trăm pixel giống nhau**. 100% chỉ nói descriptor
giống nhau, không chứng minh hai ảnh giống hệt. 0% là khoảng cách chạm/vượt p95,
không chứng minh hai ảnh hoàn toàn không giống.

p95 riêng được ước lượng từ các vector gallery đã chuẩn hóa của phiên bản đang
chạy, theo thứ tự ID tăng dần để không phụ thuộc thứ tự trả record của SQL,
tối đa `DISTANCE_SAMPLE_PAIRS` cặp khác nhau, seed `RANDOM_SEED`; nếu số cặp
ít hơn thì dùng toàn bộ cặp. **Không đưa query hoặc nhãn loài vào việc fit tham
chiếu**. Đây là ước lượng thang hiển thị, không phải tối ưu mô hình hay đánh giá
retrieval. Không refit StandardScaler, không ghi đè `distance_stats.json`.

Nếu gallery có dưới 2 ảnh, hiển thị `—`. Nếu p95 bằng 0, chỉ cặp có khoảng cách
bằng 0 (dung sai 1e-10) có thể hiển thị 100%; khoảng cách khác 0 hiển thị `—`,
không bịa thang chuẩn hóa.

## 3. Khác với điểm dùng xếp hạng

Overall/Color/Texture/Shape **giữ nguyên cách tính trước khi thêm giao diện**:
trọng số các khoảng cách descriptor → khoảng cách nhóm → chia p95 của nhóm và
clip → trọng số nhóm thực tế → `Overall = 1 − khoảng cách cuối`.

Phần mở rộng được tính **sau khi đã lấy Top-K**; không lấy trung bình hay cộng
các phần trăm từng descriptor để thay thế Overall. Hai loại p95 khác nhau:

- p95 ba nhóm: artifact production có sẵn, tham gia xếp hạng.
- p95 bảy descriptor: thang giải thích tính trong RAM từ gallery, không xếp hạng.

Tham chiếu có cache tối đa 2 gallery trong mỗi tiến trình, khóa bởi toàn bộ nội
dung vector, phiên bản, seed và số cặp. Gallery thay đổi hoặc restart thì tính
lại; query khác không làm fit lại tham chiếu. Lần đầu có thêm chi phí ước lượng
p95; các lần tiếp theo vẫn có chi phí đọc/hash vector nhưng dùng lại tham chiếu.
Không gọi YOLO/trích xuất lại các ảnh gallery chỉ để hiển thị chi tiết.

## 4. Mapping mã nguồn và API

- `app/retrieval/similarity.py::descriptor_distances`: bảy khoảng cách thô;
  được dùng chung bởi xếp hạng và phần giải thích.
- `app/retrieval/explanation.py`: tham chiếu p95 chỉ đọc, cache và bảy điểm riêng.
- `app/retrieval/search.py`: gắn phần giải thích vào các kết quả đã xếp hạng.
- `app/schemas/search.py`: `feature_comparisons` trong mỗi kết quả,
  `feature_comparison_reference` ở cấp response.
- `app/templates/results.html`, `app/static/css/style.css`: mục mở rộng và thanh %.
- `tests/test_feature_comparison.py`: công thức, dữ liệu suy biến, cache, API/web
  và so sánh bitwise với phép tính khoảng cách trước khi mở rộng.

JSON `similarity` luôn ở miền `[0, 1]` (UI nhân 100) hoặc `null` khi không có
thang tham chiếu. `distance` và `reference_p95` không nhất thiết ở `[0, 1]`.
`within_group_weight` và `effective_group_weight` chỉ cung cấp ngữ cảnh, không
được gọi là tích hệ số đóng góp cuối cùng vì pipeline còn scale/clip ở cấp nhóm.

## 5. Khởi động

Từ môi trường Python đã cài dependencies của CLEAN:

```powershell
cd "D:\PROJECT\BIRD_CBIR_CLEAN"
python -m app serve --port 8001
```

Nếu cổng 8001 đang có server, dừng **đúng tiến trình đó** bằng Ctrl+C trong
terminal của nó rồi chạy lại. Không cần index, migrate, restore hay đổi `.env`.
