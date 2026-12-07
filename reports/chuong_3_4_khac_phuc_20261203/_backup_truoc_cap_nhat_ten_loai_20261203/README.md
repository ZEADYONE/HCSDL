# Báo cáo Chương 3–4 đã chỉnh lý

Bản mới để đọc/gửi kiểm tra:

- [Word đã chỉnh lý](BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY.docx)
- [PDF đã chỉnh lý](BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY.pdf)
- [Tóm tắt thay đổi và các lưu ý trước khi nộp](TOM_TAT_CHINH_LY.md)

Nguồn nội dung vẫn là `BAO_CAO_CHUONG_3_4_KHAC_PHUC.md`; phụ lục đồng bộ ở `PHU_LUC_A_E.md`. Bản Word cũ đang bị khóa khi xuất, nên đầu ra mới dùng hậu tố `_DA_CHINH_LY`; không nhầm bản Word/PDF không có hậu tố với bản mới.

Chỉ chỉnh Chương 3–4 và phụ lục. Không sửa ứng dụng, DB, tham số hay Chương 1–2; không chạy lại đánh giá. Ảnh chụp web và mọi phép đo được giữ từ trạng thái CSDL trước đồng bộ xóa các bản ghi nhập nhầm. Mục lục, danh mục hình/bảng được cập nhật cho bản mới.

Bản trước sửa nằm trong `_backup_truoc_sua/`. Hồ sơ kiểm tra mới ở `_kiem_tra_sau_sua/`, tách khỏi hồ sơ số liệu cũ. Các tệp trong `danh_gia/` và `evidence/` không bị chỉnh sửa, ngoại trừ số đếm dựng tài liệu trong `evidence/composition.json`.

Dựng lại bằng môi trường có thư viện làm báo cáo:

```powershell
python reports/chuong_3_4_khac_phuc_20261203/tools/export_revision.py --output-base BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY
powershell.exe -NoProfile -ExecutionPolicy Bypass -File reports/chuong_3_4_khac_phuc_20261203/tools/render_revision.ps1 -OutputBase BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY
python reports/chuong_3_4_khac_phuc_20261203/tools/inspect_revision.py --output-base BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY
python reports/chuong_3_4_khac_phuc_20261203/tools/validate_revision.py --output-base BAO_CAO_CHUONG_3_4_KHAC_PHUC_DA_CHINH_LY
```

Không cần chạy công cụ đánh giá hoặc chụp lại web để dựng bản chỉnh lý này. Không gửi cả thư mục tiện ích trình duyệt hoặc bản sao lưu DB khi chỉ cần kiểm tra nội dung báo cáo.
