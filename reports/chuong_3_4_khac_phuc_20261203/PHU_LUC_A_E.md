# PHỤ LỤC A. MÃ NGUỒN VÀ CHI TIẾT TRIỂN KHAI

Các trích đoạn sau được chuyển khỏi nội dung chính để giữ trọng tâm thuật toán. Chúng lấy từ source hiện hành; tham số và kết quả được giải thích tại vị trí tương ứng trong Chương 3.

**Đoạn mã A.1. Lời gọi suy luận trong YoloBirdSegmenter.segment().**

```python
result = self._load().predict(
    source=image_bgr,
    conf=0.001,
    retina_masks=True,
    verbose=False,
)[0]
```

`source` là ảnh BGR H × W × 3; `conf=0.001` là ngưỡng thu nhận ứng viên, `retina_masks=True` yêu cầu mask chi tiết, `verbose=False` tắt log suy luận. `[0]` lấy kết quả của ảnh đầu vào duy nhất. Không có đối số `imgsz=224` trong lời gọi này. Chương trình đưa các Tensor `boxes.cls`, `boxes.conf`, `masks.data` về NumPy qua `detach().cpu().numpy()`; giữ nhãn bird có confidence ≥ `settings.yolo_confidence=0.05`. Mask sai kích thước nguồn được resize tuyến tính trước ngưỡng 0.5.

**Đoạn mã A.2. Tính điểm lựa chọn một mặt nạ ứng viên.**

```python
binary = mask > 0.5
area_ratio = float(binary.mean())
score = float(confidence) * np.sqrt(max(area_ratio, 1e-8))
candidates.append((score, binary))
```

`binary` là `bool(H,W)`; `mean()` tạo tỷ lệ diện tích, `np.sqrt()` thực hiện tiêu chí lựa chọn dưới đây và `max(candidates,key=lambda item:item[0])[1]` trả mask ứng viên có điểm lớn nhất. Mask này được truyền sang làm sạch, không lưu confidence thành một đặc trưng nhận diện loài.

**Đoạn mã A.3. validate_mask() đọc thống kê thành phần liên thông.**

```python
component_count, _, component_stats, _ = cv2.connectedComponentsWithStats(binary, 8)
component_areas = component_stats[1:, cv2.CC_STAT_AREA] if component_count > 1 else []
significant_cutoff = max(4, int(area * 0.001))
num_components = int(sum(int(value) >= significant_cutoff for value in component_areas))
```

Hàm OpenCV trả số nhãn, ảnh nhãn, ma trận thống kê và trọng tâm; chương trình chỉ giữ số nhãn và `component_stats`. Chế độ liên thông sử dụng là 8. Cột `CC_STAT_AREA` là diện tích từng thành phần, hàng 0 là nền nên bị loại. Ngưỡng `max(4,int(area*0.001))` chỉ giữ những thành phần đáng kể. Kết quả kiểm tra gồm tính hợp lệ, tỷ lệ diện tích, số thành phần, dấu hiệu biên và q. Mặt nạ không hợp lệ không được chuyển sang trích xuất.

**Đoạn mã A.4. normalize_bird() cắt theo bbox có đệm.**

```python
bbox = mask_bbox(cleaned)
assert bbox is not None
x1, y1, x2, y2 = _padded_bbox(bbox, cleaned.shape, config.bbox_padding)
crop_image = image_bgr[y1:y2, x1:x2].copy()
crop_mask = cleaned[y1:y2, x1:x2].copy()
height, width = crop_mask.shape
```

`crop_image` có shape `(h,w,3)`, `crop_mask` có shape `(h,w)` và đã sao chép để xử lý độc lập. Lời gọi resize giữ cùng kích thước đích cho hai mảng nhưng dùng hai cách nội suy:

**Đoạn mã A.5. normalize_bird() đặt giữa canvas.**

```python
canvas = np.zeros((config.target_size, config.target_size, 3), dtype=np.uint8)
canvas_mask = np.zeros((config.target_size, config.target_size), dtype=bool)
offset_x = (config.target_size - new_width) // 2
offset_y = (config.target_size - new_height) // 2
canvas[offset_y : offset_y + new_height, offset_x : offset_x + new_width] = resized_image
canvas_mask[offset_y : offset_y + new_height, offset_x : offset_x + new_width] = resized_mask
canvas[~canvas_mask] = 0
```

