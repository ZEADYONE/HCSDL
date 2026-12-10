# PHẦN 3. GIẢI THÍCH TƯỜNG TẬN CÁC BỘ ĐẶC TRƯNG

## Phạm vi tài liệu

Tài liệu tiếp nối hai bộ màu sắc, giải thích năm bộ còn lại: **GLCM 10 chiều, Gabor 36 chiều, BBox Silhouette Grid 64 chiều, Hu Moments 7 chiều và HOG 2.916 chiều**. Năm bộ này tạo 3.033 giá trị; cùng 504 giá trị màu sắc tạo thành biểu diễn 3.537 chiều.

Mỗi bộ có năm mục: ý tưởng trực quan; đầu vào và số chiều; công thức; kết quả cuối; mục đích và giới hạn. Các tham số bám theo cách trích xuất đang dùng. Ví dụ tự dựng nhằm giải thích phép tính, không phải kết quả đo trên ảnh chim thật. Các số liệu từ báo cáo được ghi riêng.

Ảnh đầu vào chung có kích thước 224 × 224. Một **pixel** là một phần tử trên lưới ảnh. Vị trí pixel được ký hiệu $p=(x,y)$: $x$ là cột tăng từ trái sang phải, $y$ là hàng tăng từ trên xuống dưới; cả hai từ 0 đến 223. Mỗi pixel màu có ba thành phần đỏ, lục, lam, mỗi thành phần từ 0 đến 255. **Mặt nạ nhị phân** $M$ cùng kích thước nhận 1 tại pixel chim và 0 tại nền. Mặt nạ không phải ảnh độ sáng: lông đen vẫn được giữ nếu mặt nạ bằng 1.

Dấu $\sum$ yêu cầu cộng các số hạng; $\in$ nghĩa là “thuộc”; $\approx$ là xấp xỉ; các đại lượng viết liền nhau được nhân. Chỉ số dưới xác định thành phần; số mũ như $a^2$ yêu cầu nhân $a$ với chính nó. **Vector** là danh sách có thứ tự các con số; số chiều là số phần tử của danh sách. Các ký hiệu chuyên biệt được giải thích tại công thức sử dụng.

---

## Nhóm 2 — Đặc trưng kết cấu: 46 chiều

### 3.3. Bộ 3 — GLCM: 10 chiều

#### 3.3.1. Ý tưởng trực quan

Hai con chim có thể có lượng màu tương tự nhưng một con có lông gần như trơn, con kia có sọc hoặc đốm. Histogram màu chưa mô tả cách các điểm sáng tối nằm cạnh nhau.

**Kết cấu** là tính chất của sự sắp xếp biến thiên sáng tối trong một vùng: mịn, thô, sọc, chấm, đều hoặc hỗn tạp. GLCM nhìn vào **các cặp pixel**, hỏi: “Một pixel có mức xám này thường nằm cạnh pixel có mức xám nào?”.

GLCM là ma trận đồng xuất hiện mức xám. “Đồng xuất hiện” không có nghĩa xuất hiện ở bất kỳ đâu trong ảnh; hai pixel phải cách nhau đúng một độ dời đã chọn. Chỉ tính cặp nếu **cả hai đầu đều thuộc chim**.

Từ ma trận, ta rút ra năm thống kê theo bốn hướng, rồi giữ trung bình và độ lệch chuẩn qua hướng. Bộ này bổ sung quan hệ sáng tối cục bộ mà hai bộ màu phía trước chưa giữ lại.

#### 3.3.2. Đầu vào và cấu trúc số chiều

Đầu vào là ảnh màu và mặt nạ 224 × 224. Ảnh được đổi thành **ảnh xám**, mỗi pixel chỉ giữ một số cường độ, rồi lượng tử hóa về 32 mức. Không giảm ảnh xuống 128 × 128 hay 160 × 160 cho GLCM.

**a. Chuyển sang mức xám**

$$
I_{\mathrm{gray}}(p)\approx0.299R(p)+0.587G(p)+0.114B(p).
$$

- **Ký hiệu:** $R,G,B$ là cường độ đỏ, lục, lam tại $p$, từ 0 đến 255. $I_{\mathrm{gray}}$ là mức xám nguyên 0–255. Các hệ số 0.299, 0.587, 0.114 cộng bằng 1. Dấu xấp xỉ nhắc rằng kết quả có làm tròn khi biểu diễn thành số nguyên.
- **Để làm gì?** Tạo một giá trị sáng tối thay cho ba thành phần màu.
- **Tại sao?** GLCM ở đây mô tả quan hệ cường độ. Trọng số các kênh khác nhau vì đóng góp vào biểu diễn độ sáng khác nhau. Đây không phải phép đo độ chói vật lý đã hiệu chuẩn.
- **Ví dụ:** ba thành phần đều bằng 100 cho mức xám 100. Đỏ thuần với đỏ bằng 255, hai thành phần kia bằng 0 cho mức xám khoảng 76.

**b. Lượng tử hóa 32 mức**

$$
q(p)=\min\!\left(\left\lfloor\frac{32I_{\mathrm{gray}}(p)}{256}\right\rfloor,31\right).
$$

- **Ký hiệu:** $q(p)$ là mức mới, 0–31. $\lfloor\cdot\rfloor$ lấy phần nguyên xuống; $\min$ lấy giá trị nhỏ hơn. 32 là số mức mới, 256 là số giá trị nguyên ban đầu và 31 là chỉ số cao nhất.
- **Để làm gì?** Gom cường độ 0–7 vào mức 0, 8–15 vào mức 1, tiếp tục đến 248–255 vào mức 31.
- **Tại sao?** Ma trận 256 × 256 quá nhiều ô so với số cặp trong một vùng chim. 32 mức làm thống kê bớt thưa và bớt nhạy với dao động nhỏ, đổi lại mất một phần chi tiết cường độ. Phép lấy nhỏ nhất là giới hạn bảo vệ; đầu vào hợp lệ vốn không tạo kết quả vượt 31.
- **Ví dụ:** mức xám 100 thành 12; 255 thành 31. Hai mức 96 và 103 đều thành 12.

**c. Bốn độ dời**

Các độ dời viết theo thứ tự $(\Delta y,\Delta x)$:

| Hướng từ pixel gốc | Độ dời | Ý nghĩa |
|---|---|---|
| Sang phải | $(0,1)$ | Cùng hàng, cột kế tiếp |
| Chéo lên phải | $(-1,1)$ | Lên một hàng, sang phải một cột |
| Lên trên | $(-1,0)$ | Cùng cột, hàng phía trên |
| Chéo lên trái | $(-1,-1)$ | Lên một hàng, sang trái một cột |

$\Delta y$ là thay đổi hàng; $\Delta x$ là thay đổi cột. Dấu âm của hàng nghĩa là đi lên. Hai độ dời chéo có khoảng cách hình học căn bậc hai của 2 pixel; hai độ dời ngang/dọc có khoảng cách 1 pixel. Chúng đều là quan hệ lân cận trên lưới.

**d. Vì sao 10 chiều và thứ tự trải phẳng**

Thứ tự năm thống kê là **Contrast, Energy, Homogeneity, Correlation, Entropy**. Mỗi thống kê giữ hai số: trung bình và độ lệch chuẩn qua bốn hướng.

$$
i=2t+u,\qquad t\in\{0,1,2,3,4\},\quad u\in\{0,1\}.
$$

- **Ký hiệu:** $t$ đánh số năm thống kê; $u=0$ chọn trung bình, $u=1$ chọn độ lệch chuẩn; $i=0,\ldots,9$ là vị trí vector. 2 là số giá trị của mỗi thống kê.
- **Để làm gì?** Đặt mỗi cặp trung bình–độ lệch chuẩn cạnh nhau.
- **Tại sao?** Cùng trung bình không có nghĩa cùng sự thay đổi theo hướng. Thứ tự cố định giúp so sánh đúng đại lượng giữa hai ảnh.
- **Ví dụ:** Energy có $t=1$, nên Mean ở vị trí 2, Std ở vị trí 3; Entropy ở vị trí 8 và 9.

Ma trận 32 × 32 và bốn hướng là trung gian, không ghép nguyên thành vector. Tăng số mức hoặc số hướng không tự tăng số chiều nếu vẫn chỉ giữ năm cặp thống kê, nhưng đổi nội dung và độ nhạy của chúng.

#### 3.3.3. Mổ xẻ từng công thức toán học

**a. Đếm cặp và đối xứng hóa**

$$
C_\delta(i,j)=\sum_{p\in\Omega_\delta}M(p)M(p+\delta)
\left(\mathbb{1}[q(p)=i,\ q(p+\delta)=j]
+\mathbb{1}[q(p)=j,\ q(p+\delta)=i]\right).
$$

- **Ký hiệu:** $\delta$ là độ dời trong bảng; $p+\delta$ là pixel láng giềng. $\Omega_\delta$ chứa các vị trí mà cả hai đầu còn trong ảnh. $i,j=0,\ldots,31$ là mức xám, không phải chỉ số vector ở mục trước. $C_\delta(i,j)$ là số đếm ô hàng $i$, cột $j$. $\mathbb{1}[\cdot]$ bằng 1 nếu mọi điều kiện trong ngoặc đúng, ngược lại bằng 0. Tích hai mặt nạ chỉ bằng 1 khi cả hai pixel thuộc chim. Hai chỉ thị thể hiện cặp thuận và cặp đảo.
- **Để làm gì?** Đếm quan hệ láng giềng, đồng thời làm ma trận đối xứng.
- **Tại sao?** Cặp chỉ có một đầu thuộc chim sẽ mô tả chuyển tiếp sang nền. Đối xứng hóa giảm phụ thuộc vào việc gọi đầu nào là gốc; không tạo bất biến với mọi phép quay.
- **Ví dụ:** cặp mức 2 và 5 cộng 1 vào $(2,5)$ và 1 vào $(5,2)$. Cặp hai mức đều là 2 cộng hai lần vào $(2,2)$. Một đầu mặt nạ bằng 0 thì không cộng.

**b. Đổi số đếm thành xác suất**

$$
P_\delta(i,j)=\frac{C_\delta(i,j)}
{\displaystyle\sum_{a=0}^{31}\sum_{b=0}^{31}C_\delta(a,b)}.
$$

- **Ký hiệu:** $P_\delta(i,j)$ là tỷ lệ cặp sau đối xứng hóa; tử số là số đếm của ô. $a,b$ chạy qua toàn ma trận, khác với $i,j$ đang chỉ ô cần tính. Tổng mẫu bằng hai lần số cặp hợp lệ trước đối xứng hóa.
- **Để làm gì?** Chuyển thành phân bố không âm có tổng 1 khi có cặp hợp lệ.
- **Tại sao?** Không chuẩn hóa sẽ làm ảnh có nhiều pixel chim thường có thống kê lớn hơn chỉ vì nhiều cặp. Phân bố giữ cơ cấu quan hệ sáng tối.
- **Ví dụ:** bốn ô $(0,0),(0,1),(1,0),(1,1)$ đều có số đếm 2; tổng 8, mỗi xác suất 0.25.

Nếu không có cặp hợp lệ theo một hướng, ma trận giữ toàn 0 và năm thống kê hướng ấy đều bằng 0. Không thực hiện chia cho 0; cũng không nhầm với vùng đồng nhất nhưng có cặp hợp lệ.

Các ví dụ tiếp theo dùng bốn ô khác 0 ở trên. Ma trận vẫn có 32 × 32 ô, nhưng chỉ mức 0 và 1 xuất hiện. Viết $P(i,j)$ thay cho $P_\delta(i,j)$ khi xét một hướng cố định.

**c. Contrast — tương phản của cặp mức xám**

$$
T_{\mathrm{contrast}}=\sum_{i=0}^{31}\sum_{j=0}^{31}(i-j)^2P(i,j).
$$

