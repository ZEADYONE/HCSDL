# Audit báo cáo – mã nguồn – DB

Ngày 03/12/2026; project `BIRD_CBIR_CLEAN`; profile `v10-224-exif`. Khảo sát production chỉ đọc. Không sửa Word gốc, mã nghiệp vụ, `.env`, trọng số, scaler, p95 hoặc vector trong DB.

## 1. Các điểm khớp và sai lệch

| ID | Loại | Phát hiện và bằng chứng | Cách trình bày / việc cần làm |
|---|---|---|---|
| A01 | Cần cập nhật báo cáo | Word block B0072 ghi 384×384; `.env`, profile và 1402 PNG thực tế là 224×224. | Chương 3–4 dùng 224; không âm thầm sửa Word gốc. HOG vẫn 160×160. |
| A02 | Cần xác minh dữ liệu | Word nói khoảng 200 loài/1400 ảnh và nguồn CUB/NABirds. DATA_SET hiện có 1407 file, DB 1402 ảnh, 32 folder cấp đầu nhưng 33 giá trị metadata. | Không kế thừa số loài/nguồn chưa kiểm chứng. Mã `0872` chưa có ánh xạ taxonomy. |
| A03 | Khớp, cần phân biệt | Bảy descriptor trọng số dương là 3537D; layout lưu 3565D. | LBP28 vẫn lưu gallery dù weight=0; query đặt 28 slot bằng 0 và không tính LBP. |
| A04 | Chi tiết triển khai | a=.10 và b=.50 là hằng trong hàm histogram; công thức Word tham số hóa a,b. | Đây là specialization, không phải trọng số Color hoặc trọng số fusion trong `.env`. |
| A05 | Ngoại lệ số học | GLCM dùng log2(P+1e−12); mẫu số Correlation nhỏ thì trả 1; P rỗng thì trả năm 0. | Công thức lý tưởng cần bổ sung quy ước số học; Energy là sqrt(ASM), không đổi hai tên. |
| A06 | Chi tiết thư viện | `filter2D` thực hiện correlation; kernel ψ=0 đối xứng qua gốc trong kiểm chứng; biên BORDER_REFLECT. | Ghi đúng hàm và điều kiện tương ứng convolution; không mô tả Gabor phức. |
| A07 | HOG đã kiểm tra | scikit-image 0.26.0 dùng hard assignment 9 bin, chia diện tích cell 256, biên gradient bằng 0, eps=1e−5, clip=.2. | Đã tính lại toàn cell histogram và 2916D; không tự thêm angular interpolation của biến thể khác. |
| A08 | Nguồn chuẩn hóa | Ba joblib hiện tại fit 1402 ảnh production gallery; không phải bộ calibration/holdout cũ. | Không gọi query demo là test độc lập; query chỉ transform, không fit lại. |
| A09 | Schema đã xác nhận | Ba cột REAL[], FK ON DELETE CASCADE; unique index image_id và file_path; không pgvector/ANN. | Tính khoảng cách ở Python, không SQL vector distance; không claim có Alembic migration. |
| A10 | Giới hạn schema | Không CHECK chiều/finite của mảng; không CHECK width/height dương. FK không buộc mọi ảnh có feature. | Kiểm tra tại tầng ứng dụng; live DB hiện 1402/1402, không missing/orphan. |
| A11 | Giới hạn quản trị | Có append đóng băng artifact, checkpoint/commit và restore DB rỗng; chưa có CRUD hoặc workflow di trú tổng quát. | Không coi cơ chế ORM là UI xóa/cập nhật đã triển khai. DB/file không có transaction nguyên tử chung. |
| A12 | Chất lượng mask | q là heuristic ở kích thước nguồn, không phải IoU. Opening có thể mất phần mảnh; co mask Gabor chưa bằng bán kính kernel. | Chưa có ground truth mask. q=100% không bảo đảm toàn vẹn chân, mỏ, đuôi hoặc vân lông. |
| A13 | EXIF / hướng | EXIF áp dụng đúng một lần; orientation_mode=none; flip thủ công mặc định tắt. | Không có cơ chế tự xác định đầu/mỏ; không đảm bảo toàn gallery đầu trái chỉ từ code. |
| A14 | Fusion | Khoảng cách chia p95 rồi clip, không trừ p5; Shape nhân q trước renormalize; S=1−D. | Phân biệt scaler với p95; phần trăm similarity không phải xác suất đúng loài. |
| A15 | Thứ hạng | SQL search không ORDER BY, Python sort stable theo input; không tự loại self-match. | Không claim tie-break theo ID. Query không trùng byte gallery nhưng chưa kiểm gần trùng sau crop/re-encode. |
| A16 | Đã chạy thực tế | Top-5 API/pipeline/phép tính độc lập toàn gallery khớp; 3 PNG roundtrip sai số 0; 82 test đạt. | Đây là kiểm chứng kỹ thuật, không phải Precision/mAP/nDCG thị giác của dataset mới. |
| A17 | Thí nghiệm lịch sử | Species ablation dùng gallery v8-hu7 cũ 1468 vector, subset nhãn 938 ảnh, khác weights/scalers so với hiện tại. | Không gán 15.60% nDCG và 8.44% mAP cũ cho 1402 ảnh mới. Đề xuất no_silhouette chưa triển khai. |
| A18 | Môi trường | CLEAN chưa có `.venv`; lần khảo sát dùng interpreter TEST đủ dependency nhưng import code CLEAN. | Phân biệt interpreter với project/DB. Ghi phiên bản thực tế và hướng dẫn chọn môi trường đúng. |
| A19 | Bảo mật | Không xuất mật khẩu. API 503 hiện trả str(exception), có nguy cơ lộ chi tiết nội bộ khi triển khai công khai. | Công khai hạn chế; không sửa nghiệp vụ và không cố gây lỗi DB để lộ thông tin. |
| A20 | Side effect phụ đã cô lập | Load Ultralytics lần đầu tạo file settings mới ở root do parent YOLO_CONFIG_DIR chưa có. | Chỉ file mới này được dời nguyên vào `tools/runtime/Ultralytics`; script đã tạo parent trước khi load. Không xóa dữ liệu người dùng. |
| A21 | Chức năng mới ở mức lý thuyết | ANN, cache/vectorization mới, classifier/PCA không nằm trong đường query production được kiểm tra. | Chỉ nêu hướng tương lai, không đưa vào thành tích hoặc sơ đồ đã triển khai. |
| A22 | Giới hạn tính độc lập | Query lấy từ media Word, đã có trong tài liệu/trao đổi thiết kế. | Không trùng byte không đồng nghĩa unseen holdout; không dùng query này để chọn tham số. |

