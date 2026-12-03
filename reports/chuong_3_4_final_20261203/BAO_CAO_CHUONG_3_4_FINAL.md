# CHƯƠNG 3. TRIỂN KHAI TRÍCH XUẤT VÀ QUẢN TRỊ CÁC ĐẶC TRƯNG ẢNH CHIM

## 3.1. Tổng quan phương pháp triển khai

Các bộ đặc trưng ở Chương 2 mô tả những khía cạnh khác nhau của một con chim: thành phần và vị trí màu sắc, sự biến thiên của kết cấu lông, hình thể tổng thể và phân bố đường nét. Để sử dụng các thông tin này trong tìm kiếm ảnh, mỗi ảnh cần được chuyển thành một tập giá trị số có cấu trúc thống nhất. Chương này trình bày cách triển khai quá trình chuyển đổi đó, các giá trị thu được trên ảnh thực tế và phương pháp quản trị chúng trong cơ sở dữ liệu.

Quy trình gồm bốn công đoạn chính: tiền xử lý để xác định vùng chim và chuẩn hóa bố cục; trích xuất bảy bộ đặc trưng; chuẩn hóa những đại lượng có thang đo khác nhau; lưu trữ các vector cùng thông tin quản lý ảnh. Nhờ thực hiện cùng quy trình, đặc trưng của ảnh trong tập lưu trữ và ảnh truy vấn có thể được so sánh trực tiếp ở Chương 4.

![Hình 3.1. Quy trình trích xuất và lưu trữ các đặc trưng ảnh chim.](../chuong_3_4_tieu_luan_20261203/figures/03_01_trich_xuat_luu_tru.png)

Trong bộ dữ liệu đang sử dụng, 1402 ảnh đã được xử lý và có đầy đủ bản ghi đặc trưng. Ảnh sau tiền xử lý có kích thước 224 × 224 pixel, chứa vùng chim ở giữa và có kênh trong suốt biểu diễn phần nền đã loại bỏ. Trong tổng số 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector. Hệ thống chỉ tạo dữ liệu đặc trưng khi vùng đối tượng đáp ứng các điều kiện sử dụng được.

Đối với tập ảnh lưu trữ ban đầu, các thống kê chuẩn hóa được xác định từ tập ảnh này. Khi xử lý ảnh truy vấn hoặc bổ sung ảnh mới, hệ thống sử dụng lại cùng các tham số đã xác định. Cách tổ chức này giữ cho các vector nằm trong cùng hệ quy chiếu; việc chuẩn hóa không được thực hiện độc lập theo từng ảnh.

## 3.2. Các công cụ và thư viện sử dụng

Python được sử dụng để tổ chức quy trình xử lý ảnh, tính toán đặc trưng và thực hiện truy vấn. Những công cụ chính cùng vai trò cụ thể được tổng hợp trong Bảng 3.1. Việc lựa chọn thư viện tập trung vào khả năng thực hiện các phép toán đã xác định ở Chương 2 và liên kết kết quả với hệ cơ sở dữ liệu.

**Bảng 3.1. Vai trò của các công cụ trong hệ thống.**


|Công cụ|Vai trò trong bài toán|
|---|---|
|Python|Tổ chức quy trình ảnh → đặc trưng → dữ liệu lưu trữ → kết quả tìm kiếm.|
|OpenCV|Giải mã/chuyển màu, đổi kích thước, xử lý mặt nạ, Gabor và Hu Moments.|
|NumPy|Tính histogram, ma trận, các thống kê và khoảng cách số học.|
|Scikit-image|Trích HOG theo ô/khối và các quy tắc chuẩn hóa.|
|Scikit-learn|StandardScaler cho GLCM, Gabor và Hu sau signed-log.|
|YOLO11l-seg|Phân đoạn vùng chim bằng mô hình đã huấn luyện trước.|
|PostgreSQL|Quản trị thông tin ảnh và ba mảng số thực đặc trưng.|
|SQLAlchemy; FastAPI/Jinja2|Liên kết cơ sở dữ liệu với quy trình truy vấn và giao diện hiển thị ảnh.|


Mô hình YOLO11l-seg đã huấn luyện trước được dùng để xác định vùng chim. Sau bước này, biểu diễn dùng tìm kiếm được xây dựng bằng các phép trích xuất đặc trưng thủ công, không sử dụng vector nhúng học sâu hoặc bộ phân loại loài. Như vậy, mô hình phân đoạn hỗ trợ chuẩn bị dữ liệu, còn thứ hạng tìm kiếm được quyết định bởi các đặc trưng màu sắc, kết cấu và hình dạng.

## 3.3. Tiền xử lý ảnh

### 3.3.1. Mục đích tiền xử lý

Ảnh thu thập có thể khác nhau về kích thước, nền, vị trí và tỷ lệ đối tượng. Nếu trích xuất trực tiếp trên toàn ảnh, màu cây cối hoặc mặt nước có thể chiếm phần lớn histogram; đường nét của cành cây cũng có thể bị ghi nhận như kết cấu của chim. Bên cạnh đó, một vùng màu có thể nằm ở những vị trí khác nhau chỉ do cách đặt đối tượng trong khung hình, làm giảm ý nghĩa của các đặc trưng có thành phần không gian.

Tiền xử lý nhằm giảm những khác biệt không thuộc nội dung cần tìm kiếm. Ảnh được giải mã thành mảng số nguyên không dấu 8 bit; ảnh màu được xử lý theo thứ tự kênh BGR và giữ riêng kênh alpha nếu có. Thông tin định hướng EXIF được áp dụng một lần để thống nhất với hướng hiển thị của ảnh. Hệ thống không suy đoán vị trí đầu hoặc đuôi từ hình thể; hướng được giữ theo ảnh đã giải mã, trừ khi người sử dụng chủ động yêu cầu lật ngang.

Chi tiết đọc tệp, xử lý đường dẫn và ánh xạ metadata được tách khỏi phần trình bày thuật toán. Đầu vào của bước phân đoạn là ảnh màu đã giải mã và có hướng hiển thị nhất quán; việc lật ngang chỉ được thực hiện khi có yêu cầu chủ động.

![Hình 3.2. Các bước tiền xử lý ảnh trước khi trích xuất đặc trưng.](../chuong_3_4_tieu_luan_20261203/figures/03_02_tien_xu_ly.png)

### 3.3.2. Xác định và phân đoạn vùng chim

**Triển khai nhánh phân đoạn.** `preprocess_array()` nhận ảnh đã giải mã, các cờ `already_preprocessed`, `flip_horizontal`, đối tượng phân đoạn và `settings`. Với ảnh truy vấn, `already_preprocessed=False` nên dùng `YoloBirdSegmenter.segment()`; với ảnh đã xử lý, alpha được ưu tiên hoặc `infer_foreground_mask()` ước lượng nền gần hằng. Cả hai nhánh cùng đi đến `normalize_bird()`:

**Đoạn mã 3.1. preprocess_array() chọn nhánh tiền xử lý.**

```python
bgr, alpha = bgr_and_alpha(image)
if already_preprocessed:
    mask = alpha > 0 if alpha is not None else infer_foreground_mask(bgr)
else:
    mask = (segmenter or get_yolo_segmenter()).segment(bgr)
return normalize_bird(
    bgr,
    mask,
    settings=config,
    flip_horizontal=flip_horizontal,
)
```

`YoloBirdSegmenter._load()` nạp mô hình bằng `ultralytics.YOLO(str(self.settings.yolo_model))` và dùng lại trong đối tượng. Trong `segment()`, lời gọi thực tế là:

**Đoạn mã 3.2. Lời gọi suy luận trong YoloBirdSegmenter.segment().**

```python
result = self._load().predict(
    source=image_bgr,
    conf=0.001,
    retina_masks=True,
    verbose=False,
)[0]
```

`source` là ảnh BGR H × W × 3; `conf=0.001` là ngưỡng thu nhận ứng viên, `retina_masks=True` yêu cầu mask chi tiết, `verbose=False` tắt log suy luận. `[0]` lấy kết quả của ảnh đầu vào duy nhất. Không có đối số `imgsz=224` trong lời gọi này. Chương trình đưa các Tensor `boxes.cls`, `boxes.conf`, `masks.data` về NumPy qua `detach().cpu().numpy()`; giữ nhãn bird có confidence ≥ `settings.yolo_confidence=0.05`. Mask sai kích thước nguồn được resize tuyến tính trước ngưỡng 0.5.

**Đoạn mã 3.3. Tính điểm lựa chọn một mặt nạ ứng viên.**

```python
binary = mask > 0.5
area_ratio = float(binary.mean())
score = float(confidence) * np.sqrt(max(area_ratio, 1e-8))
candidates.append((score, binary))
```

`binary` là `bool(H,W)`; `mean()` tạo tỷ lệ diện tích, `np.sqrt()` thực hiện tiêu chí lựa chọn dưới đây và `max(candidates,key=lambda item:item[0])[1]` trả mask ứng viên có điểm lớn nhất. Mask này được truyền sang làm sạch, không lưu confidence thành một đặc trưng nhận diện loài.

Đầu vào của mô hình phân đoạn là ảnh màu đã được giải mã, còn giữ kích thước nguồn. Đầu ra gồm các đối tượng được phát hiện, mỗi đối tượng có một khung bao, nhãn đối tượng tổng quát, độ tin cậy và mặt nạ phân đoạn. Khung bao xác định vùng hình chữ nhật chứa đối tượng; mặt nạ xác định cụ thể những pixel được xem là thuộc đối tượng đó. Nhãn “bird” ở bước này chỉ phân biệt chim với các loại đối tượng khác, không xác định loài chim.

Quá trình lựa chọn sử dụng hai ngưỡng độ tin cậy. Ngưỡng 0,001 ở bước suy luận giúp thu nhận các đối tượng ứng viên; sau đó chỉ các đối tượng mang nhãn chim và có độ tin cậy từ 0,05 trở lên mới được xét. Mặt nạ được đưa về kích thước ảnh nguồn nếu cần thiết, rồi nhị phân hóa tại ngưỡng 0,5: pixel vượt ngưỡng nhận giá trị 1, các pixel còn lại nhận giá trị 0.

Nếu có nhiều vùng chim, hệ thống chọn vùng có tích giữa độ tin cậy và căn bậc hai của tỷ lệ diện tích lớn nhất:


$$
j^*=\operatorname{argmax}_j\left[c_j\sqrt{\max\left(\frac{A_j}{HW},10^{-8}\right)}\right]
$$

(3.1)


Trong đó c_j là độ tin cậy của đối tượng j; A_j là số pixel của mặt nạ nhị phân ứng viên; H và W là chiều cao, chiều rộng ảnh nguồn. Các đại lượng này đều được lấy từ ảnh và kết quả phân đoạn. Giá trị 10⁻⁸ là hằng ổn định số học. Đầu ra của phép lựa chọn là một mặt nạ nhị phân H × W, được chuyển sang công đoạn làm sạch.

Việc kết hợp độ tin cậy với diện tích giúp ưu tiên một vùng chim vừa rõ ràng vừa có quy mô đáng kể trong ảnh, thay vì chỉ chọn một vùng rất nhỏ có độ tin cậy cao. Tuy nhiên, tiêu chí này không thay thế việc kiểm tra ảnh có đúng một con chim như yêu cầu thu thập. Nếu không có ứng viên phù hợp, quá trình xử lý dừng thay vì xem toàn bộ nền là đối tượng chim.

### 3.3.3. Làm sạch và kiểm tra mặt nạ

Mặt nạ nhị phân được làm sạch bằng phần tử cấu trúc hình ellipse kích thước 3 × 3. Phép Opening thực hiện co rồi giãn, nhằm loại những đốm nhỏ và phần nhô mảnh không bền vững. Phép Closing thực hiện giãn rồi co, giúp lấp những lỗ nhỏ hoặc khe hẹp. Hai phép toán được áp dụng lần lượt, mỗi phép một lần. Kích thước nhỏ được sử dụng để hạn chế biến dạng đường bao; phần mỏ, chân hoặc đầu lông rất mảnh vẫn có thể bị ảnh hưởng.

Sau làm sạch, hệ thống tính diện tích A, tỷ lệ đối tượng ρ=A/(HW), khung bao và số thành phần liên thông đáng kể. Một thành phần chỉ được đếm khi diện tích đạt ít nhất max(4, floor(0,001A)) pixel. Mặt nạ được chấp nhận khi ρ≥0,01 và cạnh nhỏ hơn của khung bao đạt ít nhất 8 pixel. Điều kiện này giúp loại vùng quá nhỏ hoặc quá hẹp để trích xuất đặc trưng ổn định.

**Các hàm làm sạch và kiểm tra.** Trong `app.preprocessing.core`, `clean_mask(mask,kernel_size)` chuyển mask sang `uint8` 0/1; `size` lấy từ cấu hình, được điều chỉnh thành số lẻ dương. Cấu hình hiện tại là 3. Hai lời gọi OpenCV thực tế là:

**Đoạn mã 3.4. clean_mask() áp dụng Opening và Closing.**

```python
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))
opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=1)
return closed.astype(bool)
```

Đầu vào/đầu ra hai phép hình thái có cùng H × W; `iterations=1` chỉ thực hiện mỗi phép một lần. Helper trả `bool` cho `validate_mask()`. Hàm kiểm tra dùng `mask_bbox()` và diện tích để xét kích thước tối thiểu; phần kiểm tra liên thông gọi:

**Đoạn mã 3.5. validate_mask() đọc thống kê thành phần liên thông.**

```python
component_count, _, component_stats, _ = cv2.connectedComponentsWithStats(binary, 8)
component_areas = component_stats[1:, cv2.CC_STAT_AREA] if component_count > 1 else []
significant_cutoff = max(4, int(area * 0.001))
num_components = int(sum(int(value) >= significant_cutoff for value in component_areas))
```

Hàm OpenCV trả số nhãn, ảnh nhãn, ma trận thống kê và trọng tâm; chương trình chỉ giữ số nhãn và `component_stats`. Chế độ liên thông sử dụng là 8. Cột `CC_STAT_AREA` là diện tích từng thành phần, hàng 0 là nền nên bị loại. Ngưỡng `max(4,int(area*0.001))` chỉ giữ những thành phần đáng kể. Kết quả kiểm tra gồm tính hợp lệ, tỷ lệ diện tích, số thành phần, dấu hiệu biên và q. Mặt nạ không hợp lệ không được chuyển sang trích xuất.

Chỉ số q mô tả mức độ sử dụng được của mặt nạ theo các quy tắc thiết kế:


$$
q=0.45q_A+0.25q_B+0.20q_C+0.10q_E
$$

(3.2)



$$
q_A=\min\left(1,\frac{\rho}{2\cdot0.01}\right),\quad q_B=\min\left(1,\frac{b}{2\cdot8}\right),\quad q_C=\begin{cases}1,&n=1,\\\max(0.25,1/\max(1,n)),&n\ne1.\end{cases}
$$

(3.3)


Trong các biểu thức trên, b là độ dài cạnh nhỏ hơn của khung bao; n là số thành phần liên thông đáng kể. q_E bằng 0,65 nếu tỷ lệ pixel đối tượng lớn nhất trên một trong bốn cạnh ảnh vượt 0,35, và bằng 1 trong trường hợp còn lại. q_A phản ánh quy mô vùng chim; q_B phản ánh kích thước khung bao; q_C giảm khi vùng chim bị phân mảnh; q_E giảm khi mặt nạ chiếm nhiều phần biên ảnh. q được tính trên mặt nạ sạch ở kích thước nguồn, trước khi chuẩn hóa ảnh về 224 × 224.

Các thành phần q_A, q_B, q_C, q_E có giá trị trong khoảng từ 0 đến 1; tổng có trọng số tạo q trong cùng khoảng. Mặt nạ không hợp lệ được gán q=0 và không tiếp tục trích xuất. Ở giai đoạn tìm kiếm, q được dùng để điều chỉnh ảnh hưởng của nhóm hình dạng. Đây là chỉ số theo quy tắc, không phải độ chính xác phân đoạn so với một mặt nạ chuẩn; q gần 1 vẫn có thể xuất hiện khi một phần chi tiết giải phẫu bị mất.

### 3.3.4. Chuẩn hóa kích thước và bố cục ảnh

Khung bao được xác định từ các pixel có mặt nạ bằng 1 sau làm sạch. Mỗi chiều được mở rộng thêm 10% ở hai phía, làm tròn lên số pixel nguyên và giới hạn trong ảnh nguồn. Ảnh màu và mặt nạ được cắt theo cùng khung này, bảo đảm chúng luôn khớp vị trí.

Với phần ảnh cắt có chiều rộng w và chiều cao h, hệ số thu phóng và kích thước mới được tính như sau:


$$
s=\min(T/w,T/h),\quad w^\prime=\operatorname{round}(sw),\quad h^\prime=\operatorname{round}(sh)
$$

(3.4)


T=224 là kích thước canvas đích. Kích thước w′, h′ được làm tròn và giới hạn từ 1 đến T pixel. Ảnh màu sử dụng nội suy theo diện tích khi thu nhỏ và nội suy bậc ba khi phóng lớn; mặt nạ sử dụng láng giềng gần nhất để duy trì giá trị nhị phân. Phần ảnh đã đổi kích thước được đặt giữa canvas vuông, với độ lệch mỗi chiều bằng phần nguyên của (T−kích thước mới)/2. Những pixel ngoài mặt nạ nhận màu 0; kênh alpha được tạo từ mặt nạ để lưu ảnh trong suốt.

Cách thu phóng đồng đều hai chiều bảo toàn tỷ lệ hình thể tốt hơn kéo giãn riêng chiều ngang và dọc. Phần đệm giúp các ảnh có cùng kích thước mà không buộc thân chim thon hoặc đuôi dài biến dạng thành khung vuông. Kết quả minh họa thực tế được thể hiện ở Hình 3.3.

![Hình 3.3. Ảnh gốc, mặt nạ được chọn, mặt nạ sạch và ảnh chuẩn hóa của ví dụ truy vấn.](../chuong_3_4_tieu_luan_20261203/figures/03_03_anh_tien_xu_ly.png)

**Triển khai cắt, đổi kích thước và đặt giữa.** `normalize_bird()` nhận ảnh BGR, mask và cấu hình. `mask_bbox()` dùng `np.nonzero()` lấy các tọa độ, min/max tạo bbox nửa mở; `_padded_bbox()` mở rộng theo `bbox_padding=0.10`, dùng `np.ceil()` và giới hạn theo biên ảnh. Ảnh và mask được cắt bằng cùng lát chỉ mục:

**Đoạn mã 3.6. normalize_bird() cắt theo bbox có đệm.**

```python
bbox = mask_bbox(cleaned)
assert bbox is not None
x1, y1, x2, y2 = _padded_bbox(bbox, cleaned.shape, config.bbox_padding)
crop_image = image_bgr[y1:y2, x1:x2].copy()
crop_mask = cleaned[y1:y2, x1:x2].copy()
height, width = crop_mask.shape
```

`crop_image` có shape `(h,w,3)`, `crop_mask` có shape `(h,w)` và đã sao chép để xử lý độc lập. Lời gọi resize giữ cùng kích thước đích cho hai mảng nhưng dùng hai cách nội suy:

**Đoạn mã 3.7. normalize_bird() đổi kích thước ảnh và mask.**

```python
scale = min(config.target_size / width, config.target_size / height)
new_width = max(1, min(config.target_size, round(width * scale)))
new_height = max(1, min(config.target_size, round(height * scale)))
interpolation = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC
resized_image = cv2.resize(crop_image, (new_width, new_height), interpolation=interpolation)
resized_mask = cv2.resize(
    crop_mask.astype(np.uint8), (new_width, new_height), interpolation=cv2.INTER_NEAREST
).astype(bool)
```

Các đối số `(new_width,new_height)` của OpenCV theo thứ tự rộng–cao, khác thứ tự shape NumPy. Kích thước được suy từ `config.target_size=224` và công thức thu phóng, không truyền cứng cả hai cạnh để kéo giãn hình chim. Bước đặt giữa dùng NumPy:

**Đoạn mã 3.8. normalize_bird() đặt giữa canvas.**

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

Kích thước 224 × 224 thuộc bước chuẩn hóa chung. Một số bộ đặc trưng tiếp tục đưa dữ liệu về kích thước khảo sát riêng: Gabor dùng 128 × 128, Silhouette chuẩn hóa mặt nạ về 128 × 128 và HOG dùng 160 × 160. Các kích thước này có chức năng khác nhau, không phải những phiên bản mâu thuẫn của ảnh đầu vào.

## 3.4. Triển khai trích xuất các bộ đặc trưng

Chương 2 đã xác định biểu diễn và cơ sở toán học của bảy bộ đặc trưng. Mục này tập trung vào cách chuyển các biểu thức đó thành thao tác trên mảng ảnh: hàm do nhóm xây dựng tổ chức dữ liệu, còn các hàm OpenCV, NumPy và Scikit-image thực hiện những phép tính thành phần. Các trích đoạn dưới đây lấy trực tiếp từ chương trình; mỗi đoạn chỉ trình bày phần cần thiết trong hàm được nêu, không phải một chương trình độc lập.

Đầu vào chung là `processed.image`, mảng BGR `uint8` kích thước 224 × 224 × 3 với giá trị từ 0 đến 255, và `processed.mask`, mảng `bool` 224 × 224. Hai mảng được tạo bởi `preprocess_array()` thông qua `normalize_bird()`. `BirdFeatureExtractor.extract()` trong `app.features.extractor` gọi các bộ trích xuất trên cùng cặp đầu vào rồi ghép kết quả thành `FeatureBundle`. Thứ tự của các phần được giữ cố định để việc chuẩn hóa và tính khoảng cách đọc đúng vị trí.

### 3.4.1. Global HSV Histogram

**a. Công cụ và thuật toán sử dụng**

Hàm tự xây dựng `extract_color_features(image, mask)` trong `app.features.color` điều phối cả Global và Spatial HSV. Global được tính bằng hàm hỗ trợ `_joint_hsv_histogram()`. Hàm này sử dụng `cv2.cvtColor()` của OpenCV, lựa chọn phần tử bằng mặt nạ và các hàm `np.histogramdd()`, `np.roll()`, `ravel()`, `sum()` của NumPy. Chuỗi thao tác thực hiện trọng số bão hòa, histogram ba chiều, làm trơn vòng Hue và L1 ở mục 2.1.1; không cần viết lại những công thức đó tại đây.

**b. Dữ liệu đầu vào và tham số**

Ảnh BGR và mặt nạ lấy từ kết quả tiền xử lý chung. `binary=np.asarray(mask, dtype=bool)` thống nhất kiểu mặt nạ; hàm kiểm tra cùng kích thước và mặt nạ không rỗng trước khi chuyển màu. `JOINT_BINS=(18,4,4)` là hằng trong module, không phải số bin suy ra riêng cho từng ảnh. Trong helper, `minimum_pixels=1` là mặc định của nhánh Global; miền histogram là H∈[0,180), S,V∈[0,256). Hằng 0.10/0.90 và 0.50/0.25/0.25 được ghi trực tiếp trong phép tính, khác với trọng số kết hợp khoảng cách ở Chương 4.

**c. Quy trình triển khai thuật toán**

`cv2.COLOR_BGR2HSV` yêu cầu thứ tự kênh BGR của OpenCV. Kết quả `hsv` vẫn là `uint8`, kích thước 224 × 224 × 3; H nằm từ 0 đến 179, S và V từ 0 đến 255. Helper nhận mảng này cùng mặt nạ và bộ bin:

**Đoạn mã 3.9. extract_color_features() gọi nhánh Global HSV.**

```python
hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
global_histogram = _joint_hsv_histogram(hsv, binary, JOINT_BINS)
```

Trong `_joint_hsv_histogram()`, biểu thức `hsv[mask.astype(bool)]` tạo mảng N × 3 chỉ gồm pixel chim, N là số pixel có mask bằng 1. Nếu N dưới `minimum_pixels`, `np.zeros()` trả ngay vector `float32` có số chiều bằng tích bộ bin. Nhánh bình thường chuyển Saturation sang số thực trước phép chia để tính trọng số, rồi cộng trọng số vào các ô ba chiều:

**Đoạn mã 3.10. _joint_hsv_histogram() cộng trọng số vào histogram.**

```python
saturation_weights = 0.10 + 0.90 * pixels[:, 1].astype(np.float32) / 255.0
histogram, _ = np.histogramdd(
    pixels.astype(np.float32),
    bins=bins,
    range=((0, 180), (0, 256), (0, 256)),
    weights=saturation_weights,
)
histogram = histogram.astype(np.float32)
```

`pixels.astype(np.float32)` là tập quan sát N × 3; `bins` quy định số khoảng trên từng trục; `range` xác định chính xác biên chia; `weights` là mảng N trọng số từ cột Saturation. `np.histogramdd()` trả histogram và danh sách biên; chương trình chỉ dùng histogram, chuyển về `float32`. Như vậy đây không phải ba histogram H, S, V độc lập và cũng không phải `cv2.calcHist()` đếm pixel đồng trọng số.

**Đoạn mã 3.11. Làm trơn vòng Hue và chuẩn hóa L1.**

```python
histogram = (
    0.50 * histogram
    + 0.25 * np.roll(histogram, 1, axis=0)
    + 0.25 * np.roll(histogram, -1, axis=0)
)
histogram = histogram.ravel()
total = float(histogram.sum())
if total > 0:
    histogram /= total
return histogram
```

Hai lời gọi `np.roll(..., axis=0)` dịch tuần hoàn theo trục Hue: phần tử ở đầu/cuối vẫn có bin lân cận. Các trục S,V không đổi. `ravel()` trải 18 × 4 × 4 theo thứ tự hàng C, nên V đổi nhanh nhất như chỉ số ở Chương 2. `sum()` tính tổng sau làm trơn; phép chia tại chỗ chỉ thực hiện khi tổng dương. Helper trả vector 288D cho `extract_color_features()` ghép với Spatial; đầu ra chung còn được kiểm chiều và xử lý giá trị không hữu hạn bằng `np.nan_to_num()`.

**d. Kết quả đầu ra và minh họa thực tế**

Tại pixel (x,y)=(58,123) của Q1, BGR=(49, 43, 199) và HSV=(179, 200, 199), mặt nạ bằng 1. Pixel thuộc bin (17, 3, 3), có chỉ số 287 và trọng số 0.10+0.90×200/255≈0.80588239. Sau khi cộng mọi pixel, tổng trọng số tại bin này là 298.538818; sau làm trơn là 329.987640; sau L1 là 0.05163000. Giá trị cuối là tỷ lệ của bin sau xử lý toàn vùng chim, không phải riêng trọng số pixel ví dụ.

![Hình 3.4. Histogram màu ở các giai đoạn xử lý và ba vùng Spatial.](../chuong_3_4_tieu_luan_20261203/figures/03_04_mau_sac.png)

Đầu ra Global là `np.ndarray` có `dtype=float32`, `shape=(288,)`, không âm; tổng bằng 1 khi có pixel hợp lệ. Nó nằm tại `color[0:288]`, không qua StandardScaler và được so sánh bằng Chi-square ở Chương 4.

**e. Lý do lựa chọn cách triển khai**

`np.histogramdd()` hỗ trợ trực tiếp histogram ba chiều có trọng số, tránh vòng lặp Python cho từng pixel. `np.roll()` thể hiện đúng biên tuần hoàn Hue, thay vì làm trơn như một trục tuyến tính khiến hai sắc đỏ gần nhau bị tách ở hai đầu. Helper dùng chung cho Global và Spatial để hai nhánh không lệch quy tắc trọng số/L1. Đổi số bin hoặc hằng làm trơn sẽ thay đổi định nghĩa vector, vì vậy các ảnh lưu trữ và truy vấn phải được chuyển đổi đồng bộ nếu thay cách trích xuất.

### 3.4.2. Spatial HSV Histogram

**a. Công cụ và thuật toán sử dụng**

Spatial nằm trong cùng `extract_color_features()` của `app.features.color`, dùng `mask_bbox()` do nhóm xây dựng ở `app.preprocessing.core` để xác định khung bao. NumPy chia vùng bằng `np.linspace()`, tạo mặt nạ bằng `np.zeros_like()` và ghép vector bằng `np.concatenate()`. Mỗi vùng gọi lại `_joint_hsv_histogram()`, thực hiện biểu diễn ở mục 2.1.2.

**b. Dữ liệu đầu vào và tham số**

Ảnh HSV 224 × 224 × 3 đã chuyển ở nhánh Global được dùng lại, không chuyển màu lần nữa. `mask_bbox(binary)` trả bộ bốn số nguyên `(x1,y1,x2,y2)` theo khoảng nửa mở; x2,y2 nằm ngoài pixel cuối. `SPATIAL_REGIONS=3`, `SPATIAL_BINS=(12,3,2)`, `minimum_pixels=8` là các tham số thực tế. Ba vùng là dải hình học trái–giữa–phải của khung bao chim, không phải ba nhãn giải phẫu.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.12. Chia vùng bbox và tính ba histogram Spatial.**

```python
boundaries = np.linspace(x1, x2, SPATIAL_REGIONS + 1, dtype=int)
regions: list[np.ndarray] = []
for index in range(SPATIAL_REGIONS):
    region_mask = np.zeros_like(binary)
    region_mask[y1:y2, boundaries[index] : boundaries[index + 1]] = binary[
        y1:y2, boundaries[index] : boundaries[index + 1]
    ]
    regions.append(
        _joint_hsv_histogram(hsv, region_mask, SPATIAL_BINS, minimum_pixels=8)
    )
vector = np.concatenate((global_histogram, *regions)).astype(np.float32)
```

`np.linspace(x1,x2,4,dtype=int)` tạo bốn biên nguyên từ tọa độ bbox, không chia ba trên toàn canvas 224. Với từng `index`, mặt nạ `region_mask` có cùng shape và dtype với `binary`; chỉ dải cột tương ứng được sao chép từ mặt nạ chim. Do đó pixel nền ở cùng dải vẫn bị loại. Đây là cách thực hiện mặt nạ vùng M_r đã định nghĩa ở Chương 2.

Helper nhận `hsv`, `region_mask`, bộ bin 12 × 3 × 2 và ngưỡng 8 pixel. Mỗi lần gọi trả `float32(72,)`; vùng đủ pixel được chuẩn hóa L1 riêng, vùng quá ít pixel trả toàn 0. `regions` giữ ba vector theo thứ tự trái → giữa → phải; `np.concatenate((global_histogram,*regions))` trả `float32(504,)`. Không chuẩn hóa lại toàn bộ 504 giá trị, vì sẽ thay đổi ý nghĩa từng histogram.

**d. Kết quả đầu ra và minh họa thực tế**

Khung bao cuối của Q1 là (21,29,224,206). Các biên ngang là [21, 88, 156, 224]; số pixel đối tượng trong ba vùng lần lượt 4283, 3954, 1413. Cả ba vùng đạt điều kiện 8 pixel nên đều tạo phân bố L1. Hình 3.4 cho thấy các vùng có tỷ lệ bin khác nhau dù cùng một ảnh. Mọi thành phần và vị trí vùng được giữ trong phụ lục số liệu.

Spatial gồm 216 giá trị tại `color[288:504]`. Chỉ số vùng, bin H/S/V được khôi phục theo mục 2.1.2. Mỗi vùng hợp lệ có tổng 1, nên tổng Spatial có thể bằng 3. Khi so sánh, chương trình đo Chi-square riêng từng đoạn 72D rồi lấy trung bình, không coi cả Spatial như một histogram L1 duy nhất.

**e. Lý do lựa chọn cách triển khai**

Khung bao giúp các vùng bám theo vị trí tương đối của chim thay vì phụ thuộc phần đệm. Dùng chung helper giảm lặp thuật toán và làm rõ chỉ có bộ bin, mặt nạ, ngưỡng pixel khác Global. Ngưỡng 8 hạn chế hình thành phân bố từ quá ít quan sát; nó cũng khiến vùng nhỏ mất đóng góp màu. Chia nhiều dải hoặc dùng lưới hai chiều giữ vị trí chi tiết hơn nhưng dễ nhạy tư thế; chương trình hiện giữ ba vùng đã xác định ở Chương 2.

### 3.4.3. GLCM

**a. Công cụ và thuật toán sử dụng**

`extract_texture_features()` trong `app.features.texture` tạo GLCM thông qua hai helper `_masked_glcm()` và `_glcm_properties()` do nhóm xây dựng. OpenCV chỉ chuyển ảnh BGR sang xám; NumPy chọn cặp, tích lũy ma trận, tính phân bố biên và năm thống kê. Chương trình không gọi `skimage.feature.graycomatrix()` hoặc `graycoprops()`. Phần tự xây dựng giữ điều kiện cả hai pixel phải thuộc chim, gắn với các công thức tại mục 2.2.1.

**b. Dữ liệu đầu vào và tham số**

Ảnh BGR và `binary` lấy từ tiền xử lý. `cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)` trả `uint8(224,224)` trong [0,255]. `GRAY_LEVELS=32`; bốn độ lệch `(dy,dx)` là `(0,1),(-1,1),(-1,0),(-1,-1)`. Ảnh được nâng sang `uint16` trước nhân 32 để tránh tràn số nguyên 8 bit, sau lượng tử trả về `uint8` trong [0,31]. Mười thành phần GLCM được đặt tại đầu vector kết cấu, theo thứ tự năm thuộc tính, mỗi thuộc tính gồm Mean rồi Std.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.13. Lượng tử xám và tổng hợp thống kê bốn hướng.**

```python
quantized = np.minimum(gray.astype(np.uint16) * GRAY_LEVELS // 256, GRAY_LEVELS - 1).astype(
    np.uint8
)
offsets = ((0, 1), (-1, 1), (-1, 0), (-1, -1))
per_angle = np.asarray(
    [_glcm_properties(_masked_glcm(quantized, binary, dy, dx)) for dy, dx in offsets],
    dtype=np.float64,
)
glcm = np.column_stack((per_angle.mean(axis=0), per_angle.std(axis=0))).ravel()
```

Mỗi cặp dy,dx được truyền vào `_masked_glcm(quantized,binary,dy,dx)`. Helper tính các khoảng lát cắt nguồn/đích nằm hoàn toàn trong ảnh. Hai mảng `source`, `target` có cùng shape; `valid` là phép AND giữa hai lát mặt nạ tại các vị trí cách nhau đúng độ lệch. Chỉ các vị trí có `valid=True` được cộng vào ma trận:

**Đoạn mã 3.14. _masked_glcm() chỉ đếm cặp hợp lệ.**

```python
source = quantized[y0_start:y0_stop, x0_start:x0_stop]
target = quantized[y0_start + dy : y0_stop + dy, x0_start + dx : x0_stop + dx]
valid = mask[y0_start:y0_stop, x0_start:x0_stop] & mask[
    y0_start + dy : y0_stop + dy, x0_start + dx : x0_stop + dx
]
matrix = np.zeros((levels, levels), dtype=np.float64)
if np.any(valid):
    np.add.at(matrix, (source[valid], target[valid]), 1.0)
    np.add.at(matrix, (target[valid], source[valid]), 1.0)
total = float(matrix.sum())
if total > 0:
    matrix /= total
return matrix
```

`np.add.at()` cộng dồn đúng ngay cả khi chỉ số mức xám lặp nhiều lần, khác phép gán chỉ mục tăng thông thường có thể bỏ lần xuất hiện lặp. Lần gọi thứ hai đổi nguồn/đích để đối xứng hóa; cặp trên đường chéo cũng được cộng hai lần đúng như chương trình hiện tại. Ma trận khởi tạo `float64(32,32)` được chia tổng nếu tổng dương; đây là ma trận xác suất P_δ của Chương 2, không phải vector đầu ra cuối.

Trong `_glcm_properties()`, `np.indices()` tạo lưới chỉ số i,j. Các phép `np.sum()`, `np.sqrt()` và phân bố biên tính Contrast, Energy, Homogeneity, Correlation; Entropy dùng `np.log2()` trên phần tử dương:

**Đoạn mã 3.15. _glcm_properties() tính ba thống kê đầu.**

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

**Đoạn mã 3.16. Correlation, Entropy và quy tắc số học.**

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

**d. Kết quả đầu ra và minh họa thực tế**

![Hình 3.5. Bốn ma trận GLCM được tạo từ các cặp pixel hợp lệ của Q1.](../chuong_3_4_tieu_luan_20261203/figures/03_05_glcm.png)

**Bảng 3.2. Mười thành phần GLCM trước và sau StandardScaler.**