- **Ký hiệu:** $T_{\mathrm{contrast}}$ là tương phản; $i,j$ là hai mức; $(i-j)^2$ là bình phương độ chênh; $P(i,j)$ là xác suất. Tổng chạy đủ các cặp mức.
- **Để làm gì?** Tính độ chênh sáng tối bình phương trung bình giữa các láng giềng.
- **Tại sao?** Bình phương nhấn mạnh chênh lớn và bỏ dấu. Nếu chỉ cộng hiệu có dấu, hai chiều ngược nhau có thể triệt tiêu.
- **Ví dụ:** hai ô đường chéo chênh 0; hai ô ngoài đường chéo chênh 1. Kết quả bằng 0.50. Cặp chênh 3 được nhân hệ số 9.

**d. Energy — mức tập trung phân bố**

$$
T_{\mathrm{energy}}=\sqrt{\sum_{i=0}^{31}\sum_{j=0}^{31}P(i,j)^2}.
$$

- **Ký hiệu:** $\sqrt{\cdot}$ là căn bậc hai không âm; $P(i,j)^2$ là xác suất nhân chính nó; $T_{\mathrm{energy}}$ là Energy.
- **Để làm gì?** Đo mức tập trung vào ít hay nhiều ô.
- **Tại sao?** Bình phương làm xác suất lớn đóng góp mạnh hơn. Energy đang dùng có lấy căn; tổng bình phương chưa căn thường gọi ASM, không phải cùng giá trị.
- **Ví dụ:** bốn ô đều 0.25 cho tổng bình phương 0.25 và Energy 0.50. Một ô xác suất 1 cho Energy 1.

**e. Homogeneity — đồng nhất**

$$
T_{\mathrm{homogeneity}}=\sum_{i=0}^{31}\sum_{j=0}^{31}
\frac{P(i,j)}{1+(i-j)^2}.
$$

- **Ký hiệu:** tử số là xác suất; mẫu là 1 cộng bình phương chênh mức. Số 1 giữ mẫu dương khi $i=j$. $T_{\mathrm{homogeneity}}$ là độ đồng nhất.
- **Để làm gì?** Ưu tiên cặp có mức xám gần nhau, tức gần đường chéo ma trận.
- **Tại sao?** Cặp chênh càng lớn đóng góp càng ít. Bỏ số 1 gây chia cho 0 với cặp bằng mức; bỏ toàn mẫu thì tổng luôn là 1.
- **Ví dụ:** hai ô đường chéo đóng góp 0.50; hai ô chênh 1 đóng góp tổng 0.25. Kết quả là 0.75.

**f. Phân bố biên và trung bình**

$$
P_x(i)=\sum_{j=0}^{31}P(i,j),\quad
P_y(j)=\sum_{i=0}^{31}P(i,j),\qquad
\mu_x=\sum_{i=0}^{31}iP_x(i),\quad
\mu_y=\sum_{j=0}^{31}jP_y(j).
$$

- **Ký hiệu:** $P_x$ là tổng hàng, $P_y$ là tổng cột. Chữ $x,y$ đặt tên hai đầu của cặp mức xám, không phải tọa độ ảnh. $\mu_x,\mu_y$ là trung bình mức xám từng đầu; $iP_x(i)$ là mức $i$ nhân tỷ lệ xuất hiện.
- **Để làm gì?** Rút ra phân bố và trung bình riêng của hai đầu cặp.
- **Tại sao?** Tương quan cần xét độ lệch khỏi mức thường gặp của từng đầu, không mặc định mọi ảnh có tâm ở mức 0.
- **Ví dụ:** hai phân bố biên đều có 0.50 tại mức 0 và 0.50 tại mức 1, nên cả hai trung bình bằng 0.50.

**g. Độ lệch chuẩn của hai phân bố biên**

$$
\sigma_x=\sqrt{\sum_{i=0}^{31}(i-\mu_x)^2P_x(i)},\qquad
\sigma_y=\sqrt{\sum_{j=0}^{31}(j-\mu_y)^2P_y(j)}.
$$

- **Ký hiệu:** $\sigma_x,\sigma_y$ là độ lệch chuẩn mức xám hai đầu. Hiệu là độ lệch khỏi trung bình; bình phương tránh triệt tiêu; căn đưa về cùng thang mức xám. Các phân bố và trung bình là những đại lượng vừa tính.
- **Để làm gì?** Đo độ phân tán sáng tối từng đầu.
- **Tại sao?** Chênh 1 mức có ý nghĩa khác nhau trong vùng gần đồng nhất và vùng biến thiên mạnh. Correlation cần cân theo mức phân tán.
- **Ví dụ:** các mức 0 và 1 có xác suất 0.50, trung bình 0.50; phương sai bằng 0.25 và độ lệch chuẩn bằng 0.50.

**h. Correlation — tương quan**

$$
T_{\mathrm{correlation}}=
\begin{cases}
\displaystyle\frac{\sum_{i=0}^{31}\sum_{j=0}^{31}
(i-\mu_x)(j-\mu_y)P(i,j)}{\sigma_x\sigma_y},
&\sigma_x\sigma_y>10^{-12},\\
1,&\sigma_x\sigma_y\le10^{-12}.
\end{cases}
$$

- **Ký hiệu:** tích hai độ lệch ở tử số dương khi hai đầu cùng cao/cùng thấp so với trung bình, âm khi lệch ngược chiều. Mẫu là tích hai độ lệch chuẩn; $10^{-12}$ là ngưỡng tránh mẫu quá nhỏ. Giá trị 1 ở nhánh dưới là quy ước, không phải kết quả phép chia.
- **Để làm gì?** Đo quan hệ tuyến tính giữa hai đầu cặp trên thang tương đối.
- **Tại sao?** Xu hướng cùng tăng giảm hoặc xen kẽ cao–thấp bổ sung cho độ chênh. Vùng đồng nhất có mẫu bằng 0 nên công thức thông thường không xác định.
- **Ví dụ:** bốn ô đều nhau cho tương quan 0. Chỉ hai ô $(0,0),(1,1)$ đều 0.50 cho tương quan 1; chỉ hai ô $(0,1),(1,0)$ đều 0.50 cho tương quan −1.

**i. Entropy — mức phân tán thông tin**

$$
T_{\mathrm{entropy}}=
-\sum_{\substack{0\le i,j\le31\\P(i,j)>0}}
P(i,j)\log_2\!\left(P(i,j)+10^{-12}\right).
$$

- **Ký hiệu:** $\log_2$ là logarit cơ số 2, tức số mũ đặt lên 2 để thu được đối số. Chỉ cộng ô xác suất dương. Dấu trừ đổi dấu logarit vốn âm với xác suất dưới 1. $10^{-12}$ được cộng trong logarit để ổn định số học. Đơn vị quy ước là bit.
- **Để làm gì?** Đo mức trải rộng hay khó dự đoán của cặp mức xám.
- **Tại sao?** Phân bố tập trung có ít bất định; nhiều ô mang xác suất làm bất định cao hơn. Loại ô 0 tránh logarit 0. Hằng ổn định làm kết quả hơi khác entropy lý tưởng.
- **Ví dụ:** bốn ô đều 0.25 cho entropy xấp xỉ 2 bit. Một ô xác suất 1 có entropy lý tưởng 0; công thức đang dùng có thể cho số âm rất nhỏ sát 0.

**j. Tổng hợp qua bốn hướng**

$$
\overline T=\frac14\sum_{k=1}^{4}T_k,\qquad
\operatorname{Std}(T)=\sqrt{\frac14\sum_{k=1}^{4}(T_k-\overline T)^2}.
$$

- **Ký hiệu:** $T$ là một trong năm thống kê; $T_k$ là giá trị hướng thứ $k$, với $k=1,\ldots,4$ theo bảng độ dời. $\overline T$ là Mean, $\operatorname{Std}(T)$ là Std qua hướng. Mẫu 4 dùng toàn bộ bốn giá trị, không phải mẫu 3 của ước lượng phương sai mẫu không chệch.
- **Để làm gì?** Nén bốn giá trị thành mức điển hình và mức biến đổi theo hướng.
- **Tại sao?** Trung bình không phân biệt kết cấu đều theo hướng với kết cấu sọc mạnh theo một hướng. Std giữ một phần khác biệt này, nhưng không giữ tên hướng mạnh.
- **Ví dụ:** 1, 1, 3, 3 có Mean 2, Std 1. Các giá trị 2, 2, 2, 2 có cùng Mean nhưng Std 0.

**k. Chuẩn hóa thang đo từng chiều**

$$
z_i=\frac{f_i-\mu_i^{\mathrm{fit}}}{s_i^{\mathrm{fit}}}.
$$

- **Ký hiệu:** $f_i$ là thành phần thô, $i=0,\ldots,9$; $\mu_i^{\mathrm{fit}}$ là trung bình của chiều ấy trên tập xác định tham số; $s_i^{\mathrm{fit}}$ là độ lệch chuẩn tương ứng. Chữ “fit” phân biệt thống kê giữa nhiều ảnh với Mean/Std qua hướng của một ảnh. $z_i$ là giá trị sau StandardScaler. Chiều phương sai bằng 0 dùng hệ số chia 1.
- **Để làm gì?** Cân thang các chiều trước so sánh.
- **Tại sao?** Contrast có thể lớn hàng trăm trong khi Energy không vượt 1; so sánh Euclidean trực tiếp dễ bị chiều thang lớn lấn át. Ảnh mới phải dùng lại cùng tham số đã xác định, không tự chuẩn hóa từng ảnh riêng.
- **Ví dụ:** giá trị thô 5, trung bình tập 7, độ lệch chuẩn tập 2 cho giá trị −1. Âm nghĩa là thấp hơn trung bình tập, không phải Contrast gốc âm.

#### 3.3.4. Kết quả cuối cùng

| Vị trí từ 0 | Thành phần |
|---:|---|
| 0, 1 | Contrast Mean, Contrast Std |
| 2, 3 | Energy Mean, Energy Std |
| 4, 5 | Homogeneity Mean, Homogeneity Std |
| 6, 7 | Correlation Mean, Correlation Std |
| 8, 9 | Entropy Mean, Entropy Std |

Trước chuẩn hóa, thống kê theo hướng có các miền lý tưởng: Contrast 0–961; Energy của ma trận xác suất hợp lệ từ 1/32 đến 1; Homogeneity từ 1/962 đến 1; Correlation −1 đến 1; entropy 0–10 bit vì có tối đa 1.024 ô. Hướng không có cặp trả toàn 0; entropy có sai lệch số học nhỏ đã nêu. Std qua hướng không âm, nhưng không được coi miền của thống kê theo hướng là miền của Std.

Sau StandardScaler, vector vẫn **10 chiều**, có thể âm hoặc dương, không giới hạn 0–1 và không có tổng bắt buộc bằng 1.

Trong báo cáo, Contrast Mean là 5.055533 trước chuẩn hóa và −0.745997 sau chuẩn hóa; Energy Mean là 0.116215 và 0.041206; Entropy Mean là 6.844941 và −0.830802. Đây là các tầng biểu diễn khác nhau, không phải đổi dấu tùy ý.

#### 3.3.5. Mục đích sử dụng và giới hạn

GLCM giúp phân biệt lông tương đối mịn với vùng có chênh sáng tối dày; kết cấu thay đổi nhiều theo hướng với kết cấu đều hơn. Nó bổ sung quan hệ láng giềng cho hai bộ màu.

Giới hạn: bỏ màu sau chuyển xám; chỉ xét bốn độ dời đã chọn; không lưu vị trí đốm/sọc; những cấu trúc khác nhau có thể cùng mười thống kê. Tổng hợp hướng không tạo bất biến quay tuyệt đối. Thay kích thước ảnh làm một pixel tương ứng thang chi tiết khác. Nhiễu, mặt nạ và thay đổi tương phản vẫn ảnh hưởng kết quả.

