# PHỤ LỤC KỸ THUẬT


Phụ lục lưu những chi tiết đối chiếu và tái lập được chuyển khỏi thân báo cáo. Nội dung Chương 3–4 dùng văn phong chức năng; những vị trí mã nguồn, cấu hình và giới hạn triển khai vẫn được bảo toàn tại đây và trong bộ minh chứng gốc.


## A. Nguồn số liệu và liên hệ với tài liệu gốc


Bộ gốc tại [chuong_3_4_20261203](../chuong_3_4_20261203/README.md) được giữ nguyên. [MAPPING_REPORT_CODE.md](../chuong_3_4_20261203/MAPPING_REPORT_CODE.md) đối chiếu 59 công thức Equation của Word nguồn với mã; [AUDIT_FINDINGS.md](../chuong_3_4_20261203/AUDIT_FINDINGS.md) lưu những sai lệch và giới hạn. Các mục và phương trình trong bản tiểu luận được đánh số mới cho Chương 3–4, không sửa nguyên bản Chương 1–2.


Nguồn truy vấn Q1 và các giá trị trích xuất: [QUERY_TRACE.json](../chuong_3_4_20261203/QUERY_TRACE.json), [QUERY_FEATURES.csv](../chuong_3_4_20261203/QUERY_FEATURES.csv), [TOP5_DISTANCE_BREAKDOWN.csv](../chuong_3_4_20261203/TOP5_DISTANCE_BREAKDOWN.csv). Vector ứng viên lấy từ evidence/gallery_vectors.npz; vector Q1 từ evidence/query_arrays.npz của bộ gốc.


## B. Đối chiếu trực tiếp hai vector


[DOI_CHIEU_VECTOR_ID478.csv](evidence/DOI_CHIEU_VECTOR_ID478.csv) chứa 3537 hàng; mỗi hàng có tên bộ đặc trưng, chỉ số, ý nghĩa, a, b, hiệu, bình phương hiệu và đóng góp Chi-square nếu phù hợp. Các thành phần đại diện không thay thế tổng toàn vector. [vector_comparison.json](evidence/vector_comparison.json) lưu tổng bình phương, khoảng cách và lợi thế của hạng 1 so với hạng 2.


Các bảng GLCM/Hu trong thân bài sử dụng vector chuẩn hóa. GLCM 10D nằm tại Texture[28:38]; Hu 7D nằm tại Shape[64:71]. Các vị trí này là lát cắt Python, chỉ số bắt đầu từ 0.


## C. Số liệu trung gian chi tiết


### C.1. Mômen thô, trung tâm và chuẩn hóa



|pq|m_pq|mu_pq|eta_pq|
|---|---|---|---|
|00|9650|—|—|
|10|983427|—|—|
|01|1155039|—|—|
|20|119832679|19612092.0229|0.210605299717|
|11|128682940|10973454.1292|0.117838912499|
|02|149233409|10983140.4486|0.11794292946|
|30|16686555435|477144693.596|0.0521593072811|
|21|16804097628|224346346.408|0.0245245313984|
|12|17867482828|32280892.1897|0.00352880163528|
|03|20420897031|-70534950.2616|-0.00771056284211|


### C.2. Bảy công thức Hu


A=η30+η12; B=η21+η03; C=η30−3η12; D=3η21−η03. Các chữ A/B/C/D là ký hiệu giải thích, không phải biến riêng trong hàm production (OpenCV tính nội bộ).


|i|Công thức|
|---|---|
|1|η20+η02|
|2|(η20−η02)²+4η11²|
|3|C²+D²|
|4|A²+B²|
|5|CA(A²−3B²)+DB(3A²−B²)|
|6|(η20−η02)(A²−B²)+4η11AB|
|7|DA(A²−3B²)−CB(3A²−B²)|


### C.3. Ma trận Silhouette 8 × 8 đầy đủ



|r / c|0|1|2|3|4|5|6|7|
|---|---|---|---|---|---|---|---|---|
|0|0.00000000|0.16015625|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|
|1|0.19921875|0.74218750|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|
|2|0.67968750|0.99218750|0.28515625|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|
|3|0.19531250|1.00000000|0.98828125|0.74609375|0.43750000|0.04687500|0.00000000|0.00000000|
|4|0.00000000|0.69531250|1.00000000|1.00000000|1.00000000|0.90234375|0.10156250|0.00000000|
|5|0.00000000|0.03125000|0.65625000|0.76562500|0.61328125|0.60156250|0.24218750|0.00000000|
|6|0.00000000|0.00000000|0.05078125|0.00000000|0.00000000|0.00000000|0.33593750|0.20312500|
|7|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|0.00000000|0.29296875|


### C.4. Khối HOG minh họa: 36 thành phần