`canvas` là `uint8(224,224,3)`, `canvas_mask` là `bool(224,224)`; phần ngoài đối tượng nhận 0. `rgba_image()` dùng `cv2.cvtColor(...,cv2.COLOR_BGR2BGRA)` rồi gán alpha từ mask×255 khi ghi PNG. `ProcessedBird` trả đồng thời ảnh nguồn, ảnh chuẩn hóa, mask, chất lượng và hai mảng crop; `BirdCBIRPipeline.process()` truyền cặp ảnh/mask chuẩn hóa vào `BirdFeatureExtractor.extract()`.

**Đoạn mã A.6. extract_color_features() gọi nhánh Global HSV.**

```python
hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
global_histogram = _joint_hsv_histogram(hsv, binary, JOINT_BINS)
```

Trong `_joint_hsv_histogram()`, biểu thức `hsv[mask.astype(bool)]` tạo mảng N × 3 chỉ gồm pixel chim, N là số pixel có mask bằng 1. Nếu N dưới `minimum_pixels`, `np.zeros()` trả ngay vector `float32` có số chiều bằng tích bộ bin. Nhánh bình thường chuyển Saturation sang số thực trước phép chia để tính trọng số, rồi cộng trọng số vào các ô ba chiều:

**Đoạn mã A.7. _glcm_properties() tính ba thống kê đầu.**

```python
levels = matrix.shape[0]
i, j = np.indices((levels, levels), dtype=np.float64)
delta = i - j
contrast = float(np.sum(matrix * delta**2))
energy = float(np.sqrt(np.sum(matrix**2)))
homogeneity = float(np.sum(matrix / (1.0 + delta**2)))
marginal_i = matrix.sum(axis=1)
```

`matrix.sum(axis=1/0)` tạo hai phân bố biên 32D; `np.arange(32)` cung cấp các mức xám để tính mean và std. Helper áp dụng quy tắc số học sau, bổ sung cho công thức cơ sở ở Chương 2:

**Đoạn mã A.8. Correlation, Entropy và quy tắc số học.**

```python
denominator = std_i * std_j
correlation = (
    float(np.sum((i - mean_i) * (j - mean_j) * matrix) / denominator)
    if denominator > 1e-12
    else 1.0
)
positive = matrix[matrix > 0]
entropy = float(-np.sum(positive * np.log2(positive + 1e-12)))
return contrast, energy, homogeneity, correlation, entropy
```

Nếu ma trận rỗng, helper trả năm số 0. Nếu tích độ lệch chuẩn không vượt 10⁻¹², Correlation nhận 1; Entropy cộng 10⁻¹² trước log để ổn định số học. Kết quả mỗi hướng là tuple năm số thực, ghép thành `per_angle` kích thước 4 × 5. `mean(axis=0)` và `std(axis=0)` lấy thống kê qua bốn hướng; std mặc định `ddof=0`, đúng mẫu số 4 của Chương 2. `column_stack()` ghép Mean/Std của từng thuộc tính rồi `ravel()` tạo 10D theo thứ tự Contrast, Energy, Homogeneity, Correlation, Entropy.

**Đoạn mã A.9. Chuẩn bị ảnh và mask cho Gabor.**

```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
foreground_mean = float(gray[binary].mean())
gray[~binary] = foreground_mean
resized = cv2.resize(gray, (GABOR_SIZE, GABOR_SIZE), interpolation=cv2.INTER_AREA)
resized_mask = cv2.resize(
    binary.astype(np.uint8), (GABOR_SIZE, GABOR_SIZE), interpolation=cv2.INTER_NEAREST
)
```

`gray` là `float32(224,224)` trong [0,1]. Cường độ trung bình lấy chỉ từ `gray[binary]` được điền ra ngoài chim trước resize, nhằm giảm biên tương phản nhân tạo với nền đen. Ảnh về `float32(128,128)` bằng `INTER_AREA`; mask về `uint8(128,128)` bằng `INTER_NEAREST`, không dùng nội suy ảnh màu cho mask.

