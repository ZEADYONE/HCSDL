# Báo cáo hệ CSDL lưu trữ và tìm kiếm ảnh chim

Bộ dữ liệu gồm 1402 ảnh thuộc 33 loài, trong đó Setophaga tigrina có 19 ảnh. Ảnh tiền xử lý có kích thước 224 × 224; mỗi ảnh có 3537 giá trị đặc trưng, chia thành màu sắc, kết cấu và hình dạng.

Báo cáo trình bày trích xuất, chuẩn hóa, quản trị dữ liệu, truy vấn Top-5, các ví dụ trung gian, đánh giá và demo. Phụ lục A đối chiếu công thức–mã nguồn; các phụ lục B–E cung cấp vector, thời gian, kiểm chứng và kết quả từng loài.

Đánh giá leave-one-out sử dụng 1402 truy vấn và loại chính ID truy vấn khỏi tập ứng viên. Kết quả tổng hợp: P@5=0.7986, mAP@5=0.7646, Hit@1=0.8795, Hit@5=0.9636. Liên quan theo nhãn loài là phép đo riêng, không đồng nhất với tương đồng ngoại hình. Số liệu CSV đã có được dùng để tổng hợp tài liệu; không chạy lại đánh giá hoặc thay tham số trong quá trình biên soạn.

Ảnh truy vấn và kết quả trong Word được chụp trực tiếp từ giao diện web của hệ thống. [[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]].

Phạm vi biên soạn gồm Chương 3–4 và phụ lục; Chương 1–2 không được chỉnh sửa. Mã ứng dụng, database và các tham số chuẩn hóa được giữ nguyên.
