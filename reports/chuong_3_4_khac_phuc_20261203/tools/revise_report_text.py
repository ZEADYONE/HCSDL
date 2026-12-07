"""Prepare a reviewable apply_patch payload; never evaluate or mutate the database."""
from pathlib import Path
import ast
import difflib
import hashlib
import json
import re
import sys

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
BASE = 'BAO_CAO_CHUONG_3_4_KHAC_PHUC'
BACKUP = OUT / '_backup_truoc_sua'
CHECK = OUT / '_kiem_tra_sau_sua'
BANNED = ['0872', '33 nhóm', 'nhóm metadata', 'chưa xác định', 'nhãn có tên',
          'cohort', 'Phụ lục A, Đoạn mã', 'Lượt hoàn thiện', 'lượt này',
          'lượt chạy', 'lượt demo', 'bàn giao', 'tài liệu đầu vào', 'production']


def paragraph(s, start, replacement):
    pattern = r'(?m)^' + re.escape(start) + r'[^\n]*(?:\n(?!\n)[^\n]+)*'
    s, n = re.subn(pattern, lambda _: replacement, s)
    assert n == 1, (start, n)
    return s


def section(s, start, end, replacement):
    a, b = s.index(start), s.index(end, s.index(start) + len(start))
    return s[:a] + replacement.rstrip() + '\n\n' + s[b:]


def mapping_appendix():
    rows = [
        ('(3.1)', 'Chọn vùng chim theo độ tin cậy và diện tích', 'app/preprocessing/core.py', 'YoloBirdSegmenter.segment'),
        ('(3.2)–(3.3)', 'Chất lượng mặt nạ q và các thành phần', 'app/preprocessing/core.py', 'validate_mask'),
        ('(3.4)', 'Thu phóng giữ tỷ lệ, đặt giữa ảnh', 'app/preprocessing/core.py', 'normalize_bird'),
        ('Mục 2.1.1', 'Global HSV: trọng số bão hòa, làm trơn Hue, L1', 'app/features/color.py', '_joint_hsv_histogram'),
        ('Mục 2.1.2', 'Spatial HSV: ba vùng trái–giữa–phải', 'app/features/color.py', 'extract_color_features'),
        ('Mục 2.2.1', 'GLCM: cặp có mặt nạ, năm thống kê, Mean/Std', 'app/features/texture.py', '_masked_glcm; _glcm_properties; extract_texture_features'),
        ('Mục 2.2.2', 'Gabor: kernel chuẩn hóa, đáp ứng hướng/tần số', 'app/features/gabor.py', '_kernel; extract_gabor_features'),
        ('Mục 2.3.1', 'Silhouette: tỷ lệ chiếm diện tích lưới', 'app/features/shape.py', '_bbox_normalized_mask; _silhouette_grid'),
        ('Mục 2.3.2', 'Hu nhị phân và signed-log', 'app/features/hu.py', 'extract_hu_moments'),
        ('Mục 2.3.3', 'HOG: gradient, histogram ô và L2-Hys', 'app/features/hog.py', 'extract_hog_features (gọi skimage.feature.hog)'),
        ('(3.5)', 'Xác định và áp dụng StandardScaler', 'app/features/normalization.py', 'FeatureNormalizers.fit; FeatureNormalizers.transform'),
        ('(3.6)', 'Dung lượng lý thuyết theo số chiều và số bản ghi', 'app/features/extractor.py; app/models/feature.py', 'FeatureBundle.validate; ImageFeature (cấu trúc lưu trữ, không phải hàm đo dung lượng)'),
        ('(4.1)', 'Khoảng cách Chi-square', 'app/retrieval/similarity.py', 'chi_square_distance'),
        ('(4.2)', 'Khoảng cách Euclidean', 'app/retrieval/similarity.py', 'euclidean_distance'),
        ('(4.3)–(4.5)', 'Tổng hợp khoảng cách theo nhóm', 'app/retrieval/similarity.py', 'component_distances'),
        ('(4.6)', 'Chuẩn hóa khoảng cách bằng p95', 'app/retrieval/similarity.py', 'DistanceRange.normalize'),
        ('(4.7)', 'Trọng số hiệu dụng theo q', 'app/retrieval/similarity.py', 'effective_weights'),
        ('(4.8)–(4.9)', 'Điểm tổng hợp và điểm nhóm', 'app/retrieval/similarity.py', 'similarities'),
        ('(4.10)–(4.11)', 'Thay vector Q1 và ảnh 478 vào Euclidean', 'app/retrieval/similarity.py', 'euclidean_distance'),
        ('(4.12)–(4.13)', 'Thay histogram Q1 và ảnh 478 vào Chi-square', 'app/retrieval/similarity.py', 'chi_square_distance; component_distances'),
        ('(4.14)', 'Thay các khoảng cách bộ vào tổng nhóm', 'app/retrieval/similarity.py', 'component_distances'),
        ('(4.15)', 'Thay khoảng cách nhóm và mốc p95', 'app/retrieval/similarity.py', 'DistanceRange.normalize'),
        ('(4.16)', 'Trọng số trong ví dụ Q1', 'app/retrieval/similarity.py', 'effective_weights'),
        ('(4.17)', 'Điểm xếp hạng trong ví dụ Q1', 'app/retrieval/similarity.py', 'similarities'),
        ('(4.18)–(4.20)', 'P@5, AP@5 và mAP@5 trong đánh giá', 'reports/chuong_3_4_khac_phuc_20261203/tools/evaluate_internal.py', 'main (khối tính rel, precision, ap và tổng hợp mean)'),
    ]
    # Check source targets statically, without importing the application.
    for _, _, files, functions in rows:
        names = set()
        for file in files.split('; '):
            p = ROOT / file
            assert p.is_file(), p
            tree = ast.parse(p.read_text(encoding='utf-8'))
            names.update(n.name for n in ast.walk(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef)))
        for function in functions.split('; '):
            function = function.split(' (')[0]
            assert function.split('.')[-1] in names, (files, function)
    table = '\n'.join('|' + '|'.join(row) + '|' for row in rows)
    return '''# PHỤ LỤC A. ĐỐI CHIẾU CÔNG THỨC VÀ MÃ NGUỒN

Bảng A.1 ánh xạ cơ sở toán học và các phép tính minh họa với mã nguồn. Các dòng dẫn mục Chương 2 chỉ xác định nơi triển khai bảy bộ đặc trưng, không thay đổi nội dung Chương 2. Các công thức thay số ở Chương 4 sử dụng cùng hàm khoảng cách và kết hợp điểm như hệ thống.

**Bảng A.1. Công thức ↔ mã nguồn.**

|Số công thức|Nội dung|File|Hàm|
|---|---|---|---|
''' + table + '''

Dung lượng ở (3.6) là phép tính lý thuyết từ cấu trúc lưu trữ, không phải kết quả một hàm tính khoảng cách. Các chỉ số (4.18)–(4.20) thuộc chương trình đánh giá, không được dùng để xếp hạng truy vấn trên web. Việc sắp xếp điểm giảm dần và chọn Top-K nằm ở BirdCBIRPipeline.rank() trong app/pipeline.py.
'''