**Đoạn mã A.10. _bbox_normalized_mask() chuẩn hóa hình học.**

```python
x1, y1, x2, y2 = bbox
crop = binary[y1:y2, x1:x2]
side = max(crop.shape)
canvas = np.zeros((side, side), dtype=np.uint8)
offset_y = (side - crop.shape[0]) // 2
offset_x = (side - crop.shape[1]) // 2
canvas[offset_y : offset_y + crop.shape[0], offset_x : offset_x + crop.shape[1]] = crop
return cv2.resize(canvas, (size, size), interpolation=cv2.INTER_AREA) >= 0.5
```

`bbox` lấy từ pixel mask khác 0, dùng lát cắt nửa mở nên crop không thừa pixel ở cạnh phải/dưới. `np.zeros()` tạo canvas vuông, hai độ lệch nguyên đặt crop vào giữa mà không kéo giãn tỷ lệ. `cv2.resize(...,INTER_AREA)` nhận canvas `uint8`; kết quả được so sánh `>=0.5` để trả `bool(128,128)`. Vì đầu vào resize là số nguyên 0/1, có bước làm tròn của kiểu `uint8`, không phải bản đồ tỷ lệ phủ liên tục chưa lượng tử.

**Đoạn mã A.11. FeatureNormalizers.fit() tạo scaler GLCM.**

```python
glcm = StandardScaler().fit(
    np.stack([bundle.texture[:GLCM_DIM] for bundle in bundles])
)
```

`np.stack()` tạo ma trận N × 10 từ `texture[0:10]`; scaler Gabor nhận N × 36 từ `texture[10:]`, scaler Hu nhận N × 7 signed-log từ `shape[64:71]`. `StandardScaler()` dùng mặc định `with_mean=True`, `with_std=True`, xác định `mean_`, `var_`, `scale_` theo từng cột. Bộ tham số đang triển khai được xác định trên 1402 ảnh hợp lệ của tập lưu trữ, không phải một holdout độc lập.

**Đoạn mã A.12. transform() áp dụng scaler lên GLCM.**

```python
texture = bundle.texture.copy()
shape = bundle.shape.copy()
texture[:GLCM_DIM] = self.glcm.transform(
    texture[:GLCM_DIM].reshape(1, -1)
)[0]
```



**Đoạn mã A.13. transform() áp dụng scaler lên Hu signed-log.**

```python
shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM] = self.hu.transform(
    shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM].reshape(1, -1)
)[0]
```

`reshape(1,-1)` biến vector thành ma trận một hàng đúng giao diện scaler; `[0]` lấy lại vector sau transform. Gabor được xử lý tương tự trên phần còn lại của kết cấu. Hàm trả `FeatureBundle` đã kiểm tra, giữ nguyên HSV, Silhouette và HOG ngoài các lát được chuẩn hóa. Nó không gọi `fit()` khi xử lý một truy vấn.

**Đoạn mã A.14. Lưu ba scaler đã xác định.**

```python
joblib.dump(self.glcm, directory / "glcm_scaler.joblib")
joblib.dump(self.gabor, directory / "gabor_scaler.joblib")
joblib.dump(self.hu, directory / "hu_scaler.joblib")
```

`save(directory)` dùng `joblib.dump()` lưu ba scaler đã có tham số. `FeatureNormalizers.load(directory)` dùng `joblib.load()` nạp lại các tham số đã lưu.

**Đoạn mã A.15. Khôi phục ba mảng REAL[] thành FeatureBundle.**

```python
FeatureBundle(
    np.asarray(feature.color_vector, dtype=np.float32),
    np.asarray(feature.texture_vector, dtype=np.float32),
    np.asarray(feature.shape_vector, dtype=np.float32),
).validate()
```

