# PHỤ LỤC A. ĐỐI CHIẾU CÔNG THỨC VÀ MÃ NGUỒN

Bảng A.1 ánh xạ cơ sở toán học và các phép tính minh họa với mã nguồn. Các dòng dẫn mục Chương 2 chỉ xác định nơi triển khai bảy bộ đặc trưng, không thay đổi nội dung Chương 2. Các công thức thay số ở Chương 4 sử dụng cùng hàm khoảng cách và kết hợp điểm như hệ thống.

**Bảng A.1. Công thức ↔ mã nguồn.**

|Số công thức|Nội dung|File|Hàm|
|---|---|---|---|
|(3.1)|Chọn vùng chim theo độ tin cậy và diện tích|app/preprocessing/core.py|YoloBirdSegmenter.segment|
|(3.2)–(3.3)|Chất lượng mặt nạ q và các thành phần|app/preprocessing/core.py|validate_mask|
|(3.4)|Thu phóng giữ tỷ lệ, đặt giữa ảnh|app/preprocessing/core.py|normalize_bird|
|Mục 2.1.1|Global HSV: trọng số bão hòa, làm trơn Hue, L1|app/features/color.py|_joint_hsv_histogram|
|Mục 2.1.2|Spatial HSV: ba vùng trái–giữa–phải|app/features/color.py|extract_color_features|
|Mục 2.2.1|GLCM: cặp có mặt nạ, năm thống kê, Mean/Std|app/features/texture.py|_masked_glcm; _glcm_properties; extract_texture_features|
|Mục 2.2.2|Gabor: kernel chuẩn hóa, đáp ứng hướng/tần số|app/features/gabor.py|_kernel; extract_gabor_features|
|Mục 2.3.1|Silhouette: tỷ lệ chiếm diện tích lưới|app/features/shape.py|_bbox_normalized_mask; _silhouette_grid|
|Mục 2.3.2|Hu nhị phân và signed-log|app/features/hu.py|extract_hu_moments|
|Mục 2.3.3|HOG: gradient, histogram ô và L2-Hys|app/features/hog.py|extract_hog_features (gọi skimage.feature.hog)|
|(3.5)|Xác định và áp dụng StandardScaler|app/features/normalization.py|FeatureNormalizers.fit; FeatureNormalizers.transform|
|(3.6)|Dung lượng lý thuyết theo số chiều và số bản ghi|app/features/extractor.py; app/models/feature.py|FeatureBundle.validate; ImageFeature (cấu trúc lưu trữ, không phải hàm đo dung lượng)|
|(4.1)|Khoảng cách Chi-square|app/retrieval/similarity.py|chi_square_distance|
|(4.2)|Khoảng cách Euclidean|app/retrieval/similarity.py|euclidean_distance|
|(4.3)–(4.5)|Tổng hợp khoảng cách theo nhóm|app/retrieval/similarity.py|component_distances|
|(4.6)|Chuẩn hóa khoảng cách bằng p95|app/retrieval/similarity.py|DistanceRange.normalize|
|(4.7)|Trọng số hiệu dụng theo q|app/retrieval/similarity.py|effective_weights|
|(4.8)–(4.9)|Điểm tổng hợp và điểm nhóm|app/retrieval/similarity.py|similarities|
|(4.10)–(4.11)|Thay vector Q1 và ảnh 478 vào Euclidean|app/retrieval/similarity.py|euclidean_distance|
|(4.12)–(4.13)|Thay histogram Q1 và ảnh 478 vào Chi-square|app/retrieval/similarity.py|chi_square_distance; component_distances|
|(4.14)|Thay các khoảng cách bộ vào tổng nhóm|app/retrieval/similarity.py|component_distances|
|(4.15)|Thay khoảng cách nhóm và mốc p95|app/retrieval/similarity.py|DistanceRange.normalize|
|(4.16)|Trọng số trong ví dụ Q1|app/retrieval/similarity.py|effective_weights|
|(4.17)|Điểm xếp hạng trong ví dụ Q1|app/retrieval/similarity.py|similarities|
|(4.18)–(4.20)|P@5, AP@5 và mAP@5 trong đánh giá|reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py|main (khối tính rel, precision, ap và tổng hợp mean)|

Dung lượng ở (3.6) là phép tính lý thuyết từ cấu trúc lưu trữ, không phải kết quả một hàm tính khoảng cách. Các chỉ số (4.18)–(4.20) thuộc chương trình đánh giá, không được dùng để xếp hạng truy vấn trên web. Việc sắp xếp điểm giảm dần và chọn Top-K nằm ở BirdCBIRPipeline.rank() trong app/pipeline.py.

# PHỤ LỤC B. VECTOR CỦA Q1 VÀ ẢNH 478

Tệp Q1_VECTOR_VA_ANH_478.csv chứa đủ 3537 hàng, gồm chỉ số từ 0, giá trị thô của truy vấn, giá trị dùng so sánh của hai ảnh và hiệu. Hai bảng dưới giữ GLCM và Hu; Gabor, Silhouette, HSV và HOG được tra trong CSV để tránh lặp các vector dài.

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

**Bảng B.2. Đủ 7 thành phần Hu của hai ảnh.**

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

Đối chiếu độc lập đủ 30 kết quả Q1–Q6 được lưu trong danh_gia/kiem_chung_Q1_Q6.csv; bảng số chi tiết không in lặp trong phụ lục.

## D.1. Truy vấn kiểm tra bản ghi mẫu

```sql
SELECT i.id, i.file_name, i.species,
       f.color_vector[1:5], f.texture_vector[1:5],
       f.shape_vector[1:5]
FROM images i JOIN image_features f ON f.image_id = i.id
WHERE i.id = 1;
```

**Bảng D.1. Năm giá trị đầu của từng mảng tại bản ghi mã 1.**

|Nhóm|Năm giá trị đầu|
|---|---|
|Màu|0.003037, 0.010663, 0.000937, 0.000022, 0.002265|
|Kết cấu|-0.444249, -0.877741, 3.027868, -0.748814, 0.915771|
|Hình dạng|0.000000, 0.527344, 0.660156, 0.000000, 0.000000|

# PHỤ LỤC E. KẾT QUẢ THEO TỪNG LOÀI

Bảng E.1 ghi kết quả leave-one-out của từng loài trong 32 loài, cùng điều kiện như mục 4.7.2. Tên loài giữ nguyên theo dữ liệu nguồn.

**Bảng E.1. Số ảnh và chất lượng truy xuất theo từng loài.**

|Loài|N|P@5|mAP@5|Hit@1|Hit@5|
|---|---|---|---|---|---|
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

Chương trình đánh giá đi kèm đọc vector và tham số đã lưu; lệnh sau mô tả cách tái lập phép đo cũ, không phải xác nhận đã đánh giá lại sau khi đồng bộ xóa:

```powershell
python reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py
```

CSV configurations.csv ghi kết quả các cấu hình; leave_one_out_per_query.csv ghi từng truy vấn và leave_one_out_theo_nhom.csv ghi kết quả theo loài. Điều kiện q=1 và quy tắc hòa điểm được nêu trong evaluation.json. Các tệp số liệu gốc được giữ nguyên để bảo toàn phép đo trước khi đồng bộ xóa.
