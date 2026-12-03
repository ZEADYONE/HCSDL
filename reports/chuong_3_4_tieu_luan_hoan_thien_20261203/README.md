# Báo cáo Chương 3 và 4 bản hoàn thiện triển khai

Bản mới bám theo **BIRD_CBIR_CLEAN**, ảnh chuẩn hóa 224 × 224 và cấu hình đã được đối chiếu trong các báo cáo trước. Chương 3 chuyển trọng tâm từ diễn giải lại lý thuyết sang thuật toán, hàm, thư viện, đầu vào/đầu ra và cách lưu dữ liệu thực tế. Chương 4 giữ các minh chứng và bổ sung ánh xạ hàm thực hiện.

## Tệp bàn giao

- [Báo cáo Word hoàn thiện](BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.docx).
- [PDF xuất từ Microsoft Word](BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.pdf).
- [Nội dung nguồn Markdown](BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.md).
- [Danh sách chỉnh sửa và điểm chưa xác minh](DANH_SACH_CHINH_SUA_VA_DIEM_CHUA_XAC_MINH.md).

Văn bản, bảng và đoạn mã dùng Times New Roman 13 pt; nội dung căn đều hai lề, A4, nền trắng, chữ đen. Các Equation dùng OMML chỉnh sửa được với font toán Cambria Math 13 pt.

## Nội dung chính

Bảy phần đặc trưng theo cấu trúc a–e; 49 trích đoạn gồm 288 dòng mã thật; bảng ánh xạ dictionary moments và đối số HOG; fit/transform/lưu/nạp scaler; kết nối, tạo bảng, thêm ảnh/vector, kiểm tra hợp lệ, giao dịch và đọc vector; các hàm khoảng cách, p95, trọng số và Top-5.

Sáu sơ đồ chức năng/ERD, 18 hình, các giá trị Q1, bảng GLCM/Hu, phép thay số, phân tích thứ hạng và năm truy vấn được giữ. Một dẫn chiếu HOG ở Chương 4 được cập nhật để trỏ đúng về Chương 2. Những công thức lý thuyết không còn lặp lại trong mục 3.4 được thay bằng dẫn chiếu và cách triển khai, không để số hiệu trống.

## Minh chứng đối chiếu

- [Danh mục trích đoạn mã](evidence/used_source_excerpts.json): module, hàm, dòng và nội dung gốc.
- [Ánh xạ thay đổi đánh số](evidence/revision_state.json).
- [Kiểm tra cuối](evidence/final_validation.json).
- [Kiểm tra PDF](evidence/pdf_layout_review.json); ảnh trang tại `evidence/layout_review/`.
- [Bản tiểu luận trước](../chuong_3_4_tieu_luan_20261203/README.md) và [bộ mapping/minh chứng gốc](../chuong_3_4_20261203/README.md) được giữ nguyên.

Không thay đổi mã nghiệp vụ, Chương 1–2, .env, trọng số, scaler, p95 hoặc dữ liệu PostgreSQL. Các lời gọi ghi dữ liệu trong tài liệu chỉ là trích đoạn giải thích, không được thực thi trong lượt biên soạn.