Ba đối số này được đặt trong `FeatureBundle(...)` theo thứ tự màu, kết cấu, hình dạng; `.validate()` bảo đảm có thể so sánh trước `pipeline.rank()`. Đầu ra truy vấn CSDL vì vậy là dữ liệu ứng viên, không phải Top-5 đã được PostgreSQL tính sẵn. Khối tính khoảng cách và sắp xếp thực hiện trong ứng dụng như Chương 4.

## A.1. Phép đo và xếp hạng ở tầng ứng dụng

**Đoạn mã A.16. chi_square_distance() tính khoảng cách histogram.**

```python
def chi_square_distance(first: np.ndarray, second: np.ndarray) -> float:
    first = np.asarray(first, dtype=np.float64)
    second = np.asarray(second, dtype=np.float64)
    return float(0.5 * np.sum((first - second) ** 2 / (first + second + EPSILON)))
```

**Đoạn mã A.17. euclidean_distance() tính norm hiệu hai vector.**

```python
def euclidean_distance(first: np.ndarray, second: np.ndarray) -> float:
    return float(np.linalg.norm(np.asarray(first, dtype=np.float64) - np.asarray(second, dtype=np.float64)))
```

**Đoạn mã A.18. component_distances() kết hợp khoảng cách màu.**

```python
color = config.color_joint_weight * joint_color + config.color_spatial_weight * spatial_color
```

**Đoạn mã A.19. DistanceRange.normalize() cân thang khoảng cách.**

```python
return float(np.clip(value / (self.p95 + EPSILON), 0.0, 1.0))
```

**Đoạn mã A.20. effective_weights() tính trọng số hiệu dụng.**

```python
weights = np.asarray(
    [config.weight_color, config.weight_texture, config.weight_shape * np.clip(mask_quality, 0.0, 1.0)],
    dtype=np.float64,
)
total = float(weights.sum())
if total <= EPSILON:
    weights[:] = 1.0 / 3.0
else:
    weights /= total
return {"color": float(weights[0]), "texture": float(weights[1]), "shape": float(weights[2])}
```

**Đoạn mã A.21. similarities() tạo điểm tổng và ba điểm nhóm.**

```python
normalized = scaling.normalize(distances)
final_distance = (
    weights["color"] * normalized.color
    + weights["texture"] * normalized.texture
    + weights["shape"] * normalized.shape
)
return (
    float(np.clip(1.0 - final_distance, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.color, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.texture, 0.0, 1.0)),
    float(np.clip(1.0 - normalized.shape, 0.0, 1.0)),
)
```

**Đoạn mã A.22. rank() so sánh một ứng viên với truy vấn.**

```python
score = similarities(
    component_distances(query, candidate, self.settings),
    self.distance_scaling,
    weights,
)
```

**Đoạn mã A.23. rank() sắp giảm dần và chọn Top-K.**

```python
ranked.sort(key=lambda item: item.similarity, reverse=True)
return ranked[: min(top_k, len(ranked))]
```

## A.2. Quản lý tham số và phiên làm việc

Ba scaler và p95 được nạp từ các tệp đã xác định. SQLAlchemy quản lý phiên làm việc và giao dịch; thông tin kết nối đọc từ cấu hình cục bộ. Append giữ tham số, restore yêu cầu bảng rỗng; các tệp ảnh ngoài CSDL được quản lý đồng bộ khi sao lưu. Những chi tiết này không làm thay đổi các phép đo của Chương 4.

# PHỤ LỤC B. VECTOR CỦA Q1 VÀ ẢNH 478

Tệp Q1_VECTOR_VA_ANH_478.csv kèm báo cáo chứa đủ 3537 hàng: chỉ số từ 0, giá trị thô của truy vấn, giá trị dùng so sánh của hai ảnh và hiệu. Các bộ GLCM, Gabor, Silhouette và Hu được in đầy đủ dưới đây; HSV và HOG có trong CSV để giữ tài liệu có thể đọc được.

**Bảng B.1. Đủ 10 thành phần GLCM của hai ảnh.**