---

### 3.4. Bộ 4 — Gabor: 36 chiều

#### 3.4.1. Ý tưởng trực quan

Hãy đặt lên lông chim một tấm lưới có vạch sáng–tối xen kẽ. Khi vạch phù hợp nhịp sọc lông, đáp ứng mạnh; khi khác hướng hoặc độ thưa, đáp ứng yếu. Gabor dùng **khuôn lọc dạng sóng nằm trong một cửa sổ mềm** để thực hiện ý tưởng ấy.

GLCM mô tả cặp láng giềng gần nhau. Gabor bổ sung cấu trúc có nhịp ở phạm vi rộng hơn và nhiều thang: vân mảnh, vừa, thưa. Mỗi khuôn tạo một bản đồ đáp ứng, được rút thành Mean và Std trên vùng chim thích hợp.

#### 3.4.2. Đầu vào và cấu trúc số chiều

Ảnh/mặt nạ 224 × 224 được chuyển xám, chuẩn bị nền rồi đổi về **128 × 128**. Không cắt lại khung bao riêng cho Gabor.

Ba bước sóng **4, 8, 16 pixel trên ảnh 128** kết hợp sáu góc **0°, 30°, 60°, 90°, 120°, 150°** tạo 18 khuôn; mỗi khuôn giữ hai thống kê, thành **36 chiều**. Góc xác định hướng biến thiên của sóng, vuông góc với các vạch sáng tối, không nhất thiết là góc của vạch quan sát.

Nhiều bước sóng/hướng hơn tăng phân giải nhưng tăng chi phí, số chiều và thông tin lặp. Ít hơn bỏ mất một số thang/hướng. Các giá trị này là lựa chọn đang dùng, không phải tối ưu phổ quát.

$$
i=2(6a+b)+u.
$$

- **Ký hiệu:** $a=0,1,2$ chọn bước sóng 4, 8, 16; $b=0,\ldots,5$ chọn sáu góc; $u=0$ chọn Mean, $u=1$ chọn Std; $i=0,\ldots,35$ là vị trí. 6 là số hướng, 2 là số thống kê.
- **Để làm gì?** Trải tổ hợp bước sóng–góc–thống kê.
- **Tại sao?** Cùng vị trí phải nói về cùng thang và hướng ở mọi ảnh.
- **Ví dụ:** bước sóng 8, góc 60°, Mean ở vị trí 16; Std ở vị trí 17.

#### 3.4.3. Mổ xẻ từng công thức toán học

**a. Cường độ và điền nền trung bình**

$$
I_0(p)=\frac{I_{\mathrm{gray}}(p)}{255},\qquad
\mu_F=\frac{\sum_{p\in\Omega}M(p)I_0(p)}{\sum_{p\in\Omega}M(p)},\qquad
I_F(p)=\begin{cases}I_0(p),&M(p)=1,\\\mu_F,&M(p)=0.\end{cases}
$$

- **Ký hiệu:** $I_{\mathrm{gray}}$ là mức xám 0–255 theo phép đổi đã giải thích; $I_0$ là cường độ 0–1; 255 là mức lớn nhất. $\Omega$ là toàn ảnh; $M$ là mặt nạ không rỗng. $\mu_F$ là trung bình cường độ chim, mẫu đếm pixel chim. $I_F$ là ảnh sau điền nền.
- **Để làm gì?** Cân cường độ và thay nền bằng một giá trị lấy từ chim.
- **Tại sao?** Nền 0 cạnh chim sáng tạo bước nhảy mạnh làm đáp ứng biên lấn át vân lông. Điền trung bình giảm chênh lệch nhân tạo, không loại hết chênh ở mọi pixel viền.
- **Ví dụ:** hai pixel chim mức 51 và 153 thành 0.20 và 0.60, trung bình 0.40. Mọi pixel nền được gán 0.40 bất kể nền cũ.

**b. Đổi kích thước**

$$
I=\mathcal R^{\mathrm{area}}_{128}(I_F),\qquad
M_{128}=\mathcal R^{\mathrm{nearest}}_{128}(M).
$$

- **Ký hiệu:** $\mathcal R$ là đổi kích thước về 128 × 128; “area” tổng hợp theo diện tích giao nhau của pixel cũ/mới; “nearest” chọn nhãn gần nhất. $I$ dùng lọc, $M_{128}$ vẫn nhị phân.
- **Để làm gì?** Đưa về cùng lưới tính.
- **Tại sao?** Bước sóng tính bằng pixel cần cùng kích thước quy ước. Mặt nạ dùng nhãn gần nhất để không tạo nhãn lưng chừng.
- **Ví dụ:** một pixel mới phủ đều hai vùng cường độ 0.20, 0.60 cho giá trị 0.40. Mặt nạ gần nhất chỉ nhận 0 hoặc 1.

**c. Tọa độ xoay**

$$
x'=x\cos\theta+y\sin\theta,\qquad
y'=-x\sin\theta+y\cos\theta.
$$

- **Ký hiệu:** $x,y$ là độ lệch khỏi tâm khuôn, có thể âm; không phải tọa độ ảnh tuyệt đối. $x',y'$ là tọa độ mới; dấu phẩy không phải đạo hàm. $\sin,\cos$ là lượng giác. $\theta$ chọn sáu góc; theo radian là 0, $\pi/6$, $\pi/3$, $\pi/2$, $2\pi/3$, $5\pi/6$; $\pi$ xấp xỉ 3.14159.
- **Để làm gì?** Định hướng sóng và bao khuôn.
- **Tại sao?** Không xoay trục thì các khuôn chỉ khảo sát cùng hướng.
- **Ví dụ:** góc 0° giữ tọa độ; góc 90° biến $(2,1)$ thành $(1,-2)$.

**d. Sóng có bao Gaussian**

