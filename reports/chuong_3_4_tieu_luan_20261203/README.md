# Báo cáo Chương 3–4 — bản tiểu luận

Bản biên soạn ngày 03/12/2026, bám theo hệ thống **BIRD_CBIR_CLEAN**, ảnh chuẩn hóa **224 × 224**, 1402 ảnh/vector và bảy bộ đặc trưng đang tham gia xếp hạng.

## Tài liệu bàn giao

1. [Bản Word chính thức](BAO_CAO_CHUONG_3_4_TIEU_LUAN.docx): văn bản, bảng và đề mục Times New Roman 13 pt; nội dung căn đều hai lề, khổ A4. Công thức là Equation/OMML chỉnh sửa được, dùng Cambria Math 13 pt cho ký hiệu toán.
2. [Bản PDF xem trước](BAO_CAO_CHUONG_3_4_TIEU_LUAN.pdf): kết xuất thực tế bằng Microsoft Word, dùng để kiểm tra bố cục trước khi ghép vào báo cáo chung.
3. [Nội dung Markdown](BAO_CAO_CHUONG_3_4_TIEU_LUAN.md): nguồn nội dung Chương 3–4.
4. [Phụ lục kỹ thuật](PHU_LUC_KY_THUAT.md): mapping, dữ liệu chi tiết, môi trường, giới hạn triển khai và minh chứng gốc.
5. [Danh sách điều chỉnh](DANH_SACH_DIEU_CHINH.md): những phần đã viết lại/bổ sung/chuyển và những điểm cần đồng bộ với Chương 1–2.

## Điểm chính

- 47 công thức Equation, 25 bảng số liệu và 18 hình, trong đó có sáu sơ đồ chức năng/ERD vẽ lại.
- Bảy đặc trưng đều trình bày theo mục đích → đầu vào/tham số → phép tính → kết quả → đánh đổi → đầu ra.
- Đối chiếu đầy đủ 10 thành phần GLCM và 7 Hu của Q1 với ảnh 478; thay số qua khoảng cách nhóm, p95, trọng số và điểm Top-5.
- Năm truy vấn Q1–Q5 minh họa định tính; giữ cả trường hợp chưa tốt. Q6 tự khớp được tách sang phụ lục, không dùng làm bằng chứng chất lượng ảnh mới.
- Không tạo nhãn relevance hoặc chỉ số chất lượng mới từ những ví dụ chưa được người chấm độc lập đánh giá.
- Không sửa Chương 1–2, mã nghiệp vụ, .env, trọng số, scaler, p95, cơ sở dữ liệu hoặc các báo cáo trước.

## Minh chứng mới và kiểm tra

[Đối chiếu 3537 thành phần](evidence/DOI_CHIEU_VECTOR_ID478.csv), [kết quả truy vấn](evidence/KET_QUA_TRUY_VAN_MINH_HOA.csv), [dữ liệu truy vấn đầy đủ](evidence/additional_queries.json), [kiểm tra kết xuất PDF](evidence/pdf_layout_review.json), [kiểm tra cuối](evidence/final_validation.json).

Các trang PDF được xuất thành ảnh ở `evidence/layout_review/`; các sơ đồ và ảnh minh họa nằm tại `figures/`. Công cụ tạo báo cáo nằm tại `tools/`, tách khỏi mã nghiệp vụ.

Khi ghép với Chương 1–2, cần cập nhật số trang/mục lục chung và đồng bộ những thông số cũ theo danh sách điều chỉnh. Chưa có thay đổi trực tiếp nào vào tài liệu gốc.