|i|Q1 thô|Q1 so sánh|478 so sánh|Hiệu|
|---|---|---|---|---|
|0|5.0555334|-0.74599659|-0.93511164|0.18911505|
|1|1.8611048|-0.58317286|-1.0378108|0.45463794|
|2|0.11621494|0.041205641|0.47044811|-0.42924247|
|3|0.010188583|1.2099586|2.576329|-1.3663704|
|4|0.53430146|0.20265733|0.38780409|-0.18514676|
|5|0.054805446|1.0299481|1.9124862|-0.88253808|
|6|0.84429532|-0.29755798|-0.55574781|0.25818983|
|7|0.058643997|0.7817778|0.31431693|0.46746087|
|8|6.8449411|-0.83080196|-1.5046329|0.67383099|
|9|0.24648951|0.84654498|1.0407863|-0.19424129|

**Bảng B.2. Đủ 36 thành phần Gabor của hai ảnh.**

|i|Q1 thô|Q1 so sánh|478 so sánh|Hiệu|
|---|---|---|---|---|
|0|0.027482439|-0.82714593|-0.94680506|0.11965913|
|1|0.028626591|-0.76692593|-0.84429508|0.077369153|
|2|0.029449126|-0.88414943|-1.0087377|0.12458825|
|3|0.033873435|-0.82832497|-0.98288333|0.15455836|
|4|0.034894682|-0.99418592|-0.71345615|-0.28072977|
|5|0.033517402|-1.3698175|-1.0819347|-0.2878828|
|6|0.062453672|-0.432583|-0.41296238|-0.019620627|
|7|0.066254102|-0.73208487|-0.95112932|0.21904445|
|8|0.064583257|-0.60523188|-1.2568575|0.65162563|
|9|0.071758226|-0.69089615|-1.3539319|0.66303575|
|10|0.040265296|-1.0748748|-1.5672381|0.49236333|
|11|0.040657982|-1.0983467|-1.4389867|0.34063995|
|12|0.072626412|-1.1773882|-1.3298663|0.1524781|
|13|0.072892934|-1.0338103|-1.1989366|0.16512632|
|14|0.064652547|-1.1302686|-1.0878881|-0.042380452|
|15|0.063633308|-1.0017449|-1.0804034|0.078658581|
|16|0.096021593|-0.83723491|-0.78392768|-0.053307235|
|17|0.086638838|-0.98052466|-1.1205605|0.14003587|
|18|0.14675355|-0.67057133|-0.3991572|-0.27141413|
|19|0.15423727|-0.7165575|-0.99973363|0.28317612|
|20|0.12668665|-1.0929967|-1.2715946|0.17859793|
|21|0.1248465|-1.0300022|-1.293941|0.26393878|
|22|0.08170449|-1.4029933|-1.5975764|0.19458306|
|23|0.085104495|-1.1989709|-1.5187095|0.31973863|
|24|0.15633093|-1.0631135|-0.96264422|-0.10046923|
|25|0.16539849|-0.6892184|-0.8659268|0.1767084|
|26|0.13865545|-1.0201495|-0.80339926|-0.2167502|
|27|0.092160396|-1.099727|-1.0210408|-0.078686237|
|28|0.18502791|-0.77856672|-0.44434246|-0.33422425|
|29|0.13977732|-0.88732666|-0.77536404|-0.11196262|
|30|0.18387926|-1.0858977|-0.081768498|-1.0041292|
|31|0.13117003|-1.1831244|-0.26981625|-0.91330817|
|32|0.52287972|-0.33067688|-0.90006691|0.56939003|
|33|0.32399067|-0.5783425|-1.1438404|0.56549793|
|34|0.18253027|-1.0249108|-1.4454402|0.42052937|
|35|0.13788487|-1.0485493|-1.4423162|0.39376688|

**Bảng B.3. Đủ 64 thành phần Silhouette của hai ảnh.**

