# Đặc trưng và công thức — mapping ngắn

| Descriptor | File | D | Phép tính chính |
|---|---|---:|---|
| Global HSV | app/features/color.py |288|histogram18×4×4, trọng sốS, Hue vòng, L1|
| Spatial HSV | app/features/color.py |216|3 dải bbox, histogram12×3×2 mỗi vùng, L1 riêng|
| GLCM | app/features/texture.py |10|32 mức xám, masked pairs đối xứng,5 property mean/std|
| Gabor | app/features/gabor.py |36|λ4/8/16,6 hướng, kernel zero-mean/L2, abs response mean/std|
| BBox Silhouette | app/features/shape.py |64|crop mask, pad vuông, resize128, occupancy8×8|
| Hu | app/features/hu.py |7|moments binary → Hu → signed-log|
| HOG | app/features/hog.py |2916|gray masked160, sqrt, cell16, block2×2,9 bins,L2-Hys|

Scalers: `app/features/normalization.py`, z=(x−μ_fit)/s_fit cho GLCM/Gabor/Hu.
Layout `v11-224-exif-7f`: color504 (Global0:288, Spatial288:504), texture46
(GLCM0:10, Gabor10:46), shape2987 (Silhouette0:64, Hu64:71, HOG71:2987).
Tổng lưu trữ và tìm kiếm: 3537 giá trị. PostgreSQL CHECK kích thước từng mảng.
Khoảng cách: `app/retrieval/similarity.py`; half chi-square cho histogram,
Euclidean cho descriptor số. Spatial lấy mean ba khoảng cách vùng.

HSV dùng a=0.10 trong w(p)=a+(1−a)S(p)/255 và b=0.50 trong làm trơn
`[ (1−b)/2, b, (1−b)/2 ]` theo trụcHue, modulo18 hoặc12. a,b hiện là hệ số
viết trong hàm, không phải trọng số nhóm trong `.env`.

Hu dùng −sign(φ)log10(abs(φ)) nếu abs(φ)>1e−30, ngược lại0; sau đó StandardScaler.
HOG trước gradient: sqrt(resize(mask*gray/255,160)). L2-Hys: L2 → clip0.2 → L2.
GLCM Energy là sqrt(sum(P²)), không phải ASM; homogeneity dùng1+(i−j)².

Sau khi cộng subweights từng nhóm, khoảng cách nhóm chia p95 và clip[0,1],
không trừ p5. Shape weight nhân mask_quality rồi chuẩn hóa lại trọng số nhóm.
Similarity=1−weighted distance. Không dùng classifier/embedding hoặc nhãn loài
để ép ranking. Descriptor có vùng thông tin giao nhau không có nghĩa tương đương.
