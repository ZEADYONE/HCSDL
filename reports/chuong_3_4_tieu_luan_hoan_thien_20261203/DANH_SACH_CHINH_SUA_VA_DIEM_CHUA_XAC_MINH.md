# Nội dung chỉnh sửa và những điểm cần làm rõ

## 1. Phạm vi bản hoàn thiện

Bản `BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.docx` phân tách rõ: Chương 2 trình bày biểu diễn và cơ sở toán học; Chương 3 triển khai các biểu thức bằng thuật toán, thư viện và hàm thực tế; Chương 4 sử dụng vector để đo khoảng cách và truy xuất. Bản Word trước, Chương 1–2, mã nghiệp vụ và dữ liệu gốc được giữ nguyên.

## 2. Các phần đã chỉnh sửa

|Phần|Nội dung hoàn thiện|
|---|---|
|3.3. Tiền xử lý|Bổ sung hàm đọc/giải mã Unicode và EXIF, phân nhánh ảnh nguồn/ảnh đã xử lý, lời gọi YOLO, chọn mask, Opening/Closing, kiểm mask, crop, resize và đặt giữa. Phân biệt kích thước ảnh 224 với kích thước suy luận YOLO và kích thước riêng của từng descriptor.|
|3.4. Bảy bộ đặc trưng|Viết lại theo a–e: công cụ/thuật toán; đầu vào/tham số; triển khai; đầu ra/minh họa; lý do lựa chọn. Mỗi phần nêu hàm tự xây dựng, module, hàm thư viện, kiểu/shape, tham số và đường chuyển kết quả.|
|Global và Spatial HSV|Trích lời gọi cvtColor, histogramdd có trọng số, roll vòng Hue, L1 và chia bbox thành ba vùng. Làm rõ helper dùng chung và ngưỡng pixel của hai nhánh.|
|GLCM|Làm rõ mã NumPy tự xây dựng, không dùng graycomatrix/graycoprops; chọn cặp cùng foreground, add.at, đối xứng, chuẩn hóa, năm thống kê và Mean/Std qua hướng.|
|Gabor|Trích getGaborKernel, chuẩn hóa kernel, chuẩn bị ảnh, co mask, filter2D với BORDER_REFLECT và thống kê trị tuyệt đối đáp ứng thực.|
|Silhouette|Trích bbox/crop, đệm vuông, resize uint8, array_split và mean trên từng ô.|
|Hu|Trích đúng lời gọi lồng moments → HuMoments; thêm bảng ánh xạ m00/m10/m01/mu20/nu20, phân biệt φ, signed-log và z.|
|HOG|Trích lời gọi hog thực tế; giải thích mọi đối số, các mặc định không truyền, nội bộ gradient/histogram/L2-Hys và tensor (9,9,2,2,9).|
|3.5. Chuẩn hóa|Bổ sung StandardScaler.fit/transform, ma trận N × D, các lát vector, reshape, joblib lưu/nạp và pipeline truy vấn chỉ transform. Không fit lại trong lượt biên soạn.|
|3.6. CSDL|Giữ ERD, schema và các bảng giải thích; thêm engine/session, create_all, tạo ImageRecord/ImageFeature, REAL[] qua tolist, validate, flush/commit/rollback, đọc ORM và khôi phục FeatureBundle. Không đưa giá trị chuỗi kết nối hoặc mật khẩu.|
|4.2–4.5|Bổ sung hàm/module vào bảng khối; thêm mã Chi-square, Euclidean, kết hợp nhóm, p95, trọng số q, similarity và sort Top-K. Giữ sơ đồ chức năng học thuật.|
|4.6–4.8|Giữ số liệu, bảng, công thức thay số, phân tích hạng và năm ví dụ. Chỉ sửa một dẫn chiếu HOG để trỏ đúng công thức ở 2.3.3 và triển khai ở 3.4.7.|

Tài liệu có 49 đoạn trích ngắn, tổng 288 dòng mã gốc, thay vì đưa nguyên các file chương trình. Mỗi đoạn được đối chiếu với mã nguồn; danh mục riêng ghi module, hàm và vị trí. Đoạn trích nằm trong ngữ cảnh hàm, không phải ví dụ độc lập có thể chạy nguyên khối.

## 3. Xử lý công thức và đánh số