|i|Q1 thô|Q1 so sánh|478 so sánh|Hiệu|
|---|---|---|---|---|
|0|0|0|0|0|
|1|0.16015625|0.16015625|0|0.16015625|
|2|0|0|0|0|
|3|0|0|0|0|
|4|0|0|0|0|
|5|0|0|0|0|
|6|0|0|0|0|
|7|0|0|0|0|
|8|0.19921875|0.19921875|0|0.19921875|
|9|0.7421875|0.7421875|0.16015625|0.58203125|
|10|0|0|0|0|
|11|0|0|0|0|
|12|0|0|0|0|
|13|0|0|0|0|
|14|0|0|0|0|
|15|0|0|0|0|
|16|0.6796875|0.6796875|0.6171875|0.0625|
|17|0.9921875|0.9921875|0.8671875|0.125|
|18|0.28515625|0.28515625|0.05859375|0.2265625|
|19|0|0|0|0|
|20|0|0|0|0|
|21|0|0|0|0|
|22|0|0|0|0|
|23|0|0|0|0|
|24|0.1953125|0.1953125|0.234375|-0.0390625|
|25|1|1|1|0|
|26|0.98828125|0.98828125|0.921875|0.06640625|
|27|0.74609375|0.74609375|0.53515625|0.2109375|
|28|0.4375|0.4375|0.1640625|0.2734375|
|29|0.046875|0.046875|0|0.046875|
|30|0|0|0|0|
|31|0|0|0|0|
|32|0|0|0.00390625|-0.00390625|
|33|0.6953125|0.6953125|0.73828125|-0.04296875|
|34|1|1|1|0|
|35|1|1|1|0|
|36|1|1|0.87109375|0.12890625|
|37|0.90234375|0.90234375|0.39453125|0.5078125|
|38|0.1015625|0.1015625|0.3046875|-0.203125|
|39|0|0|0.2578125|-0.2578125|
|40|0|0|0|0|
|41|0.03125|0.03125|0.015625|0.015625|
|42|0.65625|0.65625|0.484375|0.171875|
|43|0.765625|0.765625|0.48046875|0.28515625|
|44|0.61328125|0.61328125|0.0234375|0.58984375|
|45|0.6015625|0.6015625|0|0.6015625|
|46|0.2421875|0.2421875|0|0.2421875|
|47|0|0|0|0|
|48|0|0|0|0|
|49|0|0|0|0|
|50|0.05078125|0.05078125|0.04296875|0.0078125|
|51|0|0|0.0078125|-0.0078125|
|52|0|0|0|0|
|53|0|0|0|0|
|54|0.3359375|0.3359375|0|0.3359375|
|55|0.203125|0.203125|0|0.203125|
|56|0|0|0|0|
|57|0|0|0|0|
|58|0|0|0|0|
|59|0|0|0|0|
|60|0|0|0|0|
|61|0|0|0|0|
|62|0|0|0|0|
|63|0.29296875|0.29296875|0|0.29296875|

**Bảng B.4. Đủ 7 thành phần Hu của hai ảnh.**

|i|Q1 thô|Q1 so sánh|478 so sánh|Hiệu|
|---|---|---|---|---|
|0|0.48340088|-1.1358869|-1.0923083|-0.043578625|
|1|1.1929364|-1.172991|-0.88633507|-0.28665596|
|2|2.0790725|-0.53572774|-1.5463402|1.0106125|
|3|2.4705856|-1.2210113|-1.8110515|0.59004021|
|4|4.7558508|0.40869418|0.26113993|0.14755425|
|5|3.1533456|0.44034621|0.37638259|0.063963622|
|6|5.4097233|0.80394018|0.64835668|0.1555835|

# PHỤ LỤC C. SỐ ĐO THỜI GIAN

Các giá trị sau là số thực đo, không suy ra bằng trừ các phạm vi đo khác nhau. Hai bảng thuộc hai lượt đo riêng; lượt HTTP bao gồm xử lý và trả HTML của web.

**Bảng C.1. Mười lần đo từng khối (ms).**

|Lần|Trích xuất|Chuẩn hóa|Đọc CSDL|Xếp hạng|
|---|---|---|---|---|
|1|66.878|1.505|2941.431|262.918|
|2|69.714|1.343|3053.138|467.348|
|3|54.667|1.315|2754.953|636.436|
|4|31.761|1.283|3035.370|781.822|
|5|61.320|1.175|3563.039|797.629|
|6|46.681|2.020|2586.361|668.303|
|7|51.094|1.450|2760.192|396.822|
|8|54.839|1.351|3316.460|234.162|
|9|48.879|1.615|3882.304|249.351|
|10|66.091|1.619|2859.050|423.667|

