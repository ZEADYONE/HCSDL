# DANH SÁCH ĐIỀU CHỈNH CHƯƠNG 3–4

## Nội dung biên soạn lại

- Viết lại toàn bộ lập luận theo văn phong tiểu luận; mở đầu bằng mục tiêu biểu diễn nội dung ảnh, không mở bằng môi trường hoặc audit.
- Tổ chức Chương 3–4 đúng phân cấp yêu cầu. Bảy đặc trưng đều có các phần a–f: mục đích, đầu vào/tham số, phép tính, kết quả, đánh đổi, đầu ra/liên hệ Chương 2.
- Việt hóa thuật ngữ; bỏ nhãn [Mã nguồn]/[Lý thuyết] lặp lại và cách viết mệnh lệnh. Giữ tên chuẩn của thuật toán và công cụ.
- Giữ công thức, tham số và số liệu thật; giải thích đầu vào, nguồn đại lượng, miền giá trị, ý nghĩa đầu ra. Phương án thay thế chỉ được phân tích lý thuyết, không giả làm kết quả tối ưu.

## Bổ sung

- Tính lại 3537 đóng góp từ Q1 và ảnh 478, không chỉ lấy khoảng cách đã có. Trình bày đủ 10 thành phần GLCM và 7 thành phần Hu, hiệu/bình phương hiệu, tổng và căn; thêm thành phần đại diện của năm bộ còn lại.
- Thay số xuyên suốt từ khoảng cách riêng → nhóm → p95 → W(q) → D → S. Giải thích lợi thế hạng 1 so với hạng 2 bằng đóng góp từng nhóm.
- Vẽ lại sáu sơ đồ chức năng/ERD có nền trắng, chữ đen, nhãn tiếng Việt; không đặt tên tệp Python làm tên khối. Chỉnh hình đặc trưng theo phong cách học thuật.
- Thêm bốn truy vấn minh họa ngoài Q1: xanh, nhiều mảng màu, sọc, cổ/chân dài; giữ cả trường hợp chưa tốt. Truy vấn Q6 tự khớp được tách sang phụ lục, không dùng như ảnh mới để tạo ấn tượng chất lượng.
- Đánh giá tách biệt chức năng, chất lượng định tính và hiệu năng; không tạo Precision/Recall/mAP/nDCG mới thiếu người chấm độc lập.

## Chuyển khỏi thân báo cáo

Đường dẫn máy, môi trường Python, lỗi cài đặt, chi tiết route/HTTP, hàm/dòng code, hash/fingerprint/checkpoint, tác dụng phụ thư viện, cảnh báo dependency và quy trình bảo vệ nằm trong PHU_LUC_KY_THUAT.md hoặc bộ mapping/audit gốc. Các giới hạn ảnh hưởng nội dung, nhất quán dữ liệu và đánh giá vẫn được giữ ngắn gọn trong thân bài.

## Định dạng

A4; Times New Roman 13 pt; nội dung căn đều hai bên; đề mục đánh số, chữ đen và đậm; bảng có viền đơn giản, không tô; chú thích đánh số theo chương; công thức OMML 13 pt chỉnh sửa được. Công thức dùng font toán Cambria Math cho ký hiệu; các đoạn văn và bảng dùng Times New Roman. Kiểm tra kết xuất thực tế qua Microsoft Word/PDF và xem các trang công thức, bảng, hình, không chỉ đếm XML.

## Cần đồng bộ Chương 1–2, không tự sửa bản gốc

1. 384 × 384 là số cũ; chuẩn hóa chung hiện là 224 × 224. HOG vẫn dùng 160 × 160; Gabor/Silhouette dùng 128 × 128.
2. Tập nguồn có 1407 tệp, 1402 ảnh/vector hợp lệ, 5 ảnh lỗi phát hiện; không kế thừa con số 200 loài chưa xác minh. Có 33 giá trị metadata không đồng nghĩa với 33 loài đã xác minh.
3. Bảy bộ tham gia xếp hạng có 3537D; cấu trúc lưu trữ 3565D còn 28 vị trí LBP trọng số 0, không gọi là tám bộ đang xếp hạng.
4. a=0.10, b=0.50 là hằng của histogram, khác trọng số kết hợp. GLCM ghi rõ epsilon của entropy và quy tắc correlation suy biến; Gabor là trị tuyệt đối đáp ứng thực, xử lý biên phản xạ; HOG gán hướng trực tiếp/chia 256/epsilon=10⁻⁵/giới hạn 0.2; Hu phân biệt ba tầng φ/ℓ/z.
5. Scaler/p95 của tập 1402 ảnh production không phải đánh giá holdout. Các chỉ số bộ dữ liệu/cấu hình cũ là lịch sử, không gắn sang cấu hình mới.

Tất cả dữ liệu minh chứng cũ và mã nghiệp vụ được giữ nguyên. Bản tiểu luận được xuất thành tệp mới, không ghi đè báo cáo trước.
