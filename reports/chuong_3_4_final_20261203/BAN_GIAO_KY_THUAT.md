# Bàn giao báo cáo cuối và đồng bộ bảy bộ đặc trưng

Ngày: 03/12/2026. Project được sửa: `D:\PROJECT\BIRD_CBIR_CLEAN`. Không sửa source của project `TEST CSDL`; chỉ sử dụng trình Python có sẵn của môi trường đó để chạy công cụ.

## 1. Sản phẩm

- `BAO_CAO_CHUONG_3_4_FINAL.docx`: bản chính thức, 71 trang, Times New Roman 13, đoạn văn căn đều hai bên, A4. Công thức dùng Word Equation/Cambria Math; chỉ số trên/dưới được thu nhỏ theo quy tắc hiển thị toán học.
- `BAO_CAO_CHUONG_3_4_FINAL.pdf`: xuất trực tiếp bằng Microsoft Word, đã kiểm tra hiển thị.
- `BAO_CAO_CHUONG_3_4_FINAL.md`: nguồn nội dung hai chương. Mục lục có số trang được tạo ở bước xuất Word, không giả lập số trang trong Markdown.
- `PHU_LUC_KY_THUAT.md`: tám đoạn mã tính khoảng cách, kết hợp và xếp hạng được chuyển khỏi Chương 4.
- `Q1_VECTOR_VA_ANH_478.csv`: đủ 3537 hàng, chỉ số hiện hành, giá trị thô/trước so sánh của truy vấn và vector ảnh 478.
- `THOI_GIAN_DO_TRUC_TIEP.csv`: 40 số đo, gồm bốn công đoạn × mười lần.
- `evidence/top5_before_after.csv`: thứ hạng và điểm của sáu trường hợp đã đối chiếu bằng số đầy đủ.
- `evidence/final_validation.json`, `migration_verification.json`, `tests.xml`: kết quả kiểm chứng và ánh xạ đoạn mã.

Mục lục có 61 mục; danh mục hình có 18 hình; danh mục bảng có 27 bảng. Cả ba là trường Word có liên kết và số trang, đã cập nhật ba lượt đến khi phân trang ổn định. Tất cả 106 dẫn trang đã được đối chiếu tự động với nội dung trang PDF tương ứng. Khi tự sửa tiếp trong Word, cập nhật toàn bộ trường để mục lục theo phân trang mới.

Không ghi đè các bản báo cáo trước, không sửa Chương 1–2. Hash của 24 tài liệu gốc/bản trước còn nguyên.

## 2. Nội dung biên soạn

Chương 3 giữ giải thích thuật toán, công cụ, tham số và minh họa thực tế của bảy bộ. Rút phần đọc byte/Unicode, quản lý kết nối/session và xử lý ngoại lệ không trực tiếp phục vụ bài toán. Giữ 31 trích đoạn mã tiêu biểu; đã đối chiếu từng đoạn với source hiện hành, không lấy mã giả thay mã thực. Cập nhật vị trí GLCM/Gabor, chuẩn hóa, ràng buộc mảng, hình cấu trúc vector và dung lượng.

Chương 4 không còn đoạn code hoặc phần diễn giải class/cấu trúc lập trình. Mục 4.2 giải thích riêng mười khối, mỗi khối có chức năng, đầu vào, cách xử lý, đầu ra và mối liên hệ; tách luồng chuẩn bị với luồng truy vấn. Sơ đồ mới thể hiện vector, CSDL, tham số μ/s, p95, q và trọng số. Các công thức khoảng cách và tổng hợp vẫn giữ nguyên.

Giữ ví dụ Q1 xuyên suốt và Q1–Q5 định tính sau khi đối chiếu lại thứ hạng/điểm. Bảng thời gian được thay bằng phép đo trên cấu trúc mới, không cộng thời gian các phạm vi khác nhau thành một thời gian HTTP. Toàn báo cáo có 23 Word Equation chỉnh sửa được; không có LBP, slot tương thích hoặc lịch sử di trú trong nội dung chính.

## 3. Trạng thái triển khai thật

Người dùng đã đồng ý chuyển project sang DB bản sao sau kiểm chứng. Việc chuyển đã thực hiện trong `.env`; khởi động tiến trình mới sẽ dùng:

|Thành phần|Trạng thái|
|---|---|
|DB hiện hành|`bird_cbir_clean_v3_7features`|
|Phiên bản|`v11-224-exif-7f`|
|Ảnh/bộ vector|1402 / 1402|
|Color|504: Global 0:288; Spatial 288:504|
|Texture|46: GLCM 0:10; Gabor 10:46|
|Shape|2987: Silhouette 0:64; Hu 64:71; HOG 71:2987|
|Tổng|3537 giá trị hữu hạn, không còn 28 vị trí LBP|
|Ảnh chuẩn hóa|224×224, thư mục PNG hiện có được giữ nguyên|
|Scaler/p95|Giữ nguyên `models/dataset_v2_224/`, không fit lại|
|DB gốc|`bird_cbir_clean_v2`, toàn bộ dữ liệu giữ nguyên|
|Gói khôi phục hiện hành|`data/snapshots/gallery_v11_7features.jsonl.gz`|

Các chỉ số lát ở bảng theo Python, đầu cuối không bao gồm `end`. PostgreSQL dùng mảng bắt đầu từ 1.

Các module trích xuất, ghép vector, chuẩn hóa, khoảng cách, cấu hình, rebuild, append, restore, CLI, hiển thị và kiểm thử đã được cập nhật đồng bộ. Runtime không còn toán tử, lựa chọn hay trọng số LBP. Các fixture và hồ sơ lịch sử vẫn được bảo toàn làm dữ liệu đối chứng, không được dùng trực tiếp như vector runtime mới.

Các trọng số không đổi: Global/Spatial 0.90/0.10; GLCM/Gabor 0.20/0.80; Silhouette/Hu/HOG 0.72/0.10/0.18; nhóm Color/Texture/Shape 0.40/0.30/0.30. Không thay công thức hay tham số trích xuất của bảy bộ. Chỉ thay cấu trúc kết cấu và phiên bản; không chạy lại YOLO toàn dataset.

## 4. Sao lưu và chuyển đổi

`backup/original_database.dump` là bản sao lưu PostgreSQL định dạng custom trước di trú. `backup/source_and_parameters_before.zip` chứa source, tests, cấu hình và scaler/p95 trước sửa; `backup/documentation_before.zip` giữ tài liệu dự án trước cập nhật. `.gitignore` đã loại thư mục backup khỏi version control. **Archive source chứa `.env` có thông tin đăng nhập; không chia sẻ công khai hoặc gửi kèm báo cáo.**

Quy trình đã thực hiện: đọc và kiểm phiên bản/kích thước; sao lưu; tạo DB riêng mới; khôi phục dump vào DB mới; xác nhận bản sao bằng fingerprint; trong một giao dịch trên bản sao, giữ `texture_vector[29:74]` và gắn phiên bản mới. Hai vector màu/hình dạng không bị cập nhật. Thêm ba CHECK bảo đảm mảng một chiều và đúng số phần tử. Không UPDATE hoặc DELETE trên DB gốc.

Chỉ DB bản sao được VACUUM FULL/ANALYZE để đo trạng thái vật lý gọn sau chuyển đổi. Số đo trực tiếp: bảng images 565248 byte, image_features 12926976 byte, toàn DB 21960383 byte tại lần đo. Đây không phải chênh lệch do trừ thủ công; không quy toàn bộ khác biệt vật lý cho việc bỏ LBP vì khôi phục/đóng gói lại cũng ảnh hưởng trang lưu trữ. Lý thuyết phần giá trị REAL: 3537×4=14148 byte/ảnh; 1402 ảnh là 19835496 byte, chưa gồm metadata, array header, chỉ mục, nén hoặc PNG.

## 5. Kiểm chứng

