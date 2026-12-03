# Mapping công thức báo cáo → code thực tế


Phạm vi: BIRD_CBIR_CLEAN, profile v10-224-exif, ngày 03/12/2026. 59 Equation được đọc trực tiếp từ OMML trong file Word gốc. ID EQxxx là số thứ tự audit, không thay số mục/công thức của Word. Bxxxx là vị trí block trong document.xml; các mục thực tế đã xác định lại theo nội dung vì mục lục đầu Word không dùng như tiêu đề thân bài. Nguyên OMML nằm trong `source_word/equations.json`; nội dung bảng/text nằm `source_word/extracted.md`.


Mỗi phương trình dưới có: công thức gốc, vị trí triển khai, biến/ký hiệu và nguồn, input/output, tham số, trạng thái và nội dung cần bổ sung. Khớp toán học không đồng nghĩa bit-exact ở mọi dtype; nơi có eps/nhánh thư viện/thuật toán ẩn được ghi “khớp về nguyên lý + chi tiết triển khai”.


## 2.1.1 Global HSV — EQ001..EQ006



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground|
|Output / nơi dùng tiếp|Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Code chính|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Code xử lý tiếp|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|


### EQ001 — 2.1.1 Global HSV, block B0159

Công thức gốc (linear hóa từ OMML): `D_{GlobalHSV}=18×4×4=288`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|JOINT_DIM=int(np.prod(JOINT_BINS))=288; JOINT_BINS=(18,4,4) là hằng module.|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Đúng 288 chiều; không nhầm với Color tổng 504D.|


### EQ002 — 2.1.1 Global HSV, block B0160

Công thức gốc (linear hóa từ OMML): `i=16h+4s+v (0≤h<18, 0≤s<4, 0≤v<4)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|h, s, v là chỉ số ba trục kết quả histogramdd; histogram.ravel() mặc định C-order nên i=16h+4s+v.|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Không phải flatten các pixel HSV của ảnh.|


### EQ003 — 2.1.1 Global HSV, block B0163

Công thức gốc (linear hóa từ OMML): `w(p)=a+(1-a)(S(p))/(255)    0≤ a≤1`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|S(p)=pixels[:,1], với pixels=hsv[mask]. saturation_weights=.10+.90*S.astype(float32)/255 truyền vào weights của histogramdd; a=.10 trong code.|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|w là trọng số từng pixel, không phải trọng số Color. Công thức tham số hóa được triển khai với a=.10.|


### EQ004 — 2.1.1 Global HSV, block B0164

Công thức gốc (linear hóa từ OMML): `C_{h,s,v}=∑_{p∈Ω}^{​}(M)(p) w(p) 1[HSV(p)∈B(h,s,v)]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|C=histogram trước làm trơn; mask lấy foreground; histogramdd nhận pixels, bins và range ((0,180),(0,256),(0,256)).|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Hàm cộng trọng số pixel vào bin chung H/S/V, tích lũy float64 rồi cast float32. Không dùng nhãn loài.|


### EQ005 — 2.1.1 Global HSV, block B0165

Công thức gốc (linear hóa từ OMML): `accent(C)_{h,s,v}=bC_{h,s,v}+(1-b)/(2)C_{(h-1) mod 18,s,v}+(1-b)/(2)C_{(h+1) mod 18,s,v}    0≤ b≤1`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|Ctilde=.50*histogram+.25*np.roll(histogram,1, axis=0)+.25*np.roll(histogram,-1, axis=0). b=.50, H_b=18.|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Hai hệ số láng giềng đều (1−b)/2=.25; np.roll tạo modulo Hue. Không làm trơn S/V.|


### EQ006 — 2.1.1 Global HSV, block B0166

Công thức gốc (linear hóa từ OMML): `f_{h,s,v}=(accent(C)_{h,s,v})/(∑_{a,b,c}^{​}(accent(C)_{a,b,c}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu ↔ biến / nguồn đại lượng|f=histogram.ravel(); total=float(histogram.sum()); histogram/=total khi total>0.|
|Input → output; nơi dùng|HSV uint8 H∈0..179, S/V∈0..255 từ cv2.cvtColor(processed.image, BGR2HSV); mask bool 224 foreground → Weighted counts288 → Hue smoothing288 → L1 float32, Color[0:288]|
|Tham số và nguồn|Bins18×4×4, a=.10, b=.50, hai láng giềng=.25 trong code; minimum_pixels=1; không đọc a/b từ.env.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Đầu vào ít hơn minimum_pixels=1 trả vector 0. Đây là L1 riêng Global, không phải toàn Color.|


## 2.1.2 Spatial HSV — EQ007..EQ012



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên|
|Output / nơi dùng tiếp|Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Code chính|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Code xử lý tiếp|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|


### EQ007 — 2.1.2 Spatial HSV, block B0191

Công thức gốc (linear hóa từ OMML): `D_{SpatialHSV}=3×12×3×2=216`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|SPATIAL_DIM=SPATIAL_REGIONS*SPATIAL_REGION_DIM=3*72=216.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Ba vùng, mỗi vùng 12×3×2=72D.|


### EQ008 — 2.1.2 Spatial HSV, block B0192

Công thức gốc (linear hóa từ OMML): `i=72r+6h+2s+v (0≤r<3, 0≤h<12, 0≤s<3, 0≤v<2)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|r là thứ tự vòng lặp vùng 0..2; flatten histogram C-order và concatenate vùng cho i=72r+6h+2s+v.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Đây là index local Spatial; vị trí trong Color cộng 288.|


### EQ009 — 2.1.2 Spatial HSV, block B0195

Công thức gốc (linear hóa từ OMML): `M_{r}(p)=M(p) 1[p∈Ω_{r}]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|M_r=region_mask, bắt đầu zeros_like(binary), chỉ gán lát [y1:y2, boundaries[r]:boundaries[r+1]] bằng binary cùng lát.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|boundaries=np.linspace(x1, x2,4, dtype=int); bbox lấy từ mask cuối, không phải bộ phận giải phẫu.|


### EQ010 — 2.1.2 Spatial HSV, block B0196

Công thức gốc (linear hóa từ OMML): `C_{r,h,s,v}=∑_{p∈Ω}^{​}(M_{r})(p) w(p) 1[HSV(p)∈B(h,s,v)]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|C_r tạo bằng _joint_hsv_histogram(hsv, region_mask, SPATIAL_BINS, minimum_pixels=8). Trọng số Saturation như Global.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Vùng ít hơn 8 foreground pixel trả 72 số 0; bins khác Global.|


### EQ011 — 2.1.2 Spatial HSV, block B0197

Công thức gốc (linear hóa từ OMML): `accent(C)_{r,h,s,v}=bC_{r,h,s,v}+(1-b)/(2)C_{r,(h-1) mod 12,s,v}+(1-b)/(2)C_{r,(h+1) mod 12,s,v}   0≤ b≤1`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|Ctilde_r dùng .50/.25/.25 và np.roll trên trục Hue có 12 bin; b=.50 là hằng.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Modulo 12, không phải 18; không phải thay trọng số nhóm Color.|


### EQ012 — 2.1.2 Spatial HSV, block B0198

