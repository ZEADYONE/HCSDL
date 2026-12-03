# Bộ báo cáo Chương 3–4 — BIRD_CBIR_CLEAN

Ngày khảo sát: 03/12/2026. Profile: **v10-224-exif**, canvas **224×224**, gallery **1402 ảnh/vector**.

## Nên mở theo thứ tự

1. [BAO_CAO_CHUONG_3_4.docx](BAO_CAO_CHUONG_3_4.docx): bản Word, Times New Roman, 26 Equation OMML chỉnh sửa được, 21 bảng và 12 hình/sơ đồ trong nội dung.
2. [BAO_CAO_CHUONG_3_4.md](BAO_CAO_CHUONG_3_4.md): cùng nội dung, dễ đọc và tìm kiếm công thức/code.
3. [MAPPING_REPORT_CODE.md](MAPPING_REPORT_CODE.md): mapping **59 Equation gốc** và **26 công thức triển khai**, gồm file/hàm/dòng, biến, nguồn và ngoại lệ.
4. [AUDIT_FINDINGS.md](AUDIT_FINDINGS.md): các nội dung cần cập nhật, giới hạn và điểm chưa xác minh.

## Dữ liệu minh họa thực tế

- [QUERY_TRACE.json](QUERY_TRACE.json): truy vết tiền xử lý, descriptor, scaler, p95, điểm Top-5.
- [QUERY_FEATURES.csv](QUERY_FEATURES.csv): **3537 dòng** giá trị đặc trưng, chỉ số/ý nghĩa/raw/giá trị dùng so sánh.
- [TOP5_DISTANCE_BREAKDOWN.csv](TOP5_DISTANCE_BREAKDOWN.csv): phân tích khoảng cách và đóng góp vào điểm của 5 kết quả.
- [figures/top5_actual.png](figures/top5_actual.png): query và Top-5 thực tế. `figures/` còn có sơ đồ hệ thống, ERD và ảnh trung gian.
- `evidence/query_arrays.npz`, `gallery_vectors.npz`: bản chụp mảng để tính lại mà không chạy YOLO.

## Kiểm chứng và giới hạn

82 test đạt. Top-5 pipeline, API và phép tính độc lập trên toàn gallery khớp nhau; 3 PNG trích lại khớp chính xác vector DB. `evidence/acceptance.json` và `final_protection.json` là kết quả nghiệm thu/hashes. **DB, .env, mã nghiệp vụ, model, scaler/p95, PNG gallery và Word gốc không thay đổi.**

Đây là báo cáo triển khai và kiểm chứng kỹ thuật; chưa có metric relevance thị giác độc lập cho profile mới. Kết quả thí nghiệm cũ được ghi rõ là lịch sử, không nhận thành metric hiện tại. File Word đã kiểm cấu trúc ZIP/XML/Equation, nhưng lần tự động hóa Microsoft Word để duyệt trang in không hoàn tất; nên rà bố cục trước khi nộp. Không có PDF đã được duyệt để khẳng định bố cục.

## Script tái lập

`tools/collect_evidence.py`: đọc DB, chạy query và chụp dữ liệu; không fit hoặc ghi DB. `verify_runtime.py`: roundtrip PNG/vector và API chỉ đọc, preview trong báo cáo. `render_figures.py`: dựng hình từ dữ liệu đã chụp. `build_report.py`: sinh Markdown/mapping từ evidence. `export_word.py`: xuất DOCX với OMML. `validate_artifacts.py`: kiểm output và bất biến production.

Các phụ thuộc xuất Word được cài riêng tại `tools/vendor`, không thay môi trường Python production. Không cần chạy lại các script để đọc báo cáo. Dữ liệu cấu hình nhạy cảm không được xuất; chỉ lưu hash của `.env`.