|j|Trước norm|L2 đầu|Sau clip|L2-Hys cuối|
|---|---|---|---|---|
|0|0.0088495184|0.0894218167|0.0894218167|0.1318597050|
|1|0.0131107420|0.1324802453|0.1324802453|0.1953528425|
|2|0.0460231155|0.4650502349|0.2000000000|0.2949161847|
|3|0.0175504945|0.1773426572|0.1773426572|0.2615060993|
|4|0.0240698662|0.2432190170|0.2000000000|0.2949161847|
|5|0.0274749529|0.2776264305|0.2000000000|0.2949161847|
|6|0.0347365066|0.3510023255|0.2000000000|0.2949161847|
|7|0.0181533247|0.1834340816|0.1834340816|0.2704883974|
|8|0.0089410255|0.0903464694|0.0903464694|0.1332231803|
|9|0.0067551723|0.0682590567|0.0682590567|0.1006535029|
|10|0.0080984803|0.0818327947|0.0818327947|0.1206690779|
|11|0.0039562294|0.0399765510|0.0399765510|0.0589486595|
|12|0.0044498802|0.0449647491|0.0449647491|0.0663041612|
|13|0.0056473669|0.0570650044|0.0570650044|0.0841469668|
|14|0.0051152743|0.0516883637|0.0516883637|0.0762186751|
|15|0.0066044941|0.0667364971|0.0667364971|0.0984083655|
|16|0.0093832118|0.0948146344|0.0948146344|0.1398118512|
|17|0.0081661707|0.0825167864|0.0825167864|0.1216776791|
|18|0.0225140229|0.2274976719|0.2000000000|0.2949161847|
|19|0.0012188978|0.0123166083|0.0123166083|0.0181618357|
|20|0.0025593946|0.0258619399|0.0258619399|0.0381355233|
|21|0.0018299943|0.0184915613|0.0184915613|0.0272673035|
|22|0.0025373455|0.0256391405|0.0256391405|0.0378069875|
|23|0.0002427132|0.0024525468|0.0024525468|0.0036164787|
|24|0.0302516874|0.3056845276|0.2000000000|0.2949161847|
|25|0.0441689044|0.4463139695|0.2000000000|0.2949161847|
|26|0.0102587016|0.1036612048|0.1036612048|0.1528568351|
|27|0.0044949753|0.0454204220|0.0454204220|0.0669760878|
|28|0.0070752050|0.0714928944|0.0714928944|0.1054220583|
|29|0.0051676510|0.0522176146|0.0522176146|0.0769990983|
|30|0.0034499972|0.0348612208|0.0348612208|0.0514056912|
|31|0.0050958372|0.0514919568|0.0514919568|0.0759290571|
|32|0.0049595004|0.0501143132|0.0501143132|0.0738976102|
|33|0.0080250464|0.0810907669|0.0810907669|0.1195748979|
|34|0.0046014320|0.0464961360|0.0464961360|0.0685623151|
|35|0.0047936980|0.0484389277|0.0484389277|0.0714271188|


## D. Các truy vấn bổ sung và trường hợp tự khớp


[additional_queries.json](evidence/additional_queries.json) lưu nguồn, cấu hình, chất lượng mặt nạ, thời gian và Top5 của từng trường hợp. [KET_QUA_TRUY_VAN_MINH_HOA.csv](evidence/KET_QUA_TRUY_VAN_MINH_HOA.csv) giữ giá trị đầy đủ, gồm cả Q6. Các trường hợp được chọn định tính để minh họa, không phải mẫu ngẫu nhiên hoặc test độc lập; không có người chấm relevance và không tính metric mới.


Q6 (ảnh chim thân tròn, hoa văn dày từ image13.jpg của Word nguồn) cho vector trùng ảnh 378 và điểm S=1. Đây là tự khớp theo biểu diễn của hệ thống, nên chỉ dùng đối chiếu tính nhất quán, không đưa vào năm ví dụ chất lượng ảnh mới. Thuật toán production không bị thay đổi; các ứng viên vẫn được giữ theo thứ tự thực tế.


![Q6 và Top-5, chỉ dùng minh họa tự khớp.](figures/ket_qua_Q6.png)


|Trường hợp|Hạng|Mã ảnh|Metadata|S|
|---|---|---|---|---|
|Q1|1|478|Cardinalis cardinalis|0.7520988776|
|Q1|2|487|Cardinalis cardinalis|0.7204178850|
|Q1|3|493|Cardinalis cardinalis|0.7126926770|
|Q1|4|483|Cardinalis cardinalis|0.7029254396|
|Q1|5|1049|Pyrocephalus rubinus|0.6936738358|
|Q2|1|1192|TREE SWALLOW|0.5801364684|
|Q2|2|1169|TREE SWALLOW|0.5439338731|
|Q2|3|997|PARADISE TANAGER|0.5280662486|
|Q2|4|979|PARADISE TANAGER|0.5279834984|
|Q2|5|1344|WOODLAND KINGFISHER|0.5168921651|
|Q3|1|1035|PINK ROBIN|0.5594961359|
|Q3|2|1031|PINK ROBIN|0.5531271191|
|Q3|3|1231|VIOLET BACKED STARLING|0.5490600919|
|Q3|4|1025|PINK ROBIN|0.5385872347|
|Q3|5|1010|PINK ROBIN|0.5385591922|
|Q4|1|558|Certhia americana|0.5077096610|
|Q4|2|821|HOUSE SPARROW|0.4988126859|
|Q4|3|451|CALIFORNIA QUAIL|0.4839045778|
|Q4|4|444|CALIFORNIA QUAIL|0.4813015665|
|Q4|5|1241|VIOLET BACKED STARLING|0.4805206901|
|Q5|1|377|CALIFORNIA QUAIL|0.5555231053|
|Q5|2|93|ANDEAN LAPWING|0.5495562202|
|Q5|3|15|AFRICAN OYSTER CATCHER|0.5493600164|
|Q5|4|130|Anthus rubescens|0.5405060575|
|Q5|5|1206|TREE SWALLOW|0.5403894850|
|Q6|1|378|CALIFORNIA QUAIL|1.0000000000|
|Q6|2|404|CALIFORNIA QUAIL|0.7136119276|
|Q6|3|416|CALIFORNIA QUAIL|0.6709790581|
|Q6|4|1110|Setophaga coronata|0.6540802204|
|Q6|5|451|CALIFORNIA QUAIL|0.6500804951|


