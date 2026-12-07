# Bàn giao khắc phục Chương 3–4

Phạm vi: áp dụng `KHAC_PHUC_CHUONG_3_4.md` cho Chương 3–4 và phụ lục, theo yêu cầu bỏ qua Chương 1–2. Không ghép, biên soạn hay sửa nội dung hai chương đó. Xuất bản mới trong thư mục này, giữ bản FINAL trước đây.

## Nội dung hoàn tất

- Giữ 16 trích đoạn Python cốt lõi ở Chương 3; chuyển 15 đoạn và giải thích lập trình tương ứng sang Phụ lục A. Mã tính khoảng cách/xếp hạng nằm ở phụ lục, không đưa lại vào nội dung chính Chương 4.
- Bổ sung DDL sinh từ ORM, đối chiếu schema-only dump thật; thêm bảng chức năng quản trị và kết quả truy vấn SQL chỉ đọc. Không thử DELETE trên DB đang dùng.
- Bổ sung sơ đồ kiến trúc phần mềm, trách nhiệm các thành phần và cách chọn lật ngang truy vấn.
- Bổ sung đủ bảy khoảng cách và ba khoảng cách nhóm của Top-5 Q1. Tách bảng theo bộ/nhóm để đọc được trên khổ A4, không ép 13 cột nhỏ.
- Đánh giá lại từ vector lưu trữ; bổ sung LOO, bảy tổ hợp nhóm, bảy bộ riêng lẻ và kết quả từng nhãn. Không dùng số liệu đề xuất trong tệp góp ý như kết quả thực đo chưa kiểm tra.
- Đo trực tiếp mười HTTP POST /search; thêm CPU/RAM và phạm vi đo. Không suy YOLO bằng tổng trừ các số đo độc lập.
- Thêm demo web/API, phụ lục A–E trong chính Word; cập nhật mục lục, danh mục hình và bảng bằng trường Word.

## Ảnh truy vấn và kết quả: lấy từ web thật

Web ở cổng 8001 đã có một phiên v10; không dừng hoặc đổi phiên của người dùng. Phiên phục vụ minh chứng riêng được mở bằng source BIRD_CBIR_CLEAN hiện hành trên `http://127.0.0.1:8011`, trả version v11-224-exif-7f và dùng DB 1402 ảnh đúng cấu hình.

Q1–Q5 được chọn bằng input tệp và gửi trên giao diện. Các PNG `web_results_Q*.png` là bản chụp toàn trang thật. Các PNG `web_results_content_Q*.png` là ảnh chụp trực tiếp một vùng liên tục gồm ảnh truy vấn, mặt nạ và năm thẻ kết quả trên cùng trang, được dùng trong Word để nội dung dễ đọc hơn. Không ghép các thẻ, dựng lại HTML, đổi CSS, chỉnh ảnh hoặc sửa điểm số. Trang tải ảnh và Swagger cũng được chụp trên web thật. Header của giao diện hiện có một lỗi giãn/ngắt chữ ở tiêu đề; bản toàn trang vẫn giữ hiện trạng này, không chỉnh source ngoài phạm vi biên soạn.

`evidence/web/capture_manifest.json` ghi đầu vào, URL, thứ hạng, hash ảnh và các tệp ảnh trung gian lấy qua HTTP. `content_screenshots.json` ghi tọa độ vùng chụp và hash. Word nhúng nguyên tám ảnh chụp trình duyệt; các hình trích xuất HOG/GLCM/Gabor và sơ đồ vẫn là hình phân tích thuật toán từ dữ liệu trước.

Mỗi ca web được đối chiếu với phản hồi thật của API: cùng Top-5 và điểm làm tròn; các điểm đầy đủ cũng khớp dữ liệu minh chứng trước trong sai số dưới 10⁻¹². Không dùng dữ liệu Example Value của Swagger làm một kết quả thực nghiệm.

## Số liệu và cách diễn giải được sửa

CSDL có 33 nhóm metadata, gồm 32 nhãn có tên và mã 0872 (19 ảnh) chưa xác định. Tên thư mục trong đường dẫn khớp metadata. Không tự ánh xạ mã 0872 hoặc tự xác nhận 33 loài sinh học.

Đánh giá chính dùng 1383 truy vấn thuộc các nhãn có tên; gallery luôn giữ 1402 ảnh. Bảng bổ sung theo toàn bộ 33 nhóm dùng 1402 truy vấn. Loại chính ID trước Top-5; R_q là số ảnh cùng nhãn còn lại; chỉ truy vấn R_q>0 tính mAP. Tất cả truy vấn ở hai cohort đều hợp lệ. q=1 là điều kiện kiểm soát của thí nghiệm trên vector lưu sẵn, không phải đo lại chất lượng mặt nạ mọi ảnh nguồn. Hòa điểm theo ID để tái lập.

|Phạm vi|N|P@5|mAP@5|Hit@1|Hit@5|
|---|---:|---:|---:|---:|---:|
|32 nhãn có tên|1383|0.8000|0.7665|0.8807|0.9646|
|33 nhóm metadata|1402|0.7986|0.7646|0.8795|0.9636|

