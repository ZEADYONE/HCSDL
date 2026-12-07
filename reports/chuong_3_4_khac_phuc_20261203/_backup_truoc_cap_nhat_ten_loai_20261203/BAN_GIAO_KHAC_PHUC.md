# Ghi chú chỉnh lý Chương 3–4

Báo cáo trình bày bộ dữ liệu gồm 32 loài. Tại thời điểm đo, CSDL có 1402 bản ghi, gồm 1383 bản ghi thuộc 32 loài và 19 bản ghi nhập nhầm thư mục. Ảnh nhập nhầm đã được loại khỏi nguồn nhưng bản ghi và vector chưa đồng bộ xóa. Tất cả số liệu, scaler/p95, dung lượng, thời gian và hình giao diện vẫn phản ánh trạng thái đó; không chạy lại đánh giá và không thay số liệu.

Phân tích chính giữ 1383 truy vấn; tập ứng viên vẫn có 1402 bản ghi. Mốc ngẫu nhiên dùng mẫu số 1401. Báo cáo bỏ các hàng kết quả bổ sung không thuộc phạm vi 32 loài và giữ nguyên các số còn lại.

Chương 3 chỉ giữ DDL, truy vấn ORM đọc ứng viên và SQL kiểm tra. Phụ lục A thay mã chi tiết bằng bảng công thức–mã nguồn; Phụ lục B giữ GLCM/Hu, dẫn CSV cho vector còn lại; Phụ lục D dẫn CSV kiểm chứng, giữ SQL và vector mẫu. Các công thức, hình, ví dụ Q1, các ca Q2–Q5 và số đo thời gian được giữ.

Ảnh truy vấn và kết quả trong Word là ảnh chụp giao diện web thực tế đã có; không dựng lại thẻ ảnh hoặc thay điểm. Vị trí trích tệp Q1 trong hồ sơ không chứng minh nguồn gốc ảnh. [[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]].

Không sửa app/, CSDL, .env, scaler/p95 hoặc số liệu trong danh_gia/ và evidence/. Chỉ evidence/composition.json được cập nhật để dựng Word; hồ sơ kiểm tra mới nằm riêng trong _kiem_tra_sau_sua/. Các bản trước chỉnh lý được lưu trong _backup_truoc_sua/.

Chương 1–2 không được chỉnh sửa. Cụm “khoảng 200 loài, 1400 ảnh” ở hai chương đó lệch với phạm vi 32 loài; cần người biên soạn xử lý riêng trước khi ghép bản toàn văn.