- Toàn bộ 1402 vector mới đúng 504/46/2987, hữu hạn, đúng phiên bản. GLCM/Gabor giữ chính xác từng giá trị float32 của đoạn tương ứng trước đổi; màu/hình dạng giữ nguyên.
- Scaler nhận đúng 10/36/7 chiều. Hash cả ba scaler và distance_stats không đổi. Không gọi fit lại; 20000 cặp ảnh cho ba khoảng cách nhóm bằng trước chuyển đổi, sai khác lớn nhất 0. Vì các giá trị và hàm đo được giữ, phân bố khoảng cách dùng p95 không thay đổi do chuyển cấu trúc.
- Top-5 và cả bốn điểm của Q1–Q6 bằng chính xác trước/sau. Q6 vẫn chỉ là kiểm tra trùng vector, không đưa vào năm ví dụ chất lượng truy xuất.
- 16 ảnh fixture được trích và chuẩn hóa lại, đối chiếu tất cả bảy bộ với golden values. Ba PNG lấy trực tiếp theo ID 1, 478, 1192 của DB mới được trích lại và so toàn vector: sai số lớn nhất 0.
- 84 kiểm thử đạt, 0 lỗi. Hai cảnh báo deprecation từ thư viện test không ảnh hưởng kết quả; chưa cập nhật phụ thuộc ngoài phạm vi nhiệm vụ.
- Gói snapshot mới đã kiểm tra đủ số hàng, phiên bản, kích thước, giá trị hữu hạn, hash ảnh và hash artifact bằng chính trình đọc restore hiện hành. Việc khôi phục snapshot vào một DB trống thứ ba chưa được chạy riêng; DB bản sao đã được khôi phục thực tế từ pg_dump trước khi chuyển đổi.
- `python -m app check --full` trả 1402 ảnh, 1402 bộ, 3537 chiều, không thiếu artifact và không có ID không tương thích.
- Word/PDF được kiểm tra công thức, mã, bảng, các dẫn trang; không có chữ tràn lề hoặc ký tự lỗi. Mã trích dẫn của nội dung chính khớp source; bản gốc không thay đổi.

Các kiểm tra này chứng minh tính nhất quán kỹ thuật và bảo toàn phép tính, không phải phép đánh giá mức giống ngoại hình hoặc độ chính xác tìm kiếm. Không tạo relevance, nhãn loài hoặc số đo mAP/nDCG mới.

## 6. Sử dụng và khôi phục

Khởi động lại server để tiến trình nạp `.env` và source mới; không tiếp tục dùng một tiến trình đã giữ cấu hình v10 trong bộ nhớ. Trong đúng thư mục CLEAN và môi trường đã cài phụ thuộc:

```powershell
python -m app check --full
python -m app serve --port 8001
```

Không dùng `index --mode rebuild` chỉ để chuyển layout hoặc chỉ để bổ sung ảnh: việc đó fit lại thống kê. Luồng append hiện hành dùng lại artifact. Snapshot mới dùng cho `restore` vào DB trống; các snapshot phiên bản trước sẽ bị từ chối nếu nạp trực tiếp bằng mã hiện hành.

Để quay về phiên bản cũ: dừng tiến trình project, giữ thêm bản sao trạng thái hiện tại, khôi phục **đồng bộ** các tệp app, `.env`, `.env.example` và tham số từ archive trước sửa. `.env` gốc trỏ tới DB `bird_cbir_clean_v2` còn nguyên. Không chỉ đổi tên DB trong `.env` của source mới, vì hai layout không tương thích. Các hàm trích xuất/phép đo cũ và cấu hình cũ phải đi cùng DB cũ. Không cần xóa DB mới.

Nếu phải khôi phục dump, dùng `pg_restore` vào một DB mới, rỗng và đặt tên rõ ràng; không dùng tùy chọn xóa đối tượng trên DB gốc. Ghi chép khôi phục và kiểm tra đầy đủ trước khi đổi cấu hình. Không có thao tác khôi phục phá hủy nào được thực hiện trong lượt này.

## 7. Giới hạn còn lại

Chưa có tập relevance thị giác độc lập để kết luận chất lượng tổng quát; trọng số được giữ theo yêu cầu, không phải kết quả tối ưu mới. Tách nền sai, tư thế chéo hoặc bố trí nhiều mảng màu vẫn có thể làm thứ hạng chưa phù hợp. Chưa đo tải đồng thời hoặc thời gian HTTP toàn pipeline sau chuyển đổi; bảng mới chỉ đo từng phạm vi xác định trên Q1, mười lần, không báo percentile/SLA. Không thay đổi các hồ sơ đánh giá cũ ở TEST CSDL để giả vờ chúng đã chạy trên phiên bản mới.

Các công cụ trong `tools/` tái lập bước biên soạn/xuất/kiểm tra; `prepare_migration.py` là bước chụp baseline **trước** sửa, không chạy lại nó trên project đã chuyển phiên bản. Không tự động chạy lại di trú hoặc khôi phục chỉ để cập nhật mục lục Word.