## E. Mapping chức năng và thông tin môi trường



|Chức năng|Vị trí triển khai|
|---|---|
|Tiền xử lý/EXIF|app/preprocessing/core.py; orientation.py|
|Bảy bộ đặc trưng|app/features/color.py,texture.py,gabor.py,shape.py,hu.py,hog.py|
|Chuẩn hóa|app/features/normalization.py|
|Khoảng cách/p95/trọng số|app/retrieval/similarity.py|
|Điều phối/xếp hạng|app/pipeline.py; app/retrieval/search.py|
|Lược đồ và quản trị|app/models; app/database.py; app/datasets|
|Tiếp nhận/hiển thị|app/routes; app/templates|


Mã nghiệp vụ được sử dụng tại D:/PROJECT/BIRD_CBIR_CLEAN; bộ số liệu gồm 1402 ảnh, phiên bản v10-224-exif, TARGET_SIZE=224, HOG_SIZE=160. Interpreter thực thi và phiên bản thư viện của vòng trước được giữ tại [environment.json](../chuong_3_4_20261203/evidence/environment.json). Vòng biên soạn này không cài lại dependency của production, không chỉnh .env, trọng số, scaler, p95 hoặc DB. Các phụ thuộc xuất Word/PDF dùng riêng cho công cụ báo cáo.


## F. Dữ liệu và giới hạn quản trị


Ảnh nguồn và PNG lưu ngoài PostgreSQL; DB chỉ quản lý đường dẫn, metadata và REAL[]. Không có pgvector hoặc chỉ mục ANN; chưa có CHECK cardinality/finite ở tầng SQL; ứng dụng thực hiện kiểm tra số chiều và giá trị hữu hạn. Chưa có giao diện CRUD/di trú tổng quát; snapshot/restore chỉ dành cho DB đích rỗng. Đường dẫn tuyệt đối hạn chế di chuyển máy, cần sao lưu đồng bộ DB và tệp ảnh. Truy vấn SQL không ORDER BY nên thứ tự hòa điểm chưa khóa theo ID. API 503 hiện dùng str(exception), là giới hạn bảo mật cần xem xét trước khi công khai hệ thống.


## G. Đánh giá lịch sử và phạm vi sử dụng


Thí nghiệm loại đặc trưng theo loài trước đây dùng 1468 vector v8-hu7, trong đó 938 ảnh có nguồn nhãn; holdout có 504 truy vấn hợp lệ. Baseline B1 cũ dùng Global/Spatial=1/0, GLCM/Gabor=1/3 và 2/3, fit thống kê trên calibration, khác cấu hình hiện tại. nDCG=15.60%, mAP=8.44%, P@10=10.65% là kết quả lịch sử theo tiêu chí cùng loài, không phải metric thị giác của 1402 ảnh 224 × 224. Đề xuất no_silhouette 3257D chưa được triển khai trong cấu hình bảy bộ hiện tại. Pool thủ công cũ có 24 truy vấn từng được dùng lựa chọn trọng số và chưa phủ hết mọi cấu hình; đây không phải tập kiểm tra độc lập.


## H. Kiểm chứng, bảo toàn và kết xuất


Bản cũ và các CSV/JSON/NPZ không bị ghi đè. [protection.json](evidence/protection.json) lưu hash trước/sau và fingerprint DB trong kết nối chỉ đọc. Bảng đối chiếu, số liệu và các truy vấn mới chỉ tạo trong thư mục báo cáo mới. Kết quả 82 kiểm thử phần mềm và ba ảnh PNG trích lại là kết quả đã có, được kế thừa có nguồn; không phải 82 ảnh được chấm relevance.


Tài liệu chính dùng Times New Roman 13 pt cho văn bản, bảng, chú thích và đề mục. Công thức OMML 13 pt dùng Cambria Math để hiển thị ký hiệu Equation chuẩn của Word. Các hình chức năng có nền trắng, chữ đen; ảnh chim giữ màu vì chính màu là đối tượng phân tích, không phải màu trang trí. Trạng thái kiểm tra kết xuất Word/PDF thực tế được lưu trong evidence và tệp word-layout đi kèm.