|Thành phần|Trước chuẩn hóa|Sau StandardScaler|
|---|---|---|
|Contrast Mean|5.055533|-0.745997|
|Contrast Std|1.861105|-0.583173|
|Energy Mean|0.116215|0.041206|
|Energy Std|0.010189|1.209959|
|Homogeneity Mean|0.534301|0.202657|
|Homogeneity Std|0.054805|1.029948|
|Correlation Mean|0.844295|-0.297558|
|Correlation Std|0.058644|0.781778|
|Entropy Mean|6.844941|-0.830802|
|Entropy Std|0.246490|0.846545|


Một cặp pixel thật ở (y,x)=(123,51) và (123,52) có mức xám 66 và 78, được lượng tử thành 8 và 9. Cả hai thuộc chim nên cặp này được cộng vào hai ô đối xứng. Bảng 3.2 tổng hợp dữ liệu từ tất cả cặp hợp lệ và bốn hướng, không chỉ cặp minh họa.

10 giá trị thô được chuyển sang `float32`, trả về bởi `extract_texture_features()` và đặt tại `texture[0:10]`. Gabor được ghép tiếp tại `texture[10:46]`, tạo nhóm kết cấu 46 chiều. StandardScaler riêng của GLCM và Gabor được áp dụng ở mục 3.5 trước so sánh. Không có phần tử dự phòng ngoài hai bộ này.

**e. Lý do lựa chọn cách triển khai**

Chỉ lấy cặp có hai đầu trong mask tránh đưa nền 0 vào thống kê lông. NumPy cho phép diễn đạt rõ quy tắc này, bốn độ lệch và thứ tự đầu ra; dùng hàm GLCM toàn ảnh mà không xử lý cặp hợp lệ sẽ không tương đương. Lượng tử 32 mức làm ma trận gọn hơn 256 mức; Mean/Std giảm vector còn 10D nhưng không giữ danh tính từng hướng. Các quy tắc ngoại lệ được xác định thống nhất cho ảnh lưu trữ và truy vấn.

### 3.4.4. Gabor

**a. Công cụ và thuật toán sử dụng**

`extract_gabor_features()` trong `app.features.gabor` dùng `_kernel()` do nhóm xây dựng và các hàm OpenCV `getGaborKernel()`, `resize()`, `getStructuringElement()`, `erode()`, `filter2D()`. NumPy chuẩn hóa kernel, lấy trị tuyệt đối và Mean/Std. Các thao tác này triển khai kernel, đáp ứng thực và thống kê ở mục 2.2.2, không phải Gabor phức.

**b. Dữ liệu đầu vào và tham số**

Đầu vào là ảnh BGR và mask chung. Các hằng module gồm `GABOR_SIZE=128`, bước sóng `(4.0,8.0,16.0)`, sáu hướng `index*np.pi/6`, `EPSILON=1e-8`. Trong `_kernel(wavelength,orientation)`, σ=0.56λ, cạnh kernel là `ceil(6σ)` rồi tăng 1 nếu chẵn, nên lần lượt 15,27,55; γ=0.5 và ψ=0.0. `GABOR_KERNELS` được tạo theo thứ tự bước sóng rồi hướng khi nạp module, dùng lại giữa các ảnh.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.17. _kernel() tạo và chuẩn hóa bộ lọc Gabor.**

```python
kernel = cv2.getGaborKernel(
    (size, size),
    sigma,
    orientation,
    wavelength,
    gamma=0.5,
    psi=0.0,
    ktype=cv2.CV_32F,
)
kernel -= float(kernel.mean())
kernel /= float(np.sqrt(np.sum(kernel * kernel)) + EPSILON)
return kernel
```

`cv2.getGaborKernel()` trả ma trận `float32`, cạnh `size`, với góc `orientation` tính bằng radian và bước sóng tính theo pixel trên ảnh 128. `kernel.mean()` và phép chia norm thực hiện bước trừ trung bình/chuẩn hóa kernel trong Chương 2; epsilon được cộng ngoài căn. Đầu ra `_kernel()` được lưu để dùng làm đối số bộ lọc.

**Đoạn mã 3.18. Chuẩn bị ảnh và mask cho Gabor.**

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

**Đoạn mã 3.19. Co mask, lọc ảnh và thống kê đáp ứng.**

```python
erosion_radius = max(1, int(round(wavelength / 2.0)))
support = cv2.getStructuringElement(
    cv2.MORPH_ELLIPSE,
    (erosion_radius * 2 + 1, erosion_radius * 2 + 1),
)
valid = cv2.erode(resized_mask, support, iterations=1).astype(bool)
if not np.any(valid):
    valid = resized_mask.astype(bool)
response = np.abs(cv2.filter2D(resized, cv2.CV_32F, kernel, borderType=cv2.BORDER_REFLECT))
values = response[valid]
statistics.extend((float(values.mean()), float(values.std())))
```

Ở mỗi λ, bán kính co là 2,4 hoặc 8. Phần tử ellipse có cạnh `2*erosion_radius+1`; `erode(...,iterations=1)` tạo vùng thống kê rồi chuyển sang `bool`. Nếu vùng co rỗng, chương trình dùng mask 128 ban đầu. `cv2.filter2D()` nhận ảnh đã chuẩn bị, `ddepth=cv2.CV_32F`, kernel và `BORDER_REFLECT`; đầu ra là đáp ứng tương quan hai chiều cùng kích thước ảnh. `np.abs()` lấy trị tuyệt đối, `response[valid]` chọn N giá trị của Ω*, `mean()/std()` tạo hai số của bộ lọc. Với ψ=0, kernel đối xứng qua gốc nên phép tương quan phù hợp với biểu thức tích chập đang dùng ở Chương 2. `std()` dùng `ddof=0`.

**d. Kết quả đầu ra và minh họa thực tế**

![Hình 3.6. Các kernel Gabor và đáp ứng thực tế theo bước sóng, hướng.](../chuong_3_4_tieu_luan_20261203/figures/03_06_gabor.png)

**Bảng 3.3. Mean và Std của 18 bộ lọc trước StandardScaler.**


|λ|θ (độ)|Mean|Std|
|---|---|---|---|
|4|0|0.027482|0.028627|
|4|30|0.029449|0.033873|
|4|60|0.034895|0.033517|
|4|90|0.062454|0.066254|
|4|120|0.064583|0.071758|
|4|150|0.040265|0.040658|
|8|0|0.072626|0.072893|
|8|30|0.064653|0.063633|
|8|60|0.096022|0.086639|
|8|90|0.146754|0.154237|
|8|120|0.126687|0.124846|
|8|150|0.081704|0.085104|
|16|0|0.156331|0.165398|
|16|30|0.138655|0.092160|
|16|60|0.185028|0.139777|
|16|90|0.183879|0.131170|
|16|120|0.522880|0.323991|
|16|150|0.182530|0.137885|


`np.asarray(statistics,dtype=np.float32)` tạo vector `(36,)`, theo λ tăng, θ tăng, mỗi bộ Mean rồi Std. Hàm kiểm chiều, dùng `np.nan_to_num()`, sau đó trả vector cho tầng ghép tại `texture[10:46]`. StandardScaler của Gabor được áp dụng ở mục 3.5 trước Euclidean.

**e. Lý do lựa chọn cách triển khai**

Tạo kernel một lần tránh tính lại cùng bộ lọc cho mỗi ảnh. Phép lọc OpenCV thực hiện thao tác ma trận hiệu quả hơn vòng lặp Python; việc tự chuẩn bị ảnh và mask giữ được quy tắc thống kê riêng. Điền trung bình và co mask giảm tác động nền nhưng không loại tuyệt đối đường bao, vì bán kính co nhỏ hơn bán kính một số kernel. Giữ Mean/Std giúp vector 36D gọn, đổi lại mất vị trí đáp ứng; không diễn giải chúng thành số vân lông đã nhận dạng.

### 3.4.5. BBox Silhouette Grid

**a. Công cụ và thuật toán sử dụng**

`extract_shape_features()` trong `app.features.shape` gọi `_silhouette_grid()`, rồi `_bbox_normalized_mask()`; cả ba do nhóm xây dựng. `mask_bbox()` lấy khung bao, NumPy tạo canvas/chia lưới/tính mean và `cv2.resize()` chuẩn hóa mặt nạ. Đây là cách triển khai tỷ lệ chiếm diện tích ô tại mục 2.3.1.

**b. Dữ liệu đầu vào và tham số**

Bộ trích xuất chỉ nhận mask, không nhận màu ảnh. Nó kiểm mặt nạ hai chiều không rỗng, đổi sang `bool`; helper hình học chuyển sang `uint8`. `size=128` là đối số mặc định của helper; `GRID_SIZE=8` là hằng module. Trong chuẩn hóa bbox, `crop.shape` là `(chiều cao,chiều rộng)` và `side=max(crop.shape)`.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.20. _bbox_normalized_mask() chuẩn hóa hình học.**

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

**Đoạn mã 3.21. _silhouette_grid() tính tỷ lệ từng ô.**

```python
def _silhouette_grid(mask: np.ndarray) -> np.ndarray:
    normalized = _bbox_normalized_mask(mask)
    cells: list[float] = []
    for rows in np.array_split(normalized, GRID_SIZE, axis=0):
        for cell in np.array_split(rows, GRID_SIZE, axis=1):
            cells.append(float(np.mean(cell)) if cell.size else 0.0)
    return np.asarray(cells, dtype=np.float32)
```

`np.array_split(...,axis=0)` tách tám dải hàng, sau đó `axis=1` tách tám cột. Với 128 chia hết cho 8, mỗi `cell` là `bool(16,16)`. `np.mean(cell)` chính là số pixel True chia 256 của Chương 2. Vòng ngoài theo hàng, vòng trong theo cột giữ chỉ số i=8r+c; danh sách được chuyển thành `float32(64,)`. `extract_shape_features()` kiểm chiều và giá trị trước trả kết quả.

**d. Kết quả đầu ra và minh họa thực tế**

![Hình 3.7. Mặt nạ sau chuẩn hóa bbox và lưới tỷ lệ chiếm diện tích.](../chuong_3_4_tieu_luan_20261203/figures/03_07_silhouette.png)

Ô hàng 3, cột 3 có 191 pixel chim trong 256 pixel: f_27=191/256=0.74609375. Chỉ số 27 được suy từ 8×3+3. Đây là tỷ lệ trong ô của mặt nạ đã chuẩn hóa theo khung bao, không phải tỷ lệ so với toàn bộ diện tích chim.

Đầu ra có 64 số trong [0,1], tại `shape[0:64]`. Tổng không cần bằng 1. Vector không qua StandardScaler, được giữ nguyên tỷ lệ và đưa vào Euclidean; Hu và HOG được ghép sau nó.

**e. Lý do lựa chọn cách triển khai**

Crop sát bbox loại phần đệm không thuộc hình chim; đệm vuông trước resize giữ tỷ lệ tốt hơn kéo giãn hai chiều. Dùng mean trên ô nhị phân diễn đạt trực tiếp tỷ lệ diện tích, không cần thuật toán học tham số. Lưới 8 × 8 gọn nhưng vẫn nhạy tư thế và biên mặt nạ; thay đổi lưới phải thay số chiều, lát cắt và dữ liệu lưu trữ tương ứng.

### 3.4.6. Hu Moments

**a. Công cụ và thuật toán sử dụng**

Hàm tự xây dựng `extract_hu_moments(mask)` ở `app.features.hu` dùng hai hàm OpenCV `cv2.moments()` và `cv2.HuMoments()`. Nhóm không viết lại bảy đa thức Hu; phần tự xây dựng kiểm đầu vào và biến đổi signed-log bằng NumPy. Chuẩn hóa theo tập dữ liệu thuộc `FeatureNormalizers.transform()` ở module khác. Ba tầng φ → ℓ → z tương ứng mục 2.3.2.

**b. Dữ liệu đầu vào và tham số**

Mask 224 × 224 từ `ProcessedBird` được chuyển bằng `np.asarray(mask,dtype=np.uint8)` thành 0/1. Hàm từ chối mask không hai chiều hoặc không có pixel khác 0. `binaryImage=True` yêu cầu OpenCV coi mọi pixel khác 0 có trọng số 1; đây là mômen vùng nhị phân, không phải mômen cường độ sáng của ảnh lông. `HU_DIM=7` và ngưỡng 10⁻³⁰ là hằng trong hàm/module.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.22. extract_hu_moments() tính Hu và signed-log.**

```python
raw = cv2.HuMoments(cv2.moments(binary, binaryImage=True)).ravel()
result = np.zeros(HU_DIM, dtype=np.float32)
nonzero = np.abs(raw) > 1e-30
result[nonzero] = -np.sign(raw[nonzero]) * np.log10(np.abs(raw[nonzero]))
result = np.nan_to_num(result, nan=0.0, posinf=30.0, neginf=-30.0)
```

Lời gọi thực tế được viết lồng: `cv2.moments(binary,binaryImage=True)` tạo dictionary mômen, dictionary này được truyền ngay vào `cv2.HuMoments()` để tạo bảy bất biến. Dictionary gồm 10 mômen thô, 7 mômen trung tâm và 7 mômen trung tâm chuẩn hóa. Bảng sau nối các khóa quan trọng với ký hiệu đã giải thích ở Chương 2.

**Bảng 3.4. Ánh xạ kết quả cv2.moments() với đại lượng Chương 2.**

|Khóa / kết quả|Đại lượng và kiểu dữ liệu|Vai trò trong triển khai|
|---|---|---|
|`m00`|m₀₀; số thực Python|Tổng trọng số 1 của vùng mask, bằng diện tích pixel chim.|
|`m10`, `m01`|m₁₀, m₀₁; số thực|OpenCV dùng cùng m00 để xác định trọng tâm trước mômen trung tâm.|
|`mu20`, `mu11`, `mu02`|μ₂₀, μ₁₁, μ₀₂; số thực|Các mômen bậc hai sau quy về trọng tâm.|
|`nu20`, `nu11`, `nu02`|η₂₀, η₁₁, η₀₂; số thực|Mômen trung tâm đã chuẩn hóa theo diện tích, dùng tạo Hu.|
|Các khóa bậc ba `mu30`… / `nu30`…|Mômen trung tâm / chuẩn hóa|Thành phần để tạo những Hu liên quan bậc ba.|
|`cv2.HuMoments(...)`|`float64(7,1)`|Bảy φ gốc; `ravel()` đưa về `(7,)` theo thứ tự φ₁…φ₇.|

`np.abs(raw)>1e-30` tạo mặt nạ bảy phần tử; chỉ các vị trí này được biến đổi bằng `-np.sign()*np.log10(np.abs())`, đúng signed-log ở Chương 2. Các vị trí còn lại giữ 0 từ `np.zeros()`. Kết quả gán vào mảng `float32`; `np.nan_to_num()` thay NaN bằng 0 và vô cực bằng ±30, không cắt mọi giá trị hữu hạn vào [−30,30]. Hàm trả ℓ; `FeatureNormalizers` mới dùng scaler Hu để tạo z. Tách hai bước tránh nhầm giá trị có ý nghĩa mômen với giá trị dùng khoảng cách.

**d. Kết quả đầu ra và minh họa thực tế**

Q1 có m00=9650, m10=983427, m01=1155039; trọng tâm bằng (101.909534, 119.693161). Ví dụ η20=0.210605300, η02=0.117942929, nên φ1=0.328548229.

**Bảng 3.5. Ba tầng giá trị của bảy Hu trên Q1.**


|i|φ gốc|ℓ signed-log|z so sánh|
|---|---|---|---|
|1|0.3285482|0.483401|-1.135887|
|2|0.06413035|1.192936|-1.172991|
|3|0.00833542|2.079072|-0.535728|
|4|0.003383875|2.470586|-1.221011|
|5|1.754484e-05|4.755851|0.408694|
|6|0.0007025131|3.153346|0.440346|
|7|3.892929e-06|5.409723|0.803940|


Đầu ra extractor là `float32(7,)` sau signed-log; nó nằm tại `shape[64:71]`, sau transform vẫn 7D nhưng thang z khác. Các giá trị φ và mômen trung gian trong bảng minh họa được đọc từ bộ minh chứng của cùng Q1, không phải những trường riêng được lưu trong DB. DB lưu z để so sánh với z của truy vấn.

**e. Lý do lựa chọn cách triển khai**

OpenCV tính nhất quán các mômen và bảy tổ hợp Hu, giảm sai sót khi tự viết các đa thức dài. `binaryImage=True` phù hợp mục tiêu hình thể, còn signed-log và scaler xử lý dải số chênh nhau nhiều bậc. Cách làm không tạo tính bất biến tuyệt đối trên ảnh raster hoặc mask sai. Việc dùng thư viện không có nghĩa Hu là kết quả phân loại loài hay nhận diện riêng một bộ phận.

### 3.4.7. HOG

**a. Công cụ và thuật toán sử dụng**

`extract_hog_features(image,mask)` trong `app.features.hog` do nhóm xây dựng để chuẩn bị ảnh và kiểm đầu ra. Hàm nhập `hog` từ `skimage.feature`, rồi giao các bước căn cường độ, gradient, histogram ô và L2-Hys cho Scikit-image. Chuỗi này thực hiện mô tả ở mục 2.3.3; nhóm không có một bộ HOG tự viết thay thế trong đường truy xuất hiện tại.

**b. Dữ liệu đầu vào và tham số**

Ảnh BGR/mask lấy từ tiền xử lý 224 × 224. Các hằng trong `app.features.hog` xác định kích thước HOG 160, số hướng 9, cell 16 và block 2 cell. Vì ảnh đã được chuyển sang mức xám hai chiều, lời gọi dùng mặc định `channel_axis=None`; không tính HOG đa kênh màu.

**c. Quy trình triển khai thuật toán**

**Đoạn mã 3.23. extract_hog_features() gọi HOG của Scikit-image.**

```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
gray[~binary] = 0.0
resized = cv2.resize(gray, (HOG_SIZE, HOG_SIZE), interpolation=cv2.INTER_AREA)
vector = hog(
    resized,
    orientations=HOG_BINS,
    pixels_per_cell=(HOG_CELL_SIZE, HOG_CELL_SIZE),
    cells_per_block=(HOG_BLOCK_CELLS, HOG_BLOCK_CELLS),
    block_norm="L2-Hys",
    transform_sqrt=True,
    feature_vector=True,
).astype(np.float32)
```