Công thức gốc (linear hóa từ OMML): `f_{r,h,s,v}=(accent(C)_{r,h,s,v})/(∑_{a,b,c}^{​}(accent(C)_{r,a,b,c}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:57](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:57>) — `extract_color_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|f_r là smoothed histogram chia tổng riêng vùng; np.concatenate ba vùng tạo 216D.|
|Input → output; nơi dùng|Cùng HSV/mask 224; bbox từ mask_bbox(binary), boundaries dùng linspace 4 biên nguyên → Ba histogram 72D L1 riêng →216D, ghép Color[288:504]|
|Tham số và nguồn|Ba vùng, bins12×3×2, minimum_pixels=8; gọi cùng helper với12Hue bins; các giá trị là hằng.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Mỗi vùng tổng 1 hoặc 0; Spatial tổng tối đa 3, không L1 lần nữa sau ghép.|


## 2.2.1 GLCM — EQ013..EQ021



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True|
|Output / nơi dùng tiếp|Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Code chính|[app/features/texture.py:91](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:91>) — `extract_texture_features`|
|Code xử lý tiếp|[app/features/normalization.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:44>) — `transform`|


### EQ013 — 2.2.1 GLCM, block B0219

Công thức gốc (linear hóa từ OMML): `D_{GLCM}=5×2=10`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:91](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:91>) — `extract_texture_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|GLCM_DIM=10 tương ứng 5 properties × (Mean, Std); TEXTURE_DIM cơ sở=LBP 28+GLCM 10=38.|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Không gọi toàn bộ 38D là GLCM.|


### EQ014 — 2.2.1 GLCM, block B0222

Công thức gốc (linear hóa từ OMML): `P_{δ}(i,j)=(C_{δ}(i,j))/(∑_{a,b}^{​}(C_{δ})(a,b))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:38](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:38>) — `_masked_glcm`|
|Ký hiệu ↔ biến / nguồn đại lượng|C_delta được cộng tại (source, target) và (target, source) bằng np.add.at; matrix/=matrix.sum().|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Chỉ cặp có cả hai mask=True; C đã đối xứng, diagonal tăng hai lần; không cặp thì P=zeros.|


### EQ015 — 2.2.1 GLCM, block B0224

