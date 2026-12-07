# Báo cáo Chương 3–4

Bản hiện hành:

- [Word hoàn chỉnh](BAO_CAO_CHUONG_3_4_HOAN_CHINH.docx)
- [PDF hoàn chỉnh](BAO_CAO_CHUONG_3_4_HOAN_CHINH.pdf)

Nguồn nội dung ở BAO_CAO_CHUONG_3_4_KHAC_PHUC.md; phụ lục đồng bộ ở PHU_LUC_A_E.md. Bộ dữ liệu gồm 1402 ảnh thuộc 33 loài; các bảng đánh giá dùng toàn bộ 1402 truy vấn. Hai CSV trình bày số liệu nằm trong so_lieu_bao_cao/.

Giữ Times New Roman 13, thân bài căn đều hai bên, công thức Word chỉnh sửa được và các danh mục có số trang. Bản Word được nêu trong yêu cầu đang mở, nên bản xuất mới có tên HOAN_CHINH để không ghi đè phiên làm việc.

Nguồn gốc/giấy phép ảnh Q1–Q5 còn cần bổ sung tại mục 4.6.1. Chương 1–2 không thuộc phạm vi chỉnh sửa. Không thay đổi app/, .env, database hoặc tham số chuẩn hóa.

Xuất Word từ nguồn Markdown:

```powershell
python reports/chuong_3_4_khac_phuc_20261203/tools/export_revision.py --output-base BAO_CAO_CHUONG_3_4_HOAN_CHINH --check-dir _kiem_tra_bao_cao_33_loai
powershell.exe -NoProfile -ExecutionPolicy Bypass -File reports/chuong_3_4_khac_phuc_20261203/tools/render_revision.ps1 -OutputBase BAO_CAO_CHUONG_3_4_HOAN_CHINH -CheckDir _kiem_tra_bao_cao_33_loai
python reports/chuong_3_4_khac_phuc_20261203/tools/inspect_revision.py --output-base BAO_CAO_CHUONG_3_4_HOAN_CHINH --check-dir _kiem_tra_bao_cao_33_loai
python reports/chuong_3_4_khac_phuc_20261203/tools/validate_species_report.py
```