## 2. Bằng chứng bất biến và khả năng tái lập

`evidence/production_protection.json` giữ SHA-256 trước/sau của `.env` (chỉ hash, không nội dung), mã app, model, artifact đang dùng, Word gốc và mọi PNG gallery; fingerprint hàng của hai bảng DB. Kết nối `transaction_read_only=on` ngăn thao tác ghi SQL. `evidence/final_protection.json` kiểm tra lại ở cuối quy trình. Không INSERT, UPDATE, DELETE, DROP hoặc trích lại toàn dataset vào production.

`evidence/source_index.json` ghi vị trí hàm/dòng/hash; `database_schema.json` là schema/count/index đọc trực tiếp; `stored_vector_roundtrip.json` chứng minh liên kết extractor → scaler → DB trên 3 mẫu. `QUERY_TRACE.json`, hai CSV, query/gallery NPZ và ảnh trong `figures/` cho phép tính lại phần minh họa. Những script báo cáo không nằm trong đường chạy nghiệp vụ.

## 3. Phạm vi tài liệu và mã nguồn đã đối chiếu

Word được đọc qua XML, gồm văn bản, 14 bảng, 59 Equation OMML giữ nguyên cấu trúc và 13 media; có contact sheet để kiểm ảnh. ID EQxxx là số audit và Bxxxx là block XML, không thay đánh số công thức trong bản Word. Mapping theo mục nội dung được xác định lại, không lấy tiêu đề mục lục đầu file làm heading thân bài.

Đã lần theo CLI, route, service, pipeline, preprocessing/EXIF, các extractor, normalization, similarity, ORM, gallery rebuild/append/snapshot/restore và template. Implementation Python HOG đang cài được chụp riêng, extension Cython được kiểm chứng số từ toàn bộ cell histogram và vector. Các báo cáo đánh giá cũ ở TEST được đọc với điều kiện khác profile; không chạy lại hoặc nhận chúng là metric mới của CLEAN.

## 4. Nội dung chưa đủ bằng chứng

Chưa xác minh taxonomy/nguồn sinh học từng nhóm, ảnh gần trùng, độ đúng của mask, relevance thị giác độc lập ở profile mới, tính tối ưu của bins/kernel/weights, tốc độ nhiều người dùng hoặc chất lượng ANN. Giải thích lợi ích/đánh đổi là phân tích lý thuyết có ghi rõ, không bịa lý do lịch sử nhóm đã chọn một tham số. Không lấy khoảng cách đặc trưng làm nhãn đúng để tự đánh giá hệ thống.

Đã kiểm cấu trúc công thức trong DOCX là OMML chỉnh sửa được. Trạng thái kiểm tra bố cục in và số trang nếu thực hiện được ghi riêng tại `evidence/docx_validation.json` và artifact PDF; không tự đồng nhất kiểm ZIP/XML với xem từng trang Word.

## 5. Việc nhóm nên làm trước bảo vệ

- Cập nhật phần dataset Chương 1 bằng số liệu có nguồn và kích thước 224, không tự gọi 33 metadata là 33 loài đã xác minh.
- Đọc mapping để phân biệt φ/ℓ/z, scaler/p95, 3565D lưu và 3537D hoạt động; a,b không phải trọng số fusion.
- Demo bằng ảnh gốc, mặc định Top-5, đúng interpreter/project/DB; không nhập lại dataset chỉ để demo.
- Ghi q=100% là heuristic, không IoU; phân biệt test chức năng với metric relevance và số đo lịch sử.
- Nếu muốn bỏ đặc trưng/tối ưu tiếp, xây protocol đúng profile với tiêu chí khóa trước và đánh giá độc lập; không đổi code chỉ để báo cáo khớp đẹp.
