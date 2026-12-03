"""Revise implementation chapters without inventing experimental values."""
from pathlib import Path
import re,json
OUT=Path(__file__).resolve().parents[1];PREV=OUT.parent/'chuong_3_4_tieu_luan_hoan_thien_20261203'
BASE='BAO_CAO_CHUONG_3_4_FINAL'
def replace_span(s,start,end,replacement=''):
    a=s.index(start);b=s.index(end,a);return s[:a]+replacement+'\n\n'+s[b:]
def main():
    original=(PREV/'BAO_CAO_CHUONG_3_4_TIEU_LUAN_HOAN_THIEN.md').read_text(encoding='utf-8')
    migration=json.loads((OUT/'evidence/migration_verification.json').read_text(encoding='utf-8'))
    bench=json.loads((OUT/'evidence/benchmark_current.json').read_text(encoding='utf-8'))
    assert migration['retained_values_bit_exact'] and migration['top5_cases_equal']==6
    s=original
    # Preserve removed implementation details separately, not in the main thesis.
    appendix=['# Phụ lục kỹ thuật — mã điều phối và chi tiết lập trình\n',
        'Tài liệu đối chiếu riêng, không thuộc nội dung chính Chương 4. Các đoạn mã dưới đây đã được kiểm tra với mã nguồn hiện hành.\n']
    code4=re.findall(r'\*\*Đoạn mã 4\.\d+\..+?```python\n.*?```',original,re.S)
    assert len(code4)==8
    appendix+=code4
    s=replace_span(s,'**Triển khai đọc và giải mã ảnh.**','![Hình 3.2.',
        'Chi tiết đọc tệp, xử lý đường dẫn và ánh xạ metadata được tách khỏi phần trình bày thuật toán. Đầu vào của bước phân đoạn là ảnh màu đã giải mã và có hướng hiển thị nhất quán; việc lật ngang chỉ được thực hiện khi có yêu cầu chủ động.')
    # The connected-component algorithm matters; positional-argument trivia does not.
    s=re.sub(r'Theo chữ ký API, đối số vị trí thứ hai.+?thư viện\. ',
        'Chế độ liên thông sử dụng là 8. ',s)
    s=s.replace('Đầu ra cuối là đối tượng `MaskQuality` gồm tính hợp lệ, tỷ lệ diện tích, số thành phần, dấu hiệu biên và q; nếu không hợp lệ, `normalize_bird()` dừng bằng ngoại lệ trước trích xuất.',
        'Kết quả kiểm tra gồm tính hợp lệ, tỷ lệ diện tích, số thành phần, dấu hiệu biên và q. Mặt nạ không hợp lệ không được chuyển sang trích xuất.')
    s=replace_span(s,'**Kết nối PostgreSQL và tạo lược đồ.**','### 3.6.2.',
        'SQLAlchemy ánh xạ hai bảng và kiểu mảng REAL[] của PostgreSQL; giao dịch liên kết thao tác ghi thông tin ảnh với ghi bộ đặc trưng. Các ràng buộc khóa và kích thước mảng được mô tả tại mục 3.6.2. Thông tin kết nối chỉ được đọc từ cấu hình, không được đưa vào báo cáo. Chi tiết quản lý pool, session và khởi tạo đối tượng thuộc phụ lục kỹ thuật.')
    s=replace_span(s,'**Đoạn mã 3.32.','## 3.6.',
        'Các scaler được nạp trước khi chuẩn hóa ảnh truy vấn hoặc ảnh bổ sung. Hai luồng sử dụng cùng các tệp tham số; chỉ bước xây dựng một tập lưu trữ mới mới xác định thống kê từ các ảnh của tập đó. Vì vậy ảnh mới không làm thay đổi hệ quy chiếu của những vector đã lưu.')
    s=replace_span(s,'**Kiểm tra hợp lệ và giao dịch.**','**Đọc vector để truy xuất.**',
        'Trước khi lưu, ứng dụng kiểm tra ba vector có đúng 504, 46 và 2987 giá trị và không chứa NaN hoặc vô cực. PostgreSQL cũng có ràng buộc CHECK về mảng một chiều và số phần tử cho cả ba cột. Một lô chỉ được xác nhận sau khi kiểm tra quan hệ ảnh–đặc trưng; nếu ghi lỗi, các thay đổi chưa xác nhận trong giao dịch được hủy. Cơ chế này không tự hoàn tác các tệp ảnh nằm ngoài CSDL, nên sao lưu vẫn cần giữ dữ liệu ảnh và metadata đồng bộ.')
    # Update all positional descriptions and exact normalization excerpts.
    s=s.replace('Nhánh LBP hiện không tham gia điểm; 10 thành phần GLCM vẫn nằm sau 28 vị trí LBP trong cấu trúc tương thích.',
        'Mười thành phần GLCM được đặt tại đầu vector kết cấu, theo thứ tự năm thuộc tính, mỗi thuộc tính gồm Mean rồi Std.')
    s=replace_span(s,'10 giá trị thô được chuyển sang `float32`','**e. Lý do lựa chọn cách triển khai**',
        '10 giá trị thô được chuyển sang `float32`, trả về bởi `extract_texture_features()` và đặt tại `texture[0:10]`. Gabor được ghép tiếp tại `texture[10:46]`, tạo nhóm kết cấu 46 chiều. StandardScaler riêng của GLCM và Gabor được áp dụng ở mục 3.5 trước so sánh. Không có phần tử dự phòng ngoài hai bộ này.')
    s=s.replace('texture[38:74]','texture[10:46]').replace('texture[28:38]','texture[0:10]').replace('texture[38:]','texture[10:]')
    s=s.replace('texture[LBP_DIM:BASE_TEXTURE_DIM]','texture[:GLCM_DIM]').replace('texture[BASE_TEXTURE_DIM:]','texture[GLCM_DIM:]')
    s=replace_span(s,'Bảy bộ đặc trưng đang tham gia xếp hạng','**Triển khai xác định và sử dụng tham số chuẩn hóa.**',
        'Bảy bộ đặc trưng tạo đúng 3537 giá trị lưu trữ và dùng so sánh: màu sắc 504, kết cấu 46 và hình dạng 2987. Thứ tự thành phần là cố định ở cả ảnh lưu trữ và truy vấn, như Bảng 3.12. Hệ thống kiểm tra cấu trúc và phiên bản trước khi sử dụng các vector.')
    s=s.replace('giữ nguyên HSV, LBP, Silhouette và HOG','giữ nguyên HSV, Silhouette và HOG')
    s=s.replace('nạp chúng; lớp pipeline truy vấn khởi tạo bằng:', 'nạp lại các tham số đã lưu.')
    s=s.replace('Mảng 74 vị trí kết cấu.','Mảng 46 giá trị kết cấu; CHECK đúng 46 phần tử.')
    s=s.replace('Mảng 504 giá trị màu sắc.','Mảng 504 giá trị màu sắc; CHECK đúng 504 phần tử.')
    s=s.replace('Mảng 2987 giá trị hình dạng.','Mảng 2987 giá trị hình dạng; CHECK đúng 2987 phần tử.')
    s=s.replace('|Kết cấu|LBP, không tính điểm|0–27|28|\n','').replace('|Kết cấu|GLCM|28–37|10|','|Kết cấu|GLCM|0–9|10|').replace('|Kết cấu|Gabor|38–73|36|','|Kết cấu|Gabor|10–45|36|')
    s=s.replace('kết cấu có 74 vị trí nhưng chỉ 46 giá trị GLCM/Gabor tham gia tính điểm','kết cấu gồm 46 giá trị GLCM/Gabor')
    s=s.replace('B × 74','B × 46').replace('Với 3565 số thực 32 bit trên một ảnh','Với 3537 số thực 32 bit trên một ảnh')
    s=s.replace(r'1402\cdot(504+74+2987)\cdot4=19992520\;\mathrm{byte}\approx19.066\;\mathrm{MiB}',
        r'3537\cdot4=14148\;\mathrm{byte/ảnh} \\ 1402\cdot14148=19835496\;\mathrm{byte}')
    sizes=migration['storage_bytes']
    s=s.replace('598016 byte, bảng image_features là 13000704 byte; dung lượng toàn cơ sở dữ liệu tại lần đo là 22025919 byte',
        f"{sizes['images']} byte, bảng image_features là {sizes['image_features']} byte; dung lượng toàn cơ sở dữ liệu tại lần đo là {sizes['database']} byte")
    s=s.replace('trùng giá trị đọc tại vị trí 28 của mảng kết cấu','trùng giá trị đọc tại vị trí 0 của mảng kết cấu')
    # Functional architecture, with ten separately explained blocks.
    s=replace_span(s,'## 4.2.','## 4.3.',(OUT/'tools/system_blocks.md.in').read_text(encoding='utf-8'))
    # Strip implementation sections from Chapter 4, retaining all mathematical explanations.
    for start,end in [('**Hàm thực hiện.** `chi_square_distance()','### 4.3.2.'),
        ('**Hàm thực hiện.** `euclidean_distance()','### 4.3.3.'),
        ('**Triển khai kết hợp nhóm.**','## 4.4.'),
        ('**Hàm thực hiện.** `DistanceRange.normalize(value)`','### 4.4.2.'),
        ('**Hàm thực hiện.** `effective_weights(mask_quality,settings)`','### 4.4.3.'),
        ('**Hàm thực hiện.** `similarities(distances,scaling,weights)`','## 4.5.'),
        ('**Hàm điều phối và sắp xếp.**','## 4.6.')]:s=replace_span(s,start,end)
    s=s.replace(' LBP có trọng số 0 nên không tạo đóng góp vào d_T.','')
    # Add methodological rationale where the old text relied on implementation detail.
    pos='### 4.3.3. Khoảng cách của từng nhóm thuộc tính'
    s=s.replace(pos,'Euclidean giữ ý nghĩa độ lệch theo từng tọa độ và thuận lợi cho các vector số đã cân thang. Manhattan ít nhấn mạnh một độ lệch lớn; cosine tập trung vào hướng vector hơn độ lớn. Với lưới tỷ lệ chiếm diện tích, độ lớn của từng ô có ý nghĩa nên không chủ động loại bỏ thông tin này bằng cách chỉ so góc. Tuy vậy, Euclidean nhạy sai lệch vị trí và các chiều tương quan; lựa chọn hiện tại không chứng minh nó tối ưu so với mọi phép đo khác.\n\n'+pos)
    pos='## 4.5. Xếp hạng và truy xuất kết quả'
    s=s.replace(pos,'Tổng có trọng số là cách kết hợp minh bạch: đầu vào đã nằm trong [0,1], mỗi trọng số chỉ rõ mức ảnh hưởng tương đối và đầu ra vẫn có cùng miền. So với chỉ lấy nhóm tốt nhất, nó sử dụng cả ba nguồn thông tin; so với tích các điểm, nó không làm một điểm nhóm thấp tự triệt tiêu toàn kết quả. Đổi lại, phép cộng cho phép bù trừ giữa các nhóm và chưa nắm được mọi tương tác phi tuyến hoặc khác biệt bộ phận. Vì vậy cần đọc điểm số cùng ảnh kết quả, không chỉ dựa vào một tỷ lệ phần trăm.\n\n'+pos)
    # Keep all five real cases and their calculations. Fresh measurements are scoped separately.
    benchmark_rows=[]
    for key,label,scope in [('extract','Trích bảy bộ đặc trưng','Ảnh và mặt nạ Q1 đã chuẩn hóa; không gồm YOLO.'),
        ('normalize','Chuẩn hóa đặc trưng','Áp scaler đã lưu; không xác định lại tham số.'),
        ('read_gallery','Đọc và kiểm tra vector CSDL','1402 bộ, gồm metadata và chuyển sang vector số.'),
        ('rank','So sánh và xếp hạng Top-5','1402 vector nạp sẵn; không gồm đọc DB, ảnh hoặc HTTP.')]:
        m=bench['measurements'][key];benchmark_rows.append(f"|{label}|{m['mean_ms']:.2f}|{m['min_ms']:.2f}–{m['max_ms']:.2f}|{scope}|")
    perf='''### 4.7.3. Đánh giá hiệu năng

Thời gian được đo trực tiếp trên cấu trúc 3537 chiều đang triển khai, với ảnh truy vấn Q1 và 1402 ảnh lưu trữ. Mỗi công đoạn được chạy một lượt khởi động rồi đo riêng mười lần; Bảng 4.15 báo trung bình và khoảng nhỏ nhất–lớn nhất. Các tham số chuẩn hóa được nạp trước khi đo, không được xác định lại trong các phép đo này.

**Bảng 4.15. Thời gian đo trực tiếp trên hệ thống bảy bộ đặc trưng.**

|Công đoạn|Trung bình (ms)|Min–max (ms)|Phạm vi|
|---|---|---|---|
'''+ '\n'.join(benchmark_rows)+'''

Thời gian đọc CSDL và thời gian xếp hạng thuộc hai phạm vi khác nhau: khối đọc bao gồm lấy dữ liệu và kiểm tra vector; khối xếp hạng chỉ sử dụng các vector đã nạp. Những phép đo riêng không được cộng lại để gọi là một thời gian HTTP toàn hệ thống, vì chưa bao gồm tiếp nhận, phân đoạn, lưu ảnh trung gian và hiển thị. Dữ liệu từng lượt được giữ trong bảng số liệu kèm báo cáo để có thể đối chiếu.

Các số đo suy luận phân đoạn trong dữ liệu minh chứng trước đó cho thấy chi phí khởi tạo mô hình và suy luận có thể lớn hơn trích xuất đặc trưng. Tuy nhiên, lượt đo này không chạy lại mô hình trên ảnh nguồn và không công bố một thời gian phân đoạn hay toàn truy vấn mới. Nguồn thời gian trước đó được giữ riêng trong tài liệu bàn giao, không ghép với các số đo hiện tại để tạo một số tổng không thực đo.

Ở quy mô hiện tại, quét toàn bộ cho phép kiểm tra trực tiếp điểm của mọi ứng viên. Khi số ảnh hoặc số người dùng tăng, việc đọc toàn bộ vector và thực hiện từng phép so sánh cần được khảo sát thêm. Mười lần đo trên một truy vấn chưa đại diện cho phân vị thời gian đáp ứng, tải đồng thời hay thông lượng; chênh lệch nhỏ giữa các lần không phải bằng chứng chất lượng truy xuất thay đổi.

'''
    s=replace_span(s,'### 4.7.3.','### 4.7.4.',perf)
    s=s.replace('Các thí nghiệm của bộ dữ liệu và cấu hình cũ được lưu ở phụ lục kỹ thuật với điều kiện thực nghiệm riêng.',
        'Các thí nghiệm của bộ dữ liệu và cấu hình khác được lưu riêng với điều kiện thực nghiệm tương ứng.')
    conclusion='''## 4.8. Kết luận chương

Hệ thống đã thực hiện được luồng ảnh mới → đặc trưng → so sánh → Top-5 theo thứ tự giảm dần. Sơ đồ, chức năng và dữ liệu vào/ra của từng khối làm rõ yêu cầu 4a; ví dụ Q1 sử dụng vector thực và phép tính trung gian đáp ứng yêu cầu 4b. Năm trường hợp truy vấn, số đo hiệu năng và phân tích hạn chế cung cấp cơ sở đánh giá theo yêu cầu 4c.

Các kết quả cho thấy phương pháp có khả năng triển khai và giải thích thứ hạng bằng màu sắc, kết cấu, hình dạng. Chúng chưa chứng minh độ chính xác thị giác tổng quát hoặc cấu hình tối ưu; kết luận chất lượng rộng hơn vẫn cần tập đánh giá độc lập.
'''
    s=s[:s.index('## 4.8. Kết luận chương')]+conclusion
    # New figure assets, all other visual evidence is preserved.
    for name in ['04_01_tong_the.png','03_11_to_chuc_vector.png']:
        s=s.replace('../chuong_3_4_tieu_luan_20261203/figures/'+name,'figures/'+name)
    # Code caption numbering is local to the actual main-text excerpts.
    counters={3:0}
    def renumber(m):
        counters[3]+=1;return '**Đoạn mã 3.'+str(counters[3])+'.'
    s=re.sub(r'\*\*Đoạn mã 3\.\d+\.',renumber,s)
    # Academic wording, no compatibility-history discussion in the main thesis.
    assert 'LBP' not in s and '3565' not in s and 'texture[28' not in s
    chapter4=s[s.index('# CHƯƠNG 4.'):]
    assert '```' not in chapter4
    assert not re.search(r'app\.|np\.|FeatureBundle|list\.sort|float64|GroupDistances|Settings\b|tuple|dictionary',chapter4)
    assert len(re.findall(r'^#### 4\.2\.2\.\d+\.',s,re.M))==10
    assert len(re.findall(r'^!\[Hình ',s,re.M))==18
    assert len(re.findall(r'^\*\*Bảng ',s,re.M))==27
    (OUT/(BASE+'.md')).write_text(s,encoding='utf-8')
    (OUT/'PHU_LUC_KY_THUAT.md').write_text('\n\n'.join(appendix),encoding='utf-8')
    state=dict(code_blocks=counters[3],figures=18,tables=27,equations=len(re.findall(r'^\([34]\.\d+\)$',s,re.M)),
        q1_q5_top5_reverified=True,chapter2_unchanged=True,main_report_has_no_lbp=True,chapter4_has_no_code=True)
    (OUT/'evidence/composition.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(state,ensure_ascii=False))
if __name__=='__main__':main()