`cv2.cvtColor()` trả ảnh xám `uint8`; `astype(np.float32)/255.0` đưa về [0,1]. Chỉ mục `~binary` gán nền 0 trước resize, để màu nền nguồn không tham gia gradient. `cv2.resize(...,INTER_AREA)` trả ảnh xám `float32(160,160)`; chính mảng `resized` được truyền vào `hog()`, không phải ảnh 224 ban đầu. Ý nghĩa các đối số thực tế được tổng hợp dưới đây.

**Bảng 3.6. Đối số của skimage.feature.hog() trong hệ thống.**

|Đối số|Giá trị truyền vào / nguồn|Bước thực hiện|
|---|---|---|
|`resized`|Ảnh xám 160 × 160, float32, không âm|Dữ liệu cường độ trước căn, sau đổi kích thước.|
|`orientations`|`HOG_BINS=9`|Chín khoảng hướng không dấu của histogram ô.|
|`pixels_per_cell`|`(16,16)` từ `HOG_CELL_SIZE`|Tạo 10 × 10 ô, mỗi ô 256 pixel.|
|`cells_per_block`|`(2,2)` từ `HOG_BLOCK_CELLS`|Ghép bốn ô; khối trượt một ô tạo 9 × 9 khối.|
|`block_norm`|`"L2-Hys"`|Chuẩn hóa, giới hạn 0.2 rồi chuẩn hóa lại.|
|`transform_sqrt`|`True`|Thư viện lấy căn cường độ sau resize, trước gradient.|
|`feature_vector`|`True`|Trải tensor khối/ô/hướng thành một vector.|
|Không truyền `visualize`|Mặc định `False` của hàm|Đường trích xuất chỉ trả vector, không trả ảnh HOG.|

Trong Scikit-image, `_hog_channel_gradient()` tính sai phân trung tâm trên ảnh đã căn, đặt thành phần gradient vuông góc cạnh tương ứng bằng 0 ở biên. Histogram được tích lũy qua `_hoghistogram.hog_histograms()`; cách cài đặt đã đối chiếu dùng chín khoảng không dấu, gán trực tiếp vào khoảng và chia diện tích cell, tương ứng mục 2.3.3. `_hog_normalize_block()` với nhánh L2-Hys dùng epsilon 10⁻⁵, giới hạn 0.2 ở bước giữa; vector cuối có thể có giá trị lớn hơn 0.2. Đây là các bước bên trong thư viện, không phải những hàm mà mã nhóm gọi riêng từng lần.

Tensor trước trải có thứ tự `(9,9,2,2,9)` cho khối hàng, khối cột, ô hàng, ô cột, hướng. `feature_vector=True` và `ravel()` nội bộ giữ công thức chỉ số của Chương 2. Không có một resize HOG bổ sung từ 160 về 224 sau đó. Hàm bao ngoài đổi vector sang `float32`, kiểm đúng 2916 thành phần, rồi trả cho tầng ghép.

**d. Kết quả đầu ra và minh họa thực tế**

![Hình 3.8. Ảnh cường độ sau căn, độ lớn gradient và hình minh họa HOG của Q1.](../chuong_3_4_tieu_luan_20261203/figures/03_08_hog.png)

Pixel (y,x)=(62,20) có J trái=0.000000000, J phải=0.864256203, J trên=0.854758620, J dưới=0.000000000. Vì vậy Gx=0.864256203, Gy=-0.854758620, độ lớn=1.215545591, hướng=135.316557°. Hướng này thuộc bin k=6, tức [120°,140°). Bảng 3.7 lấy ô hàng 3, cột 1 của cùng ảnh, còn Hình 3.9 lấy khối hàng 3, cột 1.

**Bảng 3.7. Histogram ô minh họa trước chuẩn hóa khối.**


|Khoảng hướng k|Góc (độ)|Giá trị trước chuẩn hóa khối|
|---|---|---|
|0|[0, 20)|0.008849518|
|1|[20, 40)|0.013110742|
|2|[40, 60)|0.046023116|
|3|[60, 80)|0.017550495|
|4|[80, 100)|0.024069866|
|5|[100, 120)|0.027474953|
|6|[120, 140)|0.034736507|
|7|[140, 160)|0.018153325|
|8|[160, 180)|0.008941025|


![Hình 3.9. Các bước L2-Hys của một khối thực tế trong dữ liệu minh chứng.](../chuong_3_4_tieu_luan_20261203/figures/03_09_hog_block.png)

Ảnh/histogram trung gian được tạo phục vụ minh họa từ bộ số liệu đã có; lời gọi production nêu trên không trả chúng. Đầu ra tìm kiếm là `float32(2916,)`, không âm, nằm tại `shape[71:2987]`. Chuẩn hóa độc lập từng block không đồng nghĩa L2 cho toàn vector; hệ thống không áp StandardScaler riêng cho HOG.

**e. Lý do lựa chọn cách triển khai**

Dùng `hog()` giúp các bước gradient và chuẩn hóa khối đi theo cùng một cài đặt đã đối chiếu, thay vì ghép nhiều phép tính tự viết dễ lệch quy ước hướng, biên hoặc epsilon. Wrapper chịu trách nhiệm riêng về mask, cường độ và kích thước để gallery/query dùng chung. Cell 16 và block 2 × 2 giữ cấu hình của Chương 2; tăng chi tiết có thể làm vector dài và nhạy tư thế hơn, không tự bảo đảm chất lượng tốt hơn.

**Bảng 3.8. Đối chiếu bộ đặc trưng, Chương 2 và hàm triển khai.**


|Bộ đặc trưng|Mục Chương 2|Hàm nhóm / module|Hàm thư viện chính|
|---|---|---|---|
|Global HSV|2.1.1|extract_color_features(); _joint_hsv_histogram() — app.features.color|cv2.cvtColor; np.histogramdd; np.roll|
|Spatial HSV|2.1.2|Cùng hàm màu; mask_bbox() — app.preprocessing.core|np.linspace; np.zeros_like; np.concatenate|
|GLCM|2.2.1|extract_texture_features(); _masked_glcm(); _glcm_properties() — app.features.texture|cv2.cvtColor; np.add.at; np.sum; np.log2|
|Gabor|2.2.2|extract_gabor_features(); _kernel() — app.features.gabor|cv2.getGaborKernel; cv2.filter2D; cv2.erode|
|BBox Silhouette|2.3.1|extract_shape_features(); _bbox_normalized_mask(); _silhouette_grid() — app.features.shape|cv2.resize; np.array_split; np.mean|
|Hu Moments|2.3.2|extract_hu_moments() — app.features.hu|cv2.moments; cv2.HuMoments; np.log10|
|HOG|2.3.3|extract_hog_features() — app.features.hog|cv2.cvtColor; cv2.resize; skimage.feature.hog|



## 3.5. Chuẩn hóa và tổ chức dữ liệu đặc trưng

Các bộ đặc trưng không có cùng thang giá trị. HSV là phân bố tần suất đã chuẩn hóa L1; Silhouette là tỷ lệ chiếm diện tích; HOG đã chuẩn hóa từng khối; GLCM, Gabor và Hu chứa các đại lượng có độ phân tán khác nhau. Nếu so sánh trực tiếp các đại lượng số chưa cân bằng, những chiều có biên độ lớn có thể chi phối Euclidean mà không phản ánh mức quan trọng mong muốn.

Hệ thống sử dụng StandardScaler riêng cho GLCM10, Gabor36 và Hu7 sau signed-log. Với N ảnh lưu trữ, thống kê của chiều j được xác định:


$$
\mu_j=\frac1N\sum_{n=1}^Nx_{nj},\quad v_j=\frac1N\sum_{n=1}^N(x_{nj}-\mu_j)^2,\quad z_j=\frac{x_j-\mu_j}{s_j}
$$

(3.5)


x_nj là giá trị trước chuẩn hóa ở ảnh n, chiều j; μ_j và v_j là trung bình và phương sai tổng thể của chiều đó. Thông thường s_j=√v_j; các chiều có phương sai bằng 0 hoặc gần hằng theo quy tắc thư viện dùng s_j=1 để tránh chia 0. z_j là giá trị dùng so sánh và có thể âm hoặc lớn hơn 1. Các tham số này được xác định trên 1402 ảnh của tập lưu trữ hiện tại, không phải một tập kiểm tra độc lập.

Khi có ảnh truy vấn, hệ thống lấy x_j từ bộ trích xuất của ảnh đó rồi áp dụng chính μ_j,s_j đã lưu. Ảnh truy vấn không được dùng để xác định lại trung bình và phương sai. Nếu mỗi ảnh tự chuẩn hóa theo một bộ tham số riêng, các vector sẽ không còn cùng hệ quy chiếu với dữ liệu trong cơ sở dữ liệu.

Chẳng hạn, Contrast Mean của Q1 có x=5.055533409; thống kê đã lưu cho chiều này là μ=10.310919580, s=7.044785807. Thay số: z=(5.055533409−10.310919580)/7.044785807=-0.745996594. Chính giá trị z này được đưa vào khoảng cách GLCM ở Chương 4.

**Bảng 3.9. Phân biệt mục đích các phép chuẩn hóa.**


|Phép biến đổi|Tác dụng và đầu ra|
|---|---|
|L1 histogram HSV|Đếm có trọng số → tỷ lệ không âm, tổng 1 riêng mỗi histogram.|
|Signed-log Hu|φ → ℓ, nén độ lớn và giữ dấu; chưa là z.|
|L2-Hys HOG|Chuẩn hóa36 thành phần theo từng khối, không toàn vector.|
|StandardScaler|Cân từng chiều GLCM/Gabor/ℓ-Hu theo cùng μ,s của tập lưu trữ.|
|Chia p95 khoảng cách|Cân khoảng cách nhóm sau khi đo, trình bày ở Chương 4.|


Bảy bộ đặc trưng tạo đúng 3537 giá trị lưu trữ và dùng so sánh: màu sắc 504, kết cấu 46 và hình dạng 2987. Thứ tự thành phần là cố định ở cả ảnh lưu trữ và truy vấn, như Bảng 3.12. Hệ thống kiểm tra cấu trúc và phiên bản trước khi sử dụng các vector.

**Triển khai xác định và sử dụng tham số chuẩn hóa.** `BirdCBIRPipeline.fit_dataset()` trong `app.pipeline` nhận danh sách `FeatureBundle` thô của những ảnh hợp lệ, không nhận ảnh truy vấn tại thời điểm tìm kiếm. Các lời gọi trung tâm là:

**Đoạn mã 3.24. fit_dataset() xác định các thống kê của tập ảnh.**

```python
self.normalizers = FeatureNormalizers.fit(values)
normalized = [self.normalizers.transform(bundle) for bundle in values]
self.distance_scaling = fit_distance_scaling(normalized, settings=self.settings)
```

`FeatureNormalizers.fit()` trong `app.features.normalization` nhập `StandardScaler` từ `sklearn.preprocessing`. Ví dụ nhánh GLCM:

**Đoạn mã 3.25. FeatureNormalizers.fit() tạo scaler GLCM.**

```python
glcm = StandardScaler().fit(
    np.stack([bundle.texture[:GLCM_DIM] for bundle in bundles])
)
```

`np.stack()` tạo ma trận N × 10 từ `texture[0:10]`; scaler Gabor nhận N × 36 từ `texture[10:]`, scaler Hu nhận N × 7 signed-log từ `shape[64:71]`. `StandardScaler()` dùng mặc định `with_mean=True`, `with_std=True`, xác định `mean_`, `var_`, `scale_` theo từng cột. Bộ tham số đang triển khai được xác định trên 1402 ảnh hợp lệ của tập lưu trữ, không phải một holdout độc lập.

Ở nhánh áp dụng, `FeatureNormalizers.transform()` sao chép mảng trước khi thay các lát số học:

**Đoạn mã 3.26. transform() áp dụng scaler lên GLCM.**

```python
texture = bundle.texture.copy()
shape = bundle.shape.copy()
texture[:GLCM_DIM] = self.glcm.transform(
    texture[:GLCM_DIM].reshape(1, -1)
)[0]
```

**Đoạn mã 3.27. transform() áp dụng scaler lên Hu signed-log.**

```python
shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM] = self.hu.transform(
    shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM].reshape(1, -1)
)[0]
```

`reshape(1,-1)` biến vector thành ma trận một hàng đúng giao diện scaler; `[0]` lấy lại vector sau transform. Gabor được xử lý tương tự trên phần còn lại của kết cấu. Hàm trả `FeatureBundle` đã kiểm tra, giữ nguyên HSV, Silhouette và HOG ngoài các lát được chuẩn hóa. Nó không gọi `fit()` khi xử lý một truy vấn.

**Đoạn mã 3.28. Lưu ba scaler đã xác định.**

```python
joblib.dump(self.glcm, directory / "glcm_scaler.joblib")
joblib.dump(self.gabor, directory / "gabor_scaler.joblib")
joblib.dump(self.hu, directory / "hu_scaler.joblib")
```

`save(directory)` dùng `joblib.dump()` lưu ba scaler đã có tham số. `FeatureNormalizers.load(directory)` dùng `joblib.load()` nạp lại các tham số đã lưu.

Các scaler được nạp trước khi chuẩn hóa ảnh truy vấn hoặc ảnh bổ sung. Hai luồng sử dụng cùng các tệp tham số; chỉ bước xây dựng một tập lưu trữ mới mới xác định thống kê từ các ảnh của tập đó. Vì vậy ảnh mới không làm thay đổi hệ quy chiếu của những vector đã lưu.

## 3.6. Xây dựng hệ cơ sở dữ liệu quản trị đặc trưng

### 3.6.1. Mục đích và lựa chọn hệ quản trị cơ sở dữ liệu

Cơ sở dữ liệu liên kết mỗi ảnh với thông tin quản lý và các vector đặc trưng. Nhờ đó, hệ thống có thể truy nguồn ảnh kết quả, đọc đúng biểu diễn nội dung và kiểm tra tính tương thích trước khi so sánh. Dữ liệu ảnh được lưu dưới dạng tệp PNG bên ngoài cơ sở dữ liệu; cơ sở dữ liệu quản lý đường dẫn, thông tin ảnh và các mảng số thực.

PostgreSQL được sử dụng vì hỗ trợ dữ liệu quan hệ, kiểu mảng, khóa ngoại, ràng buộc duy nhất và giao dịch. So với CSV hoặc JSON riêng lẻ, các cơ chế này thuận lợi hơn khi bổ sung dữ liệu có quan hệ. Tệp NumPy vẫn phù hợp lưu bản chụp thí nghiệm, nhưng không thay thế đầy đủ vai trò quản trị metadata và giao dịch. Lựa chọn PostgreSQL không có nghĩa hệ thống đã có chỉ mục vector hoặc mọi phép tính khoảng cách được thực hiện trong cơ sở dữ liệu.

SQLAlchemy ánh xạ hai bảng và kiểu mảng REAL[] của PostgreSQL; giao dịch liên kết thao tác ghi thông tin ảnh với ghi bộ đặc trưng. Các ràng buộc khóa và kích thước mảng được mô tả tại mục 3.6.2. Thông tin kết nối chỉ được đọc từ cấu hình, không được đưa vào báo cáo. Chi tiết quản lý pool, session và khởi tạo đối tượng thuộc phụ lục kỹ thuật.

### 3.6.2. Thiết kế lược đồ cơ sở dữ liệu

Lược đồ gồm bảng `images` quản lý ảnh và bảng `image_features` quản lý đặc trưng. Một bản ghi đặc trưng liên kết đúng một ảnh; mỗi ảnh có tối đa một bản ghi đặc trưng theo ràng buộc duy nhất ở image_id. Trong tập dữ liệu hiện tại, mọi ảnh đều có đầy đủ đặc trưng.

![Hình 3.10. Lược đồ quan hệ giữa bảng ảnh và bảng đặc trưng.](../chuong_3_4_tieu_luan_20261203/figures/03_10_erd.png)

**Bảng 3.10. Các trường trong bảng images.**


|Trường|Kiểu dữ liệu|Vai trò / ràng buộc|
|---|---|---|
|id|INTEGER|Khóa chính, mã ảnh.|
|file_name|VARCHAR(512)|Tên tệp nguồn.|
|file_path|VARCHAR(2048)|Đường dẫn nguồn, duy nhất.|
|processed_path|VARCHAR(2048)|Đường dẫn PNG đã xử lý.|
|species|VARCHAR(255)|Thông tin thư mục; cho phép rỗng.|
|width, height|INTEGER|Kích thước ảnh nguồn sau giải mã/EXIF.|
|created_at|TIMESTAMPTZ|Thời điểm ghi, mặc định now().|


**Bảng 3.11. Các trường trong bảng image_features.**


|Trường|Kiểu dữ liệu|Vai trò / ràng buộc|
|---|---|---|
|id|INTEGER|Khóa chính của bộ đặc trưng.|
|image_id|INTEGER|Khóa ngoại, duy nhất, không rỗng.|
|color_vector|REAL[]|Mảng 504 giá trị màu sắc; CHECK đúng 504 phần tử.|
|texture_vector|REAL[]|Mảng 46 giá trị kết cấu; CHECK đúng 46 phần tử.|
|shape_vector|REAL[]|Mảng 2987 giá trị hình dạng; CHECK đúng 2987 phần tử.|
|feature_version|VARCHAR(32)|Phiên bản biểu diễn đặc trưng.|
|created_at|TIMESTAMPTZ|Thời điểm ghi, mặc định now().|


Hai bảng có khóa chính id. image_id là khóa ngoại tham chiếu images.id, không rỗng và duy nhất; khi một hàng ảnh bị xóa ở tầng dữ liệu, các đặc trưng liên quan được xóa theo ràng buộc ON DELETE CASCADE. file_path duy nhất giúp tránh hai hàng cho cùng đường dẫn nguồn. species là trường có thể rỗng, dùng lưu thông tin thư mục nguồn chứ không phải nhãn do hệ thống dự đoán. Các trường khác không nhận NULL; created_at có giá trị mặc định là thời điểm ghi.

Chỉ mục B-tree trên ID, đường dẫn, thông tin nhóm và phiên bản hỗ trợ quản lý/lọc dữ liệu. Chúng không phải chỉ mục tìm láng giềng gần trong không gian vector. Mảng REAL[] lưu số thực 32 bit; không có kiểu pgvector trong lược đồ hiện tại.

### 3.6.3. Tổ chức lưu trữ các bộ đặc trưng

Các giá trị được tổ chức thành ba mảng tương ứng ba nhóm thuộc tính, thay vì tạo hàng nghìn cột riêng. Cách này giữ cấu trúc bảng gọn, thuận tiện khi đọc toàn vector và thể hiện rõ ranh giới các nhóm phục vụ phép kết hợp khoảng cách.