def condense(s):
    blocks = [
        ('4.2.2.2', 'Khối tiền xử lý ảnh', 'Khối nhận ảnh nguồn, phân đoạn vùng chim, làm sạch và kiểm tra mặt nạ theo mục 3.3. Ảnh và mặt nạ được cắt theo khung bao có đệm, thu phóng giữ tỷ lệ rồi đặt giữa khung 224 × 224. Đầu ra gồm ảnh màu, mặt nạ nhị phân và q trong [0,1]; ảnh/mặt nạ chuyển sang trích xuất, q chuyển riêng sang tính tương đồng.'),
        ('4.2.2.3', 'Khối trích xuất đặc trưng', 'Khối nhận ảnh màu và mặt nạ chuẩn hóa, tạo bảy bộ ở mục 3.4: Global HSV 288, Spatial HSV 216, GLCM 10, Gabor 36, Silhouette 64, Hu 7 và HOG 2916 chiều. Spatial biểu diễn ba dải dọc trái–giữa–phải theo trục x của khung bao. Đầu ra là ba vector màu 504, kết cấu 46 và hình dạng 2987 chiều, tổng 3537 giá trị, chuyển sang chuẩn hóa đặc trưng.'),
        ('4.2.2.4', 'Khối chuẩn hóa đặc trưng', 'Khối nhận ba vector và các tham số đã lưu; áp StandardScaler cho GLCM 10, Gabor 36 và Hu signed-log 7 chiều theo mục 3.5. HSV, Silhouette và HOG giữ phép chuẩn hóa riêng. Đầu ra vẫn có kích thước 504, 46 và 2987, cùng hệ quy chiếu với CSDL. Không xác định lại tham số trên ảnh truy vấn.'),
        ('4.2.2.5', 'Khối cơ sở dữ liệu ảnh và đặc trưng', 'Ở luồng chuẩn bị, CSDL lưu thông tin ảnh, đường dẫn PNG và ba mảng đặc trưng cùng phiên bản. Ở luồng truy vấn, khối nhận điều kiện phiên bản và trả mã ảnh, vector cùng đường dẫn của các ứng viên. Tại thời điểm đo có 1402 bản ghi; mỗi bộ vector có 3537 giá trị. Không lọc theo tên loài và không tính Top-5 trong PostgreSQL; phép so sánh thực hiện tại ứng dụng.'),
        ('4.2.2.6', 'Khối so sánh đặc trưng', 'Đầu vào là các vector truy vấn, vector ứng viên và trọng số trong nhóm. Chi-square đo Global HSV và từng vùng Spatial; Euclidean đo GLCM, Gabor, Silhouette, Hu và HOG. Các khoảng cách riêng được kết hợp thành ba khoảng cách màu, kết cấu và hình dạng theo mục 4.3, rồi chuyển sang chuẩn hóa khoảng cách.'),
        ('4.2.2.7', 'Khối chuẩn hóa khoảng cách', 'Khối nhận ba khoảng cách nhóm cùng ba mốc p95 đã lưu, chia từng khoảng cách cho p95 tương ứng và giới hạn vào [0,1]. Đầu ra là ba khoảng cách cùng thang để kết hợp. Giá trị từ p95 trở lên bị bão hòa; đây là phép cân khoảng cách sau đo, khác StandardScaler cân từng chiều trước đo.'),
        ('4.2.2.8', 'Khối tính độ tương đồng', 'Khối nhận khoảng cách chuẩn hóa, trọng số cơ sở 0,40–0,30–0,30 và q. Trọng số hình dạng được nhân q rồi ba trọng số được chuẩn hóa lại. Đầu ra gồm điểm tổng hợp S=1−D và ba điểm nhóm trong [0,1], chuyển sang xếp hạng/hiển thị. Phép cộng có trọng số cho phép bù trừ giữa màu, kết cấu và hình thể.'),
        ('4.2.2.9', 'Khối xếp hạng', 'Khối nhận điểm của toàn bộ ứng viên, sắp giảm dần rồi chọn Top-K. K mặc định bằng 5 theo yêu cầu đề; giao diện và API cho chọn 5, 10 hoặc 20. Đầu ra là danh sách có hạng, mã ảnh, điểm tổng và điểm nhóm. Hệ thống quét toàn bộ ứng viên tương thích, không phân cụm hoặc lọc loài. Cài đặt web chưa quy định tiêu chí phụ theo ID khi hòa điểm; quy tắc ID trong thí nghiệm chỉ phục vụ tái lập.'),
        ('4.2.2.10', 'Khối hiển thị kết quả', 'Khối nhận danh sách đã xếp hạng, liên kết ảnh và các ảnh trung gian truy vấn. Với K=5, giao diện hiển thị năm ảnh giảm dần theo điểm, tên tệp/loài nếu có, điểm tổng cùng ba điểm nhóm; đồng thời trình bày ảnh gốc, ảnh sau xử lý và mặt nạ. Điểm được thể hiện theo phần trăm để người dùng đối chiếu với nội dung ảnh.'),
    ]
    for index,(number,title,body) in enumerate(blocks):
        next_heading='#### '+blocks[index+1][0]+'.' if index+1<len(blocks) else '### 4.2.3.'
        s=section(s,'#### '+number+'.',next_heading,'#### '+number+'. '+title+'\n\n'+body)
    deletions=[
        'Đầu vào là ảnh đã giải mã và lựa chọn kiểu nguồn.',
        'Đầu vào là các pixel HSV thuộc vùng chim.',
        'Histogram được làm trơn theo trục Hue vòng rồi chia',
        'Ảnh xám được lượng tử về 32 mức; bốn độ lệch',
        'Kernel được tạo theo bước sóng, hướng, sigma',
        'Mặt nạ nhị phân được chuyển thành bảy Hu',
        'Ảnh xám có nền bằng 0 được đưa về 160×160',
        'Đặc trưng thô của tập ảnh lưu trữ được dùng xác định',
        'Một bản ghi ảnh được liên kết với ba mảng vector',
    ]
    for start in deletions:s=paragraph(s,start,'')
    rewrites=[
        ('Khung bao giúp các vùng bám theo vị trí tương đối', 'Chia theo khung bao giảm phụ thuộc phần đệm. Ba dải giữ vị trí màu tương đối nhưng chưa biểu diễn bố cục hai chiều và vẫn nhạy tư thế.'),
        ('Chỉ lấy cặp có hai đầu trong mask tránh', 'Điều kiện cả hai pixel thuộc chim loại ảnh hưởng nền. Lượng tử 32 mức và tổng hợp Mean/Std tạo biểu diễn gọn 10D, đổi lại không giữ riêng thông tin từng hướng.'),
        ('Tạo kernel một lần tránh tính lại', 'Bộ lọc được tạo một lần và dùng lại. Điền trung bình ngoài mặt nạ và co vùng thống kê giảm ảnh hưởng nền, nhưng chưa loại hết đáp ứng đường bao. Mean/Std giữ vector 36D gọn, đổi lại mất vị trí đáp ứng.'),
        ('Crop sát bbox loại phần đệm', 'Chuẩn hóa theo khung bao và đệm vuông giữ tỷ lệ hình thể; lưới 8 × 8 mô tả vị trí diện tích nhưng vẫn nhạy tư thế và sai lệch mặt nạ.'),
        ('Dùng `hog()` giúp các bước gradient', 'Dùng cùng cài đặt HOG cho ảnh lưu trữ và truy vấn giữ quy ước gradient/L2-Hys nhất quán. Ô 16 và khối 2 × 2 cân bằng độ chi tiết với độ nhạy tư thế; tăng số chiều không tự bảo đảm truy xuất tốt hơn.'),
        ('Những chức năng đã triển khai gồm bổ sung dữ liệu,', 'Hệ thống hỗ trợ bổ sung, đọc dữ liệu, kiểm tra và khôi phục vào CSDL rỗng, nhưng chưa có giao diện quản trị đầy đủ cho cập nhật/xóa/di trú. Ảnh ngoài DB không thuộc giao dịch SQL nên cần sao lưu đồng bộ.'),
        ('Trước khi lưu, ứng dụng kiểm tra ba vector', 'Ứng dụng kiểm tra ba vector đúng 504, 46 và 2987 giá trị hữu hạn; PostgreSQL kiểm tra kích thước mảng và quan hệ ảnh–đặc trưng. Lỗi ghi hủy giao dịch chưa xác nhận, không tự hoàn tác tệp ảnh ngoài CSDL.'),
        ('Chi-square phù hợp với cách biểu diễn phân bố', 'Chi-square xét chênh lệch tương đối theo khối lượng từng bin, phù hợp các histogram không âm của hệ thống.'),
        ('Euclidean giữ ý nghĩa độ lệch theo từng tọa độ', 'Euclidean đo lệch theo từng tọa độ và giữ ý nghĩa độ lớn của tỷ lệ diện tích. Phép đo vẫn nhạy sai lệch vị trí và tương quan giữa các chiều.'),
        ('Tách ba nhóm thay vì ghép toàn bộ', 'Đo riêng từng bộ rồi kết hợp theo nhóm giữ phép đo phù hợp và vai trò trọng số rõ hơn một Euclidean trên toàn bộ 3537 giá trị, đặc biệt khi HOG chiếm 2916 chiều.'),
        ('Tổng có trọng số là cách kết hợp minh bạch:', 'Tổng có trọng số giữ đầu ra trong cùng miền và cho phép giải thích từng đóng góp. Đổi lại, điểm tốt của một nhóm có thể bù điểm kém của nhóm khác; phần đánh giá phân tích cơ chế này bằng các ca cụ thể.'),
    ]
    for start,body in rewrites:s=paragraph(s,start,body)
    return s