Công thức gốc (linear hóa từ OMML): `Contrast=∑_{i,j}^{​}((i-j)^{2})P(i,j)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu ↔ biến / nguồn đại lượng|i, j=np.indices(matrix.shape); delta=i−j; contrast=sum(matrix*delta**2).|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|i, j là mức lượng tử 0..31, không là tọa độ pixel.|


### EQ016 — 2.2.1 GLCM, block B0225

Công thức gốc (linear hóa từ OMML): `Homogeneity=∑_{i,j}^{​}((P(i,j))/(1+(i-j)^{2}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu ↔ biến / nguồn đại lượng|homogeneity=sum(matrix/(1.0+delta**2)).|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Mẫu số là 1+(i−j)^2, không phải 1+abs(i−j).|


### EQ017 — 2.2.1 GLCM, block B0226

Công thức gốc (linear hóa từ OMML): `Energy=sqrt(∑_{i,j}^{​}(P)(i,j)^{2})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu ↔ biến / nguồn đại lượng|energy=sqrt(sum(matrix**2)); matrix=P_delta đã chuẩn hóa.|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|ASM=sum(P²); Energy có căn. Không đổi hai tên cho nhau.|


### EQ018 — 2.2.1 GLCM, block B0227

Công thức gốc (linear hóa từ OMML): `Correlation=(∑_{i,j}^{​}((i-μ_{x}))(j-μ_{y})P(i,j))/(σ_{x}σ_{y})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu ↔ biến / nguồn đại lượng|marginal_i/j tính bằng sum theo trục; mean_i/j và std_i/j tính từ phân bố biên; correlation dùng tổng (i−mean_i)(j−mean_j)P chia tích std.|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Nếu mẫu số≤1e−12 trả 1; P rỗng trả 0 do nhánh đầu hàm. Cần bổ sung quy ước này.|


### EQ019 — 2.2.1 GLCM, block B0228

Công thức gốc (linear hóa từ OMML): `Entropy=-∑_{i,j:P(i,j)>0}^{​}(P)(i,j)log_{2}P(i,j)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu ↔ biến / nguồn đại lượng|positive=matrix[matrix>0]; entropy=−sum(positive*log2(positive+1e−12)).|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Khớp nguyên lý entropy nhưng có epsilon trong log, không bit-exact với log2(P) lý tưởng.|


### EQ020 — 2.2.1 GLCM, block B0231

Công thức gốc (linear hóa từ OMML): `bar(T)=(1)/(4)∑_{k=1}^{4}(T_{k})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:91](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:91>) — `extract_texture_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|per_angle có shape (4,5); per_angle.mean(axis=0) lấy trung bình bốn hướng cho từng thống kê.|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Mean trên hướng, trước StandardScaler.|


### EQ021 — 2.2.1 GLCM, block B0232

Công thức gốc (linear hóa từ OMML): `Std(T)=sqrt((1)/(4)∑_{k=1}^{4}((T_{k}-bar(T))^{2}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:91](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:91>) — `extract_texture_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|per_angle.std(axis=0) dùng ddof=0; column_stack((mean, std)).ravel() xen kẽ từng cặp Mean/Std.|
|Input → output; nơi dùng|Gray uint8 từ BGR2GRAY; quantized=min(gray.uint16*32//256,31); chỉ cặp có hai mask=True → Bốn ma trận32×32 →4×5 thống kê →10 Mean/Std xen kẽ, Texture[28:38]|
|Tham số và nguồn|32mức; offsets(0,1),(-1,1),(-1,0),(-1,-1); epsilon correlation/entropy1e−12; std ddof=0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Population Std, không ddof=1; thứ tự 10 chiều có tên đầy đủ trong CSV.|


## 2.2.2 Gabor — EQ022..EQ030



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128|
|Output / nơi dùng tiếp|18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Code chính|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Code xử lý tiếp|[app/features/normalization.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:44>) — `transform`|


### EQ022 — 2.2.2 Gabor, block B0256

Công thức gốc (linear hóa từ OMML): `D_{Gabor}=3×6×2=36`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|GABOR_DIM=len(GABOR_WAVELENGTHS)*len(GABOR_ORIENTATIONS)*2=3*6*2=36.|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|18 filter, mỗi filter có Mean và Std.|


### EQ023 — 2.2.2 Gabor, block B0259

Công thức gốc (linear hóa từ OMML): `g(x,y)=exp[-(x'​^{2}+γ^{2}y'​^{2})/(2σ^{2})]cos((2πx')/(λ)+ψ)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu ↔ biến / nguồn đại lượng|g=cv2.getGaborKernel((K, K), sigma, orientation, wavelength, gamma=.5, psi=0, ktype=CV_32F).|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Kernel thực cosine hữu hạn, không phải Gabor phức.|


### EQ024 — 2.2.2 Gabor, block B0260

Công thức gốc (linear hóa từ OMML): `x'=xcosθ+ysinθ,  y'=-xsinθ+ycosθ`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu ↔ biến / nguồn đại lượng|x, y là tọa độ centered của kernel; orientation=theta. getGaborKernel thực hiện xoay tọa độ bên trong OpenCV.|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Không bịa biến Python xprime/yprime trong production; chúng là đại lượng toán học của hàm thư viện.|


### EQ025 — 2.2.2 Gabor, block B0262

Công thức gốc (linear hóa từ OMML): `σ=0.56λ,  γ=0.5,  ψ=0`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu ↔ biến / nguồn đại lượng|sigma=.56*wavelength; gamma=.5 và psi=0 trong _kernel; không đọc .env.|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|K=ceil(6sigma) rồi nâng lẻ, tương ứng 15/27/55; không fit các hệ số này từ query.|


### EQ026 — 2.2.2 Gabor, block B0264

Công thức gốc (linear hóa từ OMML): `accent(g)=(g-bar(g))/(sqrt(∑(g-bar(g))^{2})+10^{-8})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu ↔ biến / nguồn đại lượng|kernel-=float(kernel.mean()); kernel/=float(sqrt(sum(kernel*kernel))+1e−8).|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Epsilon ở ngoài căn, khác eps² trong căn của L2-Hys.|


### EQ027 — 2.2.2 Gabor, block B0265

Công thức gốc (linear hóa từ OMML): `Q_{θ,λ}(p)=|(I*accent(g)_{θ,λ})(p)|`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|response=abs(cv2.filter2D(resized, CV_32F, kernel, borderType=BORDER_REFLECT)).|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|filter2D là correlation. Kernel ψ=0 đối xứng qua gốc được kiểm chứng số, nhưng vẫn phải ghi đúng phép gọi và biên.|


### EQ028 — 2.2.2 Gabor, block B0266

Công thức gốc (linear hóa từ OMML): `μ_{θ,λ}=(1)/(N)∑_{p∈Ω^{*}}^{​}(Q_{θ,λ})(p)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|values=response[valid]; float(values.mean()). valid là mask sau co hoặc mask 128 fallback.|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Omega* chỉ vùng thống kê hợp lệ, không toàn nền; đây là Mean thô trước scaler.|


### EQ029 — 2.2.2 Gabor, block B0267

Công thức gốc (linear hóa từ OMML): `σ_{θ,λ}=sqrt((1)/(N)∑_{p∈Ω^{*}}^{​}([Q_{θ,λ}(p)-μ_{θ,λ}]^{2}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|float(values.std()) dùng ddof=0; statistics.extend((mean, std)).|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Std của abs-response, trước z; vector 36 không giữ bản đồ vị trí đáp ứng.|


### EQ030 — 2.2.2 Gabor, block B0269

Công thức gốc (linear hóa từ OMML): `N=|Ω^{*}|`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:43](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:43>) — `extract_gabor_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|N=len(values)=valid.sum(); mask co ellipse với radius=max(1, round(lambda/2)); nếu rỗng dùng mask 128.|
|Input → output; nơi dùng|Gray float32/255; fill nền bằng foreground mean; AREA resize128 và mask NEAREST128 → 18 abs-response →36 Mean/Std float32, Texture[38:74]|
|Tham số và nguồn|Lambda4/8/16; theta=k*pi/6; sigma=.56lambda; gamma=.5, psi=0; K15/27/55; BORDER_REFLECT; eps1e−8; co mask theo lambda/2.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Bán kính 2/4/8 không bằng nửa kernel Gabor; không bảo đảm loại hoàn toàn ảnh hưởng biên.|


## 2.3.1 BBox Silhouette — EQ031..EQ032



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Mask bool 224; bbox crop, square pad, uint8 AREA resize128 rồi threshold>=.5|
|Output / nơi dùng tiếp|8×8 occupancy row-major64 float32[0,1], Shape[0:64]|
|Tham số và nguồn|Size128, grid8, cell 16×16; không L1/StandardScaler; hằng module.|
|Code chính|[app/features/shape.py:33](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\shape.py:33>) — `_silhouette_grid`|
|Code xử lý tiếp|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|


### EQ031 — 2.3.1 BBox Silhouette, block B0296

Công thức gốc (linear hóa từ OMML): `D_{Silhouette}=8×8=64,  i=8r+c`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/shape.py:33](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\shape.py:33>) — `_silhouette_grid`|
|Ký hiệu ↔ biến / nguồn đại lượng|SILHOUETTE_DIM=GRID_SIZE*GRID_SIZE=64; vòng lặp hàng ngoài, cột trong tạo i=8r+c.|
|Input → output; nơi dùng|Mask bool 224; bbox crop, square pad, uint8 AREA resize128 rồi threshold>=.5 → 8×8 occupancy row-major64 float32[0,1], Shape[0:64]|
|Tham số và nguồn|Size128, grid8, cell 16×16; không L1/StandardScaler; hằng module.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Vị trí nằm Shape[0:64], không có Shape Scalar.|


### EQ032 — 2.3.1 BBox Silhouette, block B0299

Công thức gốc (linear hóa từ OMML): `f_{i}=(∑_{p∈C_{i}}^{​}(M^{*})(p))/(|C_{i}|)=(∑_{p∈C_{i}}^{​}(M^{*})(p))/(256)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/shape.py:33](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\shape.py:33>) — `_silhouette_grid`|
|Ký hiệu ↔ biến / nguồn đại lượng|normalized=_bbox_normalized_mask(mask); mỗi cell 16×16 bool được lấy float(np.mean(cell)).|
|Input → output; nơi dùng|Mask bool 224; bbox crop, square pad, uint8 AREA resize128 rồi threshold>=.5 → 8×8 occupancy row-major64 float32[0,1], Shape[0:64]|
|Tham số và nguồn|Size128, grid8, cell 16×16; không L1/StandardScaler; hằng module.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Mẫu số 256 khớp128/8; resize mask uint8 có làm tròn trước threshold>=.5.|


## 2.3.2 Hu Moments — EQ033..EQ048



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True)|
|Output / nơi dùng tiếp|Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Code chính|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Code xử lý tiếp|[app/features/normalization.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:44>) — `transform`|


### EQ033 — 2.3.2 Hu Moments, block B0322

Công thức gốc (linear hóa từ OMML): `D_{Hu}=7,  Φ=[ϕ_{1},ϕ_{2},…,ϕ_{7}]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Ký hiệu ↔ biến / nguồn đại lượng|raw=cv2.HuMoments(cv2.moments(binary, binaryImage=True)).ravel(); raw là phi7 float64.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Đây là vector Hu gốc, không phải số được lưu trực tiếp vào DB.|


### EQ034 — 2.3.2 Hu Moments, block B0324

Công thức gốc (linear hóa từ OMML): `L=[l_{1},l_{2},…,l_{7}],  Z=[z_{1},z_{2},…,z_{7}]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Ký hiệu ↔ biến / nguồn đại lượng|raw=phi; result=ell float32 trong extract_hu_moments; normalizers.hu.transform tạo z trong Shape[64:71].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Giữ riêng phi/ell/z; mean_ và scale_ lấy từ hu_scaler.joblib fit gallery 1402.|


### EQ035 — 2.3.2 Hu Moments, block B0327

Công thức gốc (linear hóa từ OMML): `m_{pq}=∑_{x,y}^{​}(x^{p})y^{q}M(x,y)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|cv2.moments trả các key m00, m10, m01, m20, m11, m02, m30, m21, m12, m03; binaryImage=True coi foreground là1.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Moment theo raster224, không weighted bởi intensity hoặc kích thước vật lý.|


### EQ036 — 2.3.2 Hu Moments, block B0328

Công thức gốc (linear hóa từ OMML): `bar(x)=(m_{10})/(m_{00}),  bar(y)=(m_{01})/(m_{00})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|xbar=m10/m00; ybar=m01/m00; OpenCV dùng bên trong tính central moments, trace giữ đủ các m.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Mask không rỗng nên m00>0; centroid của query đã tính minh họa.|


### EQ037 — 2.3.2 Hu Moments, block B0329

Công thức gốc (linear hóa từ OMML): `μ_{pq}=∑_{x,y}^{​}((x-bar(x))^{p})(y-bar(y))^{q}M(x,y)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|cv2.moments trả mu20, mu11, mu02, mu30, mu21, mu12, mu03 theo tọa độ đã trừ trọng tâm.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Mu moment khác mean_ của StandardScaler.|


### EQ038 — 2.3.2 Hu Moments, block B0330

Công thức gốc (linear hóa từ OMML): `η_{pq}=(μ_{pq})/(μ_{00}^{1+(p+q)/2})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|Các key nu20, nu11, nu02, nu30, nu21, nu12, nu03 của OpenCV tương ứng eta chuẩn hóa.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Đúng số mũ 1+(p+q)/2; không thay nu bằng raw m.|


### EQ039 — 2.3.2 Hu Moments, block B0332

Công thức gốc (linear hóa từ OMML): `A=η_{30}+η_{12},  B=η_{21}+η_{03}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|A=nu30+nu12; B=nu21+nu03. Production không tạo biến A/B riêng vì HuMoments đóng gói tính toán.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Script độc lập tái lập A/B từ moments thật để kiểm đa thức.|


### EQ040 — 2.3.2 Hu Moments, block B0333

Công thức gốc (linear hóa từ OMML): `C=η_{30}-3η_{12},  D=3η_{21}-η_{03}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|C=nu30−3nu12; D=3nu21−nu03. Tính bên trong cv2.HuMoments.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Script kiểm chứng C/D từ các normalized moments của mask.|


### EQ041 — 2.3.2 Hu Moments, block B0335

Công thức gốc (linear hóa từ OMML): `ϕ_{1}=η_{20}+η_{02}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi1=nu20+nu02 tương ứng raw[0].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Đã tính lại độc lập từ nu và so số với OpenCV.|


### EQ042 — 2.3.2 Hu Moments, block B0336

Công thức gốc (linear hóa từ OMML): `ϕ_{2}=(η_{20}-η_{02})^{2}+4η_{11}^{2}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi2=(nu20−nu02)^2+4nu11^2 tương ứng raw[1].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Không nhầm mu với nu.|


### EQ043 — 2.3.2 Hu Moments, block B0337

Công thức gốc (linear hóa từ OMML): `ϕ_{3}=C^{2}+D^{2}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi3=C^2+D^2 tương ứng raw[2].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|C, D là tổ hợp eta, không cường độ màu.|


### EQ044 — 2.3.2 Hu Moments, block B0338

Công thức gốc (linear hóa từ OMML): `ϕ_{4}=A^{2}+B^{2}`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi4=A^2+B^2 tương ứng raw[3].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|A, B lấy từ eta30/eta12 và eta21/eta03.|


### EQ045 — 2.3.2 Hu Moments, block B0339

Công thức gốc (linear hóa từ OMML): `ϕ_{5}=CA(A^{2}-3B^{2})+DB(3A^{2}-B^{2})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi5=C*A*(A^2−3B^2)+D*B*(3A^2−B^2) tương ứng raw[4].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Có thể âm; signed-log giữ dấu.|


### EQ046 — 2.3.2 Hu Moments, block B0340

Công thức gốc (linear hóa từ OMML): `ϕ_{6}=(η_{20}-η_{02})(A^{2}-B^{2})+4η_{11}AB`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi6=(nu20−nu02)*(A^2−B^2)+4*nu11*A*B tương ứng raw[5].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|4eta11AB là tích với A và B, không phải subscript 11AB.|


### EQ047 — 2.3.2 Hu Moments, block B0341

Công thức gốc (linear hóa từ OMML): `ϕ_{7}=DA(A^{2}-3B^{2})-CB(3A^{2}-B^{2})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; `cv2.moments`/`cv2.HuMoments` thực hiện nội bộ, không bịa các biến Python A/B/C/D trong production.|
|Ký hiệu ↔ biến / nguồn đại lượng|phi7=D*A*(A^2−3B^2)−C*B*(3A^2−B^2) tương ứng raw[6].|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Phản chiếu có thể đổi dấu phi7; không khẳng định bất biến gương.|


### EQ048 — 2.3.2 Hu Moments, block B0343

Công thức gốc (linear hóa từ OMML): `l_{i}={[-sign(ϕ_{i})log_{10}|ϕ_{i}|,,|ϕ_{i}|>10^{-30}; 0,,|ϕ_{i}|≤10^{-30}]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Ký hiệu ↔ biến / nguồn đại lượng|nonzero=abs(raw)>1e−30; result[nonzero]=−sign(raw)*log10(abs(raw)); các chiều còn lại bằng 0.|
|Input → output; nơi dùng|Mask224 uint8 nhị phân; cv2.moments(binaryImage=True) → Phi7 float64 →ell7 float32 →z7 float32 Shape[64:71] sau normalizers|
|Tham số và nguồn|Threshold1e−30; NaN=0, Inf=±30; mean_/scale_ từ hu_scaler.joblib tại models/dataset_v2_224.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|nan_to_num thay NaN=0, Inf=±30; không clip mọi giá trị hữu hạn.|


## 2.3.3 HOG — EQ049..EQ059



|Hạng mục|Giá trị đã kiểm tra|
|---|---|
|Nguồn input / dtype / miền|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize|
|Output / nơi dùng tiếp|Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Code chính|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`|
|Code xử lý tiếp|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|


### EQ049 — 2.3.3 HOG, block B0363

Công thức gốc (linear hóa từ OMML): `D_{HOG}=9×9×2×2×9=2916`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|HOG_DIM=HOG_BLOCKS_PER_AXIS^2*HOG_REGION_DIM=9^2*36=2916.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|9 block mỗi trục từ160/16−2+1; không dùng224/16.|


### EQ050 — 2.3.3 HOG, block B0364

Công thức gốc (linear hóa từ OMML): `i=([(9b_{r}+b_{c})×2+c_{r}]×2+c_{c})×9+k`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|normalized_blocks có shape(9,9,2,2,9), ravel C-order; i=((((9br+bc)*2+cr)*2+cc)*9+k).|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp công thức/cấu hình đã kiểm tra|
|Cần trình bày/bổ sung|Chỉ số lưu Shape cộng 71; không đồng nghĩa một index là một pixel.|


### EQ051 — 2.3.3 HOG, block B0368

Công thức gốc (linear hóa từ OMML): `J=sqrt(Resize_{160×160}(M⋅(I_{gray})/(255)))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`|
|Ký hiệu ↔ biến / nguồn đại lượng|gray=BGR2GRAY.astype(float32)/255; gray[~mask]=0; resized=AREA160; hog(transform_sqrt=True) tạo J.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Sqrt sau resize, mask trước resize; không đảo hai phép toán.|


### EQ052 — 2.3.3 HOG, block B0370

Công thức gốc (linear hóa từ OMML): `G_{x}(x,y)=J(x+1,y)-J(x-1,y)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|_hog_channel_gradient: g_col[:,1:-1]=channel[:,2:]−channel[:,:-2]; g_col hai cột biên bằng 0.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Gx không chia 2; quy tắc biên thuộc implementation đang cài.|


### EQ053 — 2.3.3 HOG, block B0371

Công thức gốc (linear hóa từ OMML): `G_{y}(x,y)=J(x,y+1)-J(x,y-1)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|g_row[1:-1,:]=channel[2:,:]−channel[:-2,:]; g_row hai hàng biên bằng 0.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Gy dương theo chiều y ảnh đi xuống; không chia 2.|


### EQ054 — 2.3.3 HOG, block B0372

Công thức gốc (linear hóa từ OMML): `m(x,y)=sqrt(G_{x}(x,y)^{2}+G_{y}(x,y)^{2})`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|Magnitude là hypot(g_col, g_row) trong extension histogram; gradients chuyển float64 trước khi gọi.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Magnitude và toàn cell histogram được tính lại độc lập, khớp trong sai số accumulator.|


### EQ055 — 2.3.3 HOG, block B0373

Công thức gốc (linear hóa từ OMML): `θ(p)=[(180)/(π)atan2(G_{y}(p),G_{x}(p))] mod 180`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|Orientation là degrees(atan2(g_row, g_col)) modulo180 trong histogram implementation.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Unsigned [0,180), không [0,360).|


### EQ056 — 2.3.3 HOG, block B0375

Công thức gốc (linear hóa từ OMML): `H_{c,k}=(1)/(256)∑_{p∈c}^{​}(m)(p) 1[20k≤θ(p)<20(k+1)]`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|orientation_histogram shape10×10×9; hard assignment theo20độ; tổng magnitude trong cell chia 256, không angular interpolation.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Đã gọi extension thực và tính lại toàn cell histogram; không tự thêm nội suy của HOG biến thể khác.|


### EQ057 — 2.3.3 HOG, block B0378

Công thức gốc (linear hóa từ OMML): `u=(v)/(sqrt(∥v∥_{2}^{2}+ε^{2}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|_hog_normalize_block: out=block/sqrt(sum(block²)+eps²) ở bước L2 đầu.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|eps=1e−5 là default của _hog.py cài thực, khác epsilon khoảng cách.|


### EQ058 — 2.3.3 HOG, block B0379

Công thức gốc (linear hóa từ OMML): `t_{j}=min(u_{j},0.2)`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|out=np.minimum(out,.2) trong nhánh L2-Hys.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|Clipping ở giữa; vector cuối có thể vượt .2 sau renormalize.|


### EQ059 — 2.3.3 HOG, block B0380

Công thức gốc (linear hóa từ OMML): `b=(t)/(sqrt(∥t∥_{2}^{2}+ε^{2}))`



|Thuộc tính|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; thư viện cài đặt `skimage.feature._hog` / `_hoghistogram.hog_histograms` (nguồn Python chụp trong evidence/installed_skimage_hog.py.txt; extension được đối chiếu số đầy đủ).|
|Ký hiệu ↔ biến / nguồn đại lượng|out/=sqrt(sum(out²)+eps²) lần hai; normalized_blocks float32 rồi ravel.|
|Input → output; nơi dùng|Gray float32/255, nền0, AREA resize160; skimage sqrt sau resize → Cellhist10×10×9 →normalized blocks9×9×2×2×9 →2916 float32, Shape[71:]|
|Tham số và nguồn|Size160, cell 16, block 2, bins9; unsigned hard-bin/chia 256; L2-Hys clip.2/eps1e−5 từ skimage0.26.0; gradient biên 0.|
|Kết luận|Khớp về nguyên lý; cần đặc tả chi tiết/ngoại lệ như dòng dưới|
|Cần trình bày/bổ sung|81 block được chuẩn hóa độc lập, không L2 toàn 2916D.|


## Công thức Chương 3–4 mới và nguồn giá trị

Các ID C3/C4 khớp nguyên ID trong BAO_CAO_CHUONG_3_4.md. Đây là đặc tả triển khai, không âm thầm thay Chương 2 gốc.


### C3-01

$$
j^*=\arg\max_j c_j\sqrt{\max(A_j/(HW),10^{-8})}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/preprocessing/core.py:298](<D:\PROJECT\BIRD_CBIR_CLEAN\app\preprocessing\core.py:298>) — `segment`|
|Ký hiệu/biến|c_j=confidence; A_j=sum(binary); H, W=image_bgr.shape; tên class từ result.names|
|I/O|BGR H×W×3 → mask bool H×W|
|Nguồn tham số/số liệu|c_j/A từ YOLO đang chạy; .05 từ Settings; 1e-8 và conf=.001 trong code|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-02

$$
q=0.45q_A+0.25q_B+0.20q_C+0.10q_E
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/preprocessing/core.py:179](<D:\PROJECT\BIRD_CBIR_CLEAN\app\preprocessing\core.py:179>) — `validate_mask`|
|Ký hiệu/biến|q_A=min(1, ratio/(2*MASK_MIN_RATIO)); q_B=min(1, min_bbox_dim/(2*MASK_MIN_DIMENSION)); q_C=1 nếu một component, ngược lại max(.25,1/max(1, n)); q_E=.65 nếu cờ biên, ngược lại1|
|I/O|mask H×W → MaskQuality(valid, ratio, n, touches, q)|
|Nguồn tham số/số liệu|ratio/bbox/components từ mask; hệ số .45/.25/.20/.10 và .65/.25 trong code, ngưỡng từ .env|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-03

$$
s=\min(224/w,224/h),\quad w^\prime=\max(1,\min(224,\operatorname{round}(sw))),\quad h^\prime=\max(1,\min(224,\operatorname{round}(sh)))
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/preprocessing/core.py:230](<D:\PROJECT\BIRD_CBIR_CLEAN\app\preprocessing\core.py:230>) — `normalize_bird`|
|Ký hiệu/biến|w, h=crop_mask.shape đảo thứ tự; s=scale; w′/h′=new_width/new_height; T=Settings.target_size|
|I/O|crop BGR/mask → resize + canvas 224|
|Nguồn tham số/số liệu|224 từ .env; padding .10 từ .env; phép round Python và clamp trong code|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-04

$$
w(p)=a+(1-a)\frac{S(p)}{255},\quad C_{hsv}=\sum_{p\in\Omega}w(p)\,\mathbf{1}[p\mapsto(h,s,v)]
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu/biến|S(p)=pixels[:,1]; saturation_weights=w; histogram=C; Ω=mask true; h/s/v là chỉ số bin, không phải giá trị H/S/V|
|I/O|HSV uint8 + mask → weighted count288|
|Nguồn tham số/số liệu|a=.10 hardcoded; .90=1−a; bins=(18,4,4) hằng; S do cvtColor từ processed.image|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-05

$$
\widetilde C_{hsv}=bC_{hsv}+\frac{1-b}{2}C_{(h-1)\bmod H_b,s,v}+\frac{1-b}{2}C_{(h+1)\bmod H_b,s,v},\quad f_i=\frac{\widetilde C_i}{\sum_j\widetilde C_j}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`|
|Ký hiệu/biến|histogram trước/sau np.roll; H_b=18 Global hoặc12 Spatial; f=histogram sau /=total|
|I/O|weighted counts → smoothing chỉ Hue → histogram L1 float32|
|Nguồn tham số/số liệu|b=.50 hardcoded; hai lân cận=.25; np.roll axis0; total tính từ histogram đã ravel|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-06

$$
\operatorname{Contrast}=\sum_{i,j}(i-j)^2P_{ij},\quad \operatorname{Energy}=\sqrt{\sum_{i,j}P_{ij}^2},\quad \operatorname{Homogeneity}=\sum_{i,j}\frac{P_{ij}}{1+(i-j)^2}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu/biến|matrix=P; i, j=np.indices; delta=i−j; energy không phải ASM|
|I/O|P32×32 xác suất →3stats|
|Nguồn tham số/số liệu|P từ _masked_glcm; công thức hằng trong code|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-07

$$
\operatorname{Corr}=\frac{\sum_{i,j}(i-\mu_i)(j-\mu_j)P_{ij}}{\sigma_i\sigma_j},\quad \operatorname{Entropy}=-\sum_{P_{ij}>0}P_{ij}\log_2(P_{ij}+10^{-12})
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`|
|Ký hiệu/biến|μ_i/μ_j=marginal means; σ_i/σ_j=marginal std; positive=matrix[matrix>0]|
|I/O|P32×32 → corr, entropy|
|Nguồn tham số/số liệu|marginals tính từ ảnh; ngưỡng denominator>1e-12 trong code, nếu không thìcorr=1|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-08

$$
x^\prime=x\cos\theta+y\sin\theta,\quad y^\prime=-x\sin\theta+y\cos\theta,\quad g(x,y)=\exp\left(-\frac{x^{\prime2}+\gamma^2y^{\prime2}}{2\sigma^2}\right)\cos\left(\frac{2\pi x^\prime}{\lambda}+\psi\right)
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu/biến|σ=sigma; θ=orientation; λ=wavelength; gamma=.5, psi=0; cv2.getGaborKernel tính tọa độ centered từ −(K−1)/2..+(K−1)/2|
|I/O|tham số kernel → ma trận K×K float32|
|Nguồn tham số/số liệu|λ/θ/sigma/gamma/psi hằng trong module, không đọc .env|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-09

$$
K=\operatorname{oddceil}(6\sigma),\quad \widehat g=\frac{g-\overline g}{\sqrt{\sum(g-\overline g)^2}+10^{-8}},\quad Q=|\operatorname{filter2D}(I_{128},\widehat g)|
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`|
|Ký hiệu/biến|kernel trừ mean rồi L2; resized=I128 đã fill nền; response=Q|
|I/O|gray128 +18kernel →18abs response128|
|Nguồn tham số/số liệu|oddceil:ceil rồi tăng1 nếu chẵn; BORDER_REFLECT; EPSILON1e−8 ngoài sqrt|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-10

$$
f_{8r+c}=\frac{1}{256}\sum_{y=16r}^{16r+15}\sum_{x=16c}^{16c+15}M_{128}(y,x),\quad 0\leq r,c<8
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/shape.py:33](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\shape.py:33>) — `_silhouette_grid`|
|Ký hiệu/biến|normalized=M128; cell là lát16×16; cells là list64 occupancy|
|I/O|mask 128bool →64float32[0,1]|
|Nguồn tham số/số liệu|128/8 và square pad hằng; mask lấy từ processed.mask|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-11

$$
m_{pq}=\sum_{x,y}x^py^qM(x,y),\quad \bar x=m_{10}/m_{00},\quad \bar y=m_{01}/m_{00}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Ký hiệu/biến|cv2.moments keys m00, m10, m01, m20, m11, m02, m30, m21, m12, m03; x=col, y=row|
|I/O|maskbool 224 → raw moments float64 +centroid|
|Nguồn tham số/số liệu|coords từ ảnh raster224, không phải kích thước thật của chim|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-12

$$
\mu_{pq}=\sum_{x,y}(x-\bar x)^p(y-\bar y)^qM(x,y),\quad \eta_{pq}=\frac{\mu_{pq}}{m_{00}^{1+(p+q)/2}}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`|
|Ký hiệu/biến|moments[mu20/mu11/...], moments[nu20/nu11/...]; η tương ứng nu chứ không m|
|I/O|raw moments → centered/normalized moments → cv2.HuMoments|
|Nguồn tham số/số liệu|tính bởi OpenCV; mẫu số diện tích m00 từ mask không rỗng|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-13

$$
\ell_i=\begin{cases}-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\0,&\text{otherwise},\end{cases}\quad z_i=\frac{\ell_i-\mu_i^{(data)}}{s_i^{(data)}}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`; [app/features/normalization.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:44>) — `transform`|
|Ký hiệu/biến|raw=φ float64; result=ℓ float32; shape[64:71] sau normalizers=z|
|I/O|7Hu →7signedlog →7z|
|Nguồn tham số/số liệu|1e−30 hardcoded; mean_/scale_ từ hu_scaler.joblib; nan_to_num nan0,+inf30,−inf−30|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-14

$$
J=\sqrt{\operatorname{Resize}_{160}(M I_{gray}/255)},\quad G_x(y,x)=J(y,x+1)-J(y,x-1),\quad G_y(y,x)=J(y+1,x)-J(y-1,x)
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; `skimage.feature._hog:_hog_channel_gradient` — thư viện thực tế / alias phạm vi.|
|Ký hiệu/biến|resized=grayresize; transform_sqrt tạo J; g_col=Gx, g_row=Gy|
|I/O|float32gray224+mask →J160→2gradient160|
|Nguồn tham số/số liệu|sqrt=True, AREA resize ; central differences không chia 2; biên g_row hàng đầu/cuối=0, g_col cột đầu/cuối=0|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-15

$$
m=\sqrt{G_x^2+G_y^2},\quad \theta=(\operatorname{atan2}(G_y,G_x)180/\pi)\bmod180,\quad H_{rck}=\frac{1}{256}\sum_{p\in cell(r,c)}m(p)\mathbf1[20k\leq\theta(p)<20(k+1)]
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|`skimage.feature._hog:_hog_channel_gradient` — thư viện thực tế / alias phạm vi.; `skimage.feature._hoghistogram:hog_histograms` — thư viện thực tế / alias phạm vi.|
|Ký hiệu/biến|orientation_histogram=H10×10×9; unsigned angle[0,180); gradient chuyển float64 trước extension|
|I/O|Gx/Gy160 →cellhist10×10×9|
|Nguồn tham số/số liệu|9binhard assignment; không nội suy góc/không bỏ chia diện tích; kiểm chứng độc lập fullcellhist|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-16

$$
u=\frac{v}{\sqrt{\sum_i v_i^2+\epsilon^2}},\quad c_i=\min(u_i,0.2),\quad z=\frac{c}{\sqrt{\sum_i c_i^2+\epsilon^2}},\quad\epsilon=10^{-5}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|`skimage.feature._hog:_hog_normalize_block` — thư viện thực tế / alias phạm vi.|
|Ký hiệu/biến|v=36cellhist(block); u=L2first; c=clipped; normalized_blocks=z|
|I/O|36nonnegative →36L2-Hys float32|
|Nguồn tham số/số liệu|eps1e−5 và clip.2 trong installed _hog.py; không phải EPSILON1e−10 của similarity|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-17

$$
i=((((9b_r+b_c)2+c_r)2+c_c)9+k),\quad D=9\cdot9\cdot2\cdot2\cdot9=2916
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`; `skimage.feature._hog:hog` — thư viện thực tế / alias phạm vi.|
|Ký hiệu/biến|normalized_blocks shape(9,9,2,2,9); ravel Corder; br/bc0..8; cr/cc0..1; k0..8|
|I/O|blocktensor →2916float32|
|Nguồn tham số/số liệu|HOG_SIZE160, CELL16, BLOCK2, BINS9 constants; Shape storage offset71|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-18

$$
\mu_j^{(data)}=\frac{1}{N}\sum_{n=1}^N x_{nj},\quad v_j^{(data)}=\frac{1}{N}\sum_{n=1}^N(x_{nj}-\mu_j^{(data)})^2,\quad z_j=\frac{x_j-\mu_j^{(data)}}{s_j^{(data)}}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/features/normalization.py:25](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:25>) — `fit`|
|Ký hiệu/biến|StandardScaler.mean_/var_/scale_; scale thường sqrt(var), phương sai0/nearconstant dùngscale1 theo sklearn; không thêm epsilon tùy ý|
|I/O|rawGLCM 10/Gabor 36/Husignedlog7 →standardized corresponding dimensions|
|Nguồn tham số/số liệu|load ba joblib tại models/dataset_v2_224; fit_scope toàn 1402galleryproduction; không fit trong query|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C3-19

$$
B_{vector}=N\cdot(504+74+2987)\cdot4=1402\cdot3565\cdot4=19992520\;\mathrm{bytes}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/models/feature.py:14](<D:\PROJECT\BIRD_CBIR_CLEAN\app\models\feature.py:14>) — `ImageFeature`|
|Ký hiệu/biến|N=count(image_features);3cardinality từ SQL; REAL=_float4 bốn byte thành phần|
|I/O|sốảnh/chiều/kiểu →payload lý thuyết|
|Nguồn tham số/số liệu|count/schema PostgreSQL live; chưa tínhheader, arrayalignment, metadata, index, TOAST|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-01

$$
d_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+10^{-10}}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:22](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:22>) — `chi_square_distance`|
|Ký hiệu/biến|first/second là histogram float32 từ query/DB, castfloat64 trước tính; EPSILON1e−10|
|I/O|hai histogram cùngchiều khôngâm →scalar d≥0|
|Nguồn tham số/số liệu|query từ extractor; candidate từDB; epsilon/codehằng, khôngphải giátrịfit|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-02

$$
d_2(a,b)=\sqrt{\sum_i(a_i-b_i)^2}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:28](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:28>) — `euclidean_distance`|
|Ký hiệu/biến|GLCM/Gabor/Huz; Siloccupancy; HOGL2Hys; np.asarray(...float64) trước np.linalg.norm|
|I/O|hai vector từngdescriptor →scalar distance|
|Nguồn tham số/số liệu|scale của3descriptor lấy từ joblib; không áp χ² cho zâm|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-03

$$
d_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|
|Ký hiệu/biến|joint_color=dGlobal; spatial_color=meanregionchi; color=dC|
|I/O|288+216hist từngảnh →dC|
|Nguồn tham số/số liệu|subweights từ Settings/.env: COLOR_JOINT_WEIGHT=.9, COLOR_SPATIAL_WEIGHT=.1|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-04

$$
d_T=0d_{LBP}+0.20d_{GLCM}+0.80d_{Gabor},\quad d_S=0.72d_{Sil}+0.10d_{Hu}+0.18d_{HOG}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:83](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:83>) — `component_distances`|
|Ký hiệu/biến|texture/shape là scalar nhóm; rawdescriptor distances khôngphải điểm%|
|I/O|5L2 scalars +LBPoff →dT, dS|
|Nguồn tham số/số liệu|Settings/.env trọng số; noLBP 0khôngtínhχ²LBP trongcomponent_distances|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-05

$$
\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+10^{-10}},0,1\right),\quad g\in\{C,T,S\}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:44>) — `normalize`|
|Ký hiệu/biến|value=groupdistance; self.p95 từdistance_stats.json; p5chỉchẩn đoán|
|I/O|scalar nhóm≥0 →normalized[0,1]|
|Nguồn tham số/số liệu|p95ước lượng trên gallery profile hiện tại; EPSILON1e−10hằng|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-06

$$
(W_C,W_T,W_S)=\frac{(0.4,0.3,0.3\operatorname{clip}(q,0,1))}{0.7+0.3\operatorname{clip}(q,0,1)}
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:145](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:145>) — `effective_weights`|
|Ký hiệu/biến|q=processed.quality.quality_score chỉ query; weights dict; chuẩn hóa tổng 1|
|I/O|3baseweights+q →3Wfloat64|
|Nguồn tham số/số liệu|WEIGHT_COLOR=.4, TEXTURE=.3, SHAPE=.3 từ.env; q từvalidate_mask|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


### C4-07

$$
D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1),\quad S_g=\operatorname{clip}(1-\widehat d_g,0,1)
$$



|Hạng mục|Mapping|
|---|---|
|File/hàm/dòng|[app/retrieval/similarity.py:161](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:161>) — `similarities`|
|Ký hiệu/biến|normalized=GroupDistances; final_distance=D; score[0]=S; score[1:]=groupS|
|I/O|normalized3groups +effectiveweights →4scores[0,1]|
|Nguồn tham số/số liệu|weights từC4-06; normalized từC4-05; không cóspeciesprior|
|Trạng thái|Khớp hành vi mã nguồn; số minh họa trong QUERY_TRACE/CSV, không phải tham số tối ưu đã chứng minh.|


## Đoạn code neo để đọc cạnh công thức

Các đoạn trích dưới lấy nguyên từ source đã hash, không viết lại thành pseudo-code. Toàn bộ hàm/lineno nằm source_index.json. Nếu sửa code sau ngày audit, số dòng phải kiểm tra lại.


### [app/features/color.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\color.py:20>) — `_joint_hsv_histogram`

```python
def _joint_hsv_histogram(
    hsv: np.ndarray,
    mask: np.ndarray,
    bins: tuple[int, int, int],
    *,
    minimum_pixels: int = 1,
) -> np.ndarray:
    pixels = hsv[mask.astype(bool)]
    dimension = int(np.prod(bins))
    if len(pixels) < minimum_pixels:
        return np.zeros(dimension, dtype=np.float32)
    # Hue is unreliable for nearly gray pixels. Keep a small floor so their
    # value/saturation information remains available without allowing their
    # arbitrary hue to dominate genuinely chromatic plumage.
    saturation_weights = 0.10 + 0.90 * pixels[:, 1].astype(np.float32) / 255.0
    histogram, _ = np.histogramdd(
        pixels.astype(np.float32),
        bins=bins,
        range=((0, 180), (0, 256), (0, 256)),
        weights=saturation_weights,
    )
    histogram = histogram.astype(np.float32)
    # OpenCV hue is circular: red can occur close to both 0 and 179. Circular
    # smoothing makes those boundary bins adjacent while retaining enough
    # resolution to separate red from orange/yellow.
    histogram = (
        0.50 * histogram
        + 0.25 * np.roll(histogram, 1, axis=0)
        + 0.25 * np.roll(histogram, -1, axis=0)
    )
    histogram = histogram.ravel()
    total = float(histogram.sum())
    if total > 0:
        histogram /= total
    return histogram
```


### [app/features/texture.py:65](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\texture.py:65>) — `_glcm_properties`

```python
def _glcm_properties(matrix: np.ndarray) -> tuple[float, float, float, float, float]:
    if not np.any(matrix):
        return 0.0, 0.0, 0.0, 0.0, 0.0
    levels = matrix.shape[0]
    i, j = np.indices((levels, levels), dtype=np.float64)
    delta = i - j
    contrast = float(np.sum(matrix * delta**2))
    energy = float(np.sqrt(np.sum(matrix**2)))
    homogeneity = float(np.sum(matrix / (1.0 + delta**2)))
    marginal_i = matrix.sum(axis=1)
    marginal_j = matrix.sum(axis=0)
    mean_i = float(np.sum(np.arange(levels) * marginal_i))
    mean_j = float(np.sum(np.arange(levels) * marginal_j))
    std_i = float(np.sqrt(np.sum((np.arange(levels) - mean_i) ** 2 * marginal_i)))
    std_j = float(np.sqrt(np.sum((np.arange(levels) - mean_j) ** 2 * marginal_j)))
    denominator = std_i * std_j
    correlation = (
        float(np.sum((i - mean_i) * (j - mean_j) * matrix) / denominator)
        if denominator > 1e-12
        else 1.0
    )
    positive = matrix[matrix > 0]
    entropy = float(-np.sum(positive * np.log2(positive + 1e-12)))
    return contrast, energy, homogeneity, correlation, entropy
```


### [app/features/gabor.py:17](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\gabor.py:17>) — `_kernel`

```python
def _kernel(wavelength: float, orientation: float) -> np.ndarray:
    sigma = 0.56 * wavelength
    size = int(np.ceil(6.0 * sigma))
    if size % 2 == 0:
        size += 1
    kernel = cv2.getGaborKernel(
        (size, size),
        sigma,
        orientation,
        wavelength,
        gamma=0.5,
        psi=0.0,
        ktype=cv2.CV_32F,
    )
    kernel -= float(kernel.mean())
    kernel /= float(np.sqrt(np.sum(kernel * kernel)) + EPSILON)
    return kernel
```


### [app/features/shape.py:33](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\shape.py:33>) — `_silhouette_grid`

```python
def _silhouette_grid(mask: np.ndarray) -> np.ndarray:
    normalized = _bbox_normalized_mask(mask)
    cells: list[float] = []
    for rows in np.array_split(normalized, GRID_SIZE, axis=0):
        for cell in np.array_split(rows, GRID_SIZE, axis=1):
            cells.append(float(np.mean(cell)) if cell.size else 0.0)
    return np.asarray(cells, dtype=np.float32)
```


### [app/features/hu.py:12](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hu.py:12>) — `extract_hu_moments`

```python
def extract_hu_moments(mask: np.ndarray) -> np.ndarray:
    """Describe global silhouette geometry with signed log Hu moments.

    OpenCV computes Hu moments from normalized central moments, making them
    invariant to translation and scale and approximately invariant to rotation.
    The signed logarithm compresses their very large dynamic range; dataset
    standardization is applied later by ``FeatureNormalizers``.
    """

    binary = np.asarray(mask, dtype=np.uint8)
    if binary.ndim != 2 or not np.any(binary):
        raise ValueError("Hu Moments require a non-empty 2D mask")
    raw = cv2.HuMoments(cv2.moments(binary, binaryImage=True)).ravel()
    result = np.zeros(HU_DIM, dtype=np.float32)
    nonzero = np.abs(raw) > 1e-30
    result[nonzero] = -np.sign(raw[nonzero]) * np.log10(np.abs(raw[nonzero]))
    result = np.nan_to_num(result, nan=0.0, posinf=30.0, neginf=-30.0)
    if result.shape != (HU_DIM,):
        raise AssertionError(f"Expected {HU_DIM} Hu moments, got {result.shape}")
    return result.astype(np.float32)
```


### [app/features/hog.py:20](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\hog.py:20>) — `extract_hog_features`

```python
def extract_hog_features(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Extract HOG from 81 overlapping local regions of the normalized bird.

    The masked grayscale image is reduced to 160x160, divided into 16x16
    cells, and described by overlapping 2x2-cell blocks. Each of the 81 local
    blocks receives independent L2-Hys normalization. Background pixels are
    zeroed before resizing, so their original color cannot affect gradients.
    """

    binary = np.asarray(mask, dtype=bool)
    if image.shape[:2] != binary.shape or not np.any(binary):
        raise ValueError("HOG extraction requires a non-empty matching mask")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    gray[~binary] = 0.0
    resized = cv2.resize(gray, (HOG_SIZE, HOG_SIZE), interpolation=cv2.INTER_AREA)
    vector = hog(
        resized,
        orientations=HOG_BINS,
        pixels_per_cell=(HOG_CELL_SIZE, HOG_CELL_SIZE),
        cells_per_block=(HOG_BLOCK_CELLS, HOG_BLOCK_CELLS),
        block_norm="L2-Hys",
        transform_sqrt=True,
        feature_vector=True,
    ).astype(np.float32)
    if vector.shape != (HOG_DIM,):
        raise AssertionError(f"Expected {HOG_DIM} HOG features, got {vector.shape}")
    return np.nan_to_num(vector, nan=0.0, posinf=0.0, neginf=0.0)
```


### [app/features/normalization.py:44](<D:\PROJECT\BIRD_CBIR_CLEAN\app\features\normalization.py:44>) — `transform`

```python
    def transform(self, bundle: FeatureBundle) -> FeatureBundle:
        texture = bundle.texture.copy()
        shape = bundle.shape.copy()
        texture[LBP_DIM:BASE_TEXTURE_DIM] = self.glcm.transform(
            texture[LBP_DIM:BASE_TEXTURE_DIM].reshape(1, -1)
        )[0]
        texture[BASE_TEXTURE_DIM:] = self.gabor.transform(
            texture[BASE_TEXTURE_DIM:].reshape(1, -1)
        )[0]
        shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM] = self.hu.transform(
            shape[SILHOUETTE_DIM : SILHOUETTE_DIM + HU_DIM].reshape(1, -1)
        )[0]
        return FeatureBundle(bundle.color.copy(), texture.astype(np.float32), shape.astype(np.float32)).validate()
```


### [app/retrieval/similarity.py:145](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:145>) — `effective_weights`

```python
def effective_weights(mask_quality: float, settings: Settings | None = None) -> dict[str, float]:
    """Reduce shape influence for a low-quality query mask, then renormalize."""

    config = settings or get_settings()
    weights = np.asarray(
        [config.weight_color, config.weight_texture, config.weight_shape * np.clip(mask_quality, 0.0, 1.0)],
        dtype=np.float64,
    )
    total = float(weights.sum())
    if total <= EPSILON:
        weights[:] = 1.0 / 3.0
    else:
        weights /= total
    return {"color": float(weights[0]), "texture": float(weights[1]), "shape": float(weights[2])}
```


### [app/retrieval/similarity.py:161](<D:\PROJECT\BIRD_CBIR_CLEAN\app\retrieval\similarity.py:161>) — `similarities`

```python
def similarities(
    distances: GroupDistances,
    scaling: DistanceScaling,
    weights: dict[str, float],
) -> tuple[float, float, float, float]:
    normalized = scaling.normalize(distances)
    final_distance = (
        weights["color"] * normalized.color
        + weights["texture"] * normalized.texture
        + weights["shape"] * normalized.shape
    )
    return (
        float(np.clip(1.0 - final_distance, 0.0, 1.0)),
        float(np.clip(1.0 - normalized.color, 0.0, 1.0)),
        float(np.clip(1.0 - normalized.texture, 0.0, 1.0)),
        float(np.clip(1.0 - normalized.shape, 0.0, 1.0)),
    )
```


## Điều cần cập nhật trong Chương 1–2

384×384 → 224×224 cho preprocessing; HOG vẫn160×160. Số ảnh 1402thaycho con số 1400xấp xỉ cũ; không tự gắn33metadata=33loài. Giữ7bộ3537D nhưng bổ sung layout lưu3565D/LBP 28off. GLCMentropy thêm eps và correlationdegenerate; Gaborghi correlation/filter2D/BORDER_REFLECT/erodedmask; HOGghi actualhardbin/chia 256/eps1e−5/zero-boundary; Hu phân biệtφ/ℓ/z. a=.10, b=.50là specializationhardcoded của công thức tham số, không phải trọng sốfusion trong.env. Sửa hằng cần quản lý version và đồng bộ vector, không chỉ sửa câu chữ. Không có bằng chứng phát hiện một trong 59công thức phải thay bằng thuật toán phân loại.