![Hình 3.11. Tổ chức các bộ đặc trưng trong ba nhóm lưu trữ.](figures/03_11_to_chuc_vector.png)

**Bảng 3.12. Ánh xạ bộ đặc trưng vào các vị trí của mảng lưu trữ.**


|Nhóm|Bộ đặc trưng|Vị trí (từ 0)|Số giá trị|
|---|---|---|---|
|Màu sắc|Global HSV|0–287|288|
|Màu sắc|Spatial HSV|288–503|216|
|Kết cấu|GLCM|0–9|10|
|Kết cấu|Gabor|10–45|36|
|Hình dạng|Silhouette|0–63|64|
|Hình dạng|Hu|64–70|7|
|Hình dạng|HOG|71–2986|2916|


Chỉ số trong bảng được quy ước từ 0 để thống nhất với vector trích xuất; khi truy cập mảng trực tiếp bằng SQL cần xét quy ước chỉ số của PostgreSQL. Màu sắc gồm 504 giá trị; kết cấu gồm 46 giá trị GLCM/Gabor; hình dạng có 2987 giá trị. Các vector GLCM, Gabor và Hu được lưu ở trạng thái đã chuẩn hóa, còn HSV, Silhouette và HOG giữ kết quả sau các phép biến đổi riêng đã mô tả.

### 3.6.4. Quy trình lưu trữ và quản trị dữ liệu

Từ mỗi ảnh hợp lệ, bộ trích xuất tạo ba vector có kích thước cố định. Hệ thống kiểm tra số phần tử và tính hữu hạn, áp dụng tham số chuẩn hóa thích hợp, gắn phiên bản đặc trưng rồi ghi bản ghi ảnh và bản ghi đặc trưng liên kết. Giao dịch cơ sở dữ liệu bảo đảm các thao tác ghi được xác nhận theo một đơn vị quản lý.

Khi tạo tập lưu trữ ban đầu, các thống kê chuẩn hóa và khoảng cách được xác định từ các ảnh hợp lệ. Khi bổ sung ảnh vào tập đã có, hệ thống giữ các tham số này và chỉ chuẩn hóa ảnh mới theo cùng quy tắc, tránh làm thay đổi ý nghĩa vector cũ. Dữ liệu trùng nguồn được kiểm tra trước khi thêm; các ảnh không xử lý thành công được ghi nhận riêng, không tạo vector thay thế tùy ý.

Những chức năng đã triển khai gồm bổ sung dữ liệu, đọc metadata/vector, kiểm tra chiều và phiên bản, khôi phục từ bản chụp dữ liệu khi cơ sở dữ liệu đích rỗng. Chương trình chưa cung cấp một giao diện quản trị đầy đủ cho mọi thao tác cập nhật, xóa hoặc di trú đặc trưng tại chỗ. Ngoài ra, các tệp ảnh và hàng dữ liệu không nằm trong cùng giao dịch, nên cần duy trì nhất quán khi sao lưu hoặc chuyển hệ thống.

**Minh họa thêm bản ghi và lưu vector.** Nhánh bổ sung dùng `prepare()` và `commit_prepared()` trong `app.datasets.incremental`. `prepare()` nhận session, thư mục nguồn, nơi ảnh xử lý và cấu hình; dùng `BirdCBIRPipeline.process()/normalize()` tạo các vector với scaler đã nạp. `commit_prepared()` đọc lô đã chuẩn bị, kiểm cấu trúc/phiên bản/giá trị hữu hạn trước khi tạo model. Phần tạo một cặp bản ghi thực tế là:

**Đoạn mã 3.29. commit_prepared() tạo ảnh và bộ vector liên kết.**

```python
record = ImageRecord(file_path=row['source'],file_name=Path(row['source']).name,
    processed_path=row['processed_path'],species=row['folder_code'],
    width=int(row['original_width']),height=int(row['original_height']))
record.feature = ImageFeature(feature_version=config.feature_version,
    color_vector=arrays['color'][index].astype(float).tolist(),
    texture_vector=arrays['texture'][index].astype(float).tolist(),
    shape_vector=arrays['shape'][index].astype(float).tolist())
session.add(record)
```

`row` là metadata của ảnh đã xử lý; `arrays['color']`, `arrays['texture']`, `arrays['shape']` là các ma trận lô kích thước B × 504, B × 46 và B × 2987, cùng thứ tự ảnh. `index` chọn một hàng; `astype(float).tolist()` đổi mảng NumPy thành danh sách số cho ORM, PostgreSQL lưu vào REAL[]. `record.feature=ImageFeature(...)` gắn vector với ảnh qua quan hệ một–một; `session.add(record)` đưa đồ thị đối tượng vào session, chưa đồng nghĩa giao dịch đã commit. Các ảnh đã có được kiểm tra trùng đường dẫn và tính tương thích thay vì tạo thêm bản ghi không kiểm soát.

Trước khi lưu, ứng dụng kiểm tra ba vector có đúng 504, 46 và 2987 giá trị và không chứa NaN hoặc vô cực. PostgreSQL cũng có ràng buộc CHECK về mảng một chiều và số phần tử cho cả ba cột. Một lô chỉ được xác nhận sau khi kiểm tra quan hệ ảnh–đặc trưng; nếu ghi lỗi, các thay đổi chưa xác nhận trong giao dịch được hủy. Cơ chế này không tự hoàn tác các tệp ảnh nằm ngoài CSDL, nên sao lưu vẫn cần giữ dữ liệu ảnh và metadata đồng bộ.

**Đọc vector để truy xuất.** `search_similar_images()` trong `app.retrieval.search` nhận session, `image_data:bytes`, cấu hình và `top_k=5`. Câu truy vấn ORM hiện tại là:

**Đoạn mã 3.30. search_similar_images() đọc ứng viên đúng phiên bản.**

```python
records = session.scalars(
    select(ImageRecord)
    .options(joinedload(ImageRecord.feature))
    .join(ImageFeature)
    .where(ImageFeature.feature_version == config.feature_version)
).all()
```

`select(ImageRecord)` xác định đối tượng ảnh, `join(ImageFeature)` chỉ lấy ảnh có bộ vector; `where()` lọc phiên bản, không lọc loài. `joinedload(ImageRecord.feature)` nạp quan hệ đặc trưng cùng lượt dữ liệu; `session.scalars(...).all()` trả danh sách model ảnh. Với từng model, ba danh sách REAL[] được đổi lại thành mảng:

**Đoạn mã 3.31. Khôi phục ba mảng REAL[] thành FeatureBundle.**

```python
FeatureBundle(
    np.asarray(feature.color_vector, dtype=np.float32),
    np.asarray(feature.texture_vector, dtype=np.float32),
    np.asarray(feature.shape_vector, dtype=np.float32),
).validate()
```

Ba đối số này được đặt trong `FeatureBundle(...)` theo thứ tự màu, kết cấu, hình dạng; `.validate()` bảo đảm có thể so sánh trước `pipeline.rank()`. Đầu ra truy vấn CSDL vì vậy là dữ liệu ứng viên, không phải Top-5 đã được PostgreSQL tính sẵn. Khối tính khoảng cách và sắp xếp thực hiện trong ứng dụng như Chương 4.

### 3.6.5. Kết quả xây dựng cơ sở dữ liệu

Tập dữ liệu hiện có 1402 bản ghi ảnh và 1402 bản ghi đặc trưng, không có ảnh thiếu bộ vector hoặc đặc trưng không liên kết được với ảnh. Toàn bộ PNG đã xử lý có kích thước 224 ×224 và kênh alpha. Thông tin thư mục được ghi thành 33 giá trị metadata; đây chưa phải 33 loài đã xác minh, do vẫn có mã nhóm chưa ánh xạ.

Với 3537 số thực 32 bit trên một ảnh, dung lượng phần giá trị vector theo lý thuyết là:


$$
3537\cdot4=14148\;\mathrm{byte/ảnh} \\ 1402\cdot14148=19835496\;\mathrm{byte}
$$

(3.6)


Phép tính chưa bao gồm phần quản lý mảng, metadata, chỉ mục và tệp ảnh ngoài cơ sở dữ liệu. Số đo thực tế cho bảng images là 565248 byte, bảng image_features là 12926976 byte; dung lượng toàn cơ sở dữ liệu tại lần đo là 21960383 byte. Các mảng có thể được nén khi lưu nên dung lượng bảng không nhất thiết lớn hơn tổng giá trị chưa nén. Hai loại số đo cần được phân biệt khi đánh giá lưu trữ.

Bản ghi minh họa mang mã ảnh 1, tên nguồn train_00949.jpg. GLCM Contrast Mean trích từ PNG bằng 7.181280613, sau chuẩn hóa bằng -0.444249004, trùng giá trị đọc tại vị trí 0 của mảng kết cấu. Hu sau signed-log có thành phần đầu 0.524629235, còn giá trị đã chuẩn hóa lưu trong mảng hình dạng là -0.617245674. Ví dụ này cho thấy cần đọc đúng tầng xử lý khi đối chiếu dữ liệu.

Để kiểm chứng chất lượng dữ liệu, ba ảnh PNG đã chuẩn hóa được trích xuất lại và áp dụng cùng tham số thống kê, sau đó đối chiếu từng thành phần với vector đọc từ cơ sở dữ liệu. Cả ba trường hợp cho sai số tuyệt đối lớn nhất bằng 0 ở biểu diễn float32. Kết quả xác nhận sự nhất quán của quá trình trích xuất–chuẩn hóa–lưu trữ trên những mẫu đã kiểm tra, không thay thế đánh giá tính phù hợp thị giác của toàn hệ thống.

## 3.7. Kết luận chương

Chương 3 đã chuyển các mô tả ở Chương 2 thành một quy trình cụ thể: xác định vùng chim, chuẩn hóa ảnh, trích bảy bộ đặc trưng, cân bằng các đại lượng số và quản trị chúng trong cơ sở dữ liệu. 1402 ảnh đã có biểu diễn màu sắc, kết cấu và hình dạng phù hợp để đưa vào phép so sánh. Cấu trúc lưu trữ liên kết được vector với ảnh nguồn và ảnh đã xử lý, đồng thời duy trì các tham số chuẩn hóa dùng chung.

Các bộ đặc trưng biểu diễn những khía cạnh ngoại hình có giao nhau nhưng không hoàn toàn đồng nhất. Giá trị của chúng được thể hiện bằng dữ liệu trung gian và phép so sánh cụ thể ở chương tiếp theo. Chất lượng phân đoạn, sự khác nhau về tư thế và việc lựa chọn tham số vẫn là các yếu tố ảnh hưởng trực tiếp đến biểu diễn cuối cùng.


# CHƯƠNG 4. XÂY DỰNG HỆ THỐNG TÌM KIẾM ẢNH CHIM TƯƠNG ĐỒNG

## 4.1. Phát biểu bài toán

Hệ thống nhận một ảnh chim làm truy vấn và tìm trong tập ảnh đã lưu những ảnh có nội dung gần nhất theo màu sắc, kết cấu và hình dạng. Kết quả là năm ảnh được sắp giảm dần theo điểm tương đồng. Ảnh truy vấn có thể cùng hoặc khác loài với các ảnh đang có; tên loài không được sử dụng làm điều kiện lọc hoặc thành phần tính điểm.

Sự tương đồng ở đây được xác định trên các biểu diễn số đã xây dựng ở Chương 3. Hai ảnh khác loài vẫn có thể đứng gần nhau nếu có màu lông, cấu trúc bề mặt và hình thể tương tự. Ngược lại, cùng loài nhưng khác giới tính, ánh sáng hoặc tư thế có thể có khoảng cách lớn. Mục tiêu là tìm kiếm dựa trên nội dung, không thay thế việc nhận dạng hay phân loại sinh học.

Để so sánh có ý nghĩa, ảnh truy vấn trải qua cùng quy trình tiền xử lý, trích xuất và chuẩn hóa với tập ảnh lưu trữ. Tham số thống kê đã xác định từ tập lưu trữ được sử dụng lại cho truy vấn, không được tính riêng theo mỗi ảnh mới.

## 4.2. Sơ đồ khối và quy trình hoạt động

### 4.2.1. Sơ đồ khối tổng thể

Hệ thống được tổ chức thành hai luồng có chung quy tắc biểu diễn ảnh. Luồng chuẩn bị xử lý tập ảnh trước khi cung cấp dịch vụ tìm kiếm; luồng truy vấn xử lý một ảnh mới bằng các tham số đã được xác định. Sự phân biệt này có ý nghĩa quan trọng: tập ảnh lưu trữ cung cấp hệ quy chiếu chuẩn hóa, còn ảnh truy vấn chỉ được chuyển vào hệ quy chiếu đó, không làm thay đổi nó.

![Hình 4.1. Hai luồng xử lý và dữ liệu trao đổi giữa các khối của hệ thống.](figures/04_01_tong_the.png)

Các mũi tên liền thể hiện dữ liệu ảnh hoặc vector được chuyển theo thứ tự xử lý. Các nhánh tham số cho thấy trung bình và độ lệch chuẩn được sử dụng lại tại khối chuẩn hóa đặc trưng; p95 được xác định từ khoảng cách giữa các ảnh lưu trữ và cấp cho khối chuẩn hóa khoảng cách. Chất lượng mặt nạ q không ghép vào vector 3537 chiều mà đi riêng từ tiền xử lý đến khối tính tương đồng. Cơ sở dữ liệu cấp vector ứng viên cho khối so sánh và cấp thông tin liên kết ảnh cho khối hiển thị.

### 4.2.2. Chức năng của từng khối

#### 4.2.2.1. Khối tiếp nhận ảnh truy vấn

Khối tiếp nhận đưa ảnh do người dùng cung cấp vào hệ thống và bảo đảm dữ liệu có thể được giải mã. Đầu vào là một tệp ảnh, chẳng hạn JPEG, PNG, BMP, WebP hoặc TIFF; kích thước nguồn chưa bắt buộc là 224 × 224. Trên giao diện, dung lượng tải lên được giới hạn ở 15 MB. Tệp không phải ảnh có thể giải mã được không được chuyển tiếp như một ma trận ảnh hợp lệ.

Ảnh được đọc thành ma trận cường độ 8 bit, giữ kích thước nguồn H × W. Ảnh xám được đưa về biểu diễn màu ba kênh khi cần; ảnh có alpha giữ riêng thông tin trong suốt. Thông tin định hướng EXIF được áp dụng một lần để ma trận phù hợp với hướng hiển thị của ảnh. Bước này không suy đoán đầu chim hay tự lật trái–phải theo hình thể.

Đầu ra là ma trận ảnh màu nguồn H × W × 3 với giá trị kênh trong [0,255], kích thước nguồn và thông tin alpha nếu có. Dữ liệu được chuyển tới tiền xử lý. Nếu giải mã sai hoặc áp dụng định hướng không nhất quán, cả bố trí màu lẫn đường nét của ảnh truy vấn có thể lệch với tập lưu trữ; vì vậy tiếp nhận ảnh là bước bảo đảm tính nhất quán đầu tiên, không phải một bước nhận dạng loài.

#### 4.2.2.2. Khối tiền xử lý ảnh

Khối này loại ảnh hưởng của nền và đưa con chim về bố cục có thể so sánh. Đầu vào là ảnh nguồn từ khối tiếp nhận. Với ảnh mới còn nền, mô hình phân đoạn xác định vùng chim; mặt nạ được nhị phân hóa, làm sạch bằng các phép hình thái, kiểm tra diện tích, kích thước và tính liên thông. Cách triển khai và các ngưỡng cụ thể đã trình bày ở mục 3.3.

Sau khi có mặt nạ phù hợp, ảnh và mặt nạ được cắt theo khung bao có đệm, thu phóng giữ tỷ lệ rồi đặt vào khung vuông. Đầu ra là ảnh màu 224 × 224 × 3, mặt nạ nhị phân 224 × 224 và chỉ số chất lượng q thuộc [0,1]. Mặt nạ xác định pixel nào được xem là thuộc con chim; các vùng ngoài chim không được đưa vào histogram hay thống kê như một phần lông chim.

Ảnh màu và mặt nạ đi tới khối trích xuất, còn q được chuyển riêng đến khối tính tương đồng để điều chỉnh trọng số hình dạng. q được suy ra từ quy mô, liên thông và mức tiếp xúc biên của mặt nạ, không phải độ chính xác phân đoạn do chuyên gia xác nhận. Nền sót hoặc đuôi, chân bị mất có thể ảnh hưởng nhiều nhóm đặc trưng cùng lúc; q cao cũng không bảo đảm mọi bộ phận đều được giữ đúng.

#### 4.2.2.3. Khối trích xuất đặc trưng

Khối trích xuất chuyển nội dung ảnh thành các giá trị số có ý nghĩa và thứ tự cố định. Đầu vào là ảnh màu 224 × 224 × 3 và mặt nạ tương ứng. Trên vùng chim, hệ thống tạo ba nhóm gồm bảy bộ đặc trưng đã xác định ở Chương 2 và triển khai tại mục 3.4.

Nhóm màu gồm Global HSV 288 giá trị mô tả thành phần màu chung và Spatial HSV 216 giá trị mô tả màu tại ba vùng theo chiều ngang khung bao. Nhóm kết cấu gồm GLCM 10 giá trị thống kê quan hệ mức xám và Gabor 36 giá trị phản ánh đáp ứng ở nhiều thang, nhiều hướng. Nhóm hình dạng gồm BBox Silhouette Grid 64 giá trị tỷ lệ chiếm diện tích theo lưới, Hu Moments 7 giá trị sau signed-log và HOG 2916 giá trị hướng gradient cục bộ.

Đầu ra là vector màu 504 chiều, vector kết cấu 46 chiều và vector hình dạng 2987 chiều, tổng 3537 giá trị. Histogram màu không âm và được chuẩn hóa L1 riêng cho toàn cục hoặc từng vùng; Silhouette nằm trong [0,1]; HOG không âm sau chuẩn hóa khối; các đại lượng số còn lại có thang khác nhau. Những biểu diễn này cho phép so sánh màu lông, bề mặt và hình thể bằng phép đo số, nhưng không tự mang ý nghĩa một nhãn loài. Ba vector được chuyển tiếp tới khối chuẩn hóa đặc trưng.

#### 4.2.2.4. Khối chuẩn hóa đặc trưng