**Bảng C.2. Mười lần đo HTTP POST /search (ms).**

|Lần|Thời gian|
|---|---|
|1|5861.770|
|2|6384.938|
|3|5673.735|
|4|7817.674|
|5|5520.851|
|6|6276.749|
|7|5341.583|
|8|4852.442|
|9|4939.574|
|10|5920.922|

# PHỤ LỤC D. KIỂM CHỨNG CÀI ĐẶT VÀ CSDL

Hồ sơ kiểm thử ghi 84 trường hợp đạt, không có lỗi. Ba ảnh mã 1, 478, 1192 được trích lại cho sai số lớn nhất 0 tại float32. Q6 là phép đối chiếu vector đã lưu: ảnh 378 trả về chính nó với S=1; ca này chỉ dùng kiểm tra cài đặt, không được tính là ảnh mới để đánh giá chất lượng.

**Bảng D.1. Đối chiếu độc lập đủ 30 kết quả Q1–Q6.**

|Q / hạng|ID|Điểm hệ thống|Điểm độc lập|Sai số|
|---|---|---|---|---|
|Q1/1|478|0.752098878|0.752098878|0.00e+00|
|Q1/2|487|0.720417885|0.720417885|2.22e-16|
|Q1/3|493|0.712692677|0.712692677|0.00e+00|
|Q1/4|483|0.702925440|0.702925440|1.11e-16|
|Q1/5|1049|0.693673836|0.693673836|1.11e-16|
|Q2/1|1192|0.580136468|0.580136468|1.11e-16|
|Q2/2|1169|0.543933873|0.543933873|2.22e-16|
|Q2/3|997|0.528066249|0.528066249|1.11e-16|
|Q2/4|979|0.527983498|0.527983498|3.33e-16|
|Q2/5|1344|0.516892165|0.516892165|1.11e-16|
|Q3/1|1035|0.559496136|0.559496136|0.00e+00|
|Q3/2|1031|0.553127119|0.553127119|3.33e-16|
|Q3/3|1231|0.549060092|0.549060092|2.22e-16|
|Q3/4|1025|0.538587235|0.538587235|2.22e-16|
|Q3/5|1010|0.538559192|0.538559192|1.11e-16|
|Q4/1|558|0.507709661|0.507709661|1.11e-16|
|Q4/2|821|0.498812686|0.498812686|3.33e-16|
|Q4/3|451|0.483904578|0.483904578|1.11e-16|
|Q4/4|444|0.481301566|0.481301566|1.11e-16|
|Q4/5|1241|0.480520690|0.480520690|2.22e-16|
|Q5/1|377|0.555523105|0.555523105|3.33e-16|
|Q5/2|93|0.549556220|0.549556220|1.11e-16|
|Q5/3|15|0.549360016|0.549360016|2.22e-16|
|Q5/4|130|0.540506058|0.540506058|1.11e-16|
|Q5/5|1206|0.540389485|0.540389485|1.11e-16|
|Q6/1|378|1.000000000|1.000000000|0.00e+00|
|Q6/2|404|0.713611928|0.713611928|1.11e-16|
|Q6/3|416|0.670979058|0.670979058|1.11e-16|
|Q6/4|1110|0.654080220|0.654080220|1.11e-16|
|Q6/5|451|0.650080495|0.650080495|2.22e-16|

## D.1. Truy vấn kiểm tra bản ghi mẫu

```sql
SELECT i.id, i.file_name, i.species,
       f.color_vector[1:5], f.texture_vector[1:5],
       f.shape_vector[1:5]
FROM images i JOIN image_features f ON f.image_id = i.id
WHERE i.id = 1;
```

**Bảng D.2. Năm giá trị đầu của từng mảng tại bản ghi mã 1.**

|Nhóm|Năm giá trị đầu|
|---|---|
|Màu|0.003037, 0.010663, 0.000937, 0.000022, 0.002265|
|Kết cấu|-0.444249, -0.877741, 3.027868, -0.748814, 0.915771|
|Hình dạng|0.000000, 0.527344, 0.660156, 0.000000, 0.000000|

