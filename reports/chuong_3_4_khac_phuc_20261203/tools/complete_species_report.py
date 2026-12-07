"""Prepare the 33-species report from existing measurements, without evaluating retrieval."""
from pathlib import Path
import csv,difflib,hashlib,io,json,re,sys

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[1]
BACKUP=OUT/'_backup_truoc_cap_nhat_ten_loai_20261203'
CHECK=OUT/'_kiem_tra_bao_cao_33_loai'
SOURCE='BAO_CAO_CHUONG_3_4_KHAC_PHUC.md'
DEST='BAO_CAO_CHUONG_3_4_HOAN_CHINH'
LABEL='Setophaga tigrina'
LEGACY='0872'
FORBIDDEN=[LEGACY,'nhập nhầm','đồng bộ xóa','1383','32 loài','33 nhóm','nhóm metadata','cohort']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def paragraph(s,start,replacement):
    s,n=re.subn(r'(?m)^'+re.escape(start)+r'[^\n]*(?:\n(?!\n)[^\n]+)*',lambda _:replacement,s)
    assert n==1,(start,n)
    return s
def replace_table(s,label,rows):
    table='\n'.join('|'+'|'.join(map(str,row))+'|' for row in rows)
    s,n=re.subn(r'(?m)(^\*\*Bảng '+re.escape(label)+r'\.[^\n]*\*\*\s*\n)\|[^\n]+(?:\n\|[^\n]+)*',lambda m:m[1]+table,s)
    assert n==1,(label,n)
    return s
def csv_text(rows):
    f=io.StringIO(newline='');w=csv.writer(f,lineterminator='\n');w.writerows(rows);return f.getvalue()