Mục đích của khối là đưa ảnh mới vào đúng hệ quy chiếu của các vector lưu trữ. Đầu vào gồm ba vector vừa trích xuất và những tham số trung bình, độ lệch chuẩn đã xác định từ tập ảnh lưu trữ. Việc xử lý không làm thay đổi số chiều hoặc thứ tự các thành phần.

Với GLCM, Gabor và Hu sau signed-log, chuẩn hóa StandardScaler trừ trung bình rồi chia độ lệch chuẩn theo từng chiều, như mục 3.5. Ba bộ sử dụng ba tập tham số riêng, lần lượt có 10, 36 và 7 chiều. Giá trị sau chuẩn hóa có thể âm hoặc lớn hơn 1. Global HSV, Spatial HSV, Silhouette và HOG giữ kết quả sau các phép biến đổi riêng của bộ trích xuất; chúng không được đưa đồng loạt qua một phép chuẩn hóa toàn vector.

Đầu ra vẫn là ba vector 504, 46 và 2987 chiều, nhưng các phần số học đã cùng thang quy chiếu với dữ liệu trong CSDL. Dữ liệu này đi tới khối so sánh. Nếu xác định lại trung bình và độ lệch chuẩn trên riêng ảnh truy vấn, hai phía sẽ thuộc hai hệ quy chiếu khác nhau; khoảng cách khi đó không còn phản ánh cùng một phép so sánh. Vì vậy tham số được tái sử dụng, không được điều chỉnh theo mỗi lượt tìm kiếm.

#### 4.2.2.5. Khối cơ sở dữ liệu ảnh và đặc trưng

Cơ sở dữ liệu quản trị sự liên kết giữa ảnh và biểu diễn nội dung. Trong luồng chuẩn bị, các vector đã chuẩn hóa được lưu cùng mã ảnh, thông tin tệp, đường dẫn ảnh nguồn và ảnh đã xử lý, kích thước nguồn và phiên bản đặc trưng. Nội dung ảnh được giữ trong các tệp bên ngoài; CSDL lưu đường dẫn để tìm đúng tệp khi hiển thị. Lược đồ và cách lưu trữ đã trình bày ở mục 3.6.

Trong luồng tìm kiếm, khối này nhận điều kiện tương thích với cấu trúc và phiên bản đang dùng. Đầu ra là tập ứng viên gồm mã ảnh, thông tin ảnh, đường dẫn, ba vector màu sắc–kết cấu–hình dạng và phiên bản đặc trưng. Mỗi ảnh hiện tại có đúng một bộ vector 3537 giá trị; toàn bộ tập lưu trữ có 1402 ảnh hợp lệ.

Điều kiện lựa chọn ứng viên dựa vào khả năng so sánh dữ liệu, không dựa vào tên loài. Thông tin tên thư mục hoặc loài, nếu có, chỉ phục vụ quản lý và hiển thị, không được dùng để loại những loài khác trước xếp hạng. Các vector được chuyển cho khối so sánh; mã và đường dẫn được giữ đi kèm để liên kết điểm với đúng ảnh. Nhờ vậy, CSDL vừa là nơi quản trị dữ liệu ở luồng chuẩn bị, vừa là nguồn dữ liệu ở luồng tìm kiếm, nhưng không tự tính Top-5 trong cấu hình hiện tại.

#### 4.2.2.6. Khối so sánh đặc trưng

Khối so sánh nhận ba vector của ảnh truy vấn và ba vector tương ứng của một ảnh ứng viên, cùng các hệ số kết hợp trong từng nhóm. Hai phía đã có cùng cấu trúc, thứ tự và tham số chuẩn hóa. Đầu tiên, khối xác định bảy khoảng cách cho Global HSV, Spatial HSV, GLCM, Gabor, Silhouette, Hu Moments và HOG.

Histogram màu dùng Chi-square; Spatial được đo riêng trên ba vùng rồi lấy trung bình. Năm bộ còn lại dùng Euclidean. Mỗi khoảng cách là một số không âm, bằng 0 khi hai biểu diễn tương ứng bằng nhau theo phép đo đó. Khoảng cách nhỏ biểu thị hai ảnh gần nhau theo nguồn thông tin đang xét, không bảo đảm toàn bộ ngoại hình giống nhau hoặc hai ảnh cùng loài.

Tiếp theo, các khoảng cách riêng được kết hợp thành ba khoảng cách nhóm màu sắc, kết cấu và hình dạng theo trọng số cố định trong mục 4.3. Đầu ra gồm bảy khoảng cách bộ và ba khoảng cách nhóm; ba giá trị nhóm được chuyển tới khối chuẩn hóa khoảng cách. Tách từng bộ trước khi kết hợp giúp sử dụng phép đo phù hợp và giải thích được nguồn khác biệt, thay vì để một vector dài tự chi phối phép đo chung.

#### 4.2.2.7. Khối chuẩn hóa khoảng cách

Đầu vào của khối là ba khoảng cách nhóm và ba mốc phân vị p95 tương ứng, đã xác định từ phân bố khoảng cách giữa các ảnh lưu trữ. Dù các chiều GLCM, Gabor và Hu đã được chuẩn hóa, khoảng cách của các bộ khác chiều và các nhóm khác phép đo vẫn chưa có cùng thang. Vì vậy không nên cộng trực tiếp ba khoảng cách thô như những đại lượng tương đương.

Mỗi khoảng cách được chia cho p95 của chính nhóm đó và giới hạn về [0,1]. Đầu ra là ba khoảng cách nhóm đã chuẩn hóa: 0 biểu thị không có khác biệt theo phép đo, còn 1 là mức đã đạt hoặc vượt ngưỡng bão hòa của thang. Các giá trị đi tới khối tính tương đồng. Nguồn dữ liệu, công thức và giới hạn của phép chuẩn hóa được trình bày tại mục 4.4.1.

Mốc p95 được lấy từ tập lưu trữ, không từ điểm phù hợp của truy vấn mới. Dùng phân vị giúp hạn chế ảnh hưởng của một số khoảng cách cực lớn, nhưng các khoảng cách bị giới hạn ở 1 không còn được phân biệt với nhau trong riêng nhóm đó. Đây là bước cân thang khoảng cách sau phép đo, khác với bước cân từng chiều trước phép đo.

#### 4.2.2.8. Khối tính độ tương đồng

Khối tính tương đồng nhận ba khoảng cách đã chuẩn hóa, bộ trọng số nhóm màu–kết cấu–hình dạng là 0,40–0,30–0,30 và chỉ số q của mặt nạ truy vấn. Khối sử dụng q để giảm trọng số hình dạng khi mặt nạ có dấu hiệu kém thuận lợi, rồi chuẩn hóa lại ba trọng số để tổng bằng 1. Khi q gần 1, các trọng số hiệu dụng gần với bộ cơ sở.

Ba khoảng cách được kết hợp bằng tổng có trọng số, tạo khoảng cách tổng hợp D trong [0,1]. Điểm tương đồng tổng hợp được lấy bằng 1−D; ba điểm nhóm cũng được tính bằng 1 trừ khoảng cách chuẩn hóa của từng nhóm. Đầu ra là bốn số trong [0,1] gắn với ảnh ứng viên, gồm điểm tổng hợp và các điểm màu, kết cấu, hình dạng. Điểm tổng hợp chuyển sang xếp hạng; các điểm nhóm được giữ để hiển thị và giải thích.

Phép kết hợp cho phép những nguồn thông tin bổ sung nhau: một ảnh có hình thể gần nhưng khác màu có thể không đứng cao hơn ảnh phù hợp trên nhiều nhóm. Tuy nhiên, cơ chế bù trừ cũng có thể làm một đặc điểm ngoại hình nổi bật bị lấn át. Điểm 0,75 chỉ biểu thị mức điểm theo các đặc trưng và tham số hiện tại, không có nghĩa xác suất cùng loài là 75% hoặc hệ thống có độ chính xác 75%.

#### 4.2.2.9. Khối xếp hạng

Đầu vào là toàn bộ ảnh ứng viên đã có điểm tương đồng tổng hợp và thông tin liên kết. Khối so sánh các điểm, sắp theo thứ tự giảm dần rồi chọn tối đa năm ảnh có điểm cao nhất. Trong tập 1402 ảnh hiện tại, phép đo được thực hiện với toàn bộ ứng viên tương thích, không phân cụm và không thu hẹp theo loài trước khi chọn.

Đầu ra là danh sách thứ hạng từ 1 đến 5, kèm mã ảnh, điểm tổng hợp và ba điểm nhóm. Ảnh đứng đầu là ảnh có điểm cao nhất trong tập đang xét theo đúng hàm điểm, không nhất thiết là ảnh mà mọi người quan sát đều chọn là giống nhất. Khi hai ảnh có điểm bằng nhau, hệ thống chưa quy định một tiêu chí phụ cố định theo mã ảnh; không nên diễn giải chênh lệch thứ tự của những trường hợp hòa điểm như khác biệt nội dung đã được chứng minh.

Quét toàn bộ tránh bỏ sót ứng viên do bước tìm gần đúng, thuận lợi cho kiểm chứng ở quy mô hiện tại. Đổi lại, chi phí tăng theo số ảnh và số thành phần cần so sánh. Khối xếp hạng chuyển danh sách đã chọn cho hiển thị, không thay đổi vector hay cập nhật lại tham số của tập lưu trữ.

#### 4.2.2.10. Khối hiển thị kết quả

Khối hiển thị nhận danh sách đã xếp hạng, thông tin liên kết ảnh và các ảnh trung gian của truy vấn. Từ mã ảnh và đường dẫn quản lý trong CSDL, hệ thống lấy đúng ảnh đã xử lý tương ứng. Giao diện trình bày ảnh gốc của truy vấn, ảnh sau tiền xử lý và mặt nạ để người dùng nhận biết vùng nội dung được đưa vào phép so sánh.

Năm kết quả được đặt theo thứ tự giảm dần, kèm số hạng, tên tệp, thông tin thư mục nếu có, điểm tổng hợp và các điểm màu sắc, kết cấu, hình dạng. Các điểm trong [0,1] được thể hiện theo phần trăm để dễ đọc. Đầu ra cuối cùng vì vậy không chỉ là năm đường dẫn mà là năm ảnh có thứ tự, có số điểm và có thông tin giúp người dùng đối chiếu trực quan.

Hiển thị các điểm thành phần giúp giải thích một ảnh được chọn vì gần về màu hay vì kết cấu, hình dạng bù lại. Tuy nhiên, giao diện không biến điểm số thành kết luận đúng/sai về loài. Phản hồi của người quan sát vẫn cần thiết để đánh giá tương đồng ngoại hình, đặc biệt ở các trường hợp nhiều mảng màu hoặc hình thể khác rõ dù tổng điểm tương đối cao.

### 4.2.3. Mô tả quy trình hoạt động tổng thể

**Quy trình chuẩn bị tập ảnh lưu trữ.** Tập ảnh thu thập đi qua tiền xử lý để có ảnh màu và mặt nạ chuẩn hóa 224 × 224. Bảy bộ trích xuất chuyển từng ảnh thành ba vector thô 504, 46 và 2987 chiều. Từ các ảnh hợp lệ của tập lưu trữ, hệ thống xác định trung bình, độ lệch chuẩn riêng cho GLCM, Gabor và Hu signed-log, áp dụng chúng cho từng ảnh rồi lưu các vector cùng metadata. Các tham số này được lưu riêng để tái sử dụng, không chỉ giữ trong phiên xử lý hiện tại.

Sau khi có các vector so sánh, hệ thống lấy mẫu các cặp ảnh khác nhau của tập lưu trữ, tính khoảng cách nhóm và xác định ba p95. Đây là bước tạo thang khoảng cách của tập ảnh, không phải bước gán relevance cho truy vấn. Kết quả của luồng chuẩn bị gồm CSDL ảnh–đặc trưng, tệp ảnh đã xử lý và bộ tham số chuẩn hóa đặc trưng, chuẩn hóa khoảng cách. Khi chỉ bổ sung ảnh mới vào hệ đang có, ảnh mới dùng lại bộ tham số hiện hành để tránh trộn các hệ quy chiếu.

**Quy trình tìm kiếm khi có ảnh mới.** Người dùng cung cấp tệp ảnh; khối tiếp nhận tạo ma trận ảnh nguồn. Tiền xử lý tạo ảnh, mặt nạ chuẩn hóa và q. Khối trích xuất tạo ba vector, rồi khối chuẩn hóa áp dụng cùng trung bình và độ lệch chuẩn đã lưu. Song song với biểu diễn truy vấn, CSDL cung cấp các vector ứng viên đúng phiên bản cùng thông tin liên kết ảnh.

Với từng ứng viên, khối so sánh xác định bảy khoảng cách và kết hợp thành ba khoảng cách nhóm. Khối chuẩn hóa khoảng cách chia cho p95 tương ứng, giới hạn về [0,1]; khối tính tương đồng sử dụng trọng số và q để tạo điểm tổng hợp, điểm nhóm. Sau khi mọi ứng viên có điểm, khối xếp hạng chọn năm ảnh tốt nhất theo thứ tự giảm dần. Khối hiển thị liên kết lại các ảnh và trình bày kết quả cho người dùng. Không có bước lấy tên loài làm bộ lọc và không có bước dùng truy vấn để xác định lại scaler hoặc p95.

**Bảng 4.1. Tóm tắt đầu vào và đầu ra của các khối trong luồng tìm kiếm.**

|Khối|Đầu vào|Đầu ra|
|---|---|---|
|Tiếp nhận|Tệp ảnh mới|Ma trận màu H × W × 3, thông tin nguồn.|
|Tiền xử lý|Ảnh nguồn|Ảnh 224 × 224 × 3, mặt nạ 224 × 224, q.|
|Trích xuất|Ảnh và mặt nạ|Ba vector 504, 46, 2987 chiều.|
|Chuẩn hóa đặc trưng|Ba vector và trung bình, độ lệch chuẩn đã lưu|Ba vector cùng hệ quy chiếu CSDL.|
|CSDL|Điều kiện tương thích phiên bản|Vector ứng viên, mã và liên kết ảnh.|
|So sánh|Vector truy vấn, ứng viên và trọng số trong nhóm|Bảy khoảng cách bộ, ba khoảng cách nhóm.|
|Chuẩn hóa khoảng cách|Ba khoảng cách nhóm, ba p95|Ba khoảng cách trong [0,1].|
|Tính tương đồng|Khoảng cách chuẩn hóa, trọng số nhóm, q|Điểm tổng hợp và ba điểm nhóm.|
|Xếp hạng|Điểm của toàn bộ ứng viên|Tối đa năm ảnh có hạng và điểm.|
|Hiển thị|Danh sách đã chọn, liên kết ảnh|Năm ảnh, thứ hạng, điểm và ảnh trung gian truy vấn.|



## 4.3. Phương pháp đo khoảng cách giữa các ảnh

### 4.3.1. Khoảng cách Chi-square

Các histogram HSV là những vector không âm đã chuẩn hóa theo tổng trọng số pixel. Hệ thống sử dụng Chi-square để đo mức khác biệt giữa histogram của ảnh truy vấn a và ảnh ứng viên b:


$$
d_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+\epsilon},\quad\epsilon=10^{-10}
$$

(4.1)


a_i và b_i là tỷ lệ của cùng một ô histogram ở hai ảnh. Bình phương hiệu đo độ chênh tại ô đó; chia cho a_i+b_i làm mức đóng góp phụ thuộc tương đối vào khối lượng của ô. Hệ số 1/2 thuộc định nghĩa khoảng cách đang dùng. Hằng ε=10⁻¹⁰ tránh phép chia 0 khi cả hai ô đều rỗng. Đầu ra là một số không âm; 0 biểu thị hai histogram bằng nhau theo phép đo này.

Global được tính trên đủ 288 thành phần. Spatial được tính riêng cho từng histogram vùng 72D rồi lấy trung bình ba khoảng cách. Cách làm này giữ ý nghĩa mỗi vùng đã được chuẩn hóa L1 riêng, thay vì coi toàn bộ 216 thành phần là một phân bố tổng bằng 1.

Chi-square phù hợp với cách biểu diễn phân bố của hệ thống vì xét chênh lệch tương đối theo từng ô. Euclidean hoặc Manhattan cũng có thể dùng cho histogram; Euclidean nhấn mạnh bình phương chênh lệch, còn Manhattan cộng độ lệch tuyệt đối. Chúng không sử dụng cùng cơ chế chia cho khối lượng ô như Chi-square. Lựa chọn hiện tại là một cách kết hợp phù hợp với dữ liệu histogram, không phải khẳng định ưu thế tuyệt đối trên mọi tập ảnh.



### 4.3.2. Khoảng cách Euclidean

GLCM, Gabor, Silhouette, Hu và HOG sử dụng khoảng cách Euclidean:


$$
d_2(a,b)=\sqrt{\sum_{i=1}^d(a_i-b_i)^2}
$$

(4.2)


d là số chiều của bộ đặc trưng tương ứng; a_i và b_i là hai giá trị được dùng so sánh tại cùng chỉ số. Các hiệu được bình phương, cộng trên toàn vector rồi lấy căn bậc hai. Kết quả là một số không âm, tăng khi nhiều thành phần khác nhau hoặc một số thành phần chênh lệch lớn.

Đối với GLCM/Gabor/Hu, a và b là vector sau StandardScaler. Silhouette giữ tỷ lệ chiếm diện tích; HOG giữ các giá trị sau L2-Hys. Chuẩn hóa là cần thiết để các đại lượng số khác thang không bị so sánh như thể có cùng ý nghĩa. Riêng các z có thể âm nên không được đưa vào công thức Chi-square dành cho histogram không âm.



Euclidean giữ ý nghĩa độ lệch theo từng tọa độ và thuận lợi cho các vector số đã cân thang. Manhattan ít nhấn mạnh một độ lệch lớn; cosine tập trung vào hướng vector hơn độ lớn. Với lưới tỷ lệ chiếm diện tích, độ lớn của từng ô có ý nghĩa nên không chủ động loại bỏ thông tin này bằng cách chỉ so góc. Tuy vậy, Euclidean nhạy sai lệch vị trí và các chiều tương quan; lựa chọn hiện tại không chứng minh nó tối ưu so với mọi phép đo khác.

### 4.3.3. Khoảng cách của từng nhóm thuộc tính

Các khoảng cách riêng được kết hợp thành ba đại lượng màu sắc, kết cấu và hình dạng:


$$
d_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3
$$

(4.3)



$$
d_T=0.20d_{GLCM}+0.80d_{Gabor}
$$