Mốc ngẫu nhiên P@5 lần lượt 0.03831 và 0.03797, tính theo phân bố số ảnh thực tế. Các kết quả theo 33 nhóm tái hiện số làm tròn trong tệp góp ý; cohort chính được tách để không coi mã chưa xác định là một loài đã biết.

Đây là đánh giá truy xuất cùng nhãn nguồn, không phải đánh giá tương đồng ngoại hình được gán nhãn thủ công. Scaler/p95 đã fit từ chính gallery; kết quả là đánh giá nội bộ, không phải test độc lập. Không tối ưu lại tham số hoặc chọn bộ đặc trưng mới bằng kết quả này. Dùng riêng một bộ cao hơn ngẫu nhiên không chứng minh nó đóng góp thêm trong tổ hợp; cũng không chứng minh các trọng số hiện tại tối ưu.

Tên Q2–Q5 trong tệp góp ý là nhận dạng bằng ngoại hình, chưa có nguồn định danh đủ kiểm chứng. Vì vậy không khẳng định chắc chắn bốn loài này vắng mặt trong DB, đặc biệt khi mã 0872 còn chưa ánh xạ. Giữ mô tả màu/hoa văn/hình thể, đồng thời giải thích cách hệ thống xử lý đầu vào ngoài tập loài. Q1 dùng tên tham chiếu Cardinal do tài liệu đầu vào cung cấp; kết quả 4/5 cùng nhãn được diễn giải theo điều kiện đó.

## Hiệu năng và prototype

HTTP POST /search thật, Q1, Top-5, không lật, máy chủ ấm: trung bình 5859.02 ms, min–max 4852.44–7817.67 ms, 10 lượt. Đo từ trước gửi yêu cầu đến nhận hết HTML; gồm xử lý, đọc DB và lưu PNG, chưa gồm tải tiếp ảnh/CSS hoặc browser paint. Không gọi đây là thông lượng hay phân vị thời gian đáp ứng.

Máy: Intel Core i5-1235U, 12 CPU logic, khoảng 16 GB RAM, Windows 11. `hardware.json` giữ số byte RAM và phiên bản môi trường. Các số đo từng khối của bản FINAL được giữ với phạm vi gốc; không cộng chúng để suy một lượt HTTP.

Prototype NumPy trên ma trận nạp sẵn cho trung bình 10.11 ms trong lượt đo mới. Kết quả độc lập khớp 30/30 dòng Q1–Q6, sai số điểm lớn nhất 3.33×10⁻¹⁶. Không lấy 26.02 ms hoặc tốc độ 19 lần từ tệp góp ý làm kết quả của lượt này. Prototype chỉ dùng đánh giá và chưa thay thế code truy vấn production.

## Dữ liệu kèm và tái lập

- `danh_gia/configurations.csv`: cả hai cohort cho 14 cấu hình.
- `leave_one_out_per_query.csv`, `leave_one_out_theo_nhom.csv`: kết quả từng truy vấn và nhóm.
- `Q1_top5_distances.csv`: số đầy đủ cho các bảng khoảng cách.
- `kiem_chung_Q1_Q6.csv`: đối chiếu độc lập 30 dòng.
- `Q1_VECTOR_VA_ANH_478.csv`: đủ 3537 thành phần, giữ nguyên dữ liệu đã kiểm chứng.
- `HTTP_QUERY_TIMINGS.csv`, `evidence/web/http_timings.json`: mười thời gian HTTP.
- `evidence/actual_schema.sql`, `orm_create.sql`, `database_readonly.json`: schema và kết quả SQL thật.
- `evidence/final_validation.json`: số trang, dẫn trang, ảnh nhúng, mã trích dẫn và hash đầu ra.

Chạy lại đánh giá: `python reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py`. Không cần chạy YOLO hoặc fit lại scaler cho đánh giá này. Các công cụ capture cần server ở cổng minh chứng và tiện ích trình duyệt cài riêng trong thư mục tools; không cài thêm phụ thuộc vào môi trường production.

## Giới hạn / việc không tự làm

Không sửa Chương 1–2, không đổi tên loài theo tra cứu suy đoán, không thêm 20–30 ảnh mạng hoặc tự gán điểm của ba thành viên, không tạo video demo giả. CLI được trình bày bằng lệnh sử dụng; minh chứng truy vấn mới trong lượt này lấy qua web/API, không dựng ảnh chụp terminal.

Không đổi source app, `.env`, trọng số, scaler/p95, vector hoặc metadata DB. Các kiểm tra DB đều chỉ đọc. App có tạo các PNG truy vấn theo hoạt động thông thường; những tệp này được giữ cho việc tái lập. Phiên web minh chứng riêng được dừng sau khi chụp; phiên 8001 có sẵn được giữ nguyên.

Trong lúc thực hiện, hash của tệp ngoài phạm vi `Downloads/btl-nhom-18 (1).docx` thay đổi. Công cụ của lượt này chỉ đọc hash tệp đó, không mở để sửa/lưu và không hoàn nguyên thay đổi từ bên ngoài. `observed_external_changes.json` ghi hai hash nếu còn khác; các bản báo cáo cũ trong project và source/config/artifact vẫn được kiểm tra riêng. Bản mới chỉ chứa Chương 3–4 và phụ lục.
