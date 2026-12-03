"""Compose academic chapters, preserving audited mathematics and real measurements."""
from pathlib import Path
import json,re,csv,math,hashlib,zipfile
import xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1];OLD=OUT.parent/'chuong_3_4_20261203'


def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def n(x,d=6):return f'{float(x):.{d}f}'
def sig(x,d=6):return f'{float(x):.{d}g}'
def table(headers,rows):
    clean=lambda x:str(x).replace('|',' / ').replace('\n','; ')
    return '\n|'+'|'.join(map(clean,headers))+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(map(clean,row))+'|' for row in rows)+'\n'
def eq(latex):return '\n$$\n'+latex+'\n$$\n'


def main():
    t=load(OLD/'QUERY_TRACE.json');c=load(OUT/'evidence/vector_comparison.json')['descriptors'];adv=load(OUT/'evidence/vector_comparison.json')['advantage_over_rank2_pp'];cases=load(OUT/'evidence/additional_queries.json')
    p={};formulas={}
    def E(key,latex):p['E_'+key]=eq(latex);formulas['E_'+key]=latex
    E('SELECT',r'j^*=\operatorname{argmax}_j\left[c_j\sqrt{\max\left(\frac{A_j}{HW},10^{-8}\right)}\right]')
    E('QUALITY',r'q=0.45q_A+0.25q_B+0.20q_C+0.10q_E')
    E('QUALITY_PARTS',r'q_A=\min\left(1,\frac{\rho}{2\cdot0.01}\right),\quad q_B=\min\left(1,\frac{b}{2\cdot8}\right),\quad q_C=\begin{cases}1,&n=1,\\\max(0.25,1/\max(1,n)),&n\ne1.\end{cases}')
    E('RESIZE',r's=\min(T/w,T/h),\quad w^\prime=\operatorname{round}(sw),\quad h^\prime=\operatorname{round}(sh)')
    E('SATURATION',r'w(p)=a+(1-a)\frac{S(p)}{255},\quad a=0.10')
    E('HISTOGRAM',r'C_{h,s,v}=\sum_{p\in\Omega}w(p)\,\mathbf{1}[HSV(p)\in B(h,s,v)]')
    E('HUE',r'\widetilde C_{h,s,v}=bC_{h,s,v}+\frac{1-b}{2}C_{(h-1)\bmod H_b,s,v}+\frac{1-b}{2}C_{(h+1)\bmod H_b,s,v}')
    E('L1',r'f_i=\frac{\widetilde C_i}{\sum_j\widetilde C_j}')
    E('QUANTIZE',r'Q(p)=\min\left(\left\lfloor\frac{32I_{gray}(p)}{256}\right\rfloor,31\right)')
    E('GLCM_PROB',r'P_\delta(i,j)=\frac{C_\delta(i,j)}{\sum_{u,v}C_\delta(u,v)}')
    E('GLCM_STATS1',r'\operatorname{Contrast}=\sum_{i,j}(i-j)^2P_{ij},\quad \operatorname{Energy}=\sqrt{\sum_{i,j}P_{ij}^2},\quad \operatorname{Homogeneity}=\sum_{i,j}\frac{P_{ij}}{1+(i-j)^2}')
    E('GLCM_STATS2',r'\operatorname{Correlation}=\frac{\sum_{i,j}(i-\mu_i)(j-\mu_j)P_{ij}}{\sigma_i\sigma_j},\quad \operatorname{Entropy}=-\sum_{P_{ij}>0}P_{ij}\log_2(P_{ij}+10^{-12})')
    E('ANGLE_STATS',r'\overline t=\frac14\sum_{r=1}^4t_r,\quad s_t=\sqrt{\frac14\sum_{r=1}^4(t_r-\overline t)^2}')
    E('GABOR_KERNEL',r'g(x,y)=\exp\left(-\frac{x^{\prime2}+\gamma^2y^{\prime2}}{2\sigma^2}\right)\cos\left(\frac{2\pi x^\prime}{\lambda}+\psi\right)')
    E('GABOR_COORD',r'x^\prime=x\cos\theta+y\sin\theta,\quad y^\prime=-x\sin\theta+y\cos\theta')
    E('GABOR_NORM',r'\widehat g=\frac{g-\overline g}{\sqrt{\sum_{x,y}(g(x,y)-\overline g)^2}+10^{-8}}')
    E('GABOR_RESPONSE',r'Q_{\lambda,\theta}(x,y)=\left|\sum_{u,v}\widehat g_{\lambda,\theta}(u,v)I_{128}(x+u,y+v)\right|')
    E('GABOR_STATS',r'\operatorname{Mean}=\frac1N\sum_{p\in\Omega^*}Q(p),\quad \operatorname{Std}=\sqrt{\frac1N\sum_{p\in\Omega^*}(Q(p)-\operatorname{Mean})^2}')
    E('SILHOUETTE',r'f_{8r+c}=\frac1{256}\sum_{y=16r}^{16r+15}\sum_{x=16c}^{16c+15}M_{128}(y,x),\quad 0\leq r,c<8')
    E('MOMENTS',r'm_{pq}=\sum_{x,y}x^py^qM(x,y),\quad \overline x=m_{10}/m_{00},\quad\overline y=m_{01}/m_{00}')
    E('CENTRAL',r'\mu_{pq}=\sum_{x,y}(x-\overline x)^p(y-\overline y)^qM(x,y),\quad \eta_{pq}=\frac{\mu_{pq}}{m_{00}^{1+(p+q)/2}}')
    E('HU_LOG',r'\ell_i=\begin{cases}-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\0,&|\phi_i|\leq10^{-30}.\end{cases}')
    E('HOG_INPUT',r'J=\sqrt{\operatorname{Resize}_{160\times160}(MI_{gray}/255)}')
    E('HOG_GRADIENT',r'G_x(y,x)=J(y,x+1)-J(y,x-1),\quad G_y(y,x)=J(y+1,x)-J(y-1,x)')
    E('HOG_MAGANGLE',r'm(p)=\sqrt{G_x(p)^2+G_y(p)^2},\quad \theta(p)=\left(\operatorname{atan2}(G_y(p),G_x(p))\frac{180}{\pi}\right)\bmod180')
    E('HOG_CELL',r'H_{r,c,k}=\frac1{256}\sum_{p\in cell(r,c)}m(p)\mathbf{1}[20k\leq\theta(p)<20(k+1)]')
    E('HOG_NORM',r'u=\frac{v}{\sqrt{\sum_i v_i^2+\epsilon^2}},\quad c_i=\min(u_i,0.2),\quad z=\frac{c}{\sqrt{\sum_i c_i^2+\epsilon^2}}')
    E('HOG_INDEX',r'i=((((9b_r+b_c)2+c_r)2+c_c)9+k),\quad N_{HOG}=9\cdot9\cdot2\cdot2\cdot9=2916')
    E('SCALER',r'\mu_j=\frac1N\sum_{n=1}^Nx_{nj},\quad v_j=\frac1N\sum_{n=1}^N(x_{nj}-\mu_j)^2,\quad z_j=\frac{x_j-\mu_j}{s_j}')
    E('STORAGE',r'1402\cdot(504+74+2987)\cdot4=19992520\;\mathrm{byte}\approx19.066\;\mathrm{MiB}')
    E('CHI',r'd_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+\epsilon},\quad\epsilon=10^{-10}')
    E('L2',r'd_2(a,b)=\sqrt{\sum_{i=1}^d(a_i-b_i)^2}')
    E('GROUP_COLOR',r'd_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3')
    E('GROUP_TEXTURE',r'd_T=0.20d_{GLCM}+0.80d_{Gabor}')
    E('GROUP_SHAPE',r'd_S=0.72d_{Silhouette}+0.10d_{Hu}+0.18d_{HOG}')
    E('P95',r'\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+\epsilon},0,1\right),\quad g\in\{C,T,S\}')
    E('WEIGHTS',r'(W_C,W_T,W_S)=\frac{(0.40,0.30,0.30q)}{0.70+0.30q}')
    E('SIMILARITY',r'D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1)')
    E('GROUP_SIMILARITY',r'S_g=\operatorname{clip}(1-\widehat d_g,0,1)')
    props=['Contrast','Energy','Homogeneity','Correlation','Entropy']
    p['TOOLS']=table(['Công cụ','Vai trò trong bài toán'],[
        ['Python','Tổ chức quy trình ảnh → đặc trưng → dữ liệu lưu trữ → kết quả tìm kiếm.'],['OpenCV','Giải mã/chuyển màu, đổi kích thước, xử lý mặt nạ, Gabor và Hu Moments.'],['NumPy','Tính histogram, ma trận, các thống kê và khoảng cách số học.'],['Scikit-image','Trích HOG theo ô/khối và các quy tắc chuẩn hóa.'],['Scikit-learn','StandardScaler cho GLCM, Gabor và Hu sau signed-log.'],['YOLO11l-seg','Phân đoạn vùng chim bằng mô hình đã huấn luyện trước.'],['PostgreSQL','Quản trị thông tin ảnh và ba mảng số thực đặc trưng.'],['SQLAlchemy; FastAPI/Jinja2','Liên kết cơ sở dữ liệu với quy trình truy vấn và giao diện hiển thị ảnh.']])
    cp=t['color']['pixel'];stage=t['color']['stages'][0];j=cp['global_flat']
    p['HSV_EXAMPLE']=f"Tại pixel (x,y)=({cp['x']},{cp['y']}) của Q1, BGR=({', '.join(map(str,cp['bgr']))}) và HSV=({', '.join(map(str,cp['hsv']))}), mặt nạ bằng 1. Pixel thuộc bin ({', '.join(map(str,cp['global_bin']))}), có chỉ số 287 và trọng số 0.10+0.90×200/255≈{n(cp['weight'],8)}. Sau khi cộng mọi pixel, tổng trọng số tại bin này là {n(stage['weighted_counts'][j],6)}; sau làm trơn là {n(stage['smoothed_counts'][j],6)}; sau L1 là {n(stage['normalized'][j],8)}. Giá trị cuối là tỷ lệ của bin sau xử lý toàn vùng chim, không phải riêng trọng số pixel ví dụ."
    p['SPATIAL_EXAMPLE']=f"Khung bao cuối của Q1 là (21,29,224,206). Các biên ngang là {t['color']['spatial_boundaries']}; số pixel đối tượng trong ba vùng lần lượt {', '.join(str(v['foreground_pixels']) for v in t['color']['stages'][1:])}. Cả ba vùng đạt điều kiện 8 pixel nên đều tạo phân bố L1. Hình 3.4 cho thấy các vùng có tỷ lệ bin khác nhau dù cùng một ảnh. Mọi thành phần và vị trí vùng được giữ trong phụ lục số liệu."
    p['GLCM_VALUES']=table(['Thành phần','Trước chuẩn hóa','Sau StandardScaler'],[(props[i//2]+' '+['Mean','Std'][i%2],n(t['glcm']['raw10'][i]),n(t['scalers']['glcm']['transformed'][i])) for i in range(10)])
    pair=t['glcm']['pair_example'];p['GLCM_PAIR']=f"Một cặp pixel thật ở (y,x)=({pair['y']},{pair['x']}) và ({pair['y']},{pair['x']+1}) có mức xám {pair['gray'][0]} và {pair['gray'][1]}, được lượng tử thành {pair['quantized'][0]} và {pair['quantized'][1]}. Cả hai thuộc chim nên cặp này được cộng vào hai ô đối xứng. Bảng 3.2 tổng hợp dữ liệu từ tất cả cặp hợp lệ và bốn hướng, không chỉ cặp minh họa."
    p['GABOR_VALUES']=table(['λ','θ (độ)','Mean','Std'],[(int(v['wavelength']),int(round(v['orientation']*180/math.pi)),n(v['mean']),n(v['std'])) for v in t['gabor']['filters']])
    cell=t['silhouette']['example_cell'];p['SIL_EXAMPLE']=f"Ô hàng 3, cột 3 có {cell['foreground']} pixel chim trong 256 pixel: f_27={cell['foreground']}/256={n(cell['value'],8)}. Chỉ số 27 được suy từ 8×3+3. Đây là tỷ lệ trong ô của mặt nạ đã chuẩn hóa theo khung bao, không phải tỷ lệ so với toàn bộ diện tích chim."
    m=t['hu']['moments'];p['HU_CENTROID']=f"Q1 có m00={m['m00']:.0f}, m10={m['m10']:.0f}, m01={m['m01']:.0f}; trọng tâm bằng ({n(m['m10']/m['m00'],6)}, {n(m['m01']/m['m00'],6)}). Ví dụ η20={n(m['nu20'],9)}, η02={n(m['nu02'],9)}, nên φ1={n(m['nu20']+m['nu02'],9)}."
    p['HU_VALUES']=table(['i','φ gốc','ℓ signed-log','z so sánh'],[(i+1,sig(t['hu']['phi'][i],7),n(t['hu']['signed_log'][i]),n(t['hu']['standardized'][i])) for i in range(7)])
    hp=t['hog']['pixel'];p['HOG_PIXEL']=f"Pixel (y,x)=({hp['y']},{hp['x']}) có J trái={n(hp['J_left'],9)}, J phải={n(hp['J_right'],9)}, J trên={n(hp['J_up'],9)}, J dưới={n(hp['J_down'],9)}. Vì vậy Gx={n(hp['gx'],9)}, Gy={n(hp['gy'],9)}, độ lớn={n(hp['magnitude'],9)}, hướng={n(hp['angle'],6)}°. Hướng này thuộc bin k=6, tức [120°,140°). Bảng 3.5 lấy ô hàng3,cột1 của cùng ảnh, còn Hình 3.9 lấy khối hàng3,cột1."
    p['HOG_CELL_VALUES']=table(['Khoảng hướng k','Góc (độ)','Giá trị trước chuẩn hóa khối'],[(i,f'[{20*i}, {20*(i+1)})',n(v,9)) for i,v in enumerate(t['hog']['cell']['histogram'])])
    names=['Global HSV','Spatial HSV','GLCM','Gabor','BBox Silhouette','Hu Moments','HOG'];chap=['2.1.1','2.1.2','2.2.1','2.2.2','2.3.1','2.3.2','2.3.3'];lib=['OpenCV; NumPy histogramdd','OpenCV; NumPy histogramdd','OpenCV; NumPy','OpenCV getGaborKernel/filter2D','OpenCV; NumPy','OpenCV moments/HuMoments','Scikit-image hog']
    p['CROSSWALK']=table(['Bộ đặc trưng','Chương 2','Chương 3','Công cụ chính'],[(names[i],chap[i],f'3.4.{i+1}',lib[i]) for i in range(7)])
    sc=t['scalers']['glcm'];p['SCALER_EXAMPLE']=f"Chẳng hạn, Contrast Mean của Q1 có x={n(sc['input'][0],9)}; thống kê đã lưu cho chiều này là μ={n(sc['mean'][0],9)}, s={n(sc['scale'][0],9)}. Thay số: z=({n(sc['input'][0],9)}−{n(sc['mean'][0],9)})/{n(sc['scale'][0],9)}={n(sc['transformed'][0],9)}. Chính giá trị z này được đưa vào khoảng cách GLCM ở Chương4."
    p['NORMALIZATION_TABLE']=table(['Phép biến đổi','Tác dụng và đầu ra'],[['L1 histogram HSV','Đếm có trọng số → tỷ lệ không âm, tổng1 riêng mỗi histogram.'],['Signed-log Hu','φ → ℓ, nén độ lớn và giữ dấu; chưa là z.'],['L2-Hys HOG','Chuẩn hóa36 thành phần theo từng khối, không toàn vector.'],['StandardScaler','Cân từng chiều GLCM/Gabor/ℓ-Hu theo cùng μ,s của tập lưu trữ.'],['Chia p95 khoảng cách','Cân khoảng cách nhóm sau khi đo, trình bày ở Chương4.']])
    p['IMAGE_SCHEMA']=table(['Trường','Kiểu dữ liệu','Vai trò / ràng buộc'],[['id','INTEGER','Khóa chính, mã ảnh.'],['file_name','VARCHAR(512)','Tên tệp nguồn.'],['file_path','VARCHAR(2048)','Đường dẫn nguồn, duy nhất.'],['processed_path','VARCHAR(2048)','Đường dẫn PNG đã xử lý.'],['species','VARCHAR(255)','Thông tin thư mục; cho phép rỗng.'],['width, height','INTEGER','Kích thước ảnh nguồn sau giải mã/EXIF.'],['created_at','TIMESTAMPTZ','Thời điểm ghi, mặc định now().']])
    p['FEATURE_SCHEMA']=table(['Trường','Kiểu dữ liệu','Vai trò / ràng buộc'],[['id','INTEGER','Khóa chính của bộ đặc trưng.'],['image_id','INTEGER','Khóa ngoại, duy nhất, không rỗng.'],['color_vector','REAL[]','Mảng504 giá trị màu sắc.'],['texture_vector','REAL[]','Mảng74 vị trí kết cấu.'],['shape_vector','REAL[]','Mảng2987 giá trị hình dạng.'],['feature_version','VARCHAR(32)','Phiên bản biểu diễn đặc trưng.'],['created_at','TIMESTAMPTZ','Thời điểm ghi, mặc định now().']])
    p['VECTOR_LAYOUT']=table(['Nhóm','Bộ đặc trưng','Vị trí (từ0)','Số giá trị'],[['Màu sắc','Global HSV','0–287',288],['Màu sắc','Spatial HSV','288–503',216],['Kết cấu','LBP, không tính điểm','0–27',28],['Kết cấu','GLCM','28–37',10],['Kết cấu','Gabor','38–73',36],['Hình dạng','Silhouette','0–63',64],['Hình dạng','Hu','64–70',7],['Hình dạng','HOG','71–2986',2916]])
    p['DATABASE_RESULTS']='Tập dữ liệu hiện có 1402 bản ghi ảnh và 1402 bản ghi đặc trưng, không có ảnh thiếu bộ vector hoặc đặc trưng không liên kết được với ảnh. Toàn bộ PNG đã xử lý có kích thước224 ×224 và kênh alpha. Thông tin thư mục được ghi thành33 giá trị metadata; đây chưa phải33 loài đã xác minh, do vẫn có mã nhóm chưa ánh xạ.'
    pf=load(OLD/'evidence/stored_vector_roundtrip.json')[0];p['DB_RECORD_EXAMPLE']=f"Bản ghi minh họa mang mã ảnh {pf['image_id']}, tên nguồn train_00949.jpg. GLCM Contrast Mean trích từ PNG bằng {n(pf['raw_glcm'][0],9)}, sau chuẩn hóa bằng {n(pf['regenerated_glcm'][0],9)}, trùng giá trị đọc tại vị trí28 của mảng kết cấu. Hu sau signed-log có thành phần đầu {n(pf['raw_hu'][0],9)}, còn giá trị đã chuẩn hóa lưu trong mảng hình dạng là {n(pf['db_hu'][0],9)}. Ví dụ này cho thấy cần đọc đúng tầng xử lý khi đối chiếu dữ liệu."
    p['BLOCK_FUNCTIONS']=table(['Khối','Đầu vào → đầu ra','Chức năng'],[['Tiền xử lý','Ảnh nguồn → ảnh224 và mặt nạ','Xác định vùng chim, làm sạch, giữ tỷ lệ và đặt giữa.'],['Trích xuất','Ảnh và mặt nạ → bảy vector','Biểu diễn màu sắc, kết cấu, hình học bằng giá trị số.'],['Chuẩn hóa','Vector thô + thống kê → vector so sánh','Dùng cùng tham số với tập lưu trữ.'],['Cơ sở dữ liệu','Vector/metadata → dữ liệu liên kết','Lưu, đọc và truy nguồn ảnh ứng viên.'],['So sánh','Hai bộ vector → khoảng cách','Chi-square cho HSV; Euclidean cho năm bộ còn lại.'],['Kết hợp','Khoảng cách + p95 + q → S','Cân thang và mức ảnh hưởng ba nhóm.'],['Xếp hạng','Điểm các ảnh → Top-5','Sắp giảm dần và liên kết lại ảnh hiển thị.']])
    p['P95_VALUES']=table(['Nhóm','p95'],[(k,n(t['distance_scaling'][v]['p95'],9)) for k,v in [('Màu sắc','color'),('Kết cấu','texture'),('Hình dạng','shape')]])
    p['FEATURE_OVERVIEW']=table(['Bộ','Dữ liệu đại diện','Số thành phần'],[['Global HSV','Bin287 sau L1≈0.051630',288],['Spatial HSV','Ba vùng có4283,3954,1413 pixel chim',216],['GLCM',f'Contrast Mean thô≈{n(sc["input"][0])}',10],['Gabor','18 cặp Mean/Std tại ba λ và sáu θ',36],['Silhouette',f'Ô(3,3)={n(cell["value"],8)}',64],['Hu',f'φ1≈{n(t["hu"]["phi"][0],9)}; z1≈{n(t["hu"]["standardized"][0])}',7],['HOG','81 khối; pixel minh họa thuộc bin6',2916]])
    for key,desc in [('GLCM_COMPARISON','glcm'),('HU_COMPARISON','hu')]:
        p[key]=table(['Thành phần','Q1: a_i','Ảnh478: b_i','δ_i=a_i−b_i','δ_i²'],[(r['meaning'] if desc=='glcm' else f'Hu {r["index"]+1}',n(r['query']),n(r['candidate']),n(r['delta']),n(r['square'])) for r in c[desc]['selected']])
    def sum_numeric(desc,label):
        rows=c[desc]['selected'];chunks=[rows[i:i+4] for i in range(0,len(rows),4)];terms=[]
        for i,chunk in enumerate(chunks):terms.append((label+'=' if i==0 else '+')+'+'.join('('+n(r['delta'],7)+')^2' for r in chunk))
        terms.append(label+'='+n(c[desc]['sum_squares'],10))
        terms.append('d_{'+desc.upper()+r'}=\sqrt{'+label+r'}=\sqrt{'+n(c[desc]['sum_squares'],10)+'}='+n(c[desc]['distance'],9))
        return r' \\ '.join(terms)
    E('GLCM_NUMERIC',sum_numeric('glcm','A_G'));E('HU_NUMERIC',sum_numeric('hu','A_H'))
    p['GLCM_SUM_TEXT']=f"Tổng bình phương của mười hiệu là A_G={n(c['glcm']['sum_squares'],10)}; lấy căn thu d_GLCM={n(c['glcm']['distance'],9)}. Trong công thức thay số, các hiệu được giữ7 chữ số thập phân để nhìn rõ phép tính; tổng chính xác lấy từ các giá trị đầy đủ trong bảng dữ liệu số."
    p['GLOBAL_COMPARISON']=table(['i','a_i','b_i','δ_i','Đóng góp Chi-square'],[(r['index'],n(r['query'],7),n(r['candidate'],7),n(r['delta'],7),n(r['chi_term'],9)) for r in c['global_hsv']['selected']])
    r=c['global_hsv']['selected'][0]
    E('CHI_NUMERIC',r't_{'+str(r['index'])+r'}=\frac12\frac{('+n(r['query'],9)+'-'+n(r['candidate'],9)+')^2}{'+n(r['query'],9)+'+'+n(r['candidate'],9)+r'+10^{-10}}='+n(r['chi_term'],9)+r' \\ d_{Global}=\sum_{i=0}^{287}t_i='+n(c['global_hsv']['distance'],9))
    p['SPATIAL_COMPARISON']=table(['Vùng','i trong vùng','a_i','b_i','Đóng góp Chi-square'],[(r['index']//72,r['index']%72,n(r['query'],7),n(r['candidate'],7),n(r['chi_term'],9)) for r in c['spatial_hsv']['selected']])
    rg=c['spatial_hsv']['region_distances'];E('SPATIAL_NUMERIC',r'd_{Spatial}=\frac{'+ '+'.join(n(v,9) for v in rg)+r'}3='+n(c['spatial_hsv']['distance'],9))
    p['OTHER_COMPARISON']=table(['Bộ / chỉ số','a_i','b_i','δ_i²'],[(name+' / '+str(r['index']),n(r['query'],7),n(r['candidate'],7),n(r['square'],9)) for name,desc in [('Gabor','gabor'),('Silhouette','silhouette'),('HOG','hog')] for r in c[desc]['selected']])
    p['OTHER_DISTANCES']=' '.join(f"{name}: tổng δ²={n(c[desc]['sum_squares'],9)}, d=√({n(c[desc]['sum_squares'],9)})={n(c[desc]['distance'],9)}." for name,desc in [('Gabor','gabor'),('Silhouette','silhouette'),('HOG','hog')])
    first=t['top5'][0];dd=first['descriptor_distances'];gd=first['group_distances'];nd=first['normalized_distances'];con=first['group_contributions']
    E('GROUPS_NUMERIC',r'd_C=0.90\cdot'+n(dd['global_hsv'],9)+r'+0.10\cdot'+n(dd['spatial_hsv'],9)+'='+n(gd['color'],9)+r' \\ d_T=0.20\cdot'+n(dd['glcm'],9)+r'+0.80\cdot'+n(dd['gabor'],9)+'='+n(gd['texture'],9)+r' \\ d_S=0.72\cdot'+n(dd['silhouette'],9)+r'+0.10\cdot'+n(dd['hu'],9)+r'+0.18\cdot'+n(dd['hog'],9)+'='+n(gd['shape'],9))
    E('NORMALIZED_NUMERIC',r' \\ '.join(r'\widehat d_{'+letter+r'}=\frac{'+n(gd[g],9)+'}{'+n(t['distance_scaling'][g]['p95'],9)+r'+10^{-10}}='+n(nd[g],9) for g,letter in [('color','C'),('texture','T'),('shape','S')]))
    E('WEIGHTS_NUMERIC',r'q\approx1,\quad (W_C,W_T,W_S)=\frac{(0.40,0.30,0.30\cdot1)}{0.70+0.30\cdot1}=(0.40,0.30,0.30)')
    E('FINAL_NUMERIC',r'D=0.40\cdot'+n(nd['color'],9)+r'+0.30\cdot'+n(nd['texture'],9)+r'+0.30\cdot'+n(nd['shape'],9)+'='+n(sum(con.values()),9)+r' \\ S=1-'+n(sum(con.values()),9)+'='+n(first['similarity'],9)+r'\approx75.21\%')
    p['GROUPS_NUMERIC_EXPLANATION']=f"Cả ba khoảng cách chưa vượt p95 nên không bị bão hòa. Các đóng góp vào D lần lượt là màu sắc {n(con['color'],9)}, kết cấu {n(con['texture'],9)}, hình dạng {n(con['shape'],9)}; tổng bằng {n(sum(con.values()),9)}. q có sai số số học rất nhỏ quanh1 nên W được biểu diễn theo giá trị0.40/0.30/0.30."
    def scores(items):return table(['Hạng / mã ảnh','Màu sắc (%)','Kết cấu (%)','Hình dạng (%)','Tổng (%)'],[(f'{v["rank"]} / {v["image_id"]}',*[n(v['group_similarities'][g]*100,2) for g in ['color','texture','shape']],n(v['similarity']*100,2)) for v in items])
    p['TOP5_SCORES']=scores(t['top5'])
    p['RANK_ADVANTAGE']=table(['Nhóm','W × (S_hạng1 − S_hạng2)','Đóng góp (điểm %)'],[(name,n(adv[g]/100,9),f'{adv[g]:+.6f}') for name,g in [('Màu sắc','color'),('Kết cấu','texture'),('Hình dạng','shape')]]+[['Tổng',n(sum(adv.values())/100,9),f'{sum(adv.values()):+.6f}']])
    p['RANK_ADVANTAGE_TEXT']=f"Màu sắc tạo lợi thế {n(adv['color'],4)} điểm %, hình dạng {n(adv['shape'],4)} điểm %, trong khi kết cấu làm giảm {n(abs(adv['texture']),4)} điểm %. Tổng chênh lệch bằng {n(sum(adv.values()),4)} điểm %, đúng bằng {n(t['top5'][0]['similarity']*100,4)}−{n(t['top5'][1]['similarity']*100,4)}. Như vậy ảnh478 đứng đầu không phải vì cao hơn ở mọi thuộc tính, mà vì tổng có trọng số thuận lợi hơn."
    observations={
        'Q2':'Các ảnh đầu có vùng xanh hoặc xanh sẫm trên lưng/cánh, nhưng phần bụng, chiều dài đuôi và kiểu mỏ khác ảnh truy vấn. Với ảnh1192, điểm màu khoảng72,34% lớn hơn điểm hình dạng39,88%; kết cấu57,05% nằm giữa. Có thể quan sát hệ thống giữ được một phần tông xanh nhưng chưa tạo một danh sách đồng nhất về hình thể.',
        'Q3':'Ảnh truy vấn có đầu xanh, lưng xanh/vàng và bụng đỏ. Các kết quả đầu giữ một phần vùng bụng đỏ/hồng và thân có tương phản, nhưng nhiều ảnh thiếu mảng xanh/vàng. Ảnh1035 chỉ có điểm màu34,43%, trong khi kết cấu80,28% và hình dạng60,31% đưa điểm tổng lên55,95%. Đây là ví dụ màu tổng hợp và cấu trúc gần nhau chưa đủ giữ đúng bố trí nhiều mảng màu.',
        'Q4':'Ảnh truy vấn có các sọc đen/trắng khá rõ. Nhiều kết quả có tông nâu/xám hoặc hoa văn dạng vảy, không trùng đúng kiểu sọc. Ở ảnh558, màu74,32% nhưng kết cấu35,09% và hình dạng35,04%, nên tổng chỉ50,77%. Sự khác biệt giữa sọc và vảy cho thấy các thống kê tổng hợp chưa bảo đảm phân biệt đầy đủ kiểu vân lông.',
        'Q5':'Ảnh truy vấn có cổ dài, mỏ dài và chân mảnh; các kết quả có phần tông xám/nâu tương tự nhưng nhiều ảnh thân ngắn, cổ gọn. Ảnh377 đứng đầu với màu63,82%, kết cấu63,16%, hình dạng36,93%, tổng55,55%. Đây là trường hợp truy xuất chưa tốt theo đặc điểm hình thể nổi bật: các điểm màu/kết cấu đã bù cho sai khác lớn về cổ và thân. Khác tư thế so với tập ảnh chụp ngang cũng làm việc đối chiếu khó hơn.'}
    qualitative=[]
    for j,case in enumerate(cases[1:5],4):
        num=j+7
        qualitative.extend([f'**Trường hợp {case["case_id"]}: {case["title"]}.**',f'![Hình 4.{j}. Ảnh truy vấn {case["case_id"]} và Top-5 thực tế.](figures/ket_qua_{case["case_id"]}.png)',f'**Bảng 4.{num}. Điểm tương đồng của trường hợp {case["case_id"]}.**',scores(case['top5']),observations[case['case_id']]])
    p['QUALITATIVE_CASES']='\n\n'.join(qualitative)
    tm=t['timing_ms'];p['TIMING_VALUES']=table(['Công đoạn','Thời gian (ms)','Phạm vi'],[['Nạp mô hình',n(tm['model_load'],2),'Khởi tạo, chưa gồm suy luận.'],['Phân đoạn lần đầu',n(tm['yolo_cold_first'],2),'Có khởi tạo bộ suy luận của lần chạy.'],['Làm sạch/cắt/chuẩn hóa ảnh',n(tm['crop_resize_pad'],2),'Sau khi có mặt nạ, chưa trích đặc trưng.'],['Trích bảy bộ đặc trưng',n(tm['extract_all'],2),'Trên ảnh đã chuẩn hóa, LBP tắt.'],['Chuẩn hóa các đại lượng số',n(tm['scaler'],2),'Áp tham số đã xác định, không fit.'],['Đọc tập vector',n(tm['sql_materialization'],2),'Đọc1402 ảnh/vector, chưa tính khoảng cách.'],['So sánh/xếp hạng',n(sum(tm['rank_warm_5'])/5,2),'Trung bình5 lần trên vector đã nạp.'],['Toàn truy vấn minh họa',n(7262.671699994826,2),'Có tiếp nhận, các khối xử lý, DB và lưu ảnh kết quả.']])
    templates=[(OUT/'tools/chuong3.md.in').read_text(encoding='utf-8'),(OUT/'tools/chuong4.md.in').read_text(encoding='utf-8')]
    docs=[];equation_registry=[]
    for chapter,content in zip([3,4],templates):
        for key,value in p.items():content=content.replace('@@'+key+'@@',value)
        missing=re.findall(r'@@[^@]+@@',content);assert not missing,missing
        count=0
        def number(match):
            nonlocal count
            count+=1;latex=match[1].strip();equation_registry.append(dict(label=f'{chapter}.{count}',latex=latex))
            return '$$\n'+latex+'\n$$\n\n('+f'{chapter}.{count}'+')'
        content=re.sub(r'\$\$\s*([\s\S]*?)\s*\$\$',number,content)
        # Mechanical spacing only; no dictionary-based alteration of Vietnamese syllables or identifiers.
        for a,b in [('Chương4','Chương 4'),('tổng1','tổng 1'),('chuẩn hóa36','chuẩn hóa 36'),('vị trí28','vị trí 28'),('0.051630','0.051630'),('ảnh478','ảnh 478'),('ảnh487','ảnh 487'),('ảnh1192','ảnh 1192'),('ảnh1035','ảnh 1035'),('ảnh558','ảnh 558'),('ảnh377','ảnh 377'),('1402 ảnh/vector','1402 ảnh/vector'),('từ0','từ 0')]:content=content.replace(a,b)
        for a,b in [('Mảng504','Mảng 504'),('Mảng74','Mảng 74'),('Mảng2987','Mảng 2987'),('quanh1','quanh 1'),('bin6','bin 6'),('Bin287','Bin 287'),('Ảnh478','Ảnh 478'),('Ảnh1035','Ảnh 1035'),('Ảnh377','Ảnh 377'),('hàng3,cột1','hàng 3, cột 1'),('kích thước224','kích thước 224'),('thành33','thành 33'),('phải33','phải 33'),('Đọc1402','Đọc 1402'),('bình5','bình 5'),('phần đại diện của5','phần đại diện của 5'),('giữ7','giữ 7'),('giá trị0.40','giá trị 0.40'),('khoảng72','khoảng 72'),('dạng39','dạng 39'),('cấu57','cấu 57'),('màu34','màu 34'),('cấu80','cấu 80'),('dạng60','dạng 60'),('lên55','lên 55'),('màu74','màu 74'),('cấu35','cấu 35'),('dạng35','dạng 35'),('chỉ50','chỉ 50'),('màu63','màu 63'),('cấu63','cấu 63'),('dạng36','dạng 36'),('tổng55','tổng 55')]:content=content.replace(a,b)
        docs.append(content)
    result='\n\n'.join(docs).replace('**Bảng 4.11. Thời gian xử lý','**Bảng 4.15. Thời gian xử lý')
    assert not re.search(r'[A-Z]:[\\/]',result)
    for bad in ['Codex','fingerprint','manifest','checkpoint','deprecation','HTTP','YOLO_CONFIG_DIR','[Mã nguồn]','[Lý thuyết]','app.features.']:assert bad not in result,bad
    (OUT/'BAO_CAO_CHUONG_3_4_TIEU_LUAN.md').write_text(result,encoding='utf-8')
    (OUT/'evidence/equation_registry.json').write_text(json.dumps(equation_registry,ensure_ascii=False,indent=2),encoding='utf-8')
    appendix(t,c,cases)
    write_changes()
    inventory={}
    for name,path in [('original_word',Path(r'C:\Users\ZEADYONE\Downloads\btl-nhom-18 (1).docx')),('previous_report_word',OLD/'BAO_CAO_CHUONG_3_4.docx')]:
        with zipfile.ZipFile(path) as z:
            root=ET.fromstring(z.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
            inventory[name]=dict(paragraphs=len(root.findall('.//w:p',ns)),equations=len(root.findall('.//m:oMath',ns)),tables=len(root.findall('.//w:tbl',ns)),section_properties=ET.tostring(root.find('.//w:sectPr',ns),encoding='unicode'))
    (OUT/'evidence/source_document_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(words=len(result.split()),equations=len(equation_registry),cases_qualitative=5,case_self_match_appendix='Q6',main_no_absolute_paths=True),ensure_ascii=False))


def appendix(t,c,cases):
    a=['# PHỤ LỤC KỸ THUẬT\n','Phụ lục lưu những chi tiết đối chiếu và tái lập được chuyển khỏi thân báo cáo. Nội dung Chương 3–4 dùng văn phong chức năng; những vị trí mã nguồn, cấu hình và giới hạn triển khai vẫn được bảo toàn tại đây và trong bộ minh chứng gốc.\n',
    '## A. Nguồn số liệu và liên hệ với tài liệu gốc\n',
    'Bộ gốc tại [chuong_3_4_20261203](../chuong_3_4_20261203/README.md) được giữ nguyên. [MAPPING_REPORT_CODE.md](../chuong_3_4_20261203/MAPPING_REPORT_CODE.md) đối chiếu 59 công thức Equation của Word nguồn với mã; [AUDIT_FINDINGS.md](../chuong_3_4_20261203/AUDIT_FINDINGS.md) lưu những sai lệch và giới hạn. Các mục và phương trình trong bản tiểu luận được đánh số mới cho Chương 3–4, không sửa nguyên bản Chương 1–2.\n',
    'Nguồn truy vấn Q1 và các giá trị trích xuất: [QUERY_TRACE.json](../chuong_3_4_20261203/QUERY_TRACE.json), [QUERY_FEATURES.csv](../chuong_3_4_20261203/QUERY_FEATURES.csv), [TOP5_DISTANCE_BREAKDOWN.csv](../chuong_3_4_20261203/TOP5_DISTANCE_BREAKDOWN.csv). Vector ứng viên lấy từ evidence/gallery_vectors.npz; vector Q1 từ evidence/query_arrays.npz của bộ gốc.\n',
    '## B. Đối chiếu trực tiếp hai vector\n',
    '[DOI_CHIEU_VECTOR_ID478.csv](evidence/DOI_CHIEU_VECTOR_ID478.csv) chứa 3537 hàng; mỗi hàng có tên bộ đặc trưng, chỉ số, ý nghĩa, a, b, hiệu, bình phương hiệu và đóng góp Chi-square nếu phù hợp. Các thành phần đại diện không thay thế tổng toàn vector. [vector_comparison.json](evidence/vector_comparison.json) lưu tổng bình phương, khoảng cách và lợi thế của hạng 1 so với hạng 2.\n',
    'Các bảng GLCM/Hu trong thân bài sử dụng vector chuẩn hóa. GLCM 10D nằm tại Texture[28:38]; Hu 7D nằm tại Shape[64:71]. Các vị trí này là lát cắt Python, chỉ số bắt đầu từ 0.\n',
    '## C. Số liệu trung gian chi tiết\n','### C.1. Mômen thô, trung tâm và chuẩn hóa\n']
    m=t['hu']['moments'];a.append(table(['pq','m_pq','mu_pq','eta_pq'],[(q,sig(m['m'+q],12),sig(m['mu'+q],12) if 'mu'+q in m else '—',sig(m['nu'+q],12) if 'nu'+q in m else '—') for q in ['00','10','01','20','11','02','30','21','12','03']]))
    a.extend(['### C.2. Bảy công thức Hu\n',r'A=η30+η12; B=η21+η03; C=η30−3η12; D=3η21−η03. Các chữ A/B/C/D là ký hiệu giải thích, không phải biến riêng trong hàm production (OpenCV tính nội bộ).',table(['i','Công thức'],[[1,'η20+η02'],[2,'(η20−η02)²+4η11²'],[3,'C²+D²'],[4,'A²+B²'],[5,'CA(A²−3B²)+DB(3A²−B²)'],[6,'(η20−η02)(A²−B²)+4η11AB'],[7,'DA(A²−3B²)−CB(3A²−B²)']]),'### C.3. Ma trận Silhouette 8 × 8 đầy đủ\n',table(['r / c']+[str(i) for i in range(8)],[[i]+[n(v,8) for v in row] for i,row in enumerate(t['silhouette']['grid'])]),'### C.4. Khối HOG minh họa: 36 thành phần\n'])
    h=t['hog']['block'];a.append(table(['j','Trước norm','L2 đầu','Sau clip','L2-Hys cuối'],[(i,n(h['before'][i],10),n(h['first_norm'][i],10),n(h['clipped'][i],10),n(h['renormalized'][i],10)) for i in range(36)]))
    a.extend(['## D. Các truy vấn bổ sung và trường hợp tự khớp\n','[additional_queries.json](evidence/additional_queries.json) lưu nguồn, cấu hình, chất lượng mặt nạ, thời gian và Top5 của từng trường hợp. [KET_QUA_TRUY_VAN_MINH_HOA.csv](evidence/KET_QUA_TRUY_VAN_MINH_HOA.csv) giữ giá trị đầy đủ, gồm cả Q6. Các trường hợp được chọn định tính để minh họa, không phải mẫu ngẫu nhiên hoặc test độc lập; không có người chấm relevance và không tính metric mới.\n',
    'Q6 (ảnh chim thân tròn, hoa văn dày từ image13.jpg của Word nguồn) cho vector trùng ảnh 378 và điểm S=1. Đây là tự khớp theo biểu diễn của hệ thống, nên chỉ dùng đối chiếu tính nhất quán, không đưa vào năm ví dụ chất lượng ảnh mới. Thuật toán production không bị thay đổi; các ứng viên vẫn được giữ theo thứ tự thực tế.\n',
    '![Q6 và Top-5, chỉ dùng minh họa tự khớp.](figures/ket_qua_Q6.png)',table(['Trường hợp','Hạng','Mã ảnh','Metadata','S'],[(cc['case_id'],v['rank'],v['image_id'],v['species'],n(v['similarity'],10)) for cc in cases for v in cc['top5']]),
    '## E. Mapping chức năng và thông tin môi trường\n',table(['Chức năng','Vị trí triển khai'],[['Tiền xử lý/EXIF','app/preprocessing/core.py; orientation.py'],['Bảy bộ đặc trưng','app/features/color.py,texture.py,gabor.py,shape.py,hu.py,hog.py'],['Chuẩn hóa','app/features/normalization.py'],['Khoảng cách/p95/trọng số','app/retrieval/similarity.py'],['Điều phối/xếp hạng','app/pipeline.py; app/retrieval/search.py'],['Lược đồ và quản trị','app/models; app/database.py; app/datasets'],['Tiếp nhận/hiển thị','app/routes; app/templates']]),
    'Mã nghiệp vụ được sử dụng tại D:/PROJECT/BIRD_CBIR_CLEAN; bộ số liệu gồm 1402 ảnh, phiên bản v10-224-exif, TARGET_SIZE=224, HOG_SIZE=160. Interpreter thực thi và phiên bản thư viện của vòng trước được giữ tại [environment.json](../chuong_3_4_20261203/evidence/environment.json). Vòng biên soạn này không cài lại dependency của production, không chỉnh .env, trọng số, scaler, p95 hoặc DB. Các phụ thuộc xuất Word/PDF dùng riêng cho công cụ báo cáo.\n',
    '## F. Dữ liệu và giới hạn quản trị\n','Ảnh nguồn và PNG lưu ngoài PostgreSQL; DB chỉ quản lý đường dẫn, metadata và REAL[]. Không có pgvector hoặc chỉ mục ANN; chưa có CHECK cardinality/finite ở tầng SQL; ứng dụng thực hiện kiểm tra số chiều và giá trị hữu hạn. Chưa có giao diện CRUD/di trú tổng quát; snapshot/restore chỉ dành cho DB đích rỗng. Đường dẫn tuyệt đối hạn chế di chuyển máy, cần sao lưu đồng bộ DB và tệp ảnh. Truy vấn SQL không ORDER BY nên thứ tự hòa điểm chưa khóa theo ID. API 503 hiện dùng str(exception), là giới hạn bảo mật cần xem xét trước khi công khai hệ thống.\n',
    '## G. Đánh giá lịch sử và phạm vi sử dụng\n','Thí nghiệm loại đặc trưng theo loài trước đây dùng 1468 vector v8-hu7, trong đó 938 ảnh có nguồn nhãn; holdout có 504 truy vấn hợp lệ. Baseline B1 cũ dùng Global/Spatial=1/0, GLCM/Gabor=1/3 và 2/3, fit thống kê trên calibration, khác cấu hình hiện tại. nDCG=15.60%, mAP=8.44%, P@10=10.65% là kết quả lịch sử theo tiêu chí cùng loài, không phải metric thị giác của 1402 ảnh 224 × 224. Đề xuất no_silhouette 3257D chưa được triển khai trong cấu hình bảy bộ hiện tại. Pool thủ công cũ có 24 truy vấn từng được dùng lựa chọn trọng số và chưa phủ hết mọi cấu hình; đây không phải tập kiểm tra độc lập.\n',
    '## H. Kiểm chứng, bảo toàn và kết xuất\n','Bản cũ và các CSV/JSON/NPZ không bị ghi đè. [protection.json](evidence/protection.json) lưu hash trước/sau và fingerprint DB trong kết nối chỉ đọc. Bảng đối chiếu, số liệu và các truy vấn mới chỉ tạo trong thư mục báo cáo mới. Kết quả 82 kiểm thử phần mềm và ba ảnh PNG trích lại là kết quả đã có, được kế thừa có nguồn; không phải 82 ảnh được chấm relevance.\n',
    'Tài liệu chính dùng Times New Roman 13 pt cho văn bản, bảng, chú thích và đề mục. Công thức OMML 13 pt dùng Cambria Math để hiển thị ký hiệu Equation chuẩn của Word. Các hình chức năng có nền trắng, chữ đen; ảnh chim giữ màu vì chính màu là đối tượng phân tích, không phải màu trang trí. Trạng thái kiểm tra kết xuất Word/PDF thực tế được lưu trong evidence và tệp word-layout đi kèm.\n'])
    (OUT/'PHU_LUC_KY_THUAT.md').write_text('\n\n'.join(a),encoding='utf-8')


def write_changes():
    s='''# DANH SÁCH ĐIỀU CHỈNH CHƯƠNG 3–4

## Nội dung biên soạn lại

- Viết lại toàn bộ lập luận theo văn phong tiểu luận; mở đầu bằng mục tiêu biểu diễn nội dung ảnh, không mở bằng môi trường hoặc audit.
- Tổ chức Chương 3–4 đúng phân cấp yêu cầu. Bảy đặc trưng đều có các phần a–f: mục đích, đầu vào/tham số, phép tính, kết quả, đánh đổi, đầu ra/liên hệ Chương 2.
- Việt hóa thuật ngữ; bỏ nhãn [Mã nguồn]/[Lý thuyết] lặp lại và cách viết mệnh lệnh. Giữ tên chuẩn của thuật toán và công cụ.
- Giữ công thức, tham số và số liệu thật; giải thích đầu vào, nguồn đại lượng, miền giá trị, ý nghĩa đầu ra. Phương án thay thế chỉ được phân tích lý thuyết, không giả làm kết quả tối ưu.

## Bổ sung

- Tính lại 3537 đóng góp từ Q1 và ảnh 478, không chỉ lấy khoảng cách đã có. Trình bày đủ 10 thành phần GLCM và 7 thành phần Hu, hiệu/bình phương hiệu, tổng và căn; thêm thành phần đại diện của năm bộ còn lại.
- Thay số xuyên suốt từ khoảng cách riêng → nhóm → p95 → W(q) → D → S. Giải thích lợi thế hạng 1 so với hạng 2 bằng đóng góp từng nhóm.
- Vẽ lại sáu sơ đồ chức năng/ERD có nền trắng, chữ đen, nhãn tiếng Việt; không đặt tên tệp Python làm tên khối. Chỉnh hình đặc trưng theo phong cách học thuật.
- Thêm bốn truy vấn minh họa ngoài Q1: xanh, nhiều mảng màu, sọc, cổ/chân dài; giữ cả trường hợp chưa tốt. Truy vấn Q6 tự khớp được tách sang phụ lục, không dùng như ảnh mới để tạo ấn tượng chất lượng.
- Đánh giá tách biệt chức năng, chất lượng định tính và hiệu năng; không tạo Precision/Recall/mAP/nDCG mới thiếu người chấm độc lập.

## Chuyển khỏi thân báo cáo

Đường dẫn máy, môi trường Python, lỗi cài đặt, chi tiết route/HTTP, hàm/dòng code, hash/fingerprint/checkpoint, tác dụng phụ thư viện, cảnh báo dependency và quy trình bảo vệ nằm trong PHU_LUC_KY_THUAT.md hoặc bộ mapping/audit gốc. Các giới hạn ảnh hưởng nội dung, nhất quán dữ liệu và đánh giá vẫn được giữ ngắn gọn trong thân bài.

## Định dạng

A4; Times New Roman 13 pt; nội dung căn đều hai bên; đề mục đánh số, chữ đen và đậm; bảng có viền đơn giản, không tô; chú thích đánh số theo chương; công thức OMML 13 pt chỉnh sửa được. Công thức dùng font toán Cambria Math cho ký hiệu; các đoạn văn và bảng dùng Times New Roman. Kiểm tra kết xuất thực tế qua Microsoft Word/PDF và xem các trang công thức, bảng, hình, không chỉ đếm XML.

## Cần đồng bộ Chương 1–2, không tự sửa bản gốc

1. 384 × 384 là số cũ; chuẩn hóa chung hiện là 224 × 224. HOG vẫn dùng 160 × 160; Gabor/Silhouette dùng 128 × 128.
2. Tập nguồn có 1407 tệp, 1402 ảnh/vector hợp lệ, 5 ảnh lỗi phát hiện; không kế thừa con số 200 loài chưa xác minh. Có 33 giá trị metadata không đồng nghĩa với 33 loài đã xác minh.
3. Bảy bộ tham gia xếp hạng có 3537D; cấu trúc lưu trữ 3565D còn 28 vị trí LBP trọng số 0, không gọi là tám bộ đang xếp hạng.
4. a=0.10, b=0.50 là hằng của histogram, khác trọng số kết hợp. GLCM ghi rõ epsilon của entropy và quy tắc correlation suy biến; Gabor là trị tuyệt đối đáp ứng thực, xử lý biên phản xạ; HOG gán hướng trực tiếp/chia 256/epsilon=10⁻⁵/giới hạn 0.2; Hu phân biệt ba tầng φ/ℓ/z.
5. Scaler/p95 của tập 1402 ảnh production không phải đánh giá holdout. Các chỉ số bộ dữ liệu/cấu hình cũ là lịch sử, không gắn sang cấu hình mới.

Tất cả dữ liệu minh chứng cũ và mã nghiệp vụ được giữ nguyên. Bản tiểu luận được xuất thành tệp mới, không ghi đè báo cáo trước.
'''
    # These editorial notes are supplementary, not the academic chapter text.
    (OUT/'DANH_SACH_DIEU_CHINH.md').write_text(s,encoding='utf-8')


if __name__=='__main__':main()