(4.4)



$$
d_S=0.72d_{Silhouette}+0.10d_{Hu}+0.18d_{HOG}
$$

(4.5)


d_Global là Chi-square toàn cục; d_Spatial,r là Chi-square vùng r. Các d còn lại là Euclidean của bộ tương ứng. Những hệ số ở vế phải là trọng số hiện được sử dụng: Global/Spatial=0,90/0,10; GLCM/Gabor=0,20/0,80; Silhouette/Hu/HOG=0,72/0,10/0,18. Đây là các hệ số kết hợp khoảng cách, khác với trọng số Saturation của từng pixel hoặc hệ số làm trơn Hue.

Tách ba nhóm thay vì ghép toàn bộ 3537 giá trị để tính một Euclidean duy nhất giúp giữ phép đo thích hợp cho từng dạng dữ liệu và điều chỉnh rõ mức ảnh hưởng của từng nguồn thông tin. HOG có 2916 chiều, lớn hơn nhiều các bộ khác; nếu ghép trực tiếp, độ dài và thang vector có thể làm vai trò của các bộ không còn theo ý định thiết kế. Cách kết hợp từng nhóm có khả năng giải thích tốt hơn, nhưng vẫn phụ thuộc trọng số và thang khoảng cách; những trọng số hiện tại chưa được xem là tối ưu chung.



## 4.4. Xác định độ tương đồng tổng hợp

### 4.4.1. Chuẩn hóa khoảng cách

Ba khoảng cách d_C,d_T,d_S vẫn có thang giá trị khác nhau. Hệ thống xác định một mốc phân vị 95% cho mỗi nhóm từ khoảng cách giữa các cặp ảnh trong tập lưu trữ. Phân vị p95_g là mức mà xấp xỉ 95% khoảng cách mẫu của nhóm g không vượt quá nó. Các mốc được ước lượng từ tối đa 20000 cặp ảnh khác nhau, không lặp, với hạt giống ngẫu nhiên 42; chúng không dùng độ phù hợp đã gán cho ảnh truy vấn.

Khoảng cách được đưa về [0,1] bằng:


$$
\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+\epsilon},0,1\right),\quad g\in\{C,T,S\}
$$

(4.6)


d_g lấy từ phép kết hợp ở mục 4.3.3; p95_g lấy từ thống kê đã xác định của tập lưu trữ; ε=10⁻¹⁰ là hằng ổn định. Hàm giới hạn nhận 0 khi đầu vào nhỏ hơn 0, giữ giá trị trong khoảng và nhận 1 khi đầu vào lớn hơn 1. Các mốc thực tế của cấu hình được trình bày ở Bảng 4.2.

**Bảng 4.2. Các mốc p95 dùng chuẩn hóa khoảng cách nhóm.**


|Nhóm|p95|
|---|---|
|Màu sắc|0.914378307|
|Kết cấu|11.478437055|
|Hình dạng|4.956060974|


Việc dùng phân vị giảm tác động của một vài khoảng cách cực lớn so với lấy giá trị lớn nhất làm mốc. Tuy nhiên, các khoảng cách từ p95 trở lên đều về 1, nên không còn phân biệt ở vùng bão hòa. Phương pháp giữ thứ tự nội nhóm trong vùng chưa bị giới hạn, không bảo toàn mọi khác biệt trên toàn miền. Mốc p5 cũng được lưu để mô tả phân bố nhưng không được trừ trong phép chuẩn hóa hiện tại, nhờ đó khoảng cách thật bằng 0 vẫn về 0 mà không tạo một vùng gần nhất cùng bị cắt về 0.

Chuẩn hóa khoảng cách khác với StandardScaler: StandardScaler cân từng chiều trước khi đo, còn p95 cân khoảng cách cấp nhóm sau khi kết hợp. Hai bước này bổ sung cho nhau để các nhóm có thể tham gia cùng một công thức tổng hợp.



### 4.4.2. Xác định trọng số các nhóm thuộc tính

Trọng số cơ sở của màu sắc, kết cấu và hình dạng lần lượt là 0,40;0,30;0,30. Chất lượng mặt nạ ảnh truy vấn q được đưa vào trọng số hình dạng rồi chuẩn hóa lại:


$$
(W_C,W_T,W_S)=\frac{(0.40,0.30,0.30q)}{0.70+0.30q}
$$

(4.7)


q lấy từ quy trình ở mục 3.3.3 và được giới hạn trong [0,1]. Khi q=1, các trọng số hiệu dụng W bằng bộ cơ sở. Khi q giảm, Shape giảm tương đối và Color/Texture tăng sau chia tổng. Quy tắc nhằm giảm ảnh hưởng hình thể khi mặt nạ có dấu hiệu nhỏ, phân mảnh hoặc chiếm nhiều phần biên; nó không dùng nhãn loài.

q chỉ là chỉ số theo quy tắc nên không bảo đảm giảm Shape luôn làm kết quả tốt hơn. Mặt nạ sai còn có thể làm biến đổi màu sắc và kết cấu. Vì vậy bộ trọng số này được mô tả như cấu hình đang sử dụng, với hiệu quả tổng quát cần được xác nhận trên dữ liệu đánh giá phù hợp.



### 4.4.3. Tính điểm tương đồng

Ba khoảng cách đã chuẩn hóa được kết hợp thành khoảng cách tổng hợp, rồi chuyển thành điểm tương đồng:


$$
D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1)
$$

(4.8)



$$
S_g=\operatorname{clip}(1-\widehat d_g,0,1)
$$

(4.9)


D là tổng có trọng số; S là điểm dùng xếp hạng, còn S_g là điểm riêng từng nhóm để diễn giải kết quả. Các giá trị được giới hạn trong [0,1] và hiển thị dưới dạng phần trăm. Khi khoảng cách thấp hơn, S cao hơn. Vì tổng W bằng 1, S cũng tương ứng với tổng có trọng số của ba điểm nhóm trong sai số tính toán.

Điểm này không phải xác suất hai ảnh thuộc cùng loài, cũng không phải tỷ lệ pixel giống nhau. Nó là thang điểm do những bộ đặc trưng, phép đo và tham số kết hợp đã xác định tạo ra. Ý nghĩa của việc một ảnh được xếp cao cần được đọc cùng các điểm nhóm và nội dung ảnh.



Tổng có trọng số là cách kết hợp minh bạch: đầu vào đã nằm trong [0,1], mỗi trọng số chỉ rõ mức ảnh hưởng tương đối và đầu ra vẫn có cùng miền. So với chỉ lấy nhóm tốt nhất, nó sử dụng cả ba nguồn thông tin; so với tích các điểm, nó không làm một điểm nhóm thấp tự triệt tiêu toàn kết quả. Đổi lại, phép cộng cho phép bù trừ giữa các nhóm và chưa nắm được mọi tương tác phi tuyến hoặc khác biệt bộ phận. Vì vậy cần đọc điểm số cùng ảnh kết quả, không chỉ dựa vào một tỷ lệ phần trăm.

## 4.5. Xếp hạng và truy xuất kết quả

Hệ thống đọc các bản ghi đặc trưng có phiên bản phù hợp, tạo các vector số thực tương ứng rồi so sánh với ảnh truy vấn. Mỗi ảnh nhận bảy khoảng cách bộ, ba khoảng cách nhóm và một điểm tổng hợp. Các ứng viên được sắp theo S giảm dần và lấy năm ảnh đầu tiên; nếu tập lưu trữ có ít hơn năm ảnh hợp lệ thì chỉ trả số lượng hiện có.

![Hình 4.2. Quy trình tính độ tương đồng và xếp hạng từ các vector đặc trưng.](../chuong_3_4_tieu_luan_20261203/figures/04_02_tuong_dong_xep_hang.png)

Phương pháp hiện tại quét toàn bộ tập lưu trữ, không phân cụm hoặc dùng chỉ mục láng giềng gần đúng. Với N ảnh và chi phí vector xấp xỉ d, phần so sánh có độ phức tạp O(Nd), phần sắp xếp O(N log N). Cách làm này thuận lợi cho kiểm chứng từng đóng góp và phù hợp quy mô hiện tại 1402 ảnh, nhưng thời gian và lượng dữ liệu cần đọc tăng khi N lớn.

Khi mở rộng, có thể khảo sát tính toán theo lô hoặc cơ chế tạo tập ứng viên rồi xếp hạng lại. Những hướng này cần kiểm tra khả năng giữ các ảnh tốt theo hàm điểm cuối, vì một chỉ mục Euclidean trên vector ghép không tự động tương đương tổ hợp Chi-square, Euclidean, p95 và W(q) hiện có. Chúng chưa được tính là chức năng đã triển khai trong kết quả của chương này.



## 4.6. Minh họa quá trình truy vấn ảnh

### 4.6.1. Ảnh truy vấn và kết quả tiền xử lý

Ví dụ xuyên suốt là ảnh chim đỏ có mào, ký hiệu Q1. Ảnh được lấy từ hình minh họa trong tài liệu nguồn; không có tệp trùng byte với ảnh nguồn hoặc PNG của tập lưu trữ tại lần đối chiếu. Tuy nhiên chưa loại trừ mọi biến thể cắt ảnh hoặc nén lại, và ảnh này từng được xem trong quá trình xây dựng. Vì vậy đây là minh họa quy trình, không phải mẫu kiểm tra độc lập để ước lượng độ chính xác.

Ảnh nguồn có kích thước 492 × 322 pixel. Vùng bird được chọn có độ tin cậy khoảng 0,9569; mặt nạ sạch có 27376 pixel, tỷ lệ 0,1728 và một thành phần liên thông đáng kể. q gần bằng 1. Khung cắt có đệm là (115,0,492,322), thu phóng theo hệ số khoảng 0,5942 thành 224 × 191 rồi đặt vào canvas 224 × 224 tại độ lệch (0,16). Mặt nạ cuối có 9650 pixel, giữ hướng ảnh không lật ngang.

Hình 3.3 thể hiện ảnh gốc, mặt nạ và ảnh chuẩn hóa của Q1. q cao cho biết các điều kiện quy mô, liên thông và tỷ lệ biên đạt mức thuận lợi theo quy tắc; nó không xác nhận rằng mọi phần đuôi hoặc chân đều được phân đoạn hoàn hảo.

### 4.6.2. Kết quả trích xuất đặc trưng

**Bảng 4.3. Những kết quả trung gian đại diện của bảy bộ trên Q1.**


|Bộ|Dữ liệu đại diện|Số thành phần|
|---|---|---|
|Global HSV|Bin 287 sau L1≈0.051630|288|
|Spatial HSV|Ba vùng có4283,3954,1413 pixel chim|216|
|GLCM|Contrast Mean thô≈5.055533|10|
|Gabor|18 cặp Mean/Std tại ba λ và sáu θ|36|
|Silhouette|Ô(3,3)=0.74609375|64|
|Hu|φ1≈0.328548229; z1≈-1.135887|7|
|HOG|81 khối; pixel minh họa thuộc bin 6|2916|


Những giá trị này liên hệ trực tiếp với các bảng và hình Chương 3. Toàn bộ 3537 thành phần dùng so sánh được lưu trong bảng số liệu kèm theo; ở mục này, chúng được dùng cùng vector thực của ảnh hạng 1, mã 478, để minh họa phép tính. GLCM, Gabor và Hu dưới đây là giá trị z sau chuẩn hóa, không trộn với các giá trị thô trong bảng trích xuất.

### 4.6.3. Minh họa tính khoảng cách trực tiếp từ hai vector

**a. GLCM: sử dụng đầy đủ mười thành phần**

Gọi a_i là GLCM của Q1 và b_i là GLCM của ảnh 478, cùng sau StandardScaler. Mỗi hàng ở Bảng 4.4 tạo hiệu δ_i=a_i−b_i và bình phương δ_i². Các giá trị trình bày đã làm tròn; phép cộng trong chương trình dùng độ chính xác đầy đủ.

**Bảng 4.4. Tính Euclidean từ hai vector GLCM thực tế.**


|Thành phần|Q1: a_i|Ảnh 478: b_i|δ_i=a_i−b_i|δ_i²|
|---|---|---|---|---|
|Contrast Mean|-0.745997|-0.935112|0.189115|0.035765|
|Contrast Std|-0.583173|-1.037811|0.454638|0.206696|
|Energy Mean|0.041206|0.470448|-0.429242|0.184249|
|Energy Std|1.209959|2.576329|-1.366370|1.866968|
|Homogeneity Mean|0.202657|0.387804|-0.185147|0.034279|
|Homogeneity Std|1.029948|1.912486|-0.882538|0.778873|
|Correlation Mean|-0.297558|-0.555748|0.258190|0.066662|
|Correlation Std|0.781778|0.314317|0.467461|0.218520|
|Entropy Mean|-0.830802|-1.504633|0.673831|0.454048|
|Entropy Std|0.846545|1.040786|-0.194241|0.037730|



$$
A_G=(0.1891150)^2+(0.4546379)^2+(-0.4292425)^2+(-1.3663704)^2 \\ +(-0.1851468)^2+(-0.8825381)^2+(0.2581898)^2+(0.4674609)^2 \\ +(0.6738310)^2+(-0.1942413)^2 \\ A_G=3.8837897487 \\ d_{GLCM}=\sqrt{A_G}=\sqrt{3.8837897487}=1.970733302
$$

(4.10)


Tổng bình phương của mười hiệu là A_G=3.8837897487; lấy căn thu d_GLCM=1.970733302. Trong công thức thay số, các hiệu được giữ 7 chữ số thập phân để nhìn rõ phép tính; tổng chính xác lấy từ các giá trị đầy đủ trong bảng dữ liệu số.

**b. Hu Moments: sử dụng đầy đủ bảy thành phần**

Ở đây các a_i,b_i là bảy giá trị Hu sau signed-log và StandardScaler. Bảng 4.5 minh họa lại từng phép trừ, bình phương và tổng, tránh nhầm với khoảng cách giữa các φ gốc rất khác thang.

**Bảng 4.5. Tính Euclidean từ hai vector Hu thực tế.**


|Thành phần|Q1: a_i|Ảnh 478: b_i|δ_i=a_i−b_i|δ_i²|
|---|---|---|---|---|
|Hu 1|-1.135887|-1.092308|-0.043579|0.001899|
|Hu 2|-1.172991|-0.886335|-0.286656|0.082172|
|Hu 3|-0.535728|-1.546340|1.010612|1.021338|
|Hu 4|-1.221011|-1.811051|0.590040|0.348147|
|Hu 5|0.408694|0.261140|0.147554|0.021772|
|Hu 6|0.440346|0.376383|0.063964|0.004091|
|Hu 7|0.803940|0.648357|0.155584|0.024206|



$$
A_H=(-0.0435786)^2+(-0.2866560)^2+(1.0106125)^2+(0.5900402)^2 \\ +(0.1475542)^2+(0.0639636)^2+(0.1555835)^2 \\ A_H=1.5036256105 \\ d_{HU}=\sqrt{A_H}=\sqrt{1.5036256105}=1.226224127
$$

(4.11)


**c. Global HSV và Spatial HSV**

Với histogram, đóng góp của mỗi thành phần là 0,5(a_i−b_i)²/(a_i+b_i+10⁻¹⁰), không chỉ bình phương hiệu. Bảng 4.6 chọn một số thành phần có đóng góp rõ để minh họa; khoảng cách cuối vẫn được tính từ toàn bộ vector.

**Bảng 4.6. Một số thành phần Global HSV của Q1 và ảnh 478.**


|i|a_i|b_i|δ_i|Đóng góp Chi-square|
|---|---|---|---|---|
|22|0.0289723|0.0032533|0.0257191|0.010263117|
|266|0.0037666|0.0253566|-0.0215900|0.008002665|
|9|0.0322268|0.0723345|-0.0401077|0.007692264|
|6|0.0528680|0.0200344|0.0328336|0.007393778|



$$
t_{22}=\frac12\frac{(0.028972326-0.003253266)^2}{0.028972326+0.003253266+10^{-10}}=0.010263117 \\ d_{Global}=\sum_{i=0}^{287}t_i=0.109904166
$$

(4.12)


**Bảng 4.7. Thành phần Spatial HSV đại diện ở ba vùng.**


|Vùng|i trong vùng|a_i|b_i|Đóng góp Chi-square|
|---|---|---|---|---|
|0|63|0.0021115|0.0345238|0.014338098|
|0|69|0.0487089|0.0886217|0.005799984|
|1|3|0.2445682|0.0782666|0.042833390|
|1|9|0.1238706|0.0235353|0.034147790|
|2|4|0.1244946|0.0033358|0.057417740|
|2|69|0.0682420|0.2203518|0.040086443|



$$
d_{Spatial}=\frac{0.041058897+0.222154376+0.382331586}3=0.215181620
$$

(4.13)


Chỉ số vùng được quy ước 0,1,2 theo trái, giữa, phải. Mỗi khoảng cách vùng sử dụng đủ 72 thành phần; phép lấy trung bình diễn ra sau khi đã cộng Chi-square riêng từng vùng. Các hàng đại diện trong bảng không đủ để tự thay thế ba phép tính đầy đủ.

**d. Gabor, Silhouette và HOG**

**Bảng 4.8. Một số thành phần Euclidean của ba bộ còn lại.**


|Bộ / chỉ số|a_i|b_i|δ_i²|
|---|---|---|---|
|Gabor / 30|-1.0858977|-0.0817685|1.008275423|
|Gabor / 31|-1.1831244|-0.2698162|0.834131820|
|Gabor / 9|-0.6908962|-1.3539319|0.439616406|
|Gabor / 8|-0.6052319|-1.2568575|0.424615966|
|Silhouette / 45|0.6015625|0.0000000|0.361877441|
|Silhouette / 44|0.6132812|0.0234375|0.347915649|
|Silhouette / 9|0.7421875|0.1601562|0.338760376|
|Silhouette / 37|0.9023438|0.3945312|0.257873535|
|HOG / 1602|1.0000000|0.0089569|0.982166351|
|HOG / 27|0.7071068|0.0000000|0.499999983|
|HOG / 28|0.7071068|0.0000000|0.499999983|
|HOG / 2859|0.6882758|0.0000000|0.473723514|


Gabor: tổng δ²=5.005948466, d=√(5.005948466)=2.237397700. Silhouette: tổng δ²=2.106048584, d=√(2.106048584)=1.451223134. HOG: tổng δ²=38.337623539, d=√(38.337623539)=6.191738329.