# PHỤ LỤC E. KẾT QUẢ THEO NHÓM METADATA

Tên nhóm được giữ nguyên từ dữ liệu, không tự ánh xạ sang danh pháp khoa học. Nhóm 0872 chưa xác định tên, chỉ thuộc bảng bổ sung theo 33 nhóm; không đưa vào cohort chính 32 nhãn có tên. Gallery của cả hai cohort đều gồm 1402 ảnh.

**Bảng E.1. Số ảnh và chất lượng truy xuất theo từng nhóm.**

|Nhãn nguồn|N|P@5|mAP@5|Hit@1|Hit@5|
|---|---|---|---|---|---|
|0872 (chưa xác định)|19|0.6947|0.6272|0.7895|0.8947|
|AFRICAN OYSTER CATCHER|46|0.9130|0.8975|0.9565|1.0000|
|ANDEAN LAPWING|57|0.6596|0.5998|0.8596|0.9825|
|Anthus rubescens|24|0.3250|0.2142|0.2917|0.8333|
|BALTIMORE ORIOLE|20|0.8200|0.7868|0.9000|1.0000|
|BANDED PITA|78|0.9846|0.9817|1.0000|1.0000|
|BLACK NECKED STILT|83|0.8554|0.8351|0.9880|0.9880|
|CALIFORNIA QUAIL|102|0.8824|0.8592|0.9510|0.9804|
|CASPIAN TERN|52|0.9154|0.8960|0.9808|1.0000|
|CHUKAR PARTRIDGE|98|0.9592|0.9494|0.9898|1.0000|
|Calidris alba|48|0.9083|0.8872|0.9792|1.0000|
|Cardinalis cardinalis|21|0.8857|0.8573|0.9048|1.0000|
|Certhia americana|45|0.8044|0.7689|0.9556|1.0000|
|Chordeiles minor|16|0.4875|0.3996|0.6875|0.8750|
|DUSKY ROBIN|28|0.5786|0.4714|0.5357|0.9643|
|Eudocimus albus|17|0.6000|0.5463|0.7647|0.9412|
|GREEN JAY|19|0.9474|0.9396|1.0000|1.0000|
|GREEN WINGED DOVE|29|0.7586|0.7313|0.7931|0.8966|
|HOUSE SPARROW|29|0.4897|0.4078|0.5517|0.8621|
|Junco hyemalis - Slate-colored|22|0.5727|0.4980|0.9091|1.0000|
|KILLDEAR|52|0.7885|0.7496|0.9423|1.0000|
|LARK BUNTING|48|0.7833|0.7571|0.8958|0.9792|
|PARADISE TANAGER|46|0.9174|0.8978|0.9783|1.0000|
|PINK ROBIN|42|0.9143|0.9050|0.9762|1.0000|
|Pyrocephalus rubinus|22|0.8364|0.8009|0.9545|1.0000|
|SAYS PHOEBE|42|0.7429|0.7034|0.8571|0.9762|
|SNOWY PLOVER|37|0.5351|0.4641|0.7027|0.8649|
|Setophaga coronata|19|0.3789|0.2754|0.4211|0.7368|
|TREE SWALLOW|59|0.8068|0.7674|0.8305|0.9661|
|VIOLET BACKED STARLING|35|0.8000|0.7826|0.8286|0.8857|
|WATTLED LAPWING|56|0.7214|0.6874|0.8214|0.8929|
|WOODLAND KINGFISHER|53|0.9283|0.9199|0.9434|0.9811|
|ZEBRA DOVE|38|0.6000|0.5396|0.6842|0.8684|

Tái lập từ thư mục dự án bằng chương trình đi kèm; chương trình chỉ đọc vector, metadata và tham số đã lưu, không fit lại hoặc thay đổi production:

```powershell
python reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py
```

CSV configurations.csv ghi cả hai cohort, leave_one_out_per_query.csv ghi từng truy vấn, leave_one_out_theo_nhom.csv ghi bảng trên. Điều kiện q=1 và quy tắc hòa điểm được nêu trong evaluation.json.