def load_rows(name):
    with (OUT/'danh_gia'/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def metric_cells(row):return [f'{float(row[k]):.4f}' for k in ('P5','mAP5','Hit1','Hit5')]

def tables():
    configurations={r['configuration']:r for r in load_rows('configurations.csv') if r['cohort']=='all_metadata_groups'}
    assert len(configurations)==14 and all(r['N']=='1402' for r in configurations.values())
    groups=load_rows('leave_one_out_theo_nhom.csv')
    assert len(groups)==33 and sum(int(r['n']) for r in groups)==1402
    for row in groups:
        if row['metadata']==LEGACY:row['metadata']=LABEL
    assert len({r['metadata'] for r in groups})==33 and any(r['metadata']==LABEL and r['n']=='19' for r in groups)
    baseline=configurations['C+T+S']
    evaluation=json.loads((OUT/'danh_gia/evaluation.json').read_text(encoding='utf-8'))
    result={'4.14':[
        ['Tập truy vấn','N','P@5','mAP@5','Hit@1','Hit@5'],['---']*6,
        ['33 loài','1402',*metric_cells(baseline)],
        ['Ngẫu nhiên (kỳ vọng)','1402',f"{evaluation['random_P5']['all_metadata_groups']:.4f}",'—','—','—'],
    ]}
    combination_dims={'Color':504,'Texture':46,'Shape':2987,'C+T':550,'C+S':3491,'T+S':3033,'C+T+S':3537}
    single_dims={'global_hsv':('Global HSV',288),'spatial_hsv':('Spatial HSV',216),'glcm':('GLCM',10),'gabor':('Gabor',36),'silhouette':('Silhouette',64),'hu':('Hu Moments',7),'hog':('HOG',2916)}
    result['4.16']=[['Cấu hình','D','P@5','mAP@5','Hit@1','Hit@5'],['---']*6]+[[name,dimension,*metric_cells(configurations[name])] for name,dimension in combination_dims.items()]
    result['4.17']=[['Cấu hình','D','P@5','mAP@5','Hit@1','Hit@5'],['---']*6]+[[name,dimension,*metric_cells(configurations[key])] for key,(name,dimension) in single_dims.items()]
    # Retain the existing order and place the supplied species next to its congener.
    existing=(BACKUP/SOURCE).read_text(encoding='utf-8')
    end=existing[existing.index('# PHỤ LỤC E.'):]
    order=[line.split('|')[1] for line in end.splitlines() if line.startswith('|') and not line.startswith(('|Loài|','|---'))]
    order.insert(order.index('Setophaga coronata')+1,LABEL)
    by_name={r['metadata']:r for r in groups}
    result['E.1']=[['Loài','N','P@5','mAP@5','Hit@1','Hit@5'],['---']*6]+[[name,by_name[name]['n'],*metric_cells(by_name[name])] for name in order]
    clean_config=[['configuration','N','dimensions','P5','mAP5','Hit1','Hit5']]
    for key,row in configurations.items():
        dim=combination_dims.get(key,single_dims[key][1] if key in single_dims else None)
        clean_config.append([key,row['N'],dim,*[row[k] for k in ('P5','mAP5','Hit1','Hit5')]])
    clean_groups=[['species','N','P5','mAP5','Hit1','Hit5']]+[[name,by_name[name]['n'],*[by_name[name][k] for k in ('P5','mAP5','Hit1','Hit5')]] for name in order]
    return result,clean_config,clean_groups

def compose():
    s=(BACKUP/SOURCE).read_text(encoding='utf-8')
    old=s
    s=paragraph(s,'Bộ dữ liệu của đề tài gồm 32 loài chim.',
        'Bộ dữ liệu của đề tài gồm 33 loài chim với 1402 ảnh đã được tiền xử lý và lập chỉ mục. Mỗi ảnh có một bộ vector đặc trưng tương ứng trong CSDL. Danh mục gồm cả loài Setophaga tigrina với 19 ảnh; danh sách loài và kết quả truy xuất được tổng hợp ở Phụ lục E.')
    s=paragraph(s,'Tại thời điểm lập chỉ mục, trong 1407 ảnh đầu vào,',
        'Trong 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector. Ảnh sau tiền xử lý có kích thước 224 × 224 pixel, vùng chim ở giữa và kênh trong suốt biểu diễn nền đã loại bỏ. Hệ thống được xây dựng và đánh giá trên tập ảnh của 33 loài.')
    s=s.replace('1402 bản ghi tại thời điểm lập chỉ mục (xem mục 3.1)','1402 ảnh của tập lưu trữ')
    s=s.replace('Trường species lưu tên loài, giữ nguyên theo dữ liệu nguồn. Số bản ghi nêu trên gồm cả 19 bản ghi nhập nhầm đã nêu ở mục 3.1.',
        'Trường species lưu nhãn quản lý loài. Danh mục loài sử dụng trong báo cáo được thống nhất với các thư mục nguồn; Phụ lục E trình bày đủ 33 loài.')
    s=paragraph(s,'Relevance tự động được xác định theo nhãn:',
        'Relevance tự động được xác định theo danh mục loài: hai ảnh cùng loài là liên quan, khác loài là không liên quan. Tập đánh giá gồm toàn bộ 1402 ảnh thuộc 33 loài. Mỗi ảnh lần lượt làm truy vấn trên cùng tập lưu trữ; sau khi loại chính ảnh truy vấn, còn 1401 ứng viên. Scaler và p95 được xác định trên tập lưu trữ này. Các kết quả được tổng hợp theo cùng tập truy vấn và cùng điều kiện chuẩn hóa.')
    s=s.replace('tất cả 1383 truy vấn đều thỏa điều kiện.','tất cả 1402 truy vấn đều thỏa điều kiện.')
    s=s.replace('Kết quả leave-one-out trên 1383 truy vấn của 32 loài.','Kết quả leave-one-out trên 1402 truy vấn của 33 loài.')
    s=paragraph(s,'Trên 32 loài, trung bình 4.00/5 ảnh trả về',
        'Trên 1402 truy vấn của 33 loài, P@5 đạt 0.7986, mAP@5 đạt 0.7646, Hit@1 đạt 0.8795 và Hit@5 đạt 0.9636. Mốc ngẫu nhiên được tính từ số ảnh liên quan còn lại chia 1401, rồi lấy trung bình trên toàn bộ truy vấn; không giả định số ảnh của các loài bằng nhau.')
    s=s.replace('Kết quả của bảy tổ hợp nhóm trên 1383 truy vấn.','Kết quả của bảy tổ hợp nhóm trên 1402 truy vấn.')
    s=s.replace('Định danh Q2–Q5 còn cần nguồn xác nhận; các số liệu chưa được đánh giá lại sau khi đồng bộ xóa 19 bản ghi nhập nhầm. Chưa có truy vấn có định danh chắc chắn thuộc loài nằm ngoài 32 loài.',
        'Định danh Q2–Q5 còn cần nguồn xác nhận. Chưa có truy vấn có định danh chắc chắn thuộc loài nằm ngoài 33 loài.')
    s=s.replace('1402 ảnh, 1402 bộ vector (gồm 19 bản ghi nhập nhầm, xem mục 3.1) đúng phiên bản','1402 ảnh, 1402 bộ vector đúng phiên bản')
    s=s.replace('Trang web thực tế sau khi chọn ảnh Q1, trước khi gửi truy vấn. Số liệu thống kê trên trang chủ phản ánh CSDL trước khi đồng bộ xóa 19 bản ghi nhập nhầm; bộ dữ liệu gồm 32 loài.',
        'Trang web thực tế sau khi chọn ảnh Q1, trước khi gửi truy vấn; tập lưu trữ gồm 1402 ảnh thuộc 33 loài.')
    s=paragraph(s,'Trên 1383 truy vấn của 32 loài,',
        'Trên 1402 truy vấn của 33 loài, P@5 đạt 0.7986 và mAP@5 đạt 0.7646. Các ca nhiều màu và cổ dài chỉ ra những giới hạn của biểu diễn và phép kết hợp điểm, là cơ sở để khảo sát cải tiến tiếp theo.')
    s=s.replace('Bảng E.1 ghi kết quả leave-one-out của từng loài trong 32 loài, cùng điều kiện như mục 4.7.2. Tên loài giữ nguyên theo dữ liệu nguồn.',
        'Bảng E.1 ghi số ảnh và kết quả leave-one-out của từng loài trong 33 loài, cùng điều kiện như mục 4.7.2. Tên loài được trình bày theo danh mục của bộ dữ liệu.')
    start=s.index('Chương trình đánh giá đi kèm đọc vector và tham số đã lưu;')
    s=s[:start]+('Các bảng kết quả sử dụng cùng danh mục 33 loài. Tệp so_lieu_bao_cao/ket_qua_cau_hinh.csv chứa kết quả đầy đủ của các tổ hợp và từng bộ đặc trưng; so_lieu_bao_cao/ket_qua_theo_loai.csv chứa số ảnh và các chỉ số theo loài. Điều kiện q=1 và quy tắc hòa điểm theo ID được nêu ở mục 4.7.2.\n')
    ts,config_rows,species_rows=tables()
    for label,rows in ts.items():s=replace_table(s,label,rows)
    equations=lambda t:re.findall(r'\$\$\n(.*?)\n\$\$\s*\(([34]\.\d+)\)',t,re.S)
    assert equations(s)==equations(old)
    assert all(term.casefold() not in s.casefold() for term in FORBIDDEN)
    appendix=s[s.index('# PHỤ LỤC A.'):]
    note='''# Báo cáo hệ CSDL lưu trữ và tìm kiếm ảnh chim

Bộ dữ liệu gồm 1402 ảnh thuộc 33 loài, trong đó Setophaga tigrina có 19 ảnh. Ảnh tiền xử lý có kích thước 224 × 224; mỗi ảnh có 3537 giá trị đặc trưng, chia thành màu sắc, kết cấu và hình dạng.

Báo cáo trình bày trích xuất, chuẩn hóa, quản trị dữ liệu, truy vấn Top-5, các ví dụ trung gian, đánh giá và demo. Phụ lục A đối chiếu công thức–mã nguồn; các phụ lục B–E cung cấp vector, thời gian, kiểm chứng và kết quả từng loài.

Đánh giá leave-one-out sử dụng 1402 truy vấn và loại chính ID truy vấn khỏi tập ứng viên. Kết quả tổng hợp: P@5=0.7986, mAP@5=0.7646, Hit@1=0.8795, Hit@5=0.9636. Liên quan theo nhãn loài là phép đo riêng, không đồng nhất với tương đồng ngoại hình. Số liệu CSV đã có được dùng để tổng hợp tài liệu; không chạy lại đánh giá hoặc thay tham số trong quá trình biên soạn.

Ảnh truy vấn và kết quả trong Word được chụp trực tiếp từ giao diện web của hệ thống. [[CẦN BỔ SUNG: nguồn gốc ảnh Q1–Q5 (URL hoặc bộ dữ liệu, giấy phép)]].

Phạm vi biên soạn gồm Chương 3–4 và phụ lục; Chương 1–2 không được chỉnh sửa. Mã ứng dụng, database và các tham số chuẩn hóa được giữ nguyên.
'''
    readme=f'''# Báo cáo Chương 3–4

Bản hiện hành:

- [Word hoàn chỉnh]({DEST}.docx)
- [PDF hoàn chỉnh]({DEST}.pdf)

Nguồn nội dung ở {SOURCE}; phụ lục đồng bộ ở PHU_LUC_A_E.md. Bộ dữ liệu gồm 1402 ảnh thuộc 33 loài; các bảng đánh giá dùng toàn bộ 1402 truy vấn. Hai CSV trình bày số liệu nằm trong so_lieu_bao_cao/.

Giữ Times New Roman 13, thân bài căn đều hai bên, công thức Word chỉnh sửa được và các danh mục có số trang. Bản Word được nêu trong yêu cầu đang mở, nên bản xuất mới có tên HOAN_CHINH để không ghi đè phiên làm việc.

Nguồn gốc/giấy phép ảnh Q1–Q5 còn cần bổ sung tại mục 4.6.1. Chương 1–2 không thuộc phạm vi chỉnh sửa. Không thay đổi app/, .env, database hoặc tham số chuẩn hóa.

Xuất Word từ nguồn Markdown:

```powershell
python reports/chuong_3_4_khac_phuc_20261203/tools/export_revision.py --output-base {DEST} --check-dir _kiem_tra_bao_cao_33_loai
powershell.exe -NoProfile -ExecutionPolicy Bypass -File reports/chuong_3_4_khac_phuc_20261203/tools/render_revision.ps1 -OutputBase {DEST} -CheckDir _kiem_tra_bao_cao_33_loai
python reports/chuong_3_4_khac_phuc_20261203/tools/inspect_revision.py --output-base {DEST} --check-dir _kiem_tra_bao_cao_33_loai
python reports/chuong_3_4_khac_phuc_20261203/tools/validate_species_report.py
```
'''
    state=json.loads((OUT/'evidence/composition.json').read_text(encoding='utf-8'))
    state['code_blocks']=len(re.findall(r'^```\w+',s,re.M))
    assert state['code_blocks']==6
    updates={OUT/SOURCE:s,OUT/'PHU_LUC_A_E.md':appendix,OUT/'BAN_GIAO_KHAC_PHUC.md':note,
             OUT/'TOM_TAT_CHINH_LY.md':note,OUT/'README.md':readme,
             OUT/'so_lieu_bao_cao/ket_qua_cau_hinh.csv':csv_text(config_rows),
             OUT/'so_lieu_bao_cao/ket_qua_theo_loai.csv':csv_text(species_rows),
             OUT/'evidence/composition.json':json.dumps(state,ensure_ascii=False,indent=2)+'\n'}
    return updates

def snapshot():
    CHECK.mkdir(exist_ok=True)
    paths=[ROOT/'.env',*(ROOT/'app').rglob('*'),*(ROOT/'models').rglob('*'),*(OUT/'danh_gia').rglob('*'),*(OUT/'evidence').rglob('*')]
    protected={str(p):sha(p) for p in paths if p.is_file() and '__pycache__' not in p.parts and p!=OUT/'evidence/composition.json'}
    (CHECK/'protected_before.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'protected_files':len(protected)}))

def patch():
    result=['*** Begin Patch']
    for path,new in compose().items():
        if path.exists():
            old=path.read_text(encoding='utf-8')
            if old==new:continue
            result.append('*** Update File: '+str(path))
            diff=list(difflib.unified_diff(old.splitlines(),new.splitlines(),n=3))[2:]
            result.extend('@@' if l.startswith('@@') else l for l in diff)
        else:
            result.append('*** Add File: '+str(path));result.extend('+'+l for l in new.splitlines())
    result.append('*** End Patch')
    print(json.dumps({'patch':'\n'.join(result)},ensure_ascii=False))

if __name__=='__main__':
    if '--snapshot' in sys.argv:snapshot()
    else:patch()