Các số bình phương trong bảng chỉ là một phần của tổng. Gabor dùng đủ 36 thành phần sau StandardScaler; Silhouette dùng 64 tỷ lệ; HOG dùng 2916 giá trị sau chuẩn hóa khối. Chỉ số HOG có thể được truy ngược về khối, ô và hướng theo công thức ở mục 2.3.3 và cách triển khai ở mục 3.4.7. Việc tính lại độc lập từ toàn bộ vector cho khoảng cách trùng kết quả của hệ thống trong sai số số học.

### 4.6.4. Minh họa tính độ tương đồng tổng hợp

Từ các khoảng cách vừa xác định, quá trình tính cho ảnh 478 gồm các bước liên tiếp dưới đây.


$$
d_C=0.90\cdot0.109904166+0.10\cdot0.215181620=0.120431912 \\ d_T=0.20\cdot1.970733302+0.80\cdot2.237397700=2.184064820 \\ d_S=0.72\cdot1.451223134+0.10\cdot1.226224127+0.18\cdot6.191738329=2.282015968
$$

(4.14)



$$
\widehat d_{C}=\frac{0.120431912}{0.914378307+10^{-10}}=0.131709065 \\ \widehat d_{T}=\frac{2.184064820}{11.478437055+10^{-10}}=0.190275454 \\ \widehat d_{S}=\frac{2.282015968}{4.956060974+10^{-10}}=0.460449534
$$

(4.15)



$$
q\approx1,\quad (W_C,W_T,W_S)=\frac{(0.40,0.30,0.30\cdot1)}{0.70+0.30\cdot1}=(0.40,0.30,0.30)
$$

(4.16)



$$
D=0.40\cdot0.131709065+0.30\cdot0.190275454+0.30\cdot0.460449534=0.247901122 \\ S=1-0.247901122=0.752098878\approx75.21\%
$$

(4.17)


Cả ba khoảng cách chưa vượt p95 nên không bị bão hòa. Các đóng góp vào D lần lượt là màu sắc 0.052683626, kết cấu 0.057082636, hình dạng 0.138134860; tổng bằng 0.247901122. q có sai số số học rất nhỏ quanh 1 nên W được biểu diễn theo giá trị 0.40/0.30/0.30.

Giá trị cuối S≈75,21% là điểm dùng so sánh ảnh 478 với các ứng viên khác. Số hiển thị được làm tròn sau khi xếp hạng, không làm tròn khoảng cách ở các bước trung gian. Nó chỉ có ý nghĩa theo hàm điểm của hệ thống, không phải xác suất nhận dạng đúng loài.

### 4.6.5. Kết quả truy xuất Top 5

![Hình 4.3. Ảnh truy vấn Q1 và năm kết quả theo thứ hạng thực tế.](../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q1.png)

**Bảng 4.9. Điểm thành phần và điểm tổng hợp của Top-5 đối với Q1.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 478|86.83|80.97|53.96|75.21|
|2 / 487|80.45|82.22|50.66|72.04|
|3 / 493|82.26|81.66|46.23|71.27|
|4 / 483|82.14|76.22|48.57|70.29|
|5 / 1049|72.90|79.59|54.44|69.37|


Để giải thích ảnh 478 đứng trên ảnh 487, cần xem mức chênh lệch có trọng số chứ không chỉ một điểm riêng. Ảnh hạng 2 có điểm kết cấu cao hơn một chút, nhưng hạng 1 thuận lợi hơn về màu sắc và hình dạng. Bảng 4.10 trình bày đóng góp vào chênh lệch điểm tổng, đơn vị điểm phần trăm.

**Bảng 4.10. Đóng góp của từng nhóm vào lợi thế của hạng 1 so với hạng 2.**


|Nhóm|W × (S_hạng1 − S_hạng2)|Đóng góp (điểm %)|
|---|---|---|
|Màu sắc|0.025528778|+2.552878|
|Kết cấu|-0.003728003|-0.372800|
|Hình dạng|0.009880218|+0.988022|
|Tổng|0.031680993|+3.168099|


Màu sắc tạo lợi thế 2.5529 điểm %, hình dạng 0.9880 điểm %, trong khi kết cấu làm giảm 0.3728 điểm %. Tổng chênh lệch bằng 3.1681 điểm %, đúng bằng 75.2099−72.0418. Như vậy ảnh 478 đứng đầu không phải vì cao hơn ở mọi thuộc tính, mà vì tổng có trọng số thuận lợi hơn.

Quan sát hình cho thấy các ảnh đầu có tông đỏ/nâu đỏ, vùng mặt sẫm và cấu trúc mào–thân–đuôi tương đối gần Q1, nhưng khác độ nghiêng thân và hướng đuôi. Ảnh thứ năm có vùng đỏ/cam và cánh sẫm, dù mang metadata khác nhóm bốn ảnh đầu. Đây là nhận xét thị giác mô tả, không phải kết quả chấm mức phù hợp độc lập. Thuật toán tính trực tiếp phân bố màu, đáp ứng kết cấu và hình học, chứ chưa đo riêng màu mỏ hoặc độ dài từng bộ phận giải phẫu.

## 4.7. Đánh giá kết quả đạt được

### 4.7.1. Đánh giá khả năng đáp ứng bài toán

Hệ thống đã thực hiện được chuỗi xử lý từ ảnh đầu vào đến năm ảnh kết quả: xác định vùng chim, chuẩn hóa bố cục, trích bảy bộ đặc trưng, quản trị vector cùng thông tin ảnh, tính độ tương đồng và xếp hạng giảm dần. Các ảnh không có vùng chim hợp lệ được ghi nhận lỗi thay vì tạo mặt nạ hoặc vector tùy ý.

Bộ kiểm thử phần mềm gồm 82 trường hợp đã đạt trong vòng kiểm chứng dữ liệu trước. Ba ảnh được trích lại cho vector trùng dữ liệu đã lưu ở độ chính xác float32. Với Q1, phép tính độc lập trên toàn tập 1402 ảnh và truy vấn thực tế cùng cho Top-5 [478,487,493,483,1049]; sai số khoảng cách nhóm lớn nhất khoảng 3,6×10⁻¹⁵. Những kết quả này xác nhận tính nhất quán triển khai và lưu trữ, không phải 82 đánh giá chất lượng thị giác.

### 4.7.2. Đánh giá chất lượng truy xuất

Để quan sát hành vi trên những ngoại hình khác nhau, năm trường hợp Q1–Q5 được minh họa bằng ảnh lấy từ tài liệu nguồn, giữ cùng tập lưu trữ, trọng số và thống kê. Các trường hợp gồm chim đỏ có mào, chim màu xanh nổi bật, chim nhiều mảng màu, chim có hoa văn sọc và chim cổ/chân dài. Q1 đã phân tích đầy đủ ở mục 4.6; các trường hợp còn lại được thể hiện dưới đây.

Những ví dụ này không được chọn ngẫu nhiên, ảnh từng xuất hiện trong tài liệu và chưa có người chấm mức phù hợp độc lập. Do đó chúng được dùng để nhận xét định tính, không dùng để tính Precision, Recall, mAP hoặc nDCG. Sự khác nhau về metadata loài không được coi là nhãn không phù hợp. Một trường hợp bổ sung Q6 cho vector tự khớp với ảnh đang lưu được tách sang phụ lục kiểm chứng, không đưa vào năm ví dụ chất lượng ảnh mới.

**Trường hợp Q2: Chim có màu xanh nổi bật.**

![Hình 4.4. Ảnh truy vấn Q2 và Top-5 thực tế.](../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q2.png)

**Bảng 4.11. Điểm tương đồng của trường hợp Q2.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 1192|72.34|57.05|39.88|58.01|
|2 / 1169|66.06|65.68|27.55|54.39|
|3 / 997|63.37|60.35|31.18|52.81|
|4 / 979|51.57|56.18|51.06|52.80|
|5 / 1344|58.14|56.37|38.41|51.69|


Các ảnh đầu có vùng xanh hoặc xanh sẫm trên lưng/cánh, nhưng phần bụng, chiều dài đuôi và kiểu mỏ khác ảnh truy vấn. Với ảnh 1192, điểm màu khoảng 72,34% lớn hơn điểm hình dạng 39,88%; kết cấu 57,05% nằm giữa. Có thể quan sát hệ thống giữ được một phần tông xanh nhưng chưa tạo một danh sách đồng nhất về hình thể.

**Trường hợp Q3: Chim có nhiều mảng màu.**

![Hình 4.5. Ảnh truy vấn Q3 và Top-5 thực tế.](../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q3.png)

**Bảng 4.12. Điểm tương đồng của trường hợp Q3.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 1035|34.43|80.28|60.31|55.95|
|2 / 1031|45.68|78.19|45.29|55.31|
|3 / 1231|39.36|74.00|56.54|54.91|
|4 / 1025|36.44|74.02|56.92|53.86|
|5 / 1010|33.84|76.28|58.13|53.86|


Ảnh truy vấn có đầu xanh, lưng xanh/vàng và bụng đỏ. Các kết quả đầu giữ một phần vùng bụng đỏ/hồng và thân có tương phản, nhưng nhiều ảnh thiếu mảng xanh/vàng. Ảnh 1035 chỉ có điểm màu 34,43%, trong khi kết cấu 80,28% và hình dạng 60,31% đưa điểm tổng lên 55,95%. Đây là ví dụ màu tổng hợp và cấu trúc gần nhau chưa đủ giữ đúng bố trí nhiều mảng màu.

**Trường hợp Q4: Chim có hoa văn sọc.**

![Hình 4.6. Ảnh truy vấn Q4 và Top-5 thực tế.](../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q4.png)

**Bảng 4.13. Điểm tương đồng của trường hợp Q4.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 558|74.32|35.09|35.04|50.77|
|2 / 821|71.77|29.30|41.27|49.88|
|3 / 451|77.17|36.14|22.27|48.39|
|4 / 444|74.38|29.08|32.18|48.13|
|5 / 1241|55.17|48.27|38.34|48.05|


Ảnh truy vấn có các sọc đen/trắng khá rõ. Nhiều kết quả có tông nâu/xám hoặc hoa văn dạng vảy, không trùng đúng kiểu sọc. Ở ảnh 558, màu 74,32% nhưng kết cấu 35,09% và hình dạng 35,04%, nên tổng chỉ 50,77%. Sự khác biệt giữa sọc và vảy cho thấy các thống kê tổng hợp chưa bảo đảm phân biệt đầy đủ kiểu vân lông.

**Trường hợp Q5: Chim cổ và chân dài.**

![Hình 4.7. Ảnh truy vấn Q5 và Top-5 thực tế.](../chuong_3_4_tieu_luan_20261203/figures/ket_qua_Q5.png)

**Bảng 4.14. Điểm tương đồng của trường hợp Q5.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 377|63.82|63.16|36.93|55.55|
|2 / 93|62.47|59.99|39.90|54.96|
|3 / 15|64.61|59.98|36.99|54.94|
|4 / 130|61.52|60.07|38.07|54.05|
|5 / 1206|60.14|57.71|42.24|54.04|


Ảnh truy vấn có cổ dài, mỏ dài và chân mảnh; các kết quả có phần tông xám/nâu tương tự nhưng nhiều ảnh thân ngắn, cổ gọn. Ảnh 377 đứng đầu với màu 63,82%, kết cấu 63,16%, hình dạng 36,93%, tổng 55,55%. Đây là trường hợp truy xuất chưa tốt theo đặc điểm hình thể nổi bật: các điểm màu/kết cấu đã bù cho sai khác lớn về cổ và thân. Khác tư thế so với tập ảnh chụp ngang cũng làm việc đối chiếu khó hơn.

Qua các ví dụ, hệ thống có khả năng tìm những ảnh gần về thành phần màu và một phần cấu trúc, nhưng các yếu tố này chưa luôn cân bằng theo cảm nhận người xem. Kết quả với chim cổ dài hoặc nhiều mảng màu cho thấy việc dùng thống kê tổng hợp có thể đánh mất những quan hệ bộ phận nổi bật. Tỷ lệ kết quả quan sát phù hợp không được suy thành độ chính xác tổng quát khi chưa có tiêu chuẩn và tập đánh giá độc lập.

Các thí nghiệm của bộ dữ liệu và cấu hình khác được lưu riêng với điều kiện thực nghiệm tương ứng. Chúng không được dùng thay cho số đo chất lượng của tập 1402 ảnh hiện tại. Đặc biệt, mức phù hợp dựa trên cùng loài và mức tương đồng ngoại hình là hai tiêu chí khác nhau.

### 4.7.3. Đánh giá hiệu năng

Thời gian được đo trực tiếp trên cấu trúc 3537 chiều đang triển khai, với ảnh truy vấn Q1 và 1402 ảnh lưu trữ. Mỗi công đoạn được chạy một lượt khởi động rồi đo riêng mười lần; Bảng 4.15 báo trung bình và khoảng nhỏ nhất–lớn nhất. Các tham số chuẩn hóa được nạp trước khi đo, không được xác định lại trong các phép đo này.

**Bảng 4.15. Thời gian đo trực tiếp trên hệ thống bảy bộ đặc trưng.**

|Công đoạn|Trung bình (ms)|Min–max (ms)|Phạm vi|
|---|---|---|---|
|Trích bảy bộ đặc trưng|55.19|31.76–69.71|Ảnh và mặt nạ Q1 đã chuẩn hóa; không gồm YOLO.|
|Chuẩn hóa đặc trưng|1.47|1.18–2.02|Áp scaler đã lưu; không xác định lại tham số.|
|Đọc và kiểm tra vector CSDL|3075.23|2586.36–3882.30|1402 bộ, gồm metadata và chuyển sang vector số.|
|So sánh và xếp hạng Top-5|491.85|234.16–797.63|1402 vector nạp sẵn; không gồm đọc DB, ảnh hoặc HTTP.|

Thời gian đọc CSDL và thời gian xếp hạng thuộc hai phạm vi khác nhau: khối đọc bao gồm lấy dữ liệu và kiểm tra vector; khối xếp hạng chỉ sử dụng các vector đã nạp. Những phép đo riêng không được cộng lại để gọi là một thời gian HTTP toàn hệ thống, vì chưa bao gồm tiếp nhận, phân đoạn, lưu ảnh trung gian và hiển thị. Dữ liệu từng lượt được giữ trong bảng số liệu kèm báo cáo để có thể đối chiếu.

Các số đo suy luận phân đoạn trong dữ liệu minh chứng trước đó cho thấy chi phí khởi tạo mô hình và suy luận có thể lớn hơn trích xuất đặc trưng. Tuy nhiên, lượt đo này không chạy lại mô hình trên ảnh nguồn và không công bố một thời gian phân đoạn hay toàn truy vấn mới. Nguồn thời gian trước đó được giữ riêng trong tài liệu bàn giao, không ghép với các số đo hiện tại để tạo một số tổng không thực đo.

Ở quy mô hiện tại, quét toàn bộ cho phép kiểm tra trực tiếp điểm của mọi ứng viên. Khi số ảnh hoặc số người dùng tăng, việc đọc toàn bộ vector và thực hiện từng phép so sánh cần được khảo sát thêm. Mười lần đo trên một truy vấn chưa đại diện cho phân vị thời gian đáp ứng, tải đồng thời hay thông lượng; chênh lệch nhỏ giữa các lần không phải bằng chứng chất lượng truy xuất thay đổi.



### 4.7.4. Ưu điểm và hạn chế

Ưu điểm của phương pháp là biểu diễn được nhiều khía cạnh nội dung và có khả năng giải thích. Có thể truy ngược một histogram về vùng màu, một giá trị Gabor về thang/hướng, một ô Silhouette về vùng chiếm diện tích, hoặc một thành phần HOG về khối/ô/hướng. Ba nhóm khoảng cách và trọng số cho phép giải thích vì sao một ảnh đứng trên ảnh khác, thay vì chỉ đưa ra một điểm không rõ nguồn gốc. Cơ sở dữ liệu liên kết được ảnh với các biểu diễn và hỗ trợ bổ sung, kiểm tra, khôi phục dữ liệu.

Hạn chế đầu tiên là phụ thuộc phân đoạn: nền sót, chân hoặc đuôi bị cắt sẽ thay đổi nhiều bộ đặc trưng cùng lúc. Tư thế chụp chéo, hướng đầu và đuôi vểnh làm các vị trí màu, lưới và gradient thay đổi dù cùng một kiểu ngoại hình. EXIF được xử lý để giữ hướng hiển thị, nhưng hệ thống chưa tự phân đoạn riêng đầu, mỏ, cánh hoặc đuôi nhằm so sánh từng bộ phận.

Ánh sáng có thể làm thay đổi H,S,V và độ tương phản; giảm độ phân giải hoặc thống kê toàn vùng có thể làm mất vân lông nhỏ. Các bộ có phần giao nhau về thông tin: GLCM/Gabor cùng mô tả kết cấu; Silhouette/Hu/HOG cùng chịu ảnh hưởng đường bao nhưng giữ các cấu trúc khác nhau. Sự giao nhau không tự chứng minh một bộ vô ích, song cần được khảo sát bằng thí nghiệm loại thành phần trên tập đánh giá thích hợp.

Cuối cùng, trọng số và tham số hiện tại chưa được xác nhận tối ưu trên tập độc lập. Phương pháp quét toàn bộ hạn chế khi số lượng ảnh tăng. Các minh họa định tính và kiểm thử nhất quán chưa cung cấp một ước lượng đầy đủ về mức phù hợp thị giác trong mọi tình huống. Đây là những giới hạn cần được xem xét trước khi mở rộng kết luận hoặc chốt loại đặc trưng.

## 4.8. Kết luận chương

Hệ thống đã thực hiện được luồng ảnh mới → đặc trưng → so sánh → Top-5 theo thứ tự giảm dần. Sơ đồ, chức năng và dữ liệu vào/ra của từng khối làm rõ yêu cầu 4a; ví dụ Q1 sử dụng vector thực và phép tính trung gian đáp ứng yêu cầu 4b. Năm trường hợp truy vấn, số đo hiệu năng và phân tích hạn chế cung cấp cơ sở đánh giá theo yêu cầu 4c.

Các kết quả cho thấy phương pháp có khả năng triển khai và giải thích thứ hạng bằng màu sắc, kết cấu, hình dạng. Chúng chưa chứng minh độ chính xác thị giác tổng quát hoặc cấu hình tối ưu; kết luận chất lượng rộng hơn vẫn cần tập đánh giá độc lập.