Không giữ lại toàn bộ công thức Chương 2 trong mục 3.4. Các công thức lý thuyết được dẫn chiếu về đúng mục Chương 2, còn Chương 3 giải thích hàm thực hiện chúng. Bản chính mới còn 6 Equation tại Chương 3 và giữ 17 Equation của Chương 4; số lượng ít hơn không phải do mất công thức khi kết xuất.

|Vị trí người dùng lưu ý trong bản trước|Nội dung|Cách trình bày ở bản hoàn thiện|
|---|---|---|
|(3.18)|Mean/Std Gabor|Dẫn mục 2.2.2; trích values.mean()/values.std() và giải thích Ω* ở 3.4.4.|
|(3.19)|Tỷ lệ Silhouette|Dẫn mục 2.3.1; trích np.mean(cell), shape ô và thứ tự hàng/cột ở 3.4.5.|
|(3.28)|Chỉ số và số chiều HOG|Dẫn mục 2.3.3; trình bày hog(), tensor khối/ô/hướng và ravel nội bộ ở 3.4.7.|

Không để lại các số hiệu này dưới dạng chỗ trống trong Chương 3 mới. Những Equation còn sử dụng được giữ dưới dạng OMML có thể chỉnh sửa và kiểm tra bằng bản PDF xuất thực tế từ Microsoft Word. Các bảng Chương 3 được đánh lại số theo thứ tự xuất hiện; nội dung ERD/schema và các bảng số liệu được bảo toàn.

## 4. Những điểm chưa thể khẳng định chỉ từ mã nguồn

- Mã xác nhận giá trị tham số hiện tại, nhưng không chứng minh lịch sử vì sao nhóm chọn chúng hoặc tính tối ưu. Phần lý do lựa chọn được viết như phân tích sự phù hợp và đánh đổi, không bịa kết quả thực nghiệm tối ưu tham số.
- Thành phần HOG tích lũy histogram là extension Cython đã biên dịch. Đã đọc wrapper Python đang cài và kế thừa kiểm chứng số trên toàn histogram/vector từ bộ minh chứng trước; không có toàn bộ mã Cython để trích như mã Python của nhóm và không tạo một thân hàm giả.
- Không có mặt nạ chuẩn hoặc relevance thị giác độc lập để biến q thành IoU hay điểm similarity thành xác suất đúng. Giữ nguyên giới hạn đánh giá của bản trước; không chạy hoặc tạo metric mới.
- Metadata thư mục không tự xác nhận taxonomy; báo cáo không dùng metadata đó như một classifier. Những sai lệch Chương 1–2 về kích thước cũ, tập fit và nhãn loài vẫn cần đồng bộ riêng, không sửa tài liệu nguồn trong lượt này.

## 5. Một chi tiết lời gọi OpenCV đã làm rõ

Trong `validate_mask()`, mã hiện có `cv2.connectedComponentsWithStats(binary, 8)`. Chữ ký Python của OpenCV đặt `labels` ở đối số vị trí thứ hai; `connectivity` là một đối số sau đó. Vì vậy không diễn giải số 8 này là phép truyền `connectivity=8` tường minh. Hàm sử dụng mặc định liên thông 8 của thư viện trong cách gọi hiện tại. Báo cáo ghi đúng mã và ý nghĩa đầu ra; mã nguồn không bị sửa để biến lời gọi thành một lời gọi khác. Nếu cần làm tường minh cú pháp, đó là một thay đổi code riêng.

## 6. Cách kiểm tra và bảo toàn

- Đọc trực tiếp XML nội dung và Equation của hai DOCX nguồn; giữ hash các tệp nguồn và báo cáo trước.
- Trích mã bằng phạm vi hàm AST và vị trí dòng; không thay lời gọi thư viện bằng mã tự dựng.
- Đối chiếu phần 4.6 trở đi với bản trước: giữ nguyên nội dung trừ dẫn chiếu HOG đã nêu; các giá trị/bảng và năm truy vấn không đổi.
- Xuất PDF qua một Word COM riêng, mở tài liệu ở chế độ chỉ đọc; không đóng phiên Word của người dùng.
- Kiểm tra Equation, cỡ chữ, bảng/mã, bố cục trang PDF và khả năng đọc của các trang trọng yếu. Kết quả chi tiết tại [final_validation.json](evidence/final_validation.json).
- Không chạy lại YOLO, index, create_tables, fit, append hoặc commit; không thay .env, scaler, p95 hoặc database.
