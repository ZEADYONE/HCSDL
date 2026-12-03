"""Reorient Chapter 3 to verified implementation; preserve Chapter 4 evidence."""
from pathlib import Path
import re,json,hashlib
OUT=Path(__file__).resolve().parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_20261203';ORIGINAL=OUT.parent/'chuong_3_4_20261203'
BASE='BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN'

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def table(headers,rows):
    clean=lambda x:str(x).replace('|',' / ').replace('\n','; ')
    return '\n|'+'|'.join(map(clean,headers))+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(map(clean,r))+'|' for r in rows)+'\n'
def get_table(md,label):
    pos=md.index('**Bảng '+label+'.');tail=md[pos:];start=tail.index('\n|')
    return re.match(r'\n(?:\|[^\n]*\n)+',tail[start:])[0]
def paragraph(md,start):return next(p for p in md.splitlines() if p.startswith(start))
def before(md,heading,addition):return md.replace(heading,addition+'\n\n'+heading,1)

def main():
    old=(PREV/'BAO_CAO_CHUONG_3_4_TIEU_LUAN.md').read_text(encoding='utf-8')
    excerpts=load(OUT/'evidence/source_excerpts.json')
    p={
        'HSV_EXAMPLE':paragraph(old,'Tại pixel (x,y)'),
        'SPATIAL_EXAMPLE':paragraph(old,'Khung bao cuối của Q1'),
        'GLCM_PAIR':paragraph(old,'Một cặp pixel thật'),
        'SIL_EXAMPLE':paragraph(old,'Ô hàng 3, cột 3'),
        'HU_CENTROID':paragraph(old,'Q1 có m00='),
        'HOG_PIXEL':paragraph(old,'Pixel (y,x)='),
        'GLCM_VALUES':get_table(old,'3.2'),
        'GABOR_VALUES':get_table(old,'3.3'),
        'HU_VALUES':get_table(old,'3.4'),
        'HOG_CELL_VALUES':get_table(old,'3.5'),
    }
    p['CROSSWALK_IMPLEMENTATION']=table(['Bộ đặc trưng','Mục Chương 2','Hàm nhóm / module','Hàm thư viện chính'],[
        ['Global HSV','2.1.1','extract_color_features(); _joint_hsv_histogram() — app.features.color','cv2.cvtColor; np.histogramdd; np.roll'],
        ['Spatial HSV','2.1.2','Cùng hàm màu; mask_bbox() — app.preprocessing.core','np.linspace; np.zeros_like; np.concatenate'],
        ['GLCM','2.2.1','extract_texture_features(); _masked_glcm(); _glcm_properties() — app.features.texture','cv2.cvtColor; np.add.at; np.sum; np.log2'],
        ['Gabor','2.2.2','extract_gabor_features(); _kernel() — app.features.gabor','cv2.getGaborKernel; cv2.filter2D; cv2.erode'],
        ['BBox Silhouette','2.3.1','extract_shape_features(); _bbox_normalized_mask(); _silhouette_grid() — app.features.shape','cv2.resize; np.array_split; np.mean'],
        ['Hu Moments','2.3.2','extract_hu_moments() — app.features.hu','cv2.moments; cv2.HuMoments; np.log10'],
        ['HOG','2.3.3','extract_hog_features() — app.features.hog','cv2.cvtColor; cv2.resize; skimage.feature.hog']])
    implementation=(OUT/'tools/feature_implementation.md.in').read_text(encoding='utf-8')
    for key,value in p.items():implementation=implementation.replace('@@'+key+'@@',value)
    start=old.index('## 3.4. ');end=old.index('## 3.5. ')
    result=old[:start]+implementation+'\n\n'+old[end:]
    # Acquisition and EXIF: actual calls, input types and common query/gallery decoder.
    acquisition='''**Triển khai đọc và giải mã ảnh.** `load_image()` trong `app.preprocessing.core` nhận đường dẫn `str` hoặc `Path`, đọc byte bằng NumPy để hỗ trợ đường dẫn Unicode. `decode_image()` nhận `bytes` từ ảnh tải lên; cả hai gọi `_decode_oriented()`, nên không dùng hai cách giải mã độc lập.

@@CODE_LOAD@@

@@CODE_DECODE@@

`np.fromfile(...,dtype=np.uint8)` hoặc `np.frombuffer()` tạo mảng byte một chiều; `cv2.imdecode(...,cv2.IMREAD_UNCHANGED)` giải mã về ảnh xám, BGR hoặc BGRA, giữ alpha. Đây là kích thước nguồn H × W, chưa phải 224 × 224. `_to_uint8()` thống nhất kiểu sau giải mã; `bgr_and_alpha()` tách ảnh ba kênh và alpha để các bước sau nhận cấu trúc nhất quán.

@@CODE_EXIF@@

Pillow `Image.open(BytesIO(data))` đọc metadata, `getexif().get(274,1)` lấy mã hướng hoặc mặc định 1. `_decode_oriented()` dùng `cv2.flip()`, `cv2.rotate()` hoặc `cv2.transpose()` theo mã này; TIFF được nhận biết để tránh biến đổi lần hai sau bộ giải mã. Các hàm này làm theo EXIF, không đoán đầu–đuôi bằng hình thể. `normalize_orientation()` trong `app.preprocessing.orientation` chỉ lật ảnh và mask khi đối số `flip_horizontal=True`; mặc định và các ví dụ của báo cáo đều giữ hướng đã giải mã.'''
    result=before(result,'![Hình 3.2.',acquisition)
    segmentation='''**Triển khai nhánh phân đoạn.** `preprocess_array()` nhận ảnh đã giải mã, các cờ `already_preprocessed`, `flip_horizontal`, đối tượng phân đoạn và `settings`. Với ảnh truy vấn, `already_preprocessed=False` nên dùng `YoloBirdSegmenter.segment()`; với ảnh đã xử lý, alpha được ưu tiên hoặc `infer_foreground_mask()` ước lượng nền gần hằng. Cả hai nhánh cùng đi đến `normalize_bird()`:

@@CODE_PREPROCESS@@

`YoloBirdSegmenter._load()` nạp mô hình bằng `ultralytics.YOLO(str(self.settings.yolo_model))` và dùng lại trong đối tượng. Trong `segment()`, lời gọi thực tế là:

@@CODE_SEGMENT@@

`source` là ảnh BGR H × W × 3; `conf=0.001` là ngưỡng thu nhận ứng viên, `retina_masks=True` yêu cầu mask chi tiết, `verbose=False` tắt log suy luận. `[0]` lấy kết quả của ảnh đầu vào duy nhất. Không có đối số `imgsz=224` trong lời gọi này. Chương trình đưa các Tensor `boxes.cls`, `boxes.conf`, `masks.data` về NumPy qua `detach().cpu().numpy()`; giữ nhãn bird có confidence ≥ `settings.yolo_confidence=0.05`. Mask sai kích thước nguồn được resize tuyến tính trước ngưỡng 0.5.

@@CODE_SELECT_MASK@@

`binary` là `bool(H,W)`; `mean()` tạo tỷ lệ diện tích, `np.sqrt()` thực hiện tiêu chí lựa chọn dưới đây và `max(candidates,key=lambda item:item[0])[1]` trả mask ứng viên có điểm lớn nhất. Mask này được truyền sang làm sạch, không lưu confidence thành một đặc trưng nhận diện loài.'''
    result=before(result,'Đầu vào của mô hình phân đoạn',segmentation)
    cleanup='''**Các hàm làm sạch và kiểm tra.** Trong `app.preprocessing.core`, `clean_mask(mask,kernel_size)` chuyển mask sang `uint8` 0/1; `size` lấy từ cấu hình, được điều chỉnh thành số lẻ dương. Cấu hình hiện tại là 3. Hai lời gọi OpenCV thực tế là:

@@CODE_CLEAN@@

Đầu vào/đầu ra hai phép hình thái có cùng H × W; `iterations=1` chỉ thực hiện mỗi phép một lần. Helper trả `bool` cho `validate_mask()`. Hàm kiểm tra dùng `mask_bbox()` và diện tích để xét kích thước tối thiểu; phần kiểm tra liên thông gọi:

@@CODE_COMPONENTS@@

Hàm OpenCV trả số nhãn, ảnh nhãn, ma trận thống kê và trọng tâm; chương trình chỉ giữ số nhãn và `component_stats`. Theo chữ ký API, đối số vị trí thứ hai là đầu ra `labels`, không phải `connectivity`; lời gọi hiện tại không truyền `connectivity` tường minh, nên dùng chế độ liên thông mặc định 8 của thư viện. Cột `CC_STAT_AREA` là diện tích từng thành phần, hàng 0 là nền nên bị loại. Ngưỡng `max(4,int(area*0.001))` chỉ giữ những thành phần đáng kể. Đầu ra cuối là đối tượng `MaskQuality` gồm tính hợp lệ, tỷ lệ diện tích, số thành phần, dấu hiệu biên và q; nếu không hợp lệ, `normalize_bird()` dừng bằng ngoại lệ trước trích xuất.'''
    result=before(result,'Chỉ số q mô tả',cleanup)
    geometry='''**Triển khai cắt, đổi kích thước và đặt giữa.** `normalize_bird()` nhận ảnh BGR, mask và cấu hình. `mask_bbox()` dùng `np.nonzero()` lấy các tọa độ, min/max tạo bbox nửa mở; `_padded_bbox()` mở rộng theo `bbox_padding=0.10`, dùng `np.ceil()` và giới hạn theo biên ảnh. Ảnh và mask được cắt bằng cùng lát chỉ mục:

@@CODE_CROP@@

`crop_image` có shape `(h,w,3)`, `crop_mask` có shape `(h,w)` và đã sao chép để xử lý độc lập. Lời gọi resize giữ cùng kích thước đích cho hai mảng nhưng dùng hai cách nội suy:

@@CODE_RESIZE@@

Các đối số `(new_width,new_height)` của OpenCV theo thứ tự rộng–cao, khác thứ tự shape NumPy. Kích thước được suy từ `config.target_size=224` và công thức thu phóng, không truyền cứng cả hai cạnh để kéo giãn hình chim. Bước đặt giữa dùng NumPy:

@@CODE_PAD@@

`canvas` là `uint8(224,224,3)`, `canvas_mask` là `bool(224,224)`; phần ngoài đối tượng nhận 0. `rgba_image()` dùng `cv2.cvtColor(...,cv2.COLOR_BGR2BGRA)` rồi gán alpha từ mask×255 khi ghi PNG. `ProcessedBird` trả đồng thời ảnh nguồn, ảnh chuẩn hóa, mask, chất lượng và hai mảng crop; `BirdCBIRPipeline.process()` truyền cặp ảnh/mask chuẩn hóa vào `BirdFeatureExtractor.extract()`.'''
    result=before(result,'Kích thước 224 × 224 thuộc',geometry)
    scaling='''**Triển khai xác định và sử dụng tham số chuẩn hóa.** `BirdCBIRPipeline.fit_dataset()` trong `app.pipeline` nhận danh sách `FeatureBundle` thô của những ảnh hợp lệ, không nhận ảnh truy vấn tại thời điểm tìm kiếm. Các lời gọi trung tâm là:

@@CODE_PIPELINE@@

`FeatureNormalizers.fit()` trong `app.features.normalization` nhập `StandardScaler` từ `sklearn.preprocessing`. Ví dụ nhánh GLCM:

@@CODE_FIT_GLCM@@

`np.stack()` tạo ma trận N × 10 từ `texture[28:38]`; scaler Gabor nhận N × 36 từ `texture[38:]`, scaler Hu nhận N × 7 signed-log từ `shape[64:71]`. `StandardScaler()` dùng mặc định `with_mean=True`, `with_std=True`, xác định `mean_`, `var_`, `scale_` theo từng cột. Bộ tham số đang triển khai được xác định trên 1402 ảnh hợp lệ của tập lưu trữ, không phải một holdout độc lập.

Ở nhánh áp dụng, `FeatureNormalizers.transform()` sao chép mảng trước khi thay các lát số học:

@@CODE_SCALE@@

@@CODE_SCALE_HU@@

`reshape(1,-1)` biến vector thành ma trận một hàng đúng giao diện scaler; `[0]` lấy lại vector sau transform. Gabor được xử lý tương tự trên phần còn lại của kết cấu. Hàm trả `FeatureBundle` đã kiểm tra, giữ nguyên HSV, LBP, Silhouette và HOG ngoài các lát được chuẩn hóa. Nó không gọi `fit()` khi xử lý một truy vấn.

@@CODE_SAVE_SCALERS@@

`save(directory)` dùng `joblib.dump()` lưu ba scaler đã có tham số. `FeatureNormalizers.load(directory)` dùng `joblib.load()` nạp chúng; lớp pipeline truy vấn khởi tạo bằng:

@@CODE_LOAD_ARTIFACTS@@

`config.scaler_dir` và `config.distance_stats_path` là vị trí tệp đã xác định, không phải tham số tính lại từ ảnh mới. Trong `search_similar_images()`, `pipeline.process()` tạo đặc trưng thô rồi `pipeline.normalize(extracted.features)` gọi transform. Nhánh bổ sung dữ liệu cũng dùng cùng scaler đã nạp; nhánh rebuild mới fit lại trên tập ảnh hợp lệ trước lưu. Cách tách này duy trì hệ quy chiếu chung cho ảnh lưu trữ và truy vấn.'''
    result=before(result,'### 3.6.1.', '') if False else result
    result=before(result,'## 3.6. ',scaling)
    dbconnect='''**Kết nối PostgreSQL và tạo lược đồ.** `app.database` lấy cấu hình bằng `get_settings()`, tạo engine và bộ sinh session:

@@CODE_CONNECT@@

`settings.database_url` là chuỗi cấu hình đọc tại thời gian chạy; giá trị và thông tin đăng nhập không được đưa vào báo cáo. `create_engine()` của SQLAlchemy nhận chuỗi này, tạo đối tượng `Engine`; `pool_pre_ping=True` kiểm tra kết nối trong pool trước sử dụng, không phải lệnh truy vấn tương đồng. `sessionmaker()` trả bộ tạo `Session` gắn engine; `autoflush=False` không tự flush trước mọi truy vấn, `expire_on_commit=False` giữ thuộc tính đối tượng sau commit.

`create_tables()` do nhóm xây dựng trong cùng module nhập hai model để đăng ký metadata, rồi gọi:

@@CODE_TABLES@@

`Base` kế thừa `sqlalchemy.orm.DeclarativeBase`; `create_all(bind=engine)` dùng các model để phát lệnh tạo bảng/chỉ mục còn thiếu. Nó không phải cơ chế di trú tự sửa toàn bộ bảng đã tồn tại. Hai model ở `app.models.image` và `app.models.feature` xác định những trường, khóa và quan hệ trong ERD dưới đây; các vector được khai báo bằng `mapped_column(ARRAY(REAL),nullable=False)` của dialect PostgreSQL.'''
    result=before(result,'### 3.6.2.',dbconnect)
    dbio='''**Minh họa thêm bản ghi và lưu vector.** Nhánh bổ sung dùng `prepare()` và `commit_prepared()` trong `app.datasets.incremental`. `prepare()` nhận session, thư mục nguồn, nơi ảnh xử lý và cấu hình; dùng `BirdCBIRPipeline.process()/normalize()` tạo các vector với scaler đã nạp. `commit_prepared()` đọc lô đã chuẩn bị, kiểm cấu trúc/phiên bản/giá trị hữu hạn trước khi tạo model. Phần tạo một cặp bản ghi thực tế là:

@@CODE_INSERT@@

`row` là metadata của ảnh đã xử lý; `arrays['color']`, `arrays['texture']`, `arrays['shape']` là các ma trận lô kích thước B × 504, B × 74 và B × 2987, cùng thứ tự ảnh. `index` chọn một hàng; `astype(float).tolist()` đổi mảng NumPy thành danh sách số cho ORM, PostgreSQL lưu vào REAL[]. `record.feature=ImageFeature(...)` gắn vector với ảnh qua quan hệ một–một; `session.add(record)` đưa đồ thị đối tượng vào session, chưa đồng nghĩa giao dịch đã commit. Các ảnh đã có được kiểm tra trùng đường dẫn và tính tương thích thay vì tạo thêm bản ghi không kiểm soát.

**Kiểm tra hợp lệ và giao dịch.** `FeatureBundle.validate()` trong `app.features.extractor` kiểm chiều và giá trị hữu hạn trước dùng vector:

@@CODE_VALIDATE@@

Đầu vào là ba `np.ndarray`; hàm trả lại chính `FeatureBundle` nếu hợp lệ, hoặc phát ngoại lệ khi sai shape/NaN/vô cực. Phiên bản cũng được kiểm trước chuẩn bị lô; ở nhánh đọc tìm kiếm, chỉ những `ImageFeature.feature_version` khớp cấu hình mới được nạp. Những kiểm tra này thuộc ứng dụng, không phải ràng buộc CHECK chiều/hữu hạn tự có ở kiểu REAL[].

Trong khối giao dịch của `commit_prepared()`, chương trình flush để có dữ liệu kiểm tra trước commit:

@@CODE_FLUSH@@

`session.flush()` gửi các thay đổi đang chờ tới PostgreSQL trong giao dịch hiện tại, có thể cấp id nhưng chưa xác nhận giao dịch. `read_records(session)` đọc lại các bản ghi để kiểm tính nhất quán. Sau khi các kiểm tra hoàn tất, nhánh thành công gọi:

@@CODE_COMMIT@@

Trong nhánh `except Exception` của cùng hàm, thao tác thực tế là:

@@CODE_ROLLBACK@@

`commit()` xác nhận cả lô; `rollback()` hủy các thay đổi DB chưa commit rồi `raise` chuyển lỗi lên tầng gọi. Việc này không hoàn tác các tệp PNG và scaler ngoài DB như một giao dịch phân tán. Nhánh rebuild có trình tự `index_dataset() → pipeline.fit_dataset() → gán các vector → session.commit()`; CLI chỉ cho rebuild khi DB rỗng. Nhánh append không fit lại scaler/p95, tránh trộn vector theo hai hệ chuẩn hóa.

**Đọc vector để truy xuất.** `search_similar_images()` trong `app.retrieval.search` nhận session, `image_data:bytes`, cấu hình và `top_k=5`. Câu truy vấn ORM hiện tại là:

@@CODE_READ@@

`select(ImageRecord)` xác định đối tượng ảnh, `join(ImageFeature)` chỉ lấy ảnh có bộ vector; `where()` lọc phiên bản, không lọc loài. `joinedload(ImageRecord.feature)` nạp quan hệ đặc trưng cùng lượt dữ liệu; `session.scalars(...).all()` trả danh sách model ảnh. Với từng model, ba danh sách REAL[] được đổi lại thành mảng:

@@CODE_VECTOR_READ@@

Ba đối số này được đặt trong `FeatureBundle(...)` theo thứ tự màu, kết cấu, hình dạng; `.validate()` bảo đảm có thể so sánh trước `pipeline.rank()`. Đầu ra truy vấn CSDL vì vậy là dữ liệu ứng viên, không phải Top-5 đã được PostgreSQL tính sẵn. Khối tính khoảng cách và sắp xếp thực hiện trong ứng dụng như Chương 4.'''
    result=before(result,'### 3.6.5.',dbio)
    # Keep ERD/schema/value tables; enrich the system function table rather than diagram node labels.
    original_functions=get_table(result,'4.1')
    functions=table(['Khối','Dữ liệu vào → ra','Hàm nhóm / module','Chức năng'],[
        ['Tiền xử lý','bytes/mảng ảnh → ProcessedBird','decode_image(); preprocess_array(); normalize_bird() — app.preprocessing.core','Phân đoạn, kiểm mask, chuẩn hóa ảnh.'],
        ['Trích xuất','Ảnh/mask → FeatureBundle thô','BirdFeatureExtractor.extract() — app.features.extractor','Gọi bảy bộ theo cùng quy trình.'],
        ['Chuẩn hóa','Bundle thô + tham số → bundle so sánh','FeatureNormalizers.transform() — app.features.normalization; BirdCBIRPipeline.normalize() — app.pipeline','Dùng thống kê đã lưu, không fit truy vấn.'],
        ['Cơ sở dữ liệu','Session → model ảnh và vector','search_similar_images() — app.retrieval.search; ImageRecord/ImageFeature','Đọc ứng viên cùng phiên bản.'],
        ['So sánh','Hai bundle → GroupDistances','component_distances(); chi_square_distance(); euclidean_distance() — app.retrieval.similarity','Đo từng bộ rồi kết hợp nhóm.'],
        ['Kết hợp','Khoảng cách/p95/q → điểm','DistanceRange.normalize(); effective_weights(); similarities() — app.retrieval.similarity','Cân thang, trọng số và chuyển D sang S.'],
        ['Xếp hạng','Điểm ứng viên → Top-5','BirdCBIRPipeline.rank() — app.pipeline; search_similar_images()','Sắp điểm, chọn và liên kết ảnh hiển thị.']])
    result=result.replace(original_functions,functions,1)
    result=before(result,'### 4.3.2.','''**Hàm thực hiện.** `chi_square_distance()` trong `app.retrieval.similarity` nhận hai đoạn histogram cùng chiều, lấy từ `query.color` và `candidate.color` sau khi đã chọn đúng Global hoặc từng vùng Spatial. Hàm ép `float64` để tính toán, trả một số thực Python; đối số `EPSILON=1e-10` là hằng module:

@@CODE_CHI@@

Trong `component_distances()`, `JOINT_DIM=288` xác định đoạn Global, `SPATIAL_REGION_DIM=72` và `SPATIAL_REGIONS=3` xác định ba đoạn Spatial. Hàm được gọi riêng trên từng đoạn, rồi các khoảng cách vùng được lấy trung bình như công thức nêu trên.''')
    result=before(result,'### 4.3.3.','''**Hàm thực hiện.** `euclidean_distance()` trong cùng module nhận hai vector đã ở cùng hệ chuẩn hóa và trả một `float`:

@@CODE_EUCLIDEAN@@

`np.asarray(...,dtype=np.float64)` chuyển kiểu phục vụ phép trừ và `np.linalg.norm()` tính norm L2 của hiệu một chiều. `component_distances()` chọn các lát GLCM, Gabor, Silhouette, Hu và HOG theo layout ở mục 3.6.3; không chuyển GLCM thô để trừ trực tiếp với GLCM z đã lưu.''')
    result=before(result,'## 4.4.','''**Triển khai kết hợp nhóm.** `component_distances(query,candidate,settings)` trong `app.retrieval.similarity` nhận hai `FeatureBundle` đã chuẩn hóa và bộ cấu hình. Chẳng hạn khoảng cách màu được kết hợp bằng dòng mã:

@@CODE_GROUP_COLOR@@

Các biến `joint_color`, `spatial_color` lấy từ những lời gọi Chi-square trước đó; `config` là `Settings`, không phải trọng số fit riêng cho cặp ảnh. Với kết cấu và hình dạng, hàm nhân các biến khoảng cách Euclidean tương ứng với `texture_*_weight` và `shape_*_weight`, rồi trả `GroupDistances(color,texture,shape)` gồm ba số thực. Những phép cộng này chính là các công thức nhóm vừa nêu, không có bước phân loại loài.''')
    result=before(result,'### 4.4.2.','''**Hàm thực hiện.** `DistanceRange.normalize(value)` trong `app.retrieval.similarity` nhận một khoảng cách nhóm và dùng thuộc tính p95 đã nạp của nhóm đó:

@@CODE_P95@@

`np.clip()` giới hạn kết quả chia vào [0,1]; không có phép trừ p5. `DistanceScaling.normalize(distances)` gọi helper cho màu, kết cấu và hình dạng rồi trả `GroupDistances` mới. `DistanceScaling.load()` nạp p5/p95 từ tệp JSON đã lưu; `fit_distance_scaling()` chỉ được dùng ở bước xác định thống kê của tập lưu trữ, lấy cặp bằng `np.random.default_rng()` và phân vị bằng `np.percentile()` như mô tả phía trên.''')
    result=before(result,'### 4.4.3.','''**Hàm thực hiện.** `effective_weights(mask_quality,settings)` nhận q từ `processed.quality.quality_score` và các trọng số cơ sở của cấu hình. Phần tính thực tế là:

@@CODE_WEIGHTS@@

`np.asarray(...,dtype=np.float64)` tạo ba hệ số; q được giới hạn trước nhân Shape. Khi tổng dương, phép chia tổng trả các hệ số chuẩn hóa trong dictionary `color/texture/shape`; nếu tổng quá nhỏ, hàm có nhánh dự phòng chia đều. Với cấu hình 0.4/0.3/0.3 hiện tại, tổng luôn dương và công thức W(q) ở trên áp dụng trực tiếp.''')
    result=before(result,'## 4.5.','''**Hàm thực hiện.** `similarities(distances,scaling,weights)` nhận ba khoảng cách, đối tượng thống kê đã nạp và dictionary W(q). Hàm trả tuple bốn `float` theo thứ tự điểm tổng, màu, kết cấu, hình dạng:

@@CODE_SCORE@@

`normalized` là ba khoảng cách sau p95, không phải vector đặc trưng. Điểm tổng đầu tuple dùng sắp xếp; ba điểm còn lại dùng giải thích trên giao diện và trong các bảng thực nghiệm. Không có phép lấy nhãn loài hoặc xác suất classifier trong hàm này.''')
    ranking='''**Hàm điều phối và sắp xếp.** `BirdCBIRPipeline.rank()` trong `app.pipeline` nhận bundle truy vấn, danh sách bundle ứng viên, `mask_quality` và `top_k`. Hàm xác định W(q) một lần cho truy vấn, duyệt từng ứng viên và gọi đúng chuỗi:

@@CODE_DISTANCE_CALL@@

`self.distance_scaling` được nạp cùng scaler, `self.settings` cung cấp trọng số và `weights` là kết quả `effective_weights()`. Mỗi tuple điểm được đặt trong `RankedFeature`, giữ `candidate_index` để liên kết lại model ảnh. Sau vòng lặp:

@@CODE_TOP5@@

`list.sort()` của Python sắp tại chỗ theo `similarity`, `reverse=True` là giảm dần; lát cắt lấy tối đa `top_k` phần tử. `search_similar_images()` có mặc định `top_k=5`, dùng `candidate_index` để lấy id, tên tệp và ảnh từ danh sách bản ghi. Đây là quét toàn bộ rồi sắp xếp chính xác theo hàm điểm, không phải cây nhị phân, k-means hoặc ANN. Khi điểm bằng nhau, sort ổn định giữ thứ tự đầu vào; câu đọc DB hiện không có ORDER BY nên chưa có quy tắc hòa điểm cố định theo id.'''
    result=before(result,'## 4.6.',ranking)
    # The actual examples and metrics must remain byte-for-byte unchanged (before relinking assets).
    tail_old=old[old.index('## 4.6.'):];tail_new=result[result.index('## 4.6.'):]
    assert tail_old==tail_new
    result=result.replace('bằng công thức ở mục 3.4.7.','theo công thức ở mục 2.3.3 và cách triển khai ở mục 3.4.7.',1)
    # Only implementation-specific mathematics remains in Chapter 3; Chapter 4 IDs remain unchanged.
    chapter3,chapter4=result.split('# CHƯƠNG 4.',1)
    equation_map={};count=0
    def renumber(match):
        nonlocal count
        count+=1;equation_map[match[1]]=f'3.{count}';return f'(3.{count})'
    chapter3=re.sub(r'\((3\.\d+)\)',renumber,chapter3)
    assert count==6,count
    # Number tables in reading order and update references atomically.
    labels=re.findall(r'\*\*Bảng (3\.\d+)\.',chapter3)
    table_map={old:f'3.{j}' for j,old in enumerate(labels,1)}
    chapter3=re.sub(r'Bảng (3\.\d+)(?=[. ,])',lambda m:'Bảng '+table_map[m[1]],chapter3)
    result=chapter3+'# CHƯƠNG 4.'+chapter4
    code_counts={3:0,4:0};used=[]
    code_titles={
        'LOAD':'load_image() đọc dữ liệu ảnh nguồn','DECODE':'_decode_oriented() giải mã bằng OpenCV','EXIF':'Đọc mã định hướng EXIF bằng Pillow',
        'PREPROCESS':'preprocess_array() chọn nhánh tiền xử lý','SEGMENT':'Lời gọi suy luận trong YoloBirdSegmenter.segment()',
        'SELECT_MASK':'Tính điểm lựa chọn một mặt nạ ứng viên','CLEAN':'clean_mask() áp dụng Opening và Closing',
        'COMPONENTS':'validate_mask() đọc thống kê thành phần liên thông','CROP':'normalize_bird() cắt theo bbox có đệm',
        'RESIZE':'normalize_bird() đổi kích thước ảnh và mask','PAD':'normalize_bird() đặt giữa canvas',
        'COLOR_CALL':'extract_color_features() gọi nhánh Global HSV','HSV_HIST':'_joint_hsv_histogram() cộng trọng số vào histogram',
        'HSV_SMOOTH':'Làm trơn vòng Hue và chuẩn hóa L1','SPATIAL':'Chia vùng bbox và tính ba histogram Spatial',
        'GLCM_QUANT':'Lượng tử xám và tổng hợp thống kê bốn hướng','GLCM_PAIR':'_masked_glcm() chỉ đếm cặp hợp lệ',
        'GLCM_STATS':'_glcm_properties() tính ba thống kê đầu','GLCM_SPECIAL':'Correlation, Entropy và quy tắc số học',
        'GABOR_KERNEL':'_kernel() tạo và chuẩn hóa bộ lọc Gabor','GABOR_IMAGE':'Chuẩn bị ảnh và mask cho Gabor',
        'GABOR_FILTER':'Co mask, lọc ảnh và thống kê đáp ứng','SIL_PREP':'_bbox_normalized_mask() chuẩn hóa hình học',
        'SIL_GRID':'_silhouette_grid() tính tỷ lệ từng ô','HU':'extract_hu_moments() tính Hu và signed-log',
        'HOG':'extract_hog_features() gọi HOG của Scikit-image','PIPELINE':'fit_dataset() xác định các thống kê của tập ảnh',
        'FIT_GLCM':'FeatureNormalizers.fit() tạo scaler GLCM','SCALE':'transform() áp dụng scaler lên GLCM',
        'SCALE_HU':'transform() áp dụng scaler lên Hu signed-log','SAVE_SCALERS':'Lưu ba scaler đã xác định',
        'LOAD_ARTIFACTS':'from_saved_artifacts() nạp tham số cho truy vấn','CONNECT':'Tạo engine và bộ sinh session SQLAlchemy',
        'TABLES':'create_tables() tạo bảng từ metadata model','INSERT':'commit_prepared() tạo ảnh và bộ vector liên kết',
        'VALIDATE':'FeatureBundle.validate() kiểm chiều và giá trị hữu hạn','FLUSH':'Gửi dữ liệu chờ và đọc kiểm tra trong giao dịch',
        'COMMIT':'Xác nhận giao dịch sau các kiểm tra','ROLLBACK':'Nhánh xử lý lỗi hủy giao dịch chưa xác nhận',
        'READ':'search_similar_images() đọc ứng viên đúng phiên bản','VECTOR_READ':'Khôi phục ba mảng REAL[] thành FeatureBundle',
        'CHI':'chi_square_distance() tính khoảng cách histogram','EUCLIDEAN':'euclidean_distance() tính norm hiệu hai vector',
        'GROUP_COLOR':'component_distances() kết hợp khoảng cách màu','P95':'DistanceRange.normalize() cân thang khoảng cách',
        'WEIGHTS':'effective_weights() tính trọng số hiệu dụng','SCORE':'similarities() tạo điểm tổng và ba điểm nhóm',
        'DISTANCE_CALL':'rank() so sánh một ứng viên với truy vấn','TOP5':'rank() sắp giảm dần và chọn Top-K'}
    splitpos=result.index('# CHƯƠNG 4.')
    def code(match):
        key=match[1];chapter=3 if match.start()<splitpos else 4
        code_counts[chapter]+=1;label=f'{chapter}.{code_counts[chapter]}';item=excerpts[key]
        used.append(dict(label=label,key=key,**item))
        return f'**Đoạn mã {label}. {code_titles[key]}.**\n\n```python\n'+item['code']+'\n```'
    result=re.sub(r'@@CODE_([A-Z0-9_]+)@@',code,result)
    missing=re.findall(r'@@[^@]+@@',result);assert not missing,missing
    result=result.replace('(figures/','(../chuong_3_4_tieu_luan_20261203/figures/')
    assert 'postgresql+psycopg://' not in result
    assert not re.search(r'[A-Z]:[\\/]',result)
    registry=[]
    for match in re.finditer(r'\$\$\s*([\s\S]*?)\s*\$\$\s*\(([34]\.\d+)\)',result):registry.append(dict(label=match[2],latex=match[1].strip()))
    assert len(registry)==23,len(registry)
    (OUT/(BASE+'.md')).write_text(result,encoding='utf-8')
    (OUT/'evidence/equation_registry.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'evidence/used_source_excerpts.json').write_text(json.dumps(used,ensure_ascii=False,indent=2),encoding='utf-8')
    state=dict(code_blocks=code_counts,chapter3_equations_old_to_new=equation_map,chapter3_table_map=table_map,
               chapter4_examples_and_metrics_unchanged=True,chapter4_text_only_change='Sửa một dẫn chiếu chỉ số HOG từ công thức tại 3.4.7 sang 2.3.3 và cách triển khai 3.4.7',chapter4_evidence_sha256=hashlib.sha256(tail_old.encode()).hexdigest(),
               earlier_critical_equations={'3.18':'Gabor Mean/Std → mục 2.2.2; mean()/std() trong phần triển khai 3.4.4',
                                           '3.19':'Silhouette occupancy → mục 2.3.1; np.mean(cell) ở phần triển khai 3.4.5',
                                           '3.28':'Chỉ số/số chiều HOG → mục 2.3.3; lời gọi hog và tensor (9,9,2,2,9) ở 3.4.7'},
               not_executed=['create_tables','index_dataset','fit_dataset','prepare','commit_prepared','database writes','new query evaluation'])
    (OUT/'evidence/revision_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(words=len(result.split()),equations=len(registry),code_blocks=code_counts,old_chapter4_examples_unchanged=True),ensure_ascii=False))

if __name__=='__main__':main()
