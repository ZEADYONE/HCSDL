# Tổng hợp chỉnh lý Chương 3–4

## 1. Tệp nên gửi

[Word đã chỉnh lý](BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY.docx) và [PDF đã chỉnh lý](BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY.pdf).

File Word không có hậu tố đang bị khóa khi xuất; không đóng hoặc ghi đè phiên Word của người dùng. Bản mới được dựng từ Markdown, sau đó cập nhật trường mục lục và xuất PDF bằng Microsoft Word. Bản cũ trước sửa đã được sao lưu trong `_backup_truoc_sua/`.

## 2. Thay đổi theo nội dung yêu cầu

|Phạm vi|Nội dung đã chỉnh|
|---|---|
|3.1|Thống nhất bộ dữ liệu 32 loài; phân biệt 1383 bản ghi của bộ dữ liệu với 19 bản ghi nhập nhầm còn trong 1402 bản ghi tại thời điểm đo. Không khẳng định đã đồng bộ xóa.|
|3.3–3.5|Giữ công thức và tham số khoa học; bỏ mã và diễn giải Python chi tiết. Sửa Spatial thành ba dải dọc trái–giữa–phải theo trục x. Nêu scaler được xác định trên 1402 bản ghi tại thời điểm lập chỉ mục.|
|3.6|Giữ ba nhóm minh họa: DDL hai bảng, truy vấn ORM đọc ứng viên và SQL kiểm tra. Bỏ mô tả chữ ký hàm không cần thiết; giải thích trường tên loài cùng sai sót nhập liệu.|
|4.2, 4.4–4.5|Nêu K mặc định 5 và tùy chọn 5/10/20; sửa giới hạn tải ảnh, định dạng và phân biệt mã lỗi web/API. Diễn giải S là điểm xếp hạng, không phải xác suất cùng loài.|
|4.6|Giữ các công thức và toàn bộ ví dụ khoảng cách/Top-5 Q1; ghi đúng tệp trích từ Word không phải nguồn gốc ảnh.|
|4.7.2–4.7.4|Giữ 1383 truy vấn của 32 loài, gallery 1402 bản ghi và mẫu số ngẫu nhiên 1401. Xóa hai hàng bổ sung ngoài phạm vi 32 loài. Không đổi các số liệu còn lại.|
|4.7.5–4.7.8|Giữ ca Q2–Q5 và phân tích chưa tốt; Q1 chỉ nhận xét 4/5 kết quả mang nhãn Cardinalis cardinalis. Nêu nút thắt đọc/dựng vector và vòng lặp xếp hạng; gom giới hạn đánh giá, thêm thiếu truy vấn ngoài 32 loài có định danh chắc chắn.|
|4.8–4.9|Giữ hình web thật và demo; chú thích thống kê trang chủ thuộc DB trước đồng bộ xóa. Kết luận không trộn kết quả ngoài phạm vi 32 loài.|
|Phụ lục A|Thay 23 đoạn Python bằng một bảng công thức–mã nguồn; kiểm tra tĩnh sự tồn tại của file/hàm, phân biệt hàm ứng dụng với chương trình đánh giá.|
|Phụ lục B, D|Giữ bảng GLCM/Hu và SQL/vector mẫu; dẫn CSV cho Gabor/Silhouette và 30 dòng kiểm chứng. Đánh lại số bảng và tham chiếu.|
|Phụ lục C, E|Giữ nguyên số đo thời gian; Phụ lục E có đúng 32 loài và giữ nguyên từng số của các loài này.|

Đã bỏ lời văn dạng nhật ký và các dẫn tới đoạn mã phụ lục không còn tồn tại. Bản phụ lục riêng khớp hoàn toàn phần phụ lục trong Markdown chính.

## 3. Số trang và kiểm tra

- Trước: 96 trang; sau: 76 trang. Giảm 20 trang, khoảng 20,8%; chưa đạt mục tiêu giảm khoảng một phần ba.
- Giữ 26 công thức nguyên văn, 21 hình; còn 46 bảng và 7 khối lệnh. Chương 3 chỉ còn một trích đoạn Python ORM cùng DDL/SQL kiểm tra; Phụ lục A không còn khối Python.
- Times New Roman 13, thân bài căn đều, khổ A4; công thức Word chỉnh sửa được. Đã cập nhật mục lục, danh mục hình/bảng và xác nhận mọi tham chiếu số trang.
- Kiểm tra PDF không phát hiện chữ tràn ngoài lề hoặc ký tự thay thế. Tám ảnh chụp web gốc vẫn được nhúng nguyên tệp.
- 204 tệp ứng dụng/cấu hình/tham số/hồ sơ số liệu được đối chiếu hash và giữ nguyên. Toàn bộ công thức và số liệu ở các bảng giữ lại được đối chiếu bản sao lưu; những ô sửa nhãn/kiểu dữ liệu được kiểm tra theo nội dung chỉnh lý, không dùng để tính lại metric.
- Không chạy đánh giá, không thay DB, không đồng bộ xóa ảnh/vector, không đổi trọng số, scaler hoặc p95. Hồ sơ kiểm tra mới: `_kiem_tra_sau_sua/final_validation.json`.

Các script xuất và kiểm tra được điều chỉnh để ghi hồ sơ mới ra `_kiem_tra_sau_sua/`, không ghi đè bằng chứng cũ. Assert số đếm ở script xuất được giữ và sử dụng `evidence/composition.json` đã cập nhật. Kiểm tra nguồn cũ và các phép đo lịch sử không bị chạy lại.

## 4. Nội dung còn cần người biên soạn bổ sung

Tại mục 4.6.1 còn một vị trí:

`[[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]]`

Mục 4.7.5 dẫn về vị trí này. Không tự gán tên loài, URL hoặc giấy phép. Nội dung nhắc lại cũng có ở ghi chú `BAN_GIAO_KHAC_PHUC.md`; cần cập nhật đồng bộ khi có nguồn thật.

Chương 1–2 còn ghi “khoảng 200 loài, 1400 ảnh”, lệch với 32 loài. Hai chương đó không được sửa trong công việc này; cần xử lý riêng khi ghép báo cáo đầy đủ.

## 5. Tệp dữ liệu lịch sử còn chứa mã thư mục bị loại

Các CSV/JSON sau vẫn chứa chuỗi `0872`, được giữ nguyên theo yêu cầu:

- `danh_gia/evaluation.json`
- `danh_gia/leave_one_out_per_query.csv`
- `danh_gia/leave_one_out_theo_nhom.csv`
- `evidence/database_readonly.json`
- `evidence/pdf_layout_review.json`
- `evidence/web/capture_manifest.json`

Đây là hồ sơ gốc của trạng thái đo cũ, không phải khẳng định có một loài thứ 33. Chưa tự sửa, lọc hoặc xóa các tệp này; người dùng quyết định có gửi kèm hay không. Tệp báo cáo và phụ lục đã chỉnh lý không còn các chuỗi bị cấm. Bản sao lưu và Word/PDF cũ được giữ để đối chiếu, không phải bản mới để nộp.