$$
g_{\theta,\lambda}(x,y)=
\exp\!\left(-\frac{x'^2+\gamma^2y'^2}{2\sigma^2}\right)
\cos\!\left(\frac{2\pi x'}{\lambda}+\psi\right),
\qquad \sigma=0.56\lambda,\quad\gamma=0.50,\quad\psi=0.
$$

- **Ký hiệu:** $g$ là hệ số khuôn trước chuẩn hóa, có thể âm/dương. $\lambda$ là bước sóng 4, 8, 16; $\theta$ chọn hướng qua tọa độ xoay. $\sigma$ là độ rộng Gaussian theo $x'$, bằng 0.56 lần bước sóng. $\gamma=0.50$ tạo bao rộng hơn theo $y'$; $\psi=0$ là pha sóng. $\exp$ là mũ cơ số tự nhiên $e$; cos tạo dao động; $2\pi$ là một vòng radian. Dấu trừ và mẫu $2\sigma^2$ tạo suy giảm khi xa tâm.
- **Để làm gì?** Kết hợp nhịp sáng tối với cửa sổ cục bộ.
- **Tại sao?** Sóng chọn nhịp vân; Gaussian giới hạn phạm vi mềm. Sóng đơn lẻ không cục bộ; Gaussian đơn lẻ không chọn nhịp sáng tối.
- **Ví dụ:** bước sóng 4, góc 0° cho giá trị 1 tại tâm. Tại $x'=1,y'=0$, cos bằng 0; tại $x'=2,y'=0$, cos bằng −1, bao khoảng 0.671, nên khuôn khoảng −0.671.

**e. Kích thước khuôn**

$$
L_0=\lceil6\sigma\rceil,\qquad
L=\begin{cases}L_0,&L_0\text{ lẻ},\\L_0+1,&L_0\text{ chẵn}.\end{cases}
$$

- **Ký hiệu:** $\lceil\cdot\rceil$ lấy phần nguyên lên; $L_0$ là cạnh dự kiến, $L$ là cạnh lẻ cuối. 6 gắn cạnh khuôn với độ rộng Gaussian. Độ lệch tọa độ chạy từ $-(L-1)/2$ đến $(L-1)/2$.
- **Để làm gì?** Tạo bảng khuôn hữu hạn có tâm đúng một pixel.
- **Tại sao?** Không thể tính trên miền vô hạn; cạnh lẻ giữ đối xứng tâm. Đây vẫn là cắt hữu hạn của hàm lý tưởng.
- **Ví dụ:** bước sóng 4, 8, 16 cho $\sigma$ 2.24, 4.48, 8.96 và cạnh khuôn 15, 27, 55.

**f. Trừ trung bình và chuẩn hóa khuôn**

$$
\overline g=\frac1{L^2}\sum_{(x,y)\in K}g(x,y),\qquad
\widetilde g(x,y)=\frac{g(x,y)-\overline g}
{\sqrt{\sum_{(u,v)\in K}(g(u,v)-\overline g)^2}+10^{-8}}.
$$

- **Ký hiệu:** $K$ chứa $L^2$ vị trí khuôn; $\overline g$ là trung bình. $u,v$ chạy trong mẫu, khác vị trí cần tính $x,y$. $\widetilde g$ là khuôn sau chuẩn hóa. Căn tổng bình phương là độ dài L2. $10^{-8}$ được cộng **sau căn** để ổn định.
- **Để làm gì?** Đưa tổng khuôn gần 0 và độ dài gần 1.
- **Tại sao?** Trừ trung bình giảm đáp ứng với cường độ hằng. Chuẩn hóa độ dài tránh khuôn mạnh chỉ vì có tổng bình phương lớn hơn. Có số ổn định nên độ dài không bằng 1 tuyệt đối.
- **Ví dụ:** khuôn đồ chơi 1, 3 có trung bình 2, sau trừ là −1, 1, sau chuẩn hóa gần −0.7071, 0.7071. Đây chỉ minh họa phép tính, không phải khuôn Gabor đầy đủ.

**g. Co mặt nạ**

$$
\rho_\lambda=\max\!\left(1,\operatorname{round}(\lambda/2)\right),\qquad
\Omega^*_\lambda=\{p:(M_{128}\ominus E_{\rho_\lambda})(p)=1\}.
$$

- **Ký hiệu:** $\rho_\lambda$ là bán kính co; round làm tròn gần nhất; max lấy lớn hơn. $E_\rho$ là ellipse rời rạc cạnh $2\rho+1$. $\ominus$ là co hình thái: một pixel được giữ nếu các vị trí ellipse kiểm tra quanh nó đều thuộc mặt nạ. $\Omega^*_\lambda$ là tập pixel còn lại; dấu sao đặt tên vùng, không phải phép nhân.
- **Để làm gì?** Lấy thống kê ưu tiên phía trong chim.
- **Tại sao?** Giảm tín hiệu chuyển tiếp chim–nền. Bán kính co nhỏ hơn nửa cạnh khuôn, nên không bảo đảm toàn khuôn ở trong chim tại mọi điểm; đây là giảm nhiễu viền, không loại hoàn toàn.
- **Ví dụ:** ba bán kính là 2, 4, 8; cạnh ellipse là 5, 9, 17. Một dải chim quá mảnh có thể mất hết sau co.

Nếu vùng co rỗng, dùng lại mặt nạ 128 × 128 ban đầu. Vùng thống kê phụ thuộc bước sóng, không cố định chung cho cả 18 khuôn. Trường hợp quay về mặt nạ ban đầu có mức bảo vệ trước nhiễu viền yếu hơn.

**h. Lọc và lấy trị tuyệt đối**

$$
Q_{\theta,\lambda}(p)=|(I*\widetilde g_{\theta,\lambda})(p)|,\qquad
(I*\widetilde g)(p)=\sum_{t\in K}I(p-t)\widetilde g(t).
$$

- **Ký hiệu:** $I$ là ảnh đã chuẩn bị; $\widetilde g$ là khuôn; $*$ là tích chập, không phải nhân cùng vị trí. $t$ là độ lệch hai chiều trong khuôn. $|\cdot|$ là trị tuyệt đối: đổi số âm thành dương, giữ số không âm. $Q$ là bản đồ đáp ứng không âm.
- **Để làm gì?** Trượt khuôn, cộng các tích rồi lấy độ mạnh đáp ứng.
- **Tại sao?** Sáng–tối đảo nhau có thể làm đáp ứng đổi dấu nhưng vẫn cùng độ mạnh vân. Đây không phải biên độ từ cặp khuôn phức vuông pha nên không bất biến hoàn toàn với pha. Pha 0 làm khuôn đối xứng qua gốc, vì thế tương quan và tích chập tương đương về toán học ở đây. Mép ảnh dùng phản xạ giá trị biên.
- **Ví dụ:** khuôn đồ chơi −0.7071, 0.7071 đặt lên 0.20, 0.60 cho độ lớn khoảng 0.2828. Đảo hai cường độ đổi dấu nhưng không đổi trị tuyệt đối.

**i. Mean và Std đáp ứng**

$$
N_\lambda=|\Omega^*_\lambda|,\qquad
\mu_{\theta,\lambda}=\frac1{N_\lambda}\sum_{p\in\Omega^*_\lambda}Q_{\theta,\lambda}(p),\qquad
\sigma_{\theta,\lambda}=
\sqrt{\frac1{N_\lambda}\sum_{p\in\Omega^*_\lambda}
(Q_{\theta,\lambda}(p)-\mu_{\theta,\lambda})^2}.
$$

- **Ký hiệu:** hai vạch quanh tập $\Omega^*$ chỉ số phần tử, khác trị tuyệt đối quanh một số. $N_\lambda$ đếm pixel; $\mu_{\theta,\lambda}$ là Mean; $\sigma_{\theta,\lambda}$ là Std đáp ứng, khác độ rộng Gaussian $\sigma$. Mẫu dùng $N_\lambda$, không phải $N_\lambda-1$.
- **Để làm gì?** Rút bản đồ đáp ứng xuống mức trung bình và mức không đồng đều.
- **Tại sao?** Mean không phân biệt đáp ứng vừa phải ở mọi nơi với đáp ứng mạnh ở một số vùng. Std bổ sung phân tán nhưng không giữ vị trí vùng mạnh.
- **Ví dụ:** đáp ứng 0.20 và 0.60 cho Mean 0.40, Std 0.20; 0.40 và 0.40 cùng Mean nhưng Std 0.

**j. Chuẩn hóa trên tập ảnh**

$$
z_i=\frac{f_i-\mu_i^{\mathrm{fit}}}{s_i^{\mathrm{fit}}},\qquad i=0,\ldots,35.
$$

- **Ký hiệu:** $f_i$ là Mean hoặc Std của khuôn; hai đại lượng “fit” là trung bình và độ lệch chuẩn của cùng chiều trên tập xác định tham số. $z_i$ là kết quả StandardScaler. Chiều phương sai 0 dùng hệ số chia 1.
- **Để làm gì?** Cân thang 36 thành phần trước so sánh.
- **Tại sao?** Các bước sóng/hướng vẫn có đáp ứng điển hình khác nhau dù khuôn đã cân độ dài. Chuẩn hóa khuôn không thay chuẩn hóa giữa nhiều ảnh. Ảnh mới dùng lại tham số đã xác định.
- **Ví dụ:** Mean thô 0.06, trung bình tập 0.04, độ lệch chuẩn tập 0.01 cho kết quả 2.

#### 3.4.4. Kết quả cuối cùng

Vector **36 chiều** có thứ tự bước sóng 4 → 8 → 16; trong mỗi bước sóng là góc 0° → 150°; trong mỗi góc là Mean rồi Std.

Trước StandardScaler, các giá trị không âm, không có tổng bằng 1 và không bị buộc trong 0–1. Tổng tích của khuôn có thể lớn hơn 1 dù cường độ ảnh nằm trong 0–1. Sau StandardScaler, giá trị có thể âm/dương và không có tổng cố định.

Trong báo cáo, bước sóng 4, góc 0° có Mean 0.027482, Std 0.028627; bước sóng 16, góc 120° có Mean 0.522880, Std 0.323991. Đây là giá trị trước chuẩn hóa, không phải giới hạn chung.

#### 3.4.5. Mục đích sử dụng và giới hạn

Gabor hữu ích với sọc, nhịp vân, độ thô mịn và hướng kết cấu trên nhiều thang, bổ sung phạm vi rộng hơn cho GLCM.

Giới hạn: không giữ màu và vị trí chính xác của sọc; nhạy với quay vì giữ riêng các hướng; phụ thuộc kích thước chuẩn hóa và bước sóng; bị ảnh hưởng tương phản, nhiễu, mặt nạ và đường viền. Trị tuyệt đối không loại hết ảnh hưởng pha. Điền nền và co mặt nạ không loại hoàn toàn tín hiệu biên. Gabor cũng có thể phản ứng với cấu trúc hình dáng lớn, nên không hoàn toàn độc lập với hình dạng.

---

## Nhóm 3 — Đặc trưng hình dạng: 2.987 chiều

### 3.5. Bộ 5 — BBox Silhouette Grid: 64 chiều

#### 3.5.1. Ý tưởng trực quan

Hãy tô toàn bộ chim thành màu đen trên nền trắng, bỏ màu lông và hoa văn. Ta vẫn thấy dáng tổng thể: thân dài hay tròn, cổ cao hay thấp, cánh mở hay khép.

**Silhouette** là hình bóng nhị phân đó. Bộ này đặt hình bóng lên một lưới 8 × 8 và hỏi: “Trong mỗi ô, chim chiếm bao nhiêu phần diện tích?”.

Hai bộ kết cấu trước mô tả biến thiên cường độ. Silhouette bổ sung cấu trúc chiếm chỗ: phần nào của lưới đặc, phần nào trống. Nó chỉ cần mặt nạ, nên đổi màu hoặc thay vân lông mà giữ nguyên mặt nạ sẽ không đổi đặc trưng.

#### 3.5.2. Đầu vào và cấu trúc số chiều

Đầu vào là mặt nạ chim 224 × 224 không rỗng. Các bước:

1. Tìm khung bao nhỏ nhất theo mặt nạ và cắt phần ngoài.
2. Đệm vào khung vuông, giữ tỷ lệ hình bóng.
3. Đổi về 128 × 128 và đưa về mặt nạ nhị phân.
4. Chia 8 hàng × 8 cột; mỗi ô có 16 × 16, tức 256 pixel.
5. Tính tỷ lệ pixel chim trong từng ô.

Lưới có **64 ô**, nên vector có **64 chiều**. Lưới nhỏ hơn làm mất vị trí chi tiết; lưới lớn hơn nhạy hơn với sai mặt nạ, tư thế và dịch chuyển nhỏ. Kích thước 128 là lưới hình bóng trung gian; không phải Gabor dù hai bộ cùng dùng con số 128.

$$
i=8r+c,\qquad r,c\in\{0,\ldots,7\}.
$$

- **Ký hiệu:** $r$ là hàng ô từ trên xuống; $c$ là cột ô từ trái sang; $i=0,\ldots,63$ là vị trí vector; 8 là số ô mỗi hàng.
- **Để làm gì?** Trải lưới theo hàng: hết tám ô hàng đầu rồi đến hàng tiếp theo.
- **Tại sao?** Giữ tương ứng không gian giữa hai ảnh, thay vì trộn tỷ lệ của các ô.
- **Ví dụ:** ô hàng 3, cột 3 nằm ở vị trí 27. Ô hàng 7, cột 7 ở vị trí 63.

#### 3.5.3. Mổ xẻ từng công thức toán học

**a. Cắt khung bao và đệm vuông**

$$
w=x_{\max}-x_{\min},\qquad h=y_{\max}-y_{\min},\qquad
s=\max(w,h),\qquad
o_x=\left\lfloor\frac{s-w}{2}\right\rfloor,\quad
o_y=\left\lfloor\frac{s-h}{2}\right\rfloor.
$$

- **Ký hiệu:** $x_{\min},y_{\min}$ là biên trái/trên chứa pixel chim; $x_{\max},y_{\max}$ là biên phải/dưới không bao gồm vào khoảng. $w,h$ là rộng, cao của phần cắt; $s$ là cạnh vuông; max lấy lớn hơn; $o_x,o_y$ là khoảng đệm bên trái/trên. Floor lấy phần nguyên xuống.
- **Để làm gì?** Đặt phần cắt vào một mặt phẳng vuông chứa nền 0, gần chính giữa, trước khi đổi kích thước.
- **Tại sao?** Co kéo riêng chiều ngang và dọc của khung chữ nhật về vuông sẽ làm chim béo hoặc gầy giả tạo. Đệm trước giữ tỷ lệ. Nếu phần đệm lẻ, hai phía lệch nhau một pixel.
- **Ví dụ:** phần cắt rộng 80, cao 40 có cạnh vuông 80; đệm trái 0, đệm trên 20 và dưới 20. Hình bóng vẫn giữ tỷ lệ 2:1.

**b. Đổi kích thước và nhị phân hóa**

$$
A=\mathcal R^{\mathrm{area}}_{128}(M_{\mathrm{square}}),\qquad
M^*(p)=\mathbb{1}[\mathcal Q_8(A)(p)\ge0.50].
$$

- **Ký hiệu:** $M_{\mathrm{square}}$ là mặt nạ vuông đã đệm; $\mathcal R^{\mathrm{area}}_{128}$ là đổi về 128 × 128 theo diện tích. $A$ mô tả kết quả tổng hợp trước xét biểu diễn số. $\mathcal Q_8$ biểu thị việc kết quả được lượng tử hóa về dạng số nguyên 8 bit như mặt nạ đầu vào, thay vì giữ nguyên phần lẻ. $M^*$ là mặt nạ cuối, dấu sao chỉ trạng thái chuẩn hóa. Chỉ thị trả 1 khi giá trị đạt ít nhất 0.50, ngược lại 0.
- **Để làm gì?** Tạo hình bóng nhị phân cùng kích thước cho mọi ảnh.
- **Tại sao?** Số pixel của mỗi ô phải giống nhau để tỷ lệ có thể so sánh. Cần phân biệt nhãn cuối 0/1 với diện tích giao nhau có thể là số lẻ. Thứ tự lượng tử hóa rồi so ngưỡng phản ánh biểu diễn đang dùng; không nên diễn giải mọi giá trị biên như một mặt nạ mềm được giữ nguyên.
- **Ví dụ:** độ phủ lý tưởng 0.25 được làm tròn thành 0, nên pixel cuối là 0; 0.75 thành 1, nên pixel cuối là 1. Trường hợp đúng nửa có thể chịu quy tắc làm tròn của biểu diễn số; không được tự mặc định luôn được giữ.

Việc đổi kích thước trên lưới rời rạc có thể làm mất phần chân/mỏ quá mảnh. Giữ tỷ lệ hình học không đồng nghĩa giữ chính xác từng pixel ở đường viền.

**c. Tỷ lệ chiếm diện tích của từng ô**

$$
f_i=\frac{\displaystyle\sum_{p\in C_i}M^*(p)}{|C_i|},\qquad |C_i|=16\times16=256.
$$

- **Ký hiệu:** $C_i$ là tập pixel của ô thứ $i$; $p$ chạy trong ô ấy. $M^*(p)$ bằng 1 khi thuộc hình bóng và 0 khi thuộc nền. $\sum M^*(p)$ đếm pixel chim. $|C_i|$ là số phần tử tập, bằng 256, không phải trị tuyệt đối của một số. $f_i$ là tỷ lệ chiếm ô từ 0 đến 1.
- **Để làm gì?** Chuyển từng ô 16 × 16 thành một con số.
- **Tại sao?** Thống kê tỷ lệ ít nhạy với dịch chuyển nhỏ trong cùng ô hơn giữ toàn bộ pixel riêng lẻ. Nó vẫn giữ vị trí thô qua chỉ số ô, nhưng mất cách sắp xếp bên trong ô.
- **Ví dụ:** ô có 64 pixel chim cho 0.25; 256 pixel chim cho 1; không có chim cho 0.

**d. Tổng 64 giá trị**

$$
\sum_{i=0}^{63}f_i=\frac{\sum_p M^*(p)}{256}.
$$

- **Ký hiệu:** tổng bên trái chạy qua 64 ô; tổng bên phải chạy qua toàn mặt nạ 128 × 128. Mẫu 256 là diện tích một ô, không phải toàn ảnh.
- **Để làm gì?** Làm rõ tổng tỷ lệ ô không phải một phân bố chuẩn hóa L1.
- **Tại sao?** Mỗi ô được chia cho diện tích chính nó. Cộng 64 tỷ lệ khác với chia toàn bộ diện tích chim về 1.
- **Ví dụ:** nếu chim chiếm đúng một nửa ảnh 128 × 128, có 8.192 pixel chim; tổng đặc trưng bằng 32, không phải 1.

#### 3.5.4. Kết quả cuối cùng

Vector **64 chiều**, giá trị từ 0 đến 1, không âm. Mỗi thành phần là bội của 1/256 vì đếm trên mặt nạ nhị phân. Tổng nằm trong 0–64, không bắt buộc bằng 1. Không áp dụng StandardScaler cho bộ này trong hệ hiện tại.

Báo cáo có ô hàng 3, cột 3 chứa 191 pixel chim: vị trí 27 nhận giá trị **0.74609375**. Đây là tỷ lệ trong ô, không phải tỷ lệ của ô so với tổng diện tích chim.

#### 3.5.5. Mục đích sử dụng và giới hạn

Silhouette hữu ích khi dáng, tỷ lệ thân–cổ–đuôi hoặc tư thế cánh khác nhau. Cắt lại khung bao giúp giảm ảnh hưởng vị trí tịnh tiến và khoảng trống ngoài chim; đệm vuông giảm méo tỷ lệ.

Giới hạn: nhạy với quay, phản chiếu và tư thế; không biết màu hay vân; mất chi tiết trong ô; sai mặt nạ ở mỏ/chân/đuôi có thể đổi cả khung bao và cách đưa hình vào lưới. Khả năng chịu thay đổi tỷ lệ chỉ xấp xỉ do lưới rời rạc và làm tròn.

---

### 3.6. Bộ 6 — Hu Moments: 7 chiều

#### 3.6.1. Ý tưởng trực quan

Hãy coi mỗi pixel chim là một hạt nhỏ có cùng khối lượng đặt tại vị trí của nó. Ta có thể hỏi: tổng khối lượng bao nhiêu, điểm cân bằng ở đâu, khối lượng trải rộng theo hai trục ra sao, hình có lệch về phía nào.

Đó là trực giác của **mômen**: một phép cộng có trọng số theo tọa độ. Mômen không chỉ là “số đo xoay”; các mômen bậc khác nhau mô tả những khía cạnh khác nhau của phân bố diện tích.

Silhouette giữ hình bóng theo 64 ô, nhưng quay chim sẽ chuyển khối lượng sang ô khác. Hu tổ hợp các mômen để giảm phụ thuộc tịnh tiến, tỷ lệ và quay trong mô hình hình học lý tưởng. Nó bổ sung mô tả toàn cục có tính bất biến, đổi lại bỏ rất nhiều chi tiết không gian.

#### 3.6.2. Đầu vào và cấu trúc số chiều

Chỉ dùng **mặt nạ nhị phân 224 × 224**, không dùng màu, không dùng ảnh xám, không lấy mặt nạ 128 × 128 của lưới Silhouette để tính Hu. Mỗi pixel khác 0 có trọng lượng hình học bằng 1.

Tính mômen đến bậc ba, tổ hợp thành bảy bất biến, nén thang bằng signed-log, rồi chuẩn hóa từng chiều trên tập ảnh. **Bảy** là số bất biến Hu được chọn, không phải bảy vùng giải phẫu hay bảy hướng.

$$
j=i-1,\qquad i\in\{1,\ldots,7\}.
$$

- **Ký hiệu:** $i$ là số thứ tự toán học của bất biến $\phi_i$; $j=0,\ldots,6$ là vị trí vector.
- **Để làm gì?** Đặt bảy bất biến theo thứ tự $\phi_1$ đến $\phi_7$.
- **Tại sao?** Dùng thống nhất thứ tự qua các tầng mômen gốc, signed-log và chuẩn hóa.
- **Ví dụ:** bất biến thứ nhất ở vị trí 0; bất biến thứ bảy ở vị trí 6.

Có thể thiết kế thêm mômen hoặc bất biến khác, nhưng sẽ là bộ mô tả khác. Bảy giá trị không đủ tái tạo duy nhất một hình bóng.

#### 3.6.3. Mổ xẻ từng công thức toán học

**a. Mômen thô và ý nghĩa các số mũ**

$$
m_{pq}=\sum_{y=0}^{223}\sum_{x=0}^{223}x^p y^q M(x,y),
\qquad p,q\in\{0,1,2,3\},\quad p+q\le3.
$$

- **Ký hiệu:** $x,y$ là tọa độ pixel; $M(x,y)$ là mặt nạ 0/1. Trong mục Hu, $p,q$ là **số mũ nguyên không âm**, không phải ký hiệu pixel $p$ dùng trước. $m_{pq}$ là mômen có bậc tổng $p+q$. Quy ước lũy thừa bậc 0 bằng 1 trong phép tính mômen, kể cả tại tọa độ 0. Hai dấu tổng cộng mọi pixel.
- **Để làm gì?** Cộng diện tích có trọng số theo tọa độ. Bậc 0 đếm diện tích; bậc 1 cho thông tin vị trí; các bậc cao hơn nhấn mạnh phần xa gốc và cấu trúc phân bố.
- **Tại sao?** Nếu chỉ cộng mặt nạ thì mọi hình cùng diện tích có cùng kết quả. Tọa độ và số mũ làm pixel ở vị trí khác nhau đóng góp khác nhau; mặt nạ loại nền khỏi “khối lượng”.
- **Ví dụ:** ba pixel chim ở $(0,0),(2,0),(0,2)$ có $m_{00}=3$, $m_{10}=2$, $m_{01}=2$, $m_{20}=4$ và $m_{11}=0$.

**b. Trọng tâm**

$$
\bar x=\frac{m_{10}}{m_{00}},\qquad \bar y=\frac{m_{01}}{m_{00}}.
$$

- **Ký hiệu:** $m_{00}$ là số pixel chim, dương; $m_{10}$ là tổng tọa độ ngang; $m_{01}$ là tổng tọa độ dọc. $\bar x,\bar y$ là tọa độ trọng tâm, có thể là số lẻ và không nhất thiết trùng pixel chim.
- **Để làm gì?** Xác định điểm cân bằng của phân bố diện tích.
- **Tại sao?** Muốn mô tả hình độc lập vị trí ảnh phải chuyển từ tọa độ so với góc ảnh sang tọa độ so với chính tâm hình.
- **Ví dụ:** ba pixel trên có trọng tâm $(2/3,2/3)$. Dịch mỗi pixel sang phải 5 đơn vị làm trọng tâm ngang tăng 5, nhưng hình tương đối quanh trọng tâm không đổi.

**c. Mômen trung tâm**

$$
\mu_{pq}=\sum_y\sum_x(x-\bar x)^p(y-\bar y)^qM(x,y).
$$

- **Ký hiệu:** $\mu_{pq}$ là mômen tính quanh trọng tâm. $(x-\bar x),(y-\bar y)$ là độ lệch có dấu; các số mũ $p,q$ giữ vai trò như trước. Tổng chạy trên ảnh. $\mu_{00}=m_{00}$ là diện tích; $\mu_{10},\mu_{01}$ bằng 0 trong toán học chính xác.
- **Để làm gì?** Bỏ ảnh hưởng tịnh tiến khỏi mômen.
- **Tại sao?** Khi mọi $x$ và $\bar x$ cùng tăng một lượng, hiệu của chúng giữ nguyên; tương tự cho $y$. Nếu vẫn dùng $x^p y^q$ tuyệt đối thì chỉ đổi vị trí chim cũng làm mômen đổi.
- **Ví dụ:** với ba pixel trên, $\mu_{20}=8/3$, $\mu_{02}=8/3$, $\mu_{11}=-4/3$. Dịch cả hình mà không cắt mất pixel giữ các giá trị này.

Bậc hai mô tả sự trải rộng và liên hệ hai trục. Bậc ba có tích độ lệch lũy thừa lẻ, nên nhạy với sự lệch/bất đối xứng của phân bố diện tích. Mômen trung tâm vẫn phụ thuộc kích thước hình.

**d. Mômen trung tâm chuẩn hóa**

$$
\eta_{pq}=\frac{\mu_{pq}}{\mu_{00}^{\,1+(p+q)/2}},\qquad p+q\ge2.
$$

- **Ký hiệu:** $\eta_{pq}$ là mômen chuẩn hóa; $\mu_{pq}$ là tử số; $\mu_{00}$ là diện tích. Số mũ $1+(p+q)/2$ phụ thuộc bậc tổng; 1 tính đến diện tích hai chiều và phần còn lại tính đến lũy thừa tọa độ.
- **Để làm gì?** Bỏ hệ số phóng to/thu nhỏ đồng đều trong mô hình liên tục.
- **Tại sao?** Phóng hình làm tọa độ lệch và diện tích đều tăng. Chỉ chia cho diện tích đơn thuần không cân hết các lũy thừa tọa độ ở tử.
- **Ví dụ:** bậc hai có mẫu là diện tích bình phương; bậc ba có mẫu là diện tích mũ 2.5. Với ba pixel, $\eta_{20}=(8/3)/9=8/27$, không phải chỉ chia $8/3$ cho 3.

**e. Vì sao số mũ chính xác là như vậy?**

$$
\mu'_{pq}=a^{p+q+2}\mu_{pq},\qquad
\mu'_{00}=a^2\mu_{00},\qquad
(\mu'_{00})^{1+(p+q)/2}
=a^{p+q+2}\mu_{00}^{1+(p+q)/2},\quad a>0.
$$

- **Ký hiệu:** $a$ là hệ số phóng đồng đều; dấu phẩy trên mômen chỉ hình sau phóng, không phải đạo hàm. $a^{p+q}$ đến từ lũy thừa hai tọa độ; $a^2$ đến từ diện tích. Hai hệ số cùng tạo $a^{p+q+2}$.
- **Để làm gì?** Cho thấy tử và mẫu của mômen chuẩn hóa cùng tăng theo một hệ số nên tỷ số giữ nguyên.
- **Tại sao?** Cần tính cả số lượng diện tích lẫn khoảng cách tới trọng tâm. Trong hai chiều, phóng gấp đôi không chỉ làm khoảng cách gấp đôi mà còn làm diện tích gấp bốn.
- **Ví dụ:** bậc hai, phóng gấp 2 làm tử tăng 16 lần; diện tích tăng 4 lần và mẫu diện tích bình phương cũng tăng 16 lần. Bậc ba có tử tăng 32 lần; mẫu diện tích mũ 2.5 cũng tăng 32 lần.

Đây là lập luận liên tục hoặc giới hạn hình học lý tưởng. Phóng một mặt nạ rời rạc cần nội suy/làm tròn, nên không được khẳng định bất biến tỷ lệ tuyệt đối đến từng chữ số trên ảnh pixel.

**f. Bốn tổ hợp bậc ba**

$$
A=\eta_{30}-3\eta_{12},\qquad
B=3\eta_{21}-\eta_{03},\qquad
C=\eta_{30}+\eta_{12},\qquad
D=\eta_{21}+\eta_{03}.
$$

- **Ký hiệu:** $A,B,C,D$ là tên bốn tổ hợp mômen chuẩn hóa, không phải bốn ảnh hay bốn vùng. Chỉ số 30 nghĩa là số mũ ngang 3, dọc 0; 12 nghĩa là ngang 1, dọc 2; 21 và 03 hiểu tương tự. Số 3 xuất hiện trong tổ hợp bậc ba liên quan quy luật quay.
- **Để làm gì?** Viết bảy đa thức Hu gọn hơn và bộc lộ cấu trúc quay của các thành phần bậc ba.
- **Tại sao?** Bất biến quay không đạt được chỉ bằng giữ từng $\eta$ riêng. Cần kết hợp các thành phần thay đổi cùng nhau khi quay trục.
- **Ví dụ:** tự dựng bộ số $\eta_{30}=0.025$, $\eta_{12}=0.005$, $\eta_{21}=0.0075$, $\eta_{03}=0.0025$, ta có $A=0.01,B=0.02,C=0.03,D=0.01$.

Các ví dụ đại số tiếp theo dùng bốn số này, cùng $\eta_{20}=0.20,\eta_{02}=0.10,\eta_{11}=0.02$. Đây là bộ số để minh họa đa thức, không khẳng định là phép đo của một mặt nạ chim cụ thể.

**g. Bất biến thứ nhất**

$$
\phi_1=\eta_{20}+\eta_{02}.
$$

- **Ký hiệu:** $\phi_1$ là bất biến Hu thứ nhất; $\eta_{20},\eta_{02}$ mô tả độ trải rộng ngang/dọc đã chuẩn hóa; dấu cộng lấy tổng hai phần.
- **Để làm gì?** Đo mức trải rộng tổng thể quanh tâm sau cân diện tích.
- **Tại sao?** Quay làm phân chia độ trải rộng giữa hai trục đổi, nhưng tổng khoảng cách bình phương tới tâm không đổi.
- **Ví dụ:** 0.20 cộng 0.10 cho $\phi_1=0.30$.

**h. Bất biến thứ hai**

$$
\phi_2=(\eta_{20}-\eta_{02})^2+4\eta_{11}^2.
$$

- **Ký hiệu:** hiệu hai mômen đo chênh độ trải hai trục; $\eta_{11}$ là thành phần liên hệ hai trục; số 4 cân thành phần liên hệ trong tổ hợp quay; bình phương làm kết quả không âm.
- **Để làm gì?** Mô tả mức không đẳng hướng của phân bố bậc hai.
- **Tại sao?** Chỉ bình phương hiệu hai trục vẫn đổi khi quay. Thành phần liên hệ bù phần biến đổi đó, giống cách cộng hai thành phần của một độ dài.
- **Ví dụ:** bình phương 0.10 là 0.01; bốn lần bình phương 0.02 là 0.0016; tổng $\phi_2=0.0116$.

**i. Bất biến thứ ba**

$$
\phi_3=A^2+B^2.
$$

- **Ký hiệu:** $\phi_3$ dùng hai tổ hợp bậc ba $A,B$ vừa xác định; bình phương và cộng tạo độ dài bình phương, không âm.
- **Để làm gì?** Giữ độ mạnh của một nhóm bất đối xứng bậc ba.
- **Tại sao?** Khi quay, hai thành phần $A,B$ biến đổi phối hợp; độ dài của cặp được bảo toàn dù từng thành phần đổi.
- **Ví dụ:** $0.01^2+0.02^2=0.0005$.

**j. Bất biến thứ tư**

$$
\phi_4=C^2+D^2.
$$

- **Ký hiệu:** $\phi_4$ dùng cặp tổ hợp bậc ba $C,D$; hai bình phương không âm.
- **Để làm gì?** Giữ độ mạnh của một nhóm mômen bậc ba khác với nhóm $A,B$.
- **Tại sao?** $C,D$ có quy luật quay khác $A,B$; giữ cả hai độ dài cung cấp hai thông tin thay vì lặp cùng đại lượng.
- **Ví dụ:** $0.03^2+0.01^2=0.001$.

**k. Bất biến thứ năm**

$$
\phi_5=AC(C^2-3D^2)+BD(3C^2-D^2).
$$

- **Ký hiệu:** $AC,BD$ là tích; $C^2-3D^2$ và $3C^2-D^2$ là hai tổ hợp bình phương, với hệ số 3 của quan hệ góc bậc ba. $\phi_5$ có thể mang dấu.
- **Để làm gì?** Mô tả quan hệ giữa hai nhóm mômen bậc ba, không chỉ độ mạnh riêng lẻ.
- **Tại sao?** Hai hình có cùng $\phi_3,\phi_4$ vẫn có quan hệ tương đối khác giữa các nhóm. Các tích được chọn để phần thay đổi do quay triệt tiêu.
- **Ví dụ:** $C^2-3D^2=0.0006$, $3C^2-D^2=0.0026$; hai số hạng là 0.00000018 và 0.00000052, nên $\phi_5=0.00000070$.

**l. Bất biến thứ sáu**

$$
\phi_6=(\eta_{20}-\eta_{02})(C^2-D^2)+4\eta_{11}CD.
$$

- **Ký hiệu:** hiệu mômen bậc hai và $\eta_{11}$ được ghép với cặp bậc ba $C,D$; hệ số 4 cân phần liên hệ. $\phi_6$ có thể âm/dương.
- **Để làm gì?** Giữ quan hệ giữa tính định hướng bậc hai và cấu trúc bậc ba.
- **Tại sao?** Các nhóm mômen không độc lập về mặt hình học. Tổ hợp này giữ một quan hệ tương đối mà không giữ góc quay tuyệt đối.
- **Ví dụ:** số hạng đầu là $0.10\times0.0008=0.00008$; số hạng sau là $4\times0.02\times0.03\times0.01=0.000024$; tổng $\phi_6=0.000104$.

**m. Bất biến thứ bảy**

$$
\phi_7=BC(C^2-3D^2)-AD(3C^2-D^2).
$$

- **Ký hiệu:** các đại lượng $A,B,C,D$ giữ nguyên định nghĩa; dấu trừ giữa hai tích làm tổ hợp có tính định hướng dấu. $\phi_7$ là bất biến thứ bảy.
- **Để làm gì?** Giữ thêm quan hệ bậc ba, đặc biệt thông tin có thể đổi dấu khi phản chiếu gương.
- **Tại sao?** Bất biến với quay không đồng nghĩa bất biến với phản chiếu. Sáu Hu đầu không đổi dưới phản chiếu lý tưởng; Hu thứ bảy đổi dấu. Bỏ dấu sẽ bỏ một phần thông tin ấy.
- **Ví dụ:** hai tích lần lượt là 0.00000036 và 0.00000026, nên $\phi_7=0.00000010$.

**n. Vì sao các tổ hợp này bất biến quay?**

Có thể hình dung các cặp thành phần mômen như các mũi tên:

- Cặp $\eta_{20}-\eta_{02}$ và $2\eta_{11}$ đổi theo góc gấp hai góc quay hình. $\phi_2$ là độ dài bình phương của cặp.
- Cặp $A,B$ đổi theo góc gấp ba góc quay; $\phi_3$ giữ độ dài bình phương.
- Cặp $C,D$ đổi theo chính góc quay; $\phi_4$ giữ độ dài bình phương.
- Những tổ hợp chứa hệ số 3 trong $\phi_5,\phi_7$ chuyển thông tin góc của $C,D$ lên cùng bậc với $A,B$, rồi lấy quan hệ tương đối giữa chúng.
- Những tổ hợp bình phương trong $\phi_6$ chuyển thông tin của $C,D$ lên cùng bậc quay với nhóm bậc hai, rồi ghép thành một đại lượng không giữ góc tuyệt đối.

Đó là lý do không thể thay ngẫu nhiên dấu cộng/trừ hoặc hệ số 3, 4 mà vẫn mong giữ tính bất biến. Trên ảnh rời rạc, quay cần lấy mẫu lại, nên khả năng bất biến chỉ xấp xỉ và còn phụ thuộc chất lượng mặt nạ.

**o. Signed-log và ngưỡng rất nhỏ**

$$
\ell_i=
\begin{cases}
-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\
0,&|\phi_i|\le10^{-30}.
\end{cases}
$$

- **Ký hiệu:** $\ell_i$ là giá trị signed-log của Hu thứ $i$. $|\phi_i|$ là độ lớn không âm. Hàm sign trả 1 với số dương, −1 với số âm, 0 với số 0. $\log_{10}$ là logarit cơ số 10: chẳng hạn logarit của một phần nghìn là −3. Ngưỡng $10^{-30}$ là một phần của $10^{30}$, dùng bỏ trường hợp 0 hoặc quá nhỏ. Dấu trừ ngoài cùng đổi chiều của logarit.
- **Để làm gì?** Nén chênh lệch nhiều bậc độ lớn giữa các Hu, đồng thời giữ thông tin dấu theo quy tắc đã chọn.
- **Tại sao?** Một Hu có thể ở mức phần mười, Hu khác ở mức một phần tỷ. Dùng trực tiếp làm so sánh dễ để số lớn chi phối. Không thể lấy logarit của 0; ngưỡng cũng hạn chế khuếch đại nhiễu rất gần 0.
- **Ví dụ:** Hu $10^{-3}$ thành 3; Hu $-10^{-3}$ thành −3; Hu bằng 0 hoặc $10^{-31}$ thành 0.

Với độ lớn Hu dưới 1, signed-log có cùng dấu với Hu. Không khẳng định điều này với mọi số: nếu độ lớn vượt 1 thì dấu của logarit đổi. Ngưỡng cũng tạo chỗ gián đoạn: một giá trị vừa vượt ngưỡng có thể cho độ lớn signed-log gần 30, còn một giá trị ở dưới ngưỡng bị trả 0.

Không có bước cắt mọi giá trị hữu hạn vào khoảng −30 đến 30. Việc thay các trường hợp vô cực bằng ±30 là bảo vệ số học riêng, không phải một phép cắt ngưỡng chung.

**p. Ba tầng biểu diễn và chuẩn hóa cuối**

$$
\Phi=(\phi_1,\ldots,\phi_7)
\longrightarrow
L=(\ell_1,\ldots,\ell_7)
\longrightarrow
Z=(z_1,\ldots,z_7),\qquad
z_i=\frac{\ell_i-\mu_i^{\mathrm{fit}}}{s_i^{\mathrm{fit}}}.
$$

- **Ký hiệu:** $\Phi$ là bảy đa thức Hu gốc, $L$ là bảy giá trị signed-log, $Z$ là bảy giá trị sau StandardScaler. Mũi tên là thứ tự biến đổi. $\mu_i^{\mathrm{fit}},s_i^{\mathrm{fit}}$ là trung bình/độ lệch chuẩn của **signed-log thứ $i$** trên tập xác định tham số; không lấy trực tiếp thống kê của Hu gốc. Chiều phương sai 0 dùng hệ số chia 1.
- **Để làm gì?** Tách ý nghĩa hình học, nén thang và cân thang so sánh.
- **Tại sao?** Signed-log giảm khoảng cách theo bậc độ lớn nhưng không làm bảy chiều có cùng phân bố. Chuẩn hóa tập ảnh giải quyết phần còn lại; hai bước không thay thế nhau.
- **Ví dụ:** Hu gốc 0.001 thành signed-log 3. Nếu trung bình signed-log tập ảnh là 2 và độ lệch chuẩn 0.50 thì giá trị so sánh là 2, không phải 3 hay 0.001.

#### 3.6.4. Kết quả cuối cùng

Bộ Hu luôn có **7 chiều**, nhưng phải phân biệt rõ tầng đang nói tới:

| Tầng | Ý nghĩa | Tính chất |
|---|---|---|
| $\Phi$ | Đa thức từ mômen chuẩn hóa | Bốn Hu đầu không âm trong toán học chính xác; ba Hu sau có thể mang dấu |
| $L$ | Signed-log và quy tắc ngưỡng | Có thể âm, dương hoặc 0; không có tổng cố định |
| $Z$ | Giá trị dùng so sánh sau StandardScaler | Có thể âm/dương; không bị buộc vào 0–1 |

Trong báo cáo, diện tích 9.650 pixel, tổng tọa độ ngang 983.427 và tổng tọa độ dọc 1.155.039 cho trọng tâm xấp xỉ $(101.909534,119.693161)$. Hai mômen chuẩn hóa bậc hai 0.210605300 và 0.117942929 cho Hu thứ nhất 0.328548229. Hu này được đổi thành signed-log khoảng 0.483401, rồi giá trị chuẩn hóa khoảng −1.135887. Ba số không thể dùng lẫn như thể cùng một đại lượng.

#### 3.6.5. Mục đích sử dụng và giới hạn

Hu hữu ích khi muốn mô tả dáng tổng thể ít phụ thuộc vị trí, tỷ lệ đồng đều và hướng quay; bổ sung tính ổn định cho lưới Silhouette nhạy vị trí ô.

Giới hạn: bảy số không xác định duy nhất hình; không giữ màu/vân; nhạy với nhiễu mặt nạ, pixel xa tâm và các chi tiết mảnh vì lũy thừa tọa độ; tư thế thay đổi là biến dạng thật nên không được coi như quay cứng. Bất biến lý tưởng không bảo đảm bằng nhau tuyệt đối sau nội suy. Phản chiếu có thể đổi dấu Hu thứ bảy; signed-log gần 0 có thể biến động mạnh và chịu quy tắc ngưỡng.


---

### 3.7. Bộ 7 — HOG: 2.916 chiều

#### 3.7.1. Ý tưởng trực quan

**Gradient** mô tả cường độ thay đổi theo không gian: sáng tăng nhanh về phía nào, và tăng mạnh đến đâu. Nếu một vùng hoàn toàn đều màu xám, gradient bên trong gần 0. Gần ranh giới sáng–tối, gradient có độ lớn cao hơn.

HOG không ghi lại từng điểm ảnh. Nó chia ảnh thành các ô nhỏ rồi đếm có trọng số các hướng gradient: ô này nhiều chuyển tiếp theo ngang, dọc hay chéo. Các ô lân cận được ghép thành khối để cân độ tương phản tại chỗ.

Hu giữ bảy số hình học toàn cục và bỏ nhiều chi tiết. HOG bổ sung **phân bố hướng cục bộ** trên cả chim, gồm đường viền và biến thiên bên trong lông. Vì vậy, dù được xếp vào nhóm hình dạng, nó còn mang thông tin kết cấu; HOG không chỉ mô tả mặt nạ.

#### 3.7.2. Đầu vào và cấu trúc số chiều

Đầu vào là ảnh màu và mặt nạ 224 × 224. Riêng HOG đổi ảnh cường độ về **160 × 160**, khác kích thước đầu vào chung và khác ảnh 128 của Gabor/Silhouette.

Cấu trúc:

| Thành phần | Cấu hình | Kết quả |
|---|---|---|
| Ảnh cường độ | 160 × 160 | Một lưới tính gradient |
| Cell — ô nhỏ | 16 × 16 pixel | 10 × 10 ô |
| Hướng trong mỗi ô | 9 bin không dấu | Mỗi bin rộng 20° |
| Block — khối | 2 × 2 ô | 36 giá trị trước chuẩn hóa |
| Bước trượt khối | 1 ô | 9 × 9 khối |
| Vector cuối | 81 khối × 36 | 2.916 chiều |

Không phải 100 ô nhân 9 rồi dừng ở 900 chiều: các khối **chồng lấn** khiến một ô xuất hiện trong nhiều ngữ cảnh chuẩn hóa. Mỗi trục có 10 ô nhưng chỉ có 9 vị trí đặt khối rộng 2 ô.

Cell nhỏ hơn giữ chi tiết hơn nhưng nhạy nhiễu và làm tăng kích thước; cell lớn hơn mất vị trí cục bộ. Nhiều bin hướng hơn phân giải góc tốt hơn nhưng nhạy dao động góc; ít hơn gộp các hướng. Khối lớn hơn cân trên vùng rộng hơn nhưng làm thay đổi cấu trúc biểu diễn. Các lựa chọn 160, 16, 2 và 9 cùng quyết định số chiều đang dùng.

**a. Chỉ số trải phẳng đầy đủ**

$$
i=\left(\left((9b_r+b_c)\times2+c_r\right)\times2+c_c\right)\times9+k.
$$

- **Ký hiệu:** $b_r,b_c=0,\ldots,8$ là hàng/cột khối. $c_r,c_c=0,1$ là hàng/cột ô **bên trong khối**, không phải tọa độ toàn bộ lưới ô. $k=0,\ldots,8$ là bin hướng. $i=0,\ldots,2915$ là vị trí vector. Hệ số 9 đầu là số khối mỗi hàng; hai hệ số 2 là hai chiều ô trong khối; hệ số 9 cuối là số bin hướng. Ngoặc xác định thứ tự ghép.
- **Để làm gì?** Trải tổ chức năm chỉ số: khối hàng → khối cột → ô hàng trong khối → ô cột trong khối → hướng.
- **Tại sao?** Cùng ô hình học có thể nhận chuẩn hóa khác nhau khi nằm trong khối khác nhau; cần giữ cả chỉ số khối lẫn chỉ số ô.
- **Ví dụ:** $b_r=1,b_c=2,c_r=0,c_c=1,k=3$ cho vị trí 408. Tất cả chỉ số cao nhất cho vị trí 2915, tức phần tử thứ 2.916 khi đếm từ 1.

Công thức được đặt ngoặc đầy đủ để tránh nhầm thứ tự hoặc thừa dấu ngoặc.

#### 3.7.3. Mổ xẻ từng công thức toán học

**a. Cường độ tiền xử lý: nền 0 → đổi kích thước → căn**

$$
F(p)=M(p)\frac{I_{\mathrm{gray}}(p)}{255},\qquad
J(p)=\sqrt{\left(\mathcal R^{\mathrm{area}}_{160}F\right)(p)}.
$$

- **Ký hiệu:** $I_{\mathrm{gray}}$ là mức xám 0–255 đã giải thích ở GLCM; $M$ bằng 0 hoặc 1. $F$ là ảnh cường độ có nền bằng 0, giá trị 0–1. $\mathcal R^{\mathrm{area}}_{160}$ đổi về 160 × 160 theo diện tích. $J$ là ảnh lấy căn từng pixel **sau** đổi kích thước. $\sqrt{\cdot}$ lấy căn bậc hai không âm.
- **Để làm gì?** Loại màu nền, thống nhất lưới tính và nén chênh cường độ trước gradient.
- **Tại sao?** Nếu không loại nền trước, màu nền cũ có thể ảnh hưởng pixel mới sau nội suy. Lấy căn làm các mức tối tăng tương đối mạnh hơn, giảm một phần ảnh hưởng độ chiếu sáng. Căn và đổi kích thước không hoán đổi tùy ý vì căn là biến đổi phi tuyến.
- **Ví dụ:** hai phần có diện tích bằng nhau nhận cường độ 0 và 1. Đổi kích thước trước cho 0.50 rồi căn khoảng 0.7071. Nếu căn trước rồi lấy trung bình, kết quả chỉ 0.50; hai thứ tự khác nhau.

Nền 0 giúp bỏ màu nền gốc, nhưng đường chuyển từ chim sang nền 0 vẫn tạo gradient. Điều đó phù hợp việc HOG giữ đường viền. Không có bước co mặt nạ để chỉ lấy các gradient nội vùng như cách giảm nhiễu viền của Gabor.

**b. Gradient theo ngang và dọc**

$$
G_x(x,y)=J(x+1,y)-J(x-1,y),\qquad
G_y(x,y)=J(x,y+1)-J(x,y-1).
$$

- **Ký hiệu:** trên ảnh 160 × 160, $x$ là cột, $y$ là hàng. $G_x$ là thay đổi ngang; $G_y$ là thay đổi dọc. Dấu cộng/trừ 1 chọn hai láng giềng hai phía. Các giá trị gradient có thể âm/dương, nằm trong −1 đến 1 vì $J$ ở 0–1.
- **Để làm gì?** Xấp xỉ tốc độ đổi cường độ theo hai trục bằng sai phân trung tâm.
- **Tại sao?** Muốn biết độ mạnh và hướng chuyển tiếp phải xét chênh giữa các vị trí, không chỉ cường độ tại tâm. Biểu thức đang dùng không chia thêm cho 2; tự chèn hệ số ấy sẽ thay giá trị trung gian.
- **Ví dụ:** trái 0.20, phải 0.80 cho $G_x=0.60$; trên 0.70, dưới 0.30 cho $G_y=-0.40$.

Ở cột ngoài cùng, thành phần $G_x$ được đặt 0; ở hàng ngoài cùng, $G_y$ được đặt 0. Thành phần còn lại vẫn có thể khác 0. Không được nói mọi gradient ở toàn bộ biên ảnh đều bị đặt 0.

**c. Độ lớn gradient**

$$
m(x,y)=\sqrt{G_x(x,y)^2+G_y(x,y)^2}.
$$

- **Ký hiệu:** $m$ là độ lớn không âm của vector hai thành phần gradient; các bình phương bỏ dấu; căn trả độ dài Euclidean.
- **Để làm gì?** Đo chuyển tiếp sáng tối mạnh đến đâu mà không phụ thuộc dấu hai thành phần.
- **Tại sao?** Pixel có chuyển tiếp mạnh nên đóng góp nhiều vào histogram hướng. Chỉ đếm mỗi pixel một phiếu sẽ coi biến động rất yếu tương đương cạnh mạnh.
- **Ví dụ:** $G_x=0.30,G_y=0.40$ cho $m=0.50$. Với ví dụ ngang 0.60, dọc −0.40, độ lớn khoảng 0.7211.

**d. Hướng không dấu**

$$
\theta(p)=
\left(\operatorname{atan2}(G_y(p),G_x(p))\frac{180}{\pi}\right)\bmod180.
$$

- **Ký hiệu:** atan2 xác định góc từ cả hai thành phần, có xét phần tư và vẫn xử lý được trường hợp thành phần ngang bằng 0. $\pi$ xấp xỉ 3.14159; $180/\pi$ đổi radian sang độ. $\bmod180$ đưa hướng về từ 0° đến dưới 180°. $\theta$ ở mục HOG là hướng gradient pixel, khác góc chọn khuôn Gabor.
- **Để làm gì?** Gộp các hướng chênh nhau 180° vào cùng một hướng không dấu.
- **Tại sao?** Đổi từ cạnh tối→sáng thành sáng→tối đảo gradient, nhưng hình học đường cạnh vẫn cùng phương. Hướng không dấu giảm phụ thuộc chiều tương phản. Gradient là hướng thay đổi sáng nhất, thường vuông góc với đường cạnh, không phải hướng chạy dọc theo cạnh.
- **Ví dụ:** gradient $(1,0)$ và $(-1,0)$ đều trở thành 0°. Gradient $(0,-1)$ có góc −90°, sau lấy dư thành 90°.

Pixel có độ lớn bằng 0 không đóng góp dù góc được quy ước thế nào. Lấy dư ở đây là quy tắc quay vòng góc không âm, chẳng hạn −10° trở thành 170°.

**e. Histogram trong một cell**

$$
H(c,k)=\frac1{256}\sum_{p\in C_c}m(p)\,
\mathbb{1}[20k\le\theta(p)<20(k+1)],
\qquad k=0,\ldots,8.
$$

- **Ký hiệu:** $c$ đặt tên ô trên lưới 10 × 10; $C_c$ là 256 pixel của ô đó. $H(c,k)$ là lượng đóng góp hướng $k$ trước chuẩn hóa khối. $m(p)$ là trọng số độ lớn; chỉ thị bằng 1 nếu hướng nằm trong khoảng nửa mở đã ghi. 20° là độ rộng bin vì 180° được chia 9; $1/256$ chia theo diện tích cell.
- **Để làm gì?** Tạo chín giá trị hướng cho mỗi ô.
- **Tại sao?** Gom hướng giữ cấu trúc cục bộ và bớt phụ thuộc từng pixel. Hệ thống gán vào bin cứng, không chia phiếu nội suy giữa hai hướng lân cận, cũng không chia một pixel sang các cell lân cận trong bước tích lũy này.
- **Ví dụ:** trong ô, một pixel có độ lớn 0.50, hướng 35°, các pixel khác có độ lớn 0 thì bin 1 nhận $0.50/256=0.001953125$. Góc đúng 40° thuộc bin 2, không thuộc bin 1.

Chia theo 256 không phải chuẩn hóa L1: tổng chín bin bằng trung bình độ lớn gradient trong cell, không bắt buộc bằng 1. Gán cứng cũng làm hai góc rất gần nhưng nằm hai phía ranh giới có thể vào hai bin khác nhau.

**f. Ghép bốn cell thành vector khối**

$$
v_{9(2c_r+c_c)+k}=H\big((b_r+c_r,b_c+c_c),k\big).
$$

- **Ký hiệu:** $v$ có 36 phần tử đánh số 0–35. $b_r,b_c$ chọn góc trên trái của khối trên lưới cell; $c_r,c_c=0,1$ chọn ô tương đối; cặp trong đối số $H$ là tọa độ ô toàn cục. $k$ chọn hướng. Hệ số 2 trải bốn ô theo hàng; 9 là số bin mỗi ô.
- **Để làm gì?** Đặt histogram của bốn ô cạnh nhau để chuẩn hóa chung.
- **Tại sao?** Độ tương phản được đánh giá trong bối cảnh một vùng 2 × 2 cell, thay vì chuẩn hóa từng pixel hoặc cả ảnh bằng một hệ số.
- **Ví dụ:** ô trên trái nằm ở vị trí 0–8 của $v$; ô trên phải ở 9–17; dưới trái ở 18–26; dưới phải ở 27–35.

Các khối trượt một cell. Histogram thô của một ô có thể xuất hiện nhiều lần, nhưng kết quả sau chuẩn hóa khác nhau vì đi kèm các ô hàng xóm khác nhau.

**g. Chuẩn hóa L2 lần thứ nhất**

$$
\|v\|_2^2=\sum_{j=0}^{35}v_j^2,\qquad
u_j=\frac{v_j}{\sqrt{\|v\|_2^2+\varepsilon^2}},
\qquad\varepsilon=10^{-5}.
$$

- **Ký hiệu:** $\|v\|_2$ là độ dài Euclidean của vector; số mũ 2 cho tổng bình phương. $j$ chạy qua 36 vị trí, không phải chỉ số ảnh. $u_j$ là giá trị sau chuẩn hóa lần một. $\varepsilon$ là một phần trăm nghìn; **bình phương** của nó được cộng **bên trong căn**, khác cách cộng hằng ở chuẩn hóa khuôn Gabor.
- **Để làm gì?** Cân độ mạnh tổng thể của 36 giá trị.
- **Tại sao?** Nếu tương phản làm toàn khối mạnh lên gần như cùng hệ số, chia theo độ dài giúp giảm thay đổi đó. Hằng nhỏ tránh chia cho 0; khối toàn 0 vẫn ra 0.
- **Ví dụ:** chỉ hai thành phần đầu của $v$ bằng 3 và 4, còn lại 0, độ dài gần 5; hai giá trị sau chuẩn hóa gần 0.60 và 0.80. Đây là ví dụ đại số chuẩn hóa, không phải mức histogram điển hình.

**h. Cắt ngưỡng ở bước giữa**

$$
t_j=\min(u_j,0.20).
$$

- **Ký hiệu:** $t_j$ là giá trị sau cắt; min lấy nhỏ hơn trong hai số. 0.20 là ngưỡng cố định của bước Hys. Vì histogram không âm, chỉ cần cắt phía trên.
- **Để làm gì?** Giảm sự lấn át của các hướng có đóng góp rất mạnh.
- **Tại sao?** Một vài cạnh mạnh có thể chiếm phần lớn độ dài khối; cắt làm các thành phần yếu hơn có vai trò tương đối lớn hơn.
- **Ví dụ:** các giá trị 0.60 và 0.80 đều trở thành 0.20. Giá trị 0.05 vẫn giữ 0.05.

**i. Chuẩn hóa L2 lần thứ hai**

$$
b_j=\frac{t_j}{\sqrt{\sum_{q=0}^{35}t_q^2+\varepsilon^2}},
\qquad\varepsilon=10^{-5}.
$$

- **Ký hiệu:** $b_j$ là thành phần cuối của khối; $q$ là chỉ số chạy qua 36 giá trị sau cắt, khác $j$ đang tính. Cùng hằng $\varepsilon$ và cách đặt bên trong căn như lần một. Chữ $b$ ở đây là vector khối, khác chỉ số khối $b_r,b_c$.
- **Để làm gì?** Đưa độ dài khối về gần 1 sau khi thao tác cắt đã làm thay đổi nó.
- **Tại sao?** Nếu dừng ở bước cắt, các khối có số thành phần bị cắt khác nhau sẽ mang độ dài khác nhau. Chuẩn hóa lại phục hồi thang khối.
- **Ví dụ:** vector $t$ chỉ có hai số 0.20 và 0.20 thì độ dài gần 0.282843; hai giá trị cuối gần 0.707107. Chúng lớn hơn 0.20, dù bước giữa đã cắt về 0.20.

Nếu khối chỉ có một thành phần dương đáng kể, sau hai lần chuẩn hóa thành phần cuối có thể gần 1. Vì vậy, **0.20 không phải giới hạn trên của HOG cuối**. Với khối rất yếu, hằng ổn định làm độ dài cuối có thể nhỏ hơn 1 đáng kể; khối 0 có độ dài 0.

**j. Đối chiếu ví dụ trong báo cáo**

Một pixel minh họa có cường độ sau căn: trái 0, phải 0.864256203, trên 0.854758620, dưới 0. Vì thế:

- Gradient ngang khoảng 0.864256203.
- Gradient dọc khoảng −0.854758620.
- Độ lớn khoảng 1.215545591.
- Hướng không dấu khoảng 135.316557°.
- Hướng này vào bin 6, khoảng từ 120° đến dưới 140°.

Độ lớn vượt 1 là hợp lý vì nó là độ dài của hai thành phần, không phải cường độ của một pixel. Mỗi thành phần có độ lớn không quá 1, nhưng độ dài hai thành phần có thể lên đến căn bậc hai của 2.

Ở ô minh họa hàng 3, cột 1, bin 6 trước chuẩn hóa khối có giá trị 0.034736507. Đây là tổng đóng góp của nhiều pixel trong ô sau chia diện tích, không phải chỉ độ lớn của pixel vừa nêu.

#### 3.7.4. Kết quả cuối cùng

Vector **2.916 chiều**, được tạo từ 81 khối; mỗi khối 36 giá trị không âm. Các giá trị cuối nằm trong 0–1 theo biểu thức chuẩn hóa và không bị chặn ở 0.20. Mỗi khối có độ dài L2 không quá 1 và thường gần 1 khi có tín hiệu đủ mạnh; toàn vector không được chuẩn hóa L2 chung về 1.

Không có yêu cầu tổng các thành phần bằng 1. Không áp dụng StandardScaler riêng cho HOG trong hệ hiện tại; nó dùng chuẩn hóa L2-Hys tại từng khối. Đây là cơ chế khác chuẩn hóa từng chiều trên nhiều ảnh.

#### 3.7.5. Mục đích sử dụng và giới hạn

HOG giúp phân biệt hình dáng cục bộ, hướng cánh, cạnh mỏ/cổ và cấu trúc đường nét bên trong lông. Nó bổ sung chi tiết vị trí–hướng mà bảy Hu toàn cục bỏ đi.

Giới hạn: không giữ sắc màu; nhạy với quay, phản chiếu và tư thế; chỉ chịu dịch chuyển nhỏ ở mức nhất định chứ không bất biến tịnh tiến; phân bố hướng có thể đổi mạnh quanh ranh giới bin cứng; cell làm mất chi tiết dưới lưới; mask và nền 0 quyết định đường viền được thấy. Căn cường độ và L2-Hys giảm ảnh hưởng chiếu sáng/tương phản, không loại mọi ảnh hưởng ánh sáng.

---

## 3.8. Vị trí của năm bộ trong biểu diễn đầy đủ

### 3.8.1. Các đoạn của từng nhóm

| Nhóm | Bộ | Số chiều | Vị trí trong nhóm, đánh số từ 0 | Xử lý cuối trước so sánh |
|---|---|---:|---|---|
| Màu sắc | Global HSV | 288 | 0–287 | L1 toàn cục |
| Màu sắc | Spatial HSV | 216 | 288–503 | L1 từng vùng đủ pixel |
| Kết cấu | GLCM | 10 | 0–9 | StandardScaler |
| Kết cấu | Gabor | 36 | 10–45 | StandardScaler |
| Hình dạng | Silhouette | 64 | 0–63 | Tỷ lệ chiếm ô |
| Hình dạng | Hu | 7 | 64–70 | Signed-log rồi StandardScaler |
| Hình dạng | HOG | 2.916 | 71–2.986 | L2-Hys từng khối |

Bảng mô tả thứ tự giá trị, không có nghĩa hệ thống tính một khoảng cách Euclidean duy nhất trên mọi chiều. Các bộ giữ ý nghĩa và phép đo tương ứng.

### 3.8.2. Số chiều và những phép chuẩn hóa cần phân biệt

- Nhóm màu có 504 giá trị, nhóm kết cấu có 46, nhóm hình dạng có 2.987; tổng là 3.537.
- Chuẩn hóa L1 của histogram giữ tỷ lệ đóng góp trong một phân bố.
- Chuẩn hóa khuôn Gabor cân các hệ số của bộ lọc, chưa phải chuẩn hóa vector cuối trên tập ảnh.
- Chuẩn hóa mômen Hu theo diện tích phục vụ tính bất biến hình học; signed-log nén thang; StandardScaler cân phân bố giữa ảnh.
- Chuẩn hóa L2-Hys của HOG thực hiện tại từng khối trong một ảnh, không sử dụng trung bình và độ lệch chuẩn của toàn tập.
- StandardScaler chỉ áp dụng cho GLCM, Gabor và Hu trong cách trích xuất hiện tại. Các tham số được xác định trên tập ảnh chuẩn bị và dùng lại nhất quán cho ảnh mới.

Một vector có giá trị âm không tự nó là lỗi: với các thành phần đã StandardScaler, âm thường có nghĩa thấp hơn mức trung bình của tập xác định tham số. Ngược lại, histogram màu, tỷ lệ Silhouette và HOG cuối được định nghĩa không âm.

### 3.8.3. Cách đọc các ví dụ

Các ví dụ nhỏ dùng ít pixel, ít ô hoặc một vector ngắn nhằm làm rõ đại số. Chúng không đổi cấu hình thật: GLCM vẫn có 32 mức, Gabor vẫn có 18 khuôn, Silhouette vẫn có 64 ô, Hu vẫn có 7 giá trị và HOG vẫn có 81 khối. Các số liệu ghi “trong báo cáo” là minh họa đã có, không phải kết quả đánh giá độ chính xác nhận dạng loài và không phải cam kết về miền giá trị của mọi ảnh.