def revise_main(s):
    # Delete only the explicitly requested Python excerpts, retaining the ORM query.
    s = re.sub(r'\*\*Đoạn mã 3\.(?!16\.)\d+\.[^\n]*\*\*\n\s*```python\n.*?\n```', '', s, flags=re.S)
    s, removed = re.subn(r'^Chi tiết thao tác được cung cấp tại Phụ lục A, Đoạn mã A\.\d+\.\n?', '', s, flags=re.M)
    assert removed == 15, removed
    s = paragraph(s, 'Trong bộ dữ liệu đang sử dụng,',
        'Bộ dữ liệu của đề tài gồm 32 loài chim. Tại thời điểm lập chỉ mục và thực hiện các phép đo trong Chương 3–4, CSDL có 1402 bản ghi: 1383 bản ghi thuộc 32 loài và 19 bản ghi của ảnh nhập nhầm thư mục. Các ảnh nhập nhầm đã được loại khỏi bộ dữ liệu nhưng bản ghi tương ứng chưa được đồng bộ xóa khỏi CSDL; vì vậy các số liệu, tham số chuẩn hóa và hình chụp giao diện trong báo cáo phản ánh trạng thái trước khi loại 19 bản ghi này.\n\n'
        'Tại thời điểm lập chỉ mục, trong 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector. Ảnh sau tiền xử lý có kích thước 224 × 224 pixel, vùng chim ở giữa và kênh trong suốt biểu diễn nền đã loại bỏ. Hệ thống được xây dựng và đánh giá trên 32 loài; danh sách được trình bày ở Phụ lục E.')
    s = paragraph(s, 'Tiền xử lý nhằm giảm những khác biệt',
        'Tiền xử lý giảm những khác biệt không thuộc nội dung cần tìm kiếm. Hệ thống áp dụng định hướng EXIF một lần, giữ hướng ảnh đã giải mã và chỉ lật ngang khi người dùng yêu cầu; không tự suy đoán đầu hoặc đuôi chim.')
    s = paragraph(s, 'Chi tiết đọc tệp, xử lý đường dẫn', '')
    s = paragraph(s, '**Triển khai nhánh phân đoạn.**',
        'Hàm preprocess_array() dùng YOLO cho ảnh mới; với ảnh đã tách nền, kênh alpha hoặc mặt nạ suy ra từ nền được sử dụng. Hai nhánh cùng chuyển sang normalize_bird() để chuẩn hóa bố cục.')
    s = paragraph(s, '**Các hàm làm sạch và kiểm tra.**', '')
    s = paragraph(s, '**Triển khai cắt, đổi kích thước và đặt giữa.**', '')
    s = paragraph(s, 'T=224 là kích thước canvas đích.',
        'T=224 là kích thước canvas đích. Kích thước w′, h′ được làm tròn và giới hạn từ 1 đến T pixel. Ảnh và mặt nạ được thu phóng cùng tỷ lệ rồi đặt giữa canvas; mặt nạ giữ tính nhị phân, phần nền được biểu diễn bằng kênh trong suốt.')
    s = paragraph(s, 'Kích thước đích được suy từ tỷ lệ', '')
    s = paragraph(s, 'Chương 2 đã xác định biểu diễn',
        'Bảy bộ đặc trưng được triển khai từ cơ sở toán học ở Chương 2 bằng OpenCV, NumPy và Scikit-image. Mục này nêu tham số, ý nghĩa và kết quả trung gian; Bảng 3.8 và Phụ lục A đối chiếu với hàm thực hiện.')
    s = paragraph(s, 'Đầu vào chung là `processed.image`',
        'Đầu vào chung là ảnh màu 224 × 224 cùng mặt nạ nhị phân khớp vị trí. BirdFeatureExtractor.extract() gọi các bộ trích xuất trên cùng cặp dữ liệu và ghép kết quả theo thứ tự cố định.')
    # Collapse repeated programming-oriented subheadings, keeping scientific results.
    s = re.sub(r'^\*\*[a-e]\. [^\n]+\*\*\n*', '', s, flags=re.M)
    replacements = [
        ('Hàm tự xây dựng `extract_color_features(image, mask)`', 'Global HSV được tính bởi _joint_hsv_histogram() trong app/features/color.py: chuyển ảnh sang HSV, chọn pixel thuộc chim, cộng trọng số bão hòa, làm trơn vòng Hue và chuẩn hóa L1 theo mục 2.1.1.'),
        ('Ảnh BGR và mặt nạ lấy từ kết quả tiền xử lý chung.', 'Global dùng 18 × 4 × 4 bin, tạo 288 giá trị. Hue có miền từ 0 đến 179; Saturation và Value từ 0 đến 255. Trọng số bão hòa dùng 0.10/0.90; hệ số làm trơn Hue là 0.50/0.25/0.25. Đây là tham số trích xuất, khác trọng số kết hợp khoảng cách ở Chương 4.'),
        ('`cv2.COLOR_BGR2HSV` yêu cầu', ''),
        ('Đầu ra Global là `np.ndarray`', 'Đầu ra Global có 288 giá trị không âm, tổng bằng 1 khi vùng hợp lệ; không qua StandardScaler và được so sánh bằng Chi-square.'),
        ('`np.histogramdd()` hỗ trợ', 'Làm trơn vòng Hue giữ hai sắc đỏ ở hai đầu miền màu gần nhau. Global và Spatial dùng chung quy tắc trọng số/L1; thay bộ bin hoặc hệ số làm trơn đòi hỏi cập nhật đồng bộ vector ảnh lưu trữ và ảnh truy vấn.'),
        ('Spatial nằm trong cùng', 'Spatial HSV được triển khai trong extract_color_features() của app/features/color.py, dùng khung bao chim từ mask_bbox().'),
        ('Ảnh HSV 224 × 224 × 3 đã chuyển', 'Khung bao được chia thành ba dải dọc trái–giữa–phải, chia theo trục x của khung bao. Mỗi vùng dùng 12 × 3 × 2 bin; vùng có ít hơn 8 pixel chim trả vector rỗng về khối lượng.'),
        ('Khung bao chim được chia thành', 'Mỗi dải chỉ chọn pixel trong mặt nạ, tạo histogram 72 giá trị; ghép ba vùng với Global được vector màu 504 giá trị.'),
        ('Helper nhận `hsv`,', 'Mỗi vùng đủ pixel được chuẩn hóa L1 riêng; ba vector được ghép theo thứ tự trái → giữa → phải, không chuẩn hóa L1 lại toàn bộ vector màu.'),
        ('`extract_texture_features()` trong', 'GLCM được triển khai trong app/features/texture.py bằng extract_texture_features(), _masked_glcm() và _glcm_properties(). Chỉ những cặp có cả hai pixel thuộc chim được tính; chương trình không dùng GLCM toàn ảnh nền.'),
        ('Ảnh BGR và `binary` lấy', 'Ảnh xám được lượng tử về 32 mức. Bốn độ lệch (dy,dx) là (0,1), (−1,1), (−1,0), (−1,−1). Theo mỗi hướng, chương trình tính Contrast, Energy, Homogeneity, Correlation và Entropy; Mean/Std qua bốn hướng tạo 10 giá trị.'),
        ('Trong `_glcm_properties()`,', 'Năm thống kê được tính trực tiếp từ ma trận đồng xuất hiện và các phân bố biên; Entropy dùng log cơ số 2.'),
        ('10 giá trị thô được chuyển', 'GLCM có 10 giá trị; ghép với Gabor tạo nhóm kết cấu 46 chiều. StandardScaler riêng cho hai bộ được áp dụng trước khi tính Euclidean (mục 3.5).'),
        ('`extract_gabor_features()` trong', 'Gabor được triển khai bởi extract_gabor_features() và _kernel() trong app/features/gabor.py, dùng OpenCV tạo kernel, lọc ảnh và co mặt nạ; NumPy tính trị tuyệt đối đáp ứng cùng Mean/Std.'),
        ('Đầu vào là ảnh BGR và mask chung.', 'Ảnh Gabor có kích thước 128 × 128. Ba bước sóng là 4.0, 8.0, 16.0; sáu hướng cách nhau π/6. Mỗi kernel có σ=0.56λ, γ=0.5, ψ=0.0; cạnh lẻ tương ứng 15,27,55. Hằng ổn định chuẩn hóa kernel là 10⁻⁸.'),
        ('`np.asarray(statistics,dtype=np.float32)`', 'Đầu ra Gabor có 36 giá trị, theo bước sóng tăng rồi hướng tăng; mỗi bộ lọc đóng góp Mean và Std. Vector được chuẩn hóa bằng scaler Gabor ở mục 3.5.'),
        ('`extract_shape_features()` trong', 'BBox Silhouette được triển khai bằng extract_shape_features(), _bbox_normalized_mask() và _silhouette_grid() trong app/features/shape.py. Khung bao loại phần đệm ngoài chim; mặt nạ được đệm vuông rồi chuẩn hóa trước khi tính tỷ lệ diện tích ô.'),
        ('Bộ trích xuất chỉ nhận mask,', 'Bộ trích xuất chỉ dùng mặt nạ, không dùng màu. Mặt nạ theo khung bao được chuẩn hóa về 128 × 128 và chia lưới 8 × 8.'),
        ('Hàm tự xây dựng `extract_hu_moments(mask)`', 'Hu Moments được tính từ mặt nạ nhị phân bằng cv2.moments() và cv2.HuMoments() trong extract_hu_moments(), app/features/hu.py. Bảy giá trị gốc φ được biến đổi signed-log thành ℓ; scaler của tập lưu trữ tạo z dùng so sánh.'),
        ('Mask 224 × 224 từ', 'Mặt nạ 224 × 224 có giá trị 0/1; binaryImage=True yêu cầu mỗi pixel chim có trọng số 1. Bộ trích xuất có 7 thành phần và dùng ngưỡng 10⁻³⁰ cho phép signed-log.'),
        ('`np.abs(raw)>1e-30`', 'Signed-log chỉ áp dụng khi trị tuyệt đối Hu vượt 10⁻³⁰; các thành phần còn lại bằng 0. Các giá trị không hữu hạn được xử lý để vector dùng được; không cắt mọi giá trị hữu hạn vào [−30,30]. Scaler Hu thuộc bước tiếp theo, không thuộc phép tính mômen.'),
        ('Đầu ra extractor là `float32(7,)`', 'Đầu ra Hu có 7 giá trị sau signed-log. CSDL lưu giá trị z đã chuẩn hóa để so sánh; φ và các mômen trung gian dùng giải thích thông tin hình học.'),
        ('`extract_hog_features(image,mask)`', 'HOG được tính trong extract_hog_features(), app/features/hog.py, bằng skimage.feature.hog(). Ảnh được chuyển xám, đặt nền bằng 0, đổi về 160 × 160 rồi tính gradient, histogram ô và chuẩn hóa L2-Hys.'),
        ('Ảnh BGR/mask lấy từ tiền xử lý', 'Ảnh tiền xử lý chung là 224 × 224; kích thước khảo sát HOG riêng là 160 × 160, số hướng 9, ô 16 × 16 và khối 2 × 2 ô. HOG được tính trên ảnh xám, không trên nhiều kênh màu.'),
        ('Tensor trước trải có thứ tự', 'Thứ tự thành phần là khối hàng, khối cột, ô hàng, ô cột và hướng. Số chiều là 2916; không có bước đổi kích thước HOG từ 160 về 224.'),
        ('Ảnh và histogram trung gian được tạo riêng', 'Ảnh HOG chỉ dùng minh họa; đầu ra truy xuất là vector 2916 giá trị không âm. L2-Hys áp dụng riêng từng khối, không phải chuẩn hóa L2 toàn vector; hệ thống không áp StandardScaler cho HOG.'),
        ('**Triển khai xác định và sử dụng tham số chuẩn hóa.**', 'BirdCBIRPipeline.fit_dataset() dùng các vector thô của tập lưu trữ để xác định scaler, rồi dùng vector đã chuẩn hóa để xác định thang khoảng cách.'),
        ('Ở nhánh áp dụng,', ''),
        ('**Minh họa thêm bản ghi và lưu vector.**', 'Nhánh bổ sung trong app/datasets/incremental.py tách prepare() và commit_prepared(): chuẩn bị ảnh/vector bằng scaler hiện hành, kiểm tra lô, sau đó ghi cặp bản ghi ảnh–đặc trưng trong giao dịch.'),
        ('**Đọc vector để truy xuất.**', '**Đọc vector để truy xuất.** Câu truy vấn ORM trong app/retrieval/search.py đọc các ứng viên cùng phiên bản đặc trưng; không lọc theo tên loài.'),
    ]
    for start, replacement in replacements:
        s = paragraph(s, start, replacement)
    s = s.replace('Các tham số này được xác định trên 1402 ảnh của tập lưu trữ hiện tại.', 'Các tham số này được xác định trên 1402 bản ghi tại thời điểm lập chỉ mục (xem mục 3.1).')
    s = s.replace('Toàn bộ giá trị màu của Q1 được cung cấp ở Phụ lục B.', 'Toàn bộ giá trị màu của Q1 nằm trong Q1_VECTOR_VA_ANH_478.csv, được giới thiệu ở Phụ lục B.')
    s = s.replace('Đại lượng và kiểu dữ liệu', 'Đại lượng toán học').replace('; số thực Python', '').replace('; số thực|', '|')
    s = s.replace('|`float64(7,1)`|Bảy φ gốc; `ravel()` đưa về `(7,)` theo thứ tự φ₁…φ₇.|', '|Bảy mômen Hu|Theo thứ tự φ₁…φ₇.|')
    s = s.replace('Ảnh xám 160 × 160, float32, không âm', 'Ảnh xám 160 × 160, không âm')
    # One DDL excerpt for the two tables; the ORM and checking SQL remain.
    s = s.replace('**Đoạn SQL 3.1. Tạo bảng ảnh và các chỉ mục quản lý.**', '**Đoạn SQL 3.1. DDL của hai bảng và các chỉ mục, ràng buộc.**')
    s = s.replace('```\n\n**Đoạn SQL 3.2. Tạo bảng đặc trưng và ràng buộc dữ liệu.**\n\n```sql\n', '\n')
    s = s.replace('Đoạn mã 3.16.', 'Đoạn mã 3.1.').replace('Đoạn SQL 3.3.', 'Đoạn SQL 3.2.')
    s = s.replace('Chi tiết trình tự và tệp lược đồ đầy đủ được lưu cùng tài liệu bàn giao.', 'Lược đồ đầy đủ được cung cấp trong evidence/actual_schema.sql và evidence/orm_create.sql.')
    s = paragraph(s, 'Các kết quả kiểm tra sau được lấy', 'Các kết quả kiểm tra được lấy bằng giao dịch chỉ đọc. Quan hệ xóa dây chuyền được kiểm tra qua định nghĩa khóa ngoại, không bằng thao tác xóa thử trên CSDL đang sử dụng.')
    s = s.replace('Trường species có 33 nhóm metadata: 32 nhãn có tên và nhóm mã 0872 gồm 19 ảnh chưa xác định tên. Bảng đầy đủ ở Phụ lục E giữ nguyên tên do dữ liệu cung cấp.', 'Trường species lưu tên loài, giữ nguyên theo dữ liệu nguồn. Số bản ghi nêu trên gồm cả 19 bản ghi nhập nhầm đã nêu ở mục 3.1.')
    # Upload behavior is distinguished accurately between API and web exception wrappers.
    # Actual section wording may not start with the block title.
    start = s.index('#### 4.2.2.1.')
    end = s.index('#### 4.2.2.2.', start)
    s = s[:start] + '''#### 4.2.2.1. Khối tiếp nhận ảnh truy vấn

Khối nhận tệp tải lên và giải mã thành ảnh màu. Hàm _read_upload() trong app/routes/api.py dùng chung cho web và API: khi kiểu MIME được khai báo, nó phải là image/*; sai kiểu phát sinh HTTP 415, vượt giới hạn 15 MB phát sinh HTTP 413. API giữ các mã này; tuyến web hiện bắt ngoại lệ chung và trả trang thông báo với HTTP 422.

OpenCV giải mã JPEG, PNG, BMP, WebP và TIFF tùy hỗ trợ của bản cài đặt; giao diện chỉ gợi ý PNG/JPG/WebP. Đầu ra là ma trận ảnh cùng thông tin nguồn, chuyển sang tiền xử lý; ảnh không giải mã được không tạo truy vấn.

''' + s[end:]
    s = s.replace('sắp theo thứ tự giảm dần rồi chọn tối đa năm ảnh có điểm cao nhất.', 'sắp theo thứ tự giảm dần rồi chọn K ảnh có điểm cao nhất. K mặc định bằng 5 theo yêu cầu đề; giao diện và API cho chọn 5, 10 hoặc 20.')
    s = s.replace('|Xếp hạng|Điểm của toàn bộ ứng viên|Tối đa năm ảnh có hạng và điểm.|', '|Xếp hạng|Điểm của toàn bộ ứng viên, K|K ảnh có hạng và điểm; K mặc định 5, có thể chọn 5, 10 hoặc 20.|')
    s = s.replace('Các ứng viên được sắp theo S giảm dần và lấy năm ảnh đầu tiên; nếu tập lưu trữ có ít hơn năm ảnh hợp lệ thì chỉ trả số lượng hiện có.', 'Các ứng viên được sắp theo S giảm dần rồi chọn Top-K. K mặc định bằng 5 theo yêu cầu đề; giao diện và API cho chọn 5, 10 hoặc 20. Nếu số ứng viên nhỏ hơn K thì trả số lượng hiện có.')
    s = s.replace('Điểm số được diễn giải theo hàm điểm của hệ thống.', 'S là điểm thiết kế dùng để xếp hạng, không phải xác suất hai ảnh cùng loài.')
    s = s.replace('Điểm này không phải xác suất hai ảnh thuộc cùng loài,', 'S là điểm thiết kế dùng để xếp hạng, không phải xác suất hai ảnh cùng loài,')
    s = paragraph(s, 'Ví dụ xuyên suốt là ảnh chim đỏ có mào Q1,', 'Ví dụ xuyên suốt là ảnh chim đỏ có mào Q1 được tải lên giao diện web. Tệp sử dụng được trích từ reports/chuong_3_4_20261203/source_word/media/image3.png theo evidence/web/capture_manifest.json; đây là vị trí trích tệp, không phải nguồn gốc ảnh. [[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]]. Giao diện trả bốn ảnh có nhãn Cardinalis cardinalis; ảnh nguồn không trùng byte với các tệp đã đối chiếu trong tập lưu trữ. Ví dụ dùng để theo dõi phép tính từ đầu đến cuối.')
    s = paragraph(s, 'Relevance tự động được xác định', 'Relevance tự động được xác định theo nhãn: cùng loài là liên quan, khác loài là không liên quan. Tại thời điểm đánh giá, tên thư mục khớp trường species. Truy vấn đánh giá gồm 1383 ảnh thuộc 32 loài. Tập ứng viên vẫn gồm 1402 bản ghi, nên 19 bản ghi nhập nhầm có thể xuất hiện trong Top-5 và khi đó được tính là không liên quan; mốc ngẫu nhiên dùng mẫu số 1401. Scaler và p95 cũng được ước lượng trên 1402 bản ghi. Kết quả chưa được đánh giá lại sau khi đồng bộ xóa.')
    s = s.replace('tất cả 1383 truy vấn chính và 1402 truy vấn theo nhóm đều thỏa điều kiện.', 'tất cả 1383 truy vấn đều thỏa điều kiện.')
    s = s.replace('**Bảng 4.14. Kết quả leave-one-out với cùng gallery 1402 ảnh.**', '**Bảng 4.14. Kết quả leave-one-out trên 1383 truy vấn của 32 loài.**')
    s = '\n'.join(line for line in s.splitlines() if not line.startswith(('|33 nhóm metadata|', '|Ngẫu nhiên: 33 nhóm|', '|0872 (chưa xác định)|')))
    s = s.replace('Cohort truy vấn', 'Tập truy vấn').replace('32 nhãn có tên', '32 loài').replace('Ngẫu nhiên: 32 nhãn', 'Ngẫu nhiên (kỳ vọng)').replace('đúng cohort', 'đúng tập truy vấn')
    s = s.replace('Metadata nguồn', 'Loài').replace('Năm nhóm nhãn có P@5', 'Các loài có P@5')
    s = s.replace('Phụ lục E ghi đủ 33 nhóm, gồm cả mã chưa xác định.', 'Phụ lục E ghi kết quả của từng loài.')
    s = paragraph(s, 'Các bảng không chứng minh mọi bộ', 'Các kết quả đơn lẻ chưa đủ quyết định bỏ một bộ đặc trưng: cần loại từng bộ khỏi cùng cấu hình cha để đánh giá tính bổ sung. Các bảng hiện có không thay đổi bộ đặc trưng hoặc trọng số đang sử dụng.')
    s = paragraph(s, 'Q1–Q5 được tải lên trang web thật,', 'Q1–Q5 được tải lên trang web, chọn Top-5 và để lật ngang tắt. Các hình là ảnh chụp kết quả thực tế, không ghép thẻ hoặc sửa điểm. Nguồn gốc ảnh và giấy phép cần bổ sung theo mục 4.6.1; các ca được phân tích bằng màu sắc, hoa văn và hình thể quan sát được.')
    s = s.replace('4/5 kết quả mang nhãn Cardinalis cardinalis; theo tên tham chiếu Cardinal, P@5 và AP@5 bằng 0.80.', '4/5 kết quả mang nhãn Cardinalis cardinalis.')
    s = paragraph(s, 'Trường hợp Q1 cùng tên tham chiếu', 'Với Q1, bốn ảnh đầu mang cùng nhãn và ảnh thứ năm khác nhãn nhưng giữ mảng đỏ. Hệ thống so toàn bộ ứng viên để lấy ảnh gần nhất về nội dung, không sử dụng tên loài của truy vấn làm điều kiện lọc.')
    s = s.replace('Thời gian đọc CSDL và thời gian xếp hạng thuộc hai phạm vi khác nhau:', 'Hai khoảng thời gian lớn nhất gắn với cách cài đặt hiện tại: mỗi truy vấn, search_similar_images() đọc lại toàn bộ bản ghi và dựng lại vector, còn rank() tính điểm bằng vòng lặp Python trên từng ứng viên. Lưu vector sẵn trong bộ nhớ và tính dạng ma trận như prototype NumPy là hướng cải thiện.\n\nThời gian đọc CSDL và thời gian xếp hạng thuộc hai phạm vi khác nhau:')
    s = s.replace(' Lượt này không suy thời gian YOLO bằng cách trừ các số đo độc lập.', ' Không suy thời gian YOLO bằng cách trừ các số đo độc lập.')
    s = paragraph(s, 'Giới hạn chính là phân đoạn và tư thế,', 'Giới hạn chính là phân đoạn, tư thế, thông tin bộ phận chưa được mô tả riêng và sự bù trừ giữa các nhóm. Scaler/p95 được xác định trên cùng tập lưu trữ, nên LOO là đánh giá nội bộ, không phải tập kiểm tra độc lập. Liên quan theo nhãn loài khác với tương đồng ngoại hình do người chấm. Định danh Q2–Q5 còn cần nguồn xác nhận; các số liệu chưa được đánh giá lại sau khi đồng bộ xóa 19 bản ghi nhập nhầm. Chưa có truy vấn có định danh chắc chắn thuộc loài nằm ngoài 32 loài. Kết quả dùng riêng từng bộ chưa chứng minh lợi ích tăng thêm của mọi bộ. Hiệu năng hiện chỉ phản ánh Q1 trên một máy, chưa đo tải đồng thời.')
    s = s.replace('1402 ảnh, 1402 bộ vector đúng phiên bản', '1402 ảnh, 1402 bộ vector (gồm 19 bản ghi nhập nhầm, xem mục 3.1) đúng phiên bản')
    s = s.replace('Trang web thực tế sau khi chọn ảnh Q1, trước khi gửi truy vấn.]', 'Trang web thực tế sau khi chọn ảnh Q1, trước khi gửi truy vấn. Số liệu thống kê trên trang chủ phản ánh CSDL trước khi đồng bộ xóa 19 bản ghi nhập nhầm; bộ dữ liệu gồm 32 loài.]')
    s = s.replace(' Bản chụp toàn trang được giữ trong dữ liệu đi kèm.', '').replace('Trong lượt demo,', 'Khi đối chiếu giao diện,')
    s = paragraph(s, 'Trên 1383 truy vấn có nhãn tên,', 'Trên 1383 truy vấn của 32 loài, P@5 đạt 0.8000 và mAP@5 đạt 0.7665. Các ca nhiều màu và cổ dài chỉ ra những giới hạn của biểu diễn và phép kết hợp điểm, là cơ sở để khảo sát cải tiến tiếp theo.')
    s = section(s, '# PHỤ LỤC A.', '# PHỤ LỤC B.', mapping_appendix())
    s = paragraph(s, 'Tệp Q1_VECTOR_VA_ANH_478.csv', 'Tệp Q1_VECTOR_VA_ANH_478.csv chứa đủ 3537 hàng, gồm chỉ số từ 0, giá trị thô của truy vấn, giá trị dùng so sánh của hai ảnh và hiệu. Hai bảng dưới giữ GLCM và Hu; Gabor, Silhouette, HSV và HOG được tra trong CSV để tránh lặp các vector dài.')
    s = section(s, '**Bảng B.2.', '**Bảng B.4.', '')
    s = section(s, '**Bảng D.1.', '## D.1.', 'Đối chiếu độc lập đủ 30 kết quả Q1–Q6 được lưu trong danh_gia/kiem_chung_Q1_Q6.csv; bảng số chi tiết không in lặp trong phụ lục.')
    s = s.replace('# PHỤ LỤC E. KẾT QUẢ THEO NHÓM METADATA', '# PHỤ LỤC E. KẾT QUẢ THEO TỪNG LOÀI')
    s = paragraph(s, 'Tên nhóm được giữ nguyên từ dữ liệu,', 'Bảng E.1 ghi kết quả leave-one-out của từng loài trong 32 loài, cùng điều kiện như mục 4.7.2. Tên loài giữ nguyên theo dữ liệu nguồn.')
    s = s.replace('Số ảnh và chất lượng truy xuất theo từng nhóm.', 'Số ảnh và chất lượng truy xuất theo từng loài.').replace('|Nhãn nguồn|', '|Loài|')
    s = paragraph(s, 'Tái lập từ thư mục dự án', 'Chương trình đánh giá đi kèm đọc vector và tham số đã lưu; lệnh sau mô tả cách tái lập phép đo cũ, không phải xác nhận đã đánh giá lại sau khi đồng bộ xóa:')
    s = paragraph(s, 'CSV configurations.csv ghi', 'CSV configurations.csv ghi kết quả các cấu hình; leave_one_out_per_query.csv ghi từng truy vấn và leave_one_out_theo_nhom.csv ghi kết quả theo loài. Điều kiện q=1 và quy tắc hòa điểm được nêu trong evaluation.json. Các tệp số liệu gốc được giữ nguyên để bảo toàn phép đo trước khi đồng bộ xóa.')
    s = condense(s)
    # Sequential caption labels and every matching in-text reference, separately per type/chapter.
    caption_map = {}
    for kind, pattern in [('Bảng', r'^\*\*Bảng ([A-E34])\.(\d+)\.'), ('Hình', r'^!\[Hình ([34])\.(\d+)\.')]:
        counters = {}
        for m in re.finditer(pattern, s, re.M):
            group = m[1]; counters[group] = counters.get(group, 0) + 1
            caption_map[(kind, f'{group}.{m[2]}')] = f'{group}.{counters[group]}'
    for kind in ['Bảng', 'Hình']:
        s = re.sub(kind + r' ([A-E34]\.\d+)', lambda m: kind+' '+caption_map.get((kind,m[1]),m[1]), s)
    s = s.replace('production', 'đang vận hành')
    s = re.sub(r'\n{3,}', '\n\n', s).strip()+'\n'
    for term in BANNED:
        assert term.casefold() not in s.casefold(), term
    assert not re.search(r'^# CHƯƠNG [12]', s, re.M)
    return s, caption_map


def state_for(s, mapping):
    main, appendix = s.split('# PHỤ LỤC A.', 1)
    return dict(python_main=len(re.findall(r'^```python$',main,re.M)),
        python_appendix=len(re.findall(r'^```python$',appendix,re.M)),
        equations=len(re.findall(r'^\(([34]\.\d+)\)$',s,re.M)),
        figures=len(re.findall(r'^!\[Hình ',s,re.M)),
        tables=len(re.findall(r'^\*\*Bảng ',s,re.M)),
        code_blocks=len(re.findall(r'^```\w+',s,re.M)),
        caption_mapping={kind:{old:new for (k,old),new in mapping.items() if k==kind} for kind in ['Bảng','Hình']})


def snapshot():
    paths=[ROOT/'.env',*(ROOT/'app').rglob('*'),*(ROOT/'models').rglob('*'),*(OUT/'evidence').rglob('*'),*(OUT/'danh_gia').rglob('*')]
    protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file() and '__pycache__' not in p.parts and p!=OUT/'evidence/composition.json'}
    CHECK.mkdir(exist_ok=True)
    (CHECK/'protected_before.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'protected_files':len(protected),'snapshot':str(CHECK/'protected_before.json')}))


def payload():
    old=(BACKUP/(BASE+'.md')).read_text(encoding='utf-8')
    new,mapping=revise_main(old)
    equations=lambda s:re.findall(r'\$\$\n(.*?)\n\$\$\s*\(([34]\.\d+)\)',s,re.S)
    assert equations(old)==equations(new), 'Equations changed'
    appendix=new[new.index('# PHỤ LỤC A.'):]
    handoff='''# Ghi chú chỉnh lý Chương 3–4

Báo cáo trình bày bộ dữ liệu gồm 32 loài. Tại thời điểm đo, CSDL có 1402 bản ghi, gồm 1383 bản ghi thuộc 32 loài và 19 bản ghi nhập nhầm thư mục. Ảnh nhập nhầm đã được loại khỏi nguồn nhưng bản ghi và vector chưa đồng bộ xóa. Tất cả số liệu, scaler/p95, dung lượng, thời gian và hình giao diện vẫn phản ánh trạng thái đó; không chạy lại đánh giá và không thay số liệu.

Phân tích chính giữ 1383 truy vấn; tập ứng viên vẫn có 1402 bản ghi. Mốc ngẫu nhiên dùng mẫu số 1401. Báo cáo bỏ các hàng kết quả bổ sung không thuộc phạm vi 32 loài và giữ nguyên các số còn lại.

Chương 3 chỉ giữ DDL, truy vấn ORM đọc ứng viên và SQL kiểm tra. Phụ lục A thay mã chi tiết bằng bảng công thức–mã nguồn; Phụ lục B giữ GLCM/Hu, dẫn CSV cho vector còn lại; Phụ lục D dẫn CSV kiểm chứng, giữ SQL và vector mẫu. Các công thức, hình, ví dụ Q1, các ca Q2–Q5 và số đo thời gian được giữ.

Ảnh truy vấn và kết quả trong Word là ảnh chụp giao diện web thực tế đã có; không dựng lại thẻ ảnh hoặc thay điểm. Vị trí trích tệp Q1 trong hồ sơ không chứng minh nguồn gốc ảnh. [[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]].

Không sửa app/, CSDL, .env, scaler/p95 hoặc số liệu trong danh_gia/ và evidence/. Chỉ evidence/composition.json được cập nhật để dựng Word; hồ sơ kiểm tra mới nằm riêng trong _kiem_tra_sau_sua/. Các bản trước chỉnh lý được lưu trong _backup_truoc_sua/.

Chương 1–2 không được chỉnh sửa. Cụm “khoảng 200 loài, 1400 ảnh” ở hai chương đó lệch với phạm vi 32 loài; cần người biên soạn xử lý riêng trước khi ghép bản toàn văn.
'''
    updates={OUT/(BASE+'.md'):new,OUT/'PHU_LUC_A_E.md':appendix,OUT/'BAN_GIAO_KHAC_PHUC.md':handoff,
             OUT/'evidence/composition.json':json.dumps(state_for(new,mapping),ensure_ascii=False,indent=2)+'\n'}
    patch=['*** Begin Patch']
    for path,content in updates.items():
        before=path.read_text(encoding='utf-8')
        if before==content:continue
        lines=list(difflib.unified_diff(before.splitlines(),content.splitlines(),n=3))[2:]
        patch.append('*** Update File: '+str(path))
        patch.extend('@@' if line.startswith('@@') else line for line in lines)
    patch.append('*** End Patch')
    print(json.dumps({'patch':'\n'.join(patch),'counts':state_for(new,mapping)},ensure_ascii=False))


if __name__=='__main__':
    if '--snapshot' in sys.argv:snapshot()
    else:payload()
