# PHẦN 3. GIẢI THÍCH TƯỜNG TẬN CÁC BỘ ĐẶC TRƯNG

## Nhóm 1 — Đặc trưng màu sắc: 504 chiều

Hai bộ màu sắc cùng mô tả màu lông chim, nhưng giữ những thông tin khác nhau:

- **Global HSV Histogram — 288 chiều:** mô tả phân bố màu trên toàn bộ vùng chim.
- **Spatial HSV Histogram — 216 chiều:** mô tả phân bố màu trong ba dải trái, giữa và phải của khung bao chim.

Mỗi “chiều” là một con số có vị trí và ý nghĩa cố định trong vector. Vì vậy, vector màu 504 chiều là một danh sách gồm 504 con số, được sắp theo thứ tự: 288 số toàn cục, 72 số vùng trái, 72 số vùng giữa và 72 số vùng phải.

Các giá trị và ví dụ dưới đây bám theo cách trích xuất đang được sử dụng. Ví dụ tự dựng được ghi rõ để phân biệt với số liệu minh họa trong báo cáo.

---

## 3.1. Bộ 1 — Global HSV Histogram: 288 chiều

### 3.1.1. Ý tưởng trực quan

Hãy tưởng tượng ta có một bức ảnh chim và một bảng gồm nhiều ngăn màu. Với mỗi điểm ảnh thuộc con chim, ta xác định màu của điểm đó rồi cộng một lượng đóng góp vào ngăn tương ứng.

Sau khi xử lý toàn bộ vùng chim, bảng này cho biết:

- Những nhóm màu nào xuất hiện nhiều.
- Những nhóm màu nào xuất hiện ít.
- Các màu đó có độ đậm màu và độ sáng như thế nào.

Bảng phân bố này được gọi là **histogram**, hay biểu đồ phân bố.

Ví dụ, một con chim có nhiều lông đỏ, một ít lông đen và một ít lông trắng sẽ tạo ra phân bố khác với một con chim có phần lớn lông xanh.

Tuy nhiên, bộ đặc trưng này **không ghi nhớ vị trí của từng màu**. Nếu hai ảnh có cùng lượng đỏ và đen nhưng một ảnh đỏ ở đầu, ảnh còn lại đỏ ở đuôi, histogram toàn cục có thể rất giống nhau.

Đây là bộ đầu tiên trong bảy bộ, nên vai trò của nó là tạo mô tả màu tổng thể. Thông tin vị trí màu sẽ được bổ sung ở bộ thứ hai.

### 3.1.2. Đầu vào và cấu trúc số chiều

#### a. Điểm ảnh và mặt nạ

Ảnh đầu vào đã được tiền xử lý về kích thước **224 × 224 điểm ảnh**.

Một **điểm ảnh**, thường gọi là pixel, là một phần tử nhỏ trên lưới ảnh. Mỗi pixel có một vị trí và các giá trị mô tả màu tại vị trí đó.

Ta dùng ký hiệu $p$ để chỉ một pixel. Khi cần nói rõ tọa độ, viết $p=(x,y)$:

- $x$ là số thứ tự cột, tăng từ trái sang phải.
- $y$ là số thứ tự hàng, tăng từ trên xuống dưới.
- Với ảnh 224 × 224, cả hai tọa độ được đánh số từ 0 đến 223.

Đi kèm ảnh màu là **mặt nạ nhị phân**, cũng có kích thước 224 × 224. “Nhị phân” nghĩa là chỉ có hai trạng thái:

- Giá trị 1: pixel được xác định là thuộc chim.
- Giá trị 0: pixel thuộc nền hoặc vùng không được giữ lại.

Ký hiệu $M(p)$ biểu thị giá trị mặt nạ tại pixel $p$.

Mặt nạ không phải là độ sáng và cũng không phải màu của pixel. Một pixel lông đen vẫn có mặt nạ bằng 1 nếu nó thuộc con chim.

**Ví dụ:** pixel lông đen có màu rất tối và $M(p)=1$, nên vẫn được tính. Pixel nền màu xanh có $M(p)=0$, nên bị loại dù màu của nó rất nổi bật.

#### b. Không gian màu HSV

Mỗi pixel được biểu diễn bằng ba đại lượng:

| Đại lượng | Ý nghĩa | Miền giá trị đang dùng |
|---|---|---|
| $H$, Hue | Sắc màu: đỏ, vàng, xanh… | Số nguyên từ 0 đến 179 |
| $S$, Saturation | Độ bão hòa: màu nhạt gần xám hay màu rõ, đậm | Số nguyên từ 0 đến 255 |
| $V$, Value | Độ sáng theo thành phần lớn nhất của ba kênh màu | Số nguyên từ 0 đến 255 |

Một số điểm cần phân biệt:

- **Hue** trả lời câu hỏi “đây là sắc màu gì?”.
- **Saturation** trả lời câu hỏi “sắc màu đó rõ đến mức nào?”.
- **Value** trả lời câu hỏi “giá trị sáng của màu này cao hay thấp?”.

Chẳng hạn, đỏ nhạt và đỏ đậm có thể gần nhau về Hue nhưng khác Saturation hoặc Value.

Hue có tính **tuần hoàn**: sau khi đi hết vòng màu, ta quay về gần màu ban đầu. Theo thang đang dùng, sắc đỏ có thể xuất hiện gần cả đầu 0 lẫn cuối 179.

Với pixel xám, trắng hoặc đen, Saturation thấp. Khi đó, Hue không còn là một chỉ dẫn đáng tin cậy về sắc màu. Đó là lý do cần trọng số bão hòa ở bước sau.

#### c. Vì sao có 288 chiều?

Ba trục màu được chia như sau:

| Trục | Số khoảng chia | Chỉ số khoảng |
|---|---:|---|
| Hue | 18 | $h=0,\ldots,17$ |
| Saturation | 4 | $s=0,\ldots,3$ |
| Value | 4 | $v=0,\ldots,3$ |

Mỗi khoảng chia gọi là một **bin**.

Một bin ba chiều được xác định bởi bộ ba chỉ số $(h,s,v)$. Ví dụ, nó có thể đại diện cho “một khoảng sắc đỏ, bão hòa cao, độ sáng cao”.

Có 18 lựa chọn Hue; với mỗi lựa chọn Hue lại có 4 lựa chọn Saturation; với mỗi cặp đó lại có 4 lựa chọn Value. Do đó có tổng cộng **288 tổ hợp**.

Đây là histogram **kết hợp ba thành phần màu**. Nó giữ được thông tin “sắc màu này đi cùng mức bão hòa và độ sáng nào”, thay vì chỉ thống kê riêng ba trục.

Việc chọn số bin là một sự đánh đổi:

- Chia ít bin hơn làm vector ngắn và bớt nhạy với biến động nhỏ, nhưng có thể gộp những màu cần phân biệt.
- Chia nhiều bin hơn giữ được khác biệt màu nhỏ hơn, nhưng làm histogram thưa và nhạy hơn với ánh sáng, nén ảnh hoặc sai lệch màu.
- Cấu hình 18 × 4 × 4 là lựa chọn cụ thể của hệ thống; không có cơ sở để khẳng định đây là số bin tối ưu cho mọi bộ ảnh chim.

#### d. Chuyển giá trị màu thành chỉ số bin

$$
h=\left\lfloor\frac{18H(p)}{180}\right\rfloor,\qquad
s=\left\lfloor\frac{4S(p)}{256}\right\rfloor,\qquad
v=\left\lfloor\frac{4V(p)}{256}\right\rfloor.
$$

- **Giải thích ký hiệu:** $H(p),S(p),V(p)$ là ba giá trị màu tại pixel $p$. Các số 18, 4, 4 là số bin trên ba trục. Các mẫu số 180, 256, 256 là độ dài các khoảng lượng tử hóa: Hue dùng khoảng từ 0 đến dưới 180; hai thành phần còn lại dùng khoảng từ 0 đến dưới 256. Ký hiệu $\lfloor\cdot\rfloor$ là **lấy phần nguyên xuống**, tức lấy số nguyên lớn nhất không vượt quá số bên trong. $h,s,v$ là chỉ số bin, không phải giá trị màu ban đầu.
- **Để làm gì?** Đưa từng giá trị màu về số thứ tự của khoảng mà nó thuộc vào.
- **Tại sao phải làm thế?** Histogram cần gom nhiều giá trị màu gần nhau vào cùng một ngăn. Mẫu số 256 giúp phân chia đủ 256 giá trị nguyên từ 0 đến 255; không được thay bằng 255 một cách tùy ý vì sẽ làm sai cách đặt ranh giới.
- **Ví dụ:** với $H(p)=25,\ S(p)=128,\ V(p)=200$, ta có $h=2,\ s=2,\ v=3$. Pixel thuộc bin $(2,2,3)$.

Cụ thể:

- Mỗi bin Hue rộng 10 đơn vị: bin 0 chứa 0–9, bin 1 chứa 10–19…
- Các bin Saturation lần lượt chứa 0–63, 64–127, 128–191 và 192–255.
- Các bin Value có cùng cách chia như Saturation.

#### e. Trải histogram thành vector một chiều

Histogram ban đầu được tổ chức theo ba chỉ số. Để ghi thành một danh sách, ta dùng:

$$
i=16h+4s+v.
$$

- **Giải thích ký hiệu:** $i$ là vị trí trong vector, từ 0 đến 287. $h$ từ 0 đến 17; $s,v$ từ 0 đến 3. Hệ số 16 xuất hiện vì mỗi mức Hue chứa 4 × 4 tổ hợp Saturation–Value. Hệ số 4 xuất hiện vì mỗi mức Saturation chứa 4 mức Value. Dấu cộng ghép ba phần vị trí lại.
- **Để làm gì?** Gán một vị trí duy nhất cho mỗi bin $(h,s,v)$.
- **Tại sao phải làm thế?** Hai ảnh phải dùng cùng thứ tự để khi so sánh, thành phần ở vị trí $i$ luôn nói về cùng một nhóm màu. Trong thứ tự này, $v$ thay đổi nhanh nhất, sau đó đến $s$, cuối cùng là $h$.
- **Ví dụ:** bin $(2,2,3)$ có vị trí $i=16\times2+4\times2+3=43$. Bin cuối $(17,3,3)$ có vị trí 287, tức là con số thứ 288 nếu đếm thông thường từ 1.

### 3.1.3. Mổ xẻ từng công thức toán học

#### a. Tính trọng số bão hòa cho mỗi pixel

$$
w(p)=a+(1-a)\frac{S(p)}{255},
\qquad a=0.10.
$$

- **Giải thích ký hiệu và đại lượng:** $p$ là pixel đang xét. $S(p)$ là độ bão hòa của nó, từ 0 đến 255. Số 255 là giá trị bão hòa lớn nhất, nên phép chia đưa độ bão hòa về khoảng 0–1. $a=0.10$ là trọng số sàn. $1-a=0.90$ là phần trọng số còn lại được điều chỉnh theo bão hòa. $w(p)$ là lượng đóng góp của pixel vào histogram, nằm trong khoảng 0.10–1. Dấu ngoặc trong $1-a$ yêu cầu thực hiện phép trừ trước khi nhân.
- **Để làm gì?** Chuyển mỗi pixel thành một lượng đóng góp phụ thuộc độ rõ của sắc màu. Pixel bão hòa cao đóng góp mạnh hơn pixel gần xám.
- **Tại sao phải làm thế?** Hue của pixel gần xám có độ tin cậy thấp. Nếu mọi pixel có trọng số bằng nhau, một vùng lớn ít bão hòa có thể chi phối thống kê Hue. Tuy vậy, bỏ hẳn các pixel đó cũng làm mất thông tin về lông trắng, xám và đen. Trọng số sàn 0.10 giữ lại thông tin ấy với mức đóng góp nhỏ hơn.
- **Ví dụ:** khi $S(p)=0$, trọng số bằng 0.10. Khi $S(p)=255$, trọng số bằng 1. Khi $S(p)=85$, phép chia cho 255 cho kết quả một phần ba, nên trọng số bằng $0.10+0.90/3=0.40$.

Điểm cần hiểu: trọng số này phụ thuộc **Saturation**, không phải trực tiếp phụ thuộc độ sáng. Một pixel tối vẫn có thể có độ bão hòa cao.

Cũng cần phân biệt hai tình huống:

- Trong một ảnh có cả vùng màu rõ và vùng gần xám, trọng số làm giảm đóng góp tương đối của vùng gần xám.
- Nếu mọi pixel đều có cùng độ bão hòa, chúng cùng nhận một trọng số. Bước chuẩn hóa sau đó sẽ triệt tiêu hệ số chung này.

Ví dụ, nếu toàn bộ lông đều có Saturation bằng 0, mọi pixel đều được nhân 0.10. Sau chuẩn hóa, tổng histogram vẫn bằng 1; không phải chỉ bằng 0.10.

#### b. Gom đóng góp vào các bin màu

$$
C_{h,s,v}
=
\sum_{p\in\Omega}
M(p)\,w(p)\,
\mathbb{1}\!\left[\operatorname{HSV}(p)\in B(h,s,v)\right].
$$

- **Giải thích ký hiệu và đại lượng:** $\Omega$ là tập tất cả vị trí pixel trên ảnh 224 × 224. Dấu $\sum$ yêu cầu cộng các số hạng lại. Điều kiện $p\in\Omega$ nghĩa là lần lượt xét mọi pixel trong ảnh; dấu $\in$ đọc là “thuộc”. $M(p)$ bằng 0 hoặc 1 để loại nền hoặc giữ chim. $w(p)$ là trọng số vừa tính. $\operatorname{HSV}(p)$ là bộ ba màu tại pixel. $B(h,s,v)$ là khoảng màu ba chiều của bin đang xét. $\mathbb{1}[\cdot]$ là **hàm chỉ thị**: bằng 1 nếu điều kiện trong ngoặc vuông đúng, bằng 0 nếu sai. $C_{h,s,v}$ là tổng đóng góp chưa chuẩn hóa của bin, luôn không âm. Các đại lượng viết liền nhau được nhân với nhau.
- **Để làm gì?** Tạo một bảng đếm có trọng số, trong đó mỗi pixel thuộc chim cộng vào đúng bin màu của nó.
- **Tại sao phải làm thế?** Ba thành phần trong mỗi số hạng đảm nhiệm ba việc khác nhau: mặt nạ quyết định có giữ pixel hay không; hàm chỉ thị quyết định pixel thuộc bin nào; trọng số quyết định cộng bao nhiêu. Thiếu mặt nạ sẽ đưa màu nền vào mô tả chim. Thiếu điều kiện bin sẽ không còn phân biệt nhóm màu.
- **Ví dụ:** có ba pixel lông thuộc cùng một bin, với Saturation lần lượt 0, 85 và 255. Chúng đóng góp 0.10, 0.40 và 1, nên bin nhận tổng 1.50. Một pixel nền dù có màu đúng bin và trọng số 1 vẫn đóng góp 0 vì mặt nạ của nó bằng 0.

Như vậy, $C_{h,s,v}$ **không nhất thiết là số nguyên** và cũng không phải số pixel thuần túy.

Trong ví dụ vừa rồi, có 3 pixel nhưng tổng đóng góp là 1.50. Sự khác nhau này rất quan trọng khi diễn giải kết quả cuối.

#### c. Làm trơn tuần hoàn theo Hue

$$
\widetilde C_{h,s,v}
=
bC_{h,s,v}
+
\frac{1-b}{2}
\left(
C_{(h-1)\bmod18,s,v}
+
C_{(h+1)\bmod18,s,v}
\right),
\qquad b=0.50.
$$

- **Giải thích ký hiệu và đại lượng:** $C$ là histogram trước làm trơn; dấu ngã phía trên trong $\widetilde C$ đánh dấu histogram sau làm trơn. $h,s,v$ vẫn là chỉ số bin. $b=0.50$ là hệ số lấy từ bin hiện tại. Hệ số $(1-b)/2=0.25$ là phần lấy từ mỗi bin Hue bên cạnh. $h-1$ và $h+1$ chỉ hai bin Hue liền kề. Phép $\bmod18$, đọc là “lấy dư theo 18”, đưa chỉ số quay vòng vào tập 0–17; chẳng hạn $(-1)\bmod18=17$, còn $18\bmod18=0$. Hai chỉ số $s,v$ được giữ nguyên.
- **Để làm gì?** Tính lại mỗi bin bằng 50% giá trị của chính nó, cộng 25% từ mỗi hàng xóm theo vòng Hue.
- **Tại sao phải làm thế?** Hai màu gần nhau có thể nằm ở hai phía của ranh giới bin. Làm trơn giúp giảm thay đổi đột ngột do sai lệch Hue nhỏ. Đặc biệt, Hue ở gần 0 và gần 179 đều có thể là sắc đỏ, nên hai đầu phải được nối vòng. Nếu xem Hue như một đoạn thẳng thông thường, hai nhóm đỏ gần nhau này bị đặt xa nhau một cách giả tạo.
- **Ví dụ:** giả sử tại một cặp Saturation–Value cố định, chỉ bin Hue 0 có giá trị 100, các bin Hue còn lại đều bằng 0. Sau làm trơn, bin 0 có giá trị 50; bin 1 có giá trị 25; bin 17 có giá trị 25. Tổng vẫn là 100.

Ở đây chỉ có **trục Hue** được làm trơn. Không có phép chuyển đóng góp giữa hai mức Saturation hoặc giữa hai mức Value.

Làm trơn cũng không làm phát sinh thêm chiều: histogram trước và sau đều có 288 bin.

Ba hệ số 0.50, 0.25 và 0.25 cộng lại bằng 1. Đồng thời, mọi bin đều có đủ hai hàng xóm nhờ nối vòng. Vì thế, trong số học lý tưởng, phép làm trơn bảo toàn tổng đóng góp.

Đổi lại, nó cũng làm giảm độ sắc của phân bố Hue. Đây là sự đánh đổi giữa khả năng phân biệt màu rất gần nhau và độ ổn định trước dao động nhỏ.

#### d. Chuẩn hóa L1

$$
f_{h,s,v}
=
\frac{\widetilde C_{h,s,v}}
{\displaystyle
\sum_{\alpha=0}^{17}
\sum_{\beta=0}^{3}
\sum_{\gamma=0}^{3}
\widetilde C_{\alpha,\beta,\gamma}}.
$$

- **Giải thích ký hiệu và đại lượng:** $f_{h,s,v}$ là giá trị cuối của bin. Tử số là đóng góp sau làm trơn tại bin đang xét. Mẫu số là tổng đóng góp sau làm trơn trên toàn bộ 288 bin. $\alpha,\beta,\gamma$ là các chỉ số chạy qua lần lượt 18 mức Hue, 4 mức Saturation và 4 mức Value. Chúng có cùng vai trò với bộ chỉ số chạy $a,b,c$ thường dùng trong dấu tổng; ở đây dùng chữ Hy Lạp để tránh nhầm với hệ số sàn $a$ và hệ số làm trơn $b$. Ba dấu tổng lồng nhau nghĩa là cộng đủ mọi tổ hợp của ba chỉ số.
- **Để làm gì?** Đổi mỗi tổng đóng góp thành một tỷ lệ so với tổng đóng góp của toàn vùng chim.
- **Tại sao phải làm thế?** Nếu không chuẩn hóa, ảnh có nhiều pixel chim hơn thường có tổng histogram lớn hơn. Khi chia cho tổng, ta chủ yếu so sánh cơ cấu màu tương đối thay vì quy mô vùng chim. Vì các bin không âm, chuẩn hóa L1 ở đây chính là chia cho tổng các giá trị.
- **Ví dụ:** ba pixel có trọng số 0.10, 0.40 và 1 ở ba nhóm màu cách xa nhau, nên tổng trọng số là 1.50. Với pixel trọng số 1, sau làm trơn đóng góp của nó được chia thành 0.50 ở bin chính và 0.25 ở mỗi bin Hue lân cận. Sau chuẩn hóa, ba phần tương ứng xấp xỉ 0.3333, 0.1667 và 0.1667.

Trong ví dụ này, pixel trọng số 1 chiếm khoảng 66.67% tổng khối lượng histogram, dù nó chỉ là một trong ba pixel.

Vì vậy, cách đọc đúng là:

> Giá trị histogram là tỷ lệ đóng góp màu có trọng số sau làm trơn, không nhất thiết là tỷ lệ số pixel có màu đó.

Mặt nạ toàn cục phải chứa ít nhất một pixel. Do mỗi pixel được giữ có trọng số tối thiểu 0.10, tổng trọng số khi đó dương và phép chia có nghĩa. Mặt nạ rỗng không được coi là một mô tả màu hợp lệ.

Phép chuẩn hóa màu này không cần cộng hằng số $10^{-8}$ vào mẫu số: điều kiện tổng dương được xét trước khi chia.

#### e. Đối chiếu một ví dụ trong báo cáo

Một pixel minh họa có:

- Hue bằng 179.
- Saturation bằng 200.
- Value bằng 199.
- Mặt nạ bằng 1.

Pixel thuộc bin $(17,3,3)$, tương ứng vị trí 287.

Trọng số của nó xấp xỉ **0.805882**.

Sau khi cộng toàn bộ pixel của vùng chim, bin này có giá trị trước làm trơn khoảng **298.538818**. Sau khi nhận thêm đóng góp từ các bin Hue lân cận và giữ lại một phần giá trị của mình, nó có giá trị khoảng **329.987640**. Sau chuẩn hóa, giá trị cuối khoảng **0.051630**.

Ba con số đó mô tả ba giai đoạn khác nhau:

| Giai đoạn | Giá trị minh họa | Ý nghĩa |
|---|---:|---|
| Trước làm trơn | 298.538818 | Tổng trọng số pixel được gom trực tiếp vào bin |
| Sau làm trơn | 329.987640 | Khối lượng của bin sau phối hợp với hai bin Hue lân cận |
| Sau chuẩn hóa | 0.051630 | Tỷ lệ của bin trong tổng khối lượng histogram |

Giá trị sau làm trơn có thể lớn hơn trước làm trơn vì bin nhận đóng góp từ hàng xóm. Không được hiểu giá trị 0.051630 là kết quả riêng của một pixel vừa nêu.

### 3.1.4. Kết quả cuối cùng

Bộ Global HSV trả về **288 số**, theo thứ tự đã xác định bởi chỉ số trải phẳng.

Các tính chất chính:

- Mọi giá trị đều không âm.
- Mỗi giá trị nằm trong khoảng 0–1.
- Tổng 288 giá trị bằng 1 về mặt toán học; khi biểu diễn số có thể có sai số làm tròn rất nhỏ.
- Các giá trị không mang đơn vị vật lý.
- Vector mô tả một phân bố có trọng số đã được làm trơn.

Trong thiết kế hiện tại, bộ này **không đi qua StandardScaler**, tức không chuẩn hóa từng chiều bằng cách trừ trung bình và chia độ lệch chuẩn trên tập ảnh.

Lý do là các giá trị đã mang ý nghĩa tỷ lệ và được dùng với phép đo dành cho histogram không âm. Nếu trừ trung bình từng chiều, một số thành phần có thể trở thành âm; đồng thời, tổng bằng 1 và ý nghĩa phân bố ban đầu cũng không còn được giữ.

Điều đó không có nghĩa mọi bài toán histogram đều cấm chuẩn hóa theo cách khác. Nó có nghĩa hai bộ màu của hệ thống này được thiết kế để giữ nguyên cấu trúc phân bố sau chuẩn hóa L1.

### 3.1.5. Mục đích sử dụng và giới hạn

Bộ này có ích khi cần tìm ảnh chim có **cơ cấu màu tổng thể tương tự**, chẳng hạn:

- Hai con chim cùng có phần lớn lông đỏ và một phần lông đen.
- Hai ảnh có số pixel chim khác nhau nhưng tỷ lệ các nhóm màu gần nhau.
- Hai ảnh có Hue hơi dao động, đặc biệt quanh ranh giới hai đầu của sắc đỏ.

Những giới hạn chính:

- **Không giữ vị trí màu:** không biết màu đỏ nằm ở đầu, thân hay đuôi.
- **Không giữ hình dạng:** hai đối tượng có phân bố màu gần nhau vẫn có thể có hình dáng khác hẳn.
- **Không mô tả cách sắp xếp vân lông:** các sọc và đốm khác nhau có thể tạo histogram gần giống.
- **Vẫn bị ảnh hưởng bởi ánh sáng:** thay đổi chiếu sáng hoặc cân bằng màu có thể làm pixel chuyển bin.
- **Phụ thuộc mặt nạ:** nền bị giữ nhầm sẽ đưa màu nền vào histogram; lông bị loại nhầm sẽ mất đóng góp.
- **Giảm ảnh hưởng màu ít bão hòa:** hữu ích cho độ tin cậy Hue, nhưng cũng có thể làm những vùng lông trắng, xám, đen đóng góp yếu hơn so với vùng màu rõ trong cùng ảnh.

---

## 3.2. Bộ 2 — Spatial HSV Histogram: 216 chiều

### 3.2.1. Ý tưởng trực quan

Bộ thứ nhất trả lời: “Toàn bộ vùng chim có những màu gì và đóng góp tương đối ra sao?”.

Bộ thứ hai bổ sung câu hỏi: “Các màu đó phân bố về phía trái, giữa hay phải của con chim trong ảnh?”.

Ví dụ, hai con chim có cùng lượng đỏ và đen:

- Con thứ nhất có phần đỏ chủ yếu ở bên trái ảnh.
- Con thứ hai có phần đỏ chủ yếu ở bên phải ảnh.

Histogram toàn cục có thể không phân biệt được chúng. Khi thống kê riêng theo vùng, hai vector có thể khác nhau rõ hơn.

Tuy nhiên, ba vùng này là **các dải hình học trên ảnh**. Chúng không tự nhận biết đầu, thân hoặc đuôi.

Nếu chim quay đầu sang phải, phần đầu có thể nằm ở dải phải. Nếu chim quay sang trái, phần đầu có thể chuyển sang dải trái. Với chim đang bay hoặc có tư thế khác, quan hệ giữa vùng và bộ phận cơ thể càng thay đổi.

### 3.2.2. Đầu vào và cấu trúc số chiều

#### a. Ảnh và mặt nạ

Đầu vào vẫn là ảnh màu 224 × 224 và mặt nạ cùng kích thước.

Các giá trị HSV có cùng ý nghĩa và miền giá trị như bộ thứ nhất:

- Hue: 0–179.
- Saturation: 0–255.
- Value: 0–255.

Khác biệt nằm ở phạm vi thống kê: thay vì gom toàn bộ vùng chim thành một histogram, ta tạo ba histogram riêng.

#### b. Khung bao là gì?

**Khung bao** là hình chữ nhật nhỏ nhất, có cạnh song song với cạnh ảnh, chứa toàn bộ pixel được mặt nạ giữ lại.

Nó được xác định bằng:

- Cạnh trái đi qua cột ngoài cùng bên trái có pixel chim.
- Cạnh phải nằm ngay sau cột ngoài cùng bên phải có pixel chim.
- Cạnh trên đi qua hàng trên cùng có pixel chim.
- Cạnh dưới nằm ngay sau hàng dưới cùng có pixel chim.

Quy ước “ngay sau” cho phép mô tả bằng khoảng **bao gồm đầu trái nhưng không bao gồm đầu phải**.

Ví dụ, nếu pixel chim xuất hiện ở các cột từ 10 đến 19, giới hạn ngang của khung bao là từ 10 đến dưới 20. Có đúng 10 cột.

Ba vùng được chia theo **chiều rộng khung bao**, không phải chia đều toàn bộ ảnh 224 × 224. Điều này giúp giảm ảnh hưởng của khoảng đệm nền nằm ngoài vùng chứa chim.

#### c. Ba dải đứng và cách đặt ranh giới

$$
t_j
=
\left\lfloor
x_{\min}
+
\frac{j}{3}(x_{\max}-x_{\min})
\right\rfloor,
\qquad j\in\{0,1,2,3\}.
$$

- **Giải thích ký hiệu và đại lượng:** $x_{\min}$ là biên trái của khung bao, từ 0 đến 223. $x_{\max}$ là biên phải không được lấy vào vùng, có thể bằng 224. Hiệu $x_{\max}-x_{\min}$ là chiều rộng khung bao tính bằng số cột. $j$ là chỉ số của bốn ranh giới. $t_j$ là tọa độ nguyên của ranh giới thứ $j$. Số 3 là số vùng cần chia. Ký hiệu $\lfloor\cdot\rfloor$ lấy phần nguyên xuống.
- **Để làm gì?** Tạo bốn ranh giới để chia chiều rộng khung bao thành ba dải liên tiếp.
- **Tại sao phải làm thế?** Pixel nằm trên các cột nguyên, nên ranh giới cũng phải quy về tọa độ nguyên. Nếu chiều rộng không chia hết cho 3, các vùng có thể lệch nhau một cột. Cách đặt biên này giữ các vùng liền nhau và bao phủ đủ khung bao.
- **Ví dụ:** với biên trái bằng 10 và biên phải bằng 20, bốn ranh giới là 10, 13, 16, 20. Ba vùng chứa lần lượt các cột 10–12, 13–15 và 16–19, có chiều rộng 3, 3 và 4 cột.

Chỉ số vùng được ký hiệu $r$:

- $r=0$: vùng trái.
- $r=1$: vùng giữa.
- $r=2$: vùng phải.

Mỗi vùng trải theo chiều cao khung bao. Đây là ba **dải đứng đặt cạnh nhau theo chiều ngang**, không phải ba dải trên–giữa–dưới.

#### d. Vì sao mỗi vùng có 72 chiều?

Mỗi vùng dùng cách chia màu thô hơn bộ toàn cục:

| Trục | Số bin mỗi vùng | Chỉ số |
|---|---:|---|
| Hue | 12 | $h=0,\ldots,11$ |
| Saturation | 3 | $s=0,\ldots,2$ |
| Value | 2 | $v=0,1$ |

Mỗi vùng có 12 × 3 × 2, tức **72 bin**. Ba vùng tạo thành **216 chiều**.

Việc giảm số bin có lý do: mỗi vùng chỉ chứa một phần pixel chim. Nếu vẫn chia quá mịn, số đóng góp trong nhiều bin sẽ rất ít, khiến phân bố nhạy hơn với nhiễu hoặc dịch chuyển nhỏ.

Dùng số bin thô hơn giúp tăng độ ổn định, nhưng phải chấp nhận mất một phần khả năng phân biệt màu gần nhau.

Tương tự, tăng số vùng có thể giữ vị trí chi tiết hơn nhưng làm mỗi vùng có ít dữ liệu và nhạy hơn với tư thế. Ba vùng là mức phân chia hình học đang dùng, không phải kết quả xác định ba bộ phận của chim.

#### e. Xác định bin màu trong từng vùng

$$
h=\left\lfloor\frac{12H(p)}{180}\right\rfloor,\qquad
s=\left\lfloor\frac{3S(p)}{256}\right\rfloor,\qquad
v=\left\lfloor\frac{2V(p)}{256}\right\rfloor.
$$

- **Giải thích ký hiệu và đại lượng:** $p$ là pixel. $H(p),S(p),V(p)$ là màu tại pixel đó. Các số 12, 3, 2 là số bin đang dùng theo từng trục. Mẫu số 180 và 256 là độ dài khoảng chia màu. $h,s,v$ là chỉ số bin tương ứng. Phép lấy phần nguyên xuống đưa kết quả về chỉ số nguyên.
- **Để làm gì?** Gán màu của pixel vào một trong 72 bin của vùng chứa pixel đó.
- **Tại sao phải làm thế?** Ba vùng phải dùng chung một hệ chia màu để có thể so sánh các vùng tương ứng giữa hai ảnh. Cách chia này cũng giữ riêng mối liên hệ giữa sắc màu, độ bão hòa và độ sáng.
- **Ví dụ:** với $H(p)=25,\ S(p)=128,\ V(p)=200$, chỉ số bin là $(1,1,1)$. Pixel có cùng màu như ví dụ ở bộ toàn cục nhưng chỉ số bin khác, vì số khoảng chia đã thay đổi.

Các khoảng cụ thể:

- Hue: mỗi bin rộng 15 đơn vị.
- Saturation: bin 0 chứa 0–85; bin 1 chứa 86–170; bin 2 chứa 171–255.
- Value: bin 0 chứa 0–127; bin 1 chứa 128–255.

#### f. Trải ba histogram vùng thành vector

$$
i=72r+6h+2s+v.
$$

- **Giải thích ký hiệu và đại lượng:** $i$ là vị trí trong riêng vector Spatial, từ 0 đến 215. $r$ là chỉ số vùng, từ 0 đến 2. $h$ từ 0 đến 11; $s$ từ 0 đến 2; $v$ từ 0 đến 1. Hệ số 72 là số thành phần của một vùng. Hệ số 6 là số tổ hợp Saturation–Value cho mỗi Hue. Hệ số 2 là số mức Value cho mỗi Saturation.
- **Để làm gì?** Gán vị trí duy nhất cho từng tổ hợp vùng và bin màu.
- **Tại sao phải làm thế?** Chỉ số phải giữ được cả “màu nào” lẫn “ở vùng nào”. Thứ tự là vùng trái trước, rồi vùng giữa, cuối cùng vùng phải; bên trong mỗi vùng, Value thay đổi nhanh nhất.
- **Ví dụ:** với $r=1,\ h=2,\ s=1,\ v=0$, ta có $i=72+12+2=86$. Trong vector màu 504 chiều, thành phần này ở vị trí 374 theo cách đánh số từ 0, vì đứng sau 288 thành phần toàn cục.

Các đoạn của vector Spatial được phân bố như sau:

| Vùng | Vị trí trong Spatial | Vị trí trong vector màu 504 chiều |
|---|---|---|
| Trái | 0–71 | 288–359 |
| Giữa | 72–143 | 360–431 |
| Phải | 144–215 | 432–503 |

### 3.2.3. Mổ xẻ từng công thức toán học

#### a. Tạo mặt nạ riêng cho từng vùng

$$
M_r(p)=M(p)\,\mathbb{1}[p\in\Omega_r].
$$

- **Giải thích ký hiệu và đại lượng:** $M(p)$ là mặt nạ chim ban đầu. $r$ là chỉ số vùng trái, giữa hoặc phải. $\Omega_r$ là tập vị trí pixel nằm trong dải hình học của vùng $r$, giới hạn theo chiều cao khung bao và hai biên ngang tương ứng. $\mathbb{1}[p\in\Omega_r]$ bằng 1 khi pixel nằm trong dải đó, bằng 0 khi nằm ngoài. $M_r(p)$ là mặt nạ riêng của vùng, chỉ nhận 0 hoặc 1. Phép nhân yêu cầu cả hai điều kiện cùng đúng.
- **Để làm gì?** Giữ lại những pixel vừa thuộc chim vừa nằm trong vùng đang xét.
- **Tại sao phải làm thế?** Một dải hình chữ nhật có thể chứa nhiều nền bên cạnh chân, cổ hoặc đuôi. Chỉ cắt hình chữ nhật mà bỏ mặt nạ sẽ tính cả màu nền. Ngược lại, chỉ dùng mặt nạ chung sẽ không phân biệt trái, giữa và phải.
- **Ví dụ:** pixel nằm ở vùng trái và thuộc chim cho kết quả $1\times1=1$. Pixel nằm ở vùng trái nhưng thuộc nền cho kết quả $0\times1=0$. Pixel thuộc chim nhưng nằm ở vùng giữa có mặt nạ vùng trái bằng $1\times0=0$.

Sau bước này, mỗi vùng có một mặt nạ riêng, nhưng tất cả vẫn dùng cùng hệ tọa độ ảnh 224 × 224.

#### b. Gom bin có trọng số trong vùng

$$
C_{r,h,s,v}
=
\sum_{p\in\Omega}
M_r(p)
\left(0.10+0.90\frac{S(p)}{255}\right)
\mathbb{1}\!\left[\operatorname{HSV}(p)\in B(h,s,v)\right].
$$

- **Giải thích ký hiệu và đại lượng:** $C_{r,h,s,v}$ là đóng góp chưa chuẩn hóa của bin màu $(h,s,v)$ trong vùng $r$. $\Omega$ là tập mọi pixel của ảnh. $\sum_{p\in\Omega}$ yêu cầu cộng lần lượt theo các pixel đó. $M_r(p)$ chỉ giữ pixel chim của đúng vùng. Biểu thức trong ngoặc tròn là trọng số bão hòa, nằm từ 0.10 đến 1; 255 là bão hòa cực đại. $\operatorname{HSV}(p)$ là màu pixel; $B(h,s,v)$ là bin màu của cấu hình 12 × 3 × 2. Hàm chỉ thị bằng 1 khi màu nằm trong bin, bằng 0 nếu không.
- **Để làm gì?** Tạo histogram màu riêng cho từng vùng, dùng cùng nguyên tắc trọng số bão hòa như bộ toàn cục.
- **Tại sao phải làm thế?** Nhờ chỉ số vùng $r$, cùng một bin màu có thể được ghi nhận khác nhau ở bên trái và bên phải. Việc giữ trọng số bão hòa giúp giảm ảnh hưởng của Hue ít tin cậy trong từng vùng, đồng thời vẫn giữ thông tin lông ít màu.
- **Ví dụ:** trong vùng trái có ba pixel thuộc cùng bin: hai pixel có Saturation bằng 85 và một pixel có Saturation bằng 255. Hai pixel đầu đóng góp 0.40 mỗi pixel; pixel cuối đóng góp 1. Tổng của bin trong vùng trái là 1.80. Một pixel cùng màu ở vùng phải không được cộng vào tổng này.

Các histogram vùng được tính riêng theo hệ bin của chúng. Không thể lấy histogram toàn cục rồi chia thành ba đoạn để thu được Spatial, vì histogram toàn cục đã bỏ thông tin vị trí và dùng số bin khác.

#### c. Làm trơn tuần hoàn Hue trong mỗi vùng

$$
\widetilde C_{r,h,s,v}
=
bC_{r,h,s,v}
+
\frac{1-b}{2}
\left(
C_{r,(h-1)\bmod12,s,v}
+
C_{r,(h+1)\bmod12,s,v}
\right),
\qquad b=0.50.
$$

- **Giải thích ký hiệu và đại lượng:** $r$ xác định vùng và được giữ nguyên. $C$ là histogram trước làm trơn; $\widetilde C$ là histogram sau làm trơn. $h,s,v$ là ba chỉ số màu trong vùng. $b=0.50$ giữ 50% giá trị tại bin hiện tại. Hệ số $(1-b)/2=0.25$ lấy 25% từ mỗi hàng xóm Hue. Phép $\bmod12$ nối vòng 12 bin Hue: trước bin 0 là bin 11, sau bin 11 là bin 0. Các chỉ số Saturation và Value không thay đổi.
- **Để làm gì?** Giảm độ nhạy với biến động Hue nhỏ trong từng histogram vùng.
- **Tại sao phải làm thế?** Tính tuần hoàn của Hue vẫn tồn tại dù thay số bin từ 18 xuống 12. Đồng thời, chỉ số vùng phải được giữ nguyên để tránh đưa màu vùng trái sang vùng giữa hoặc vùng phải.
- **Ví dụ:** trong vùng giữa, tại một cặp Saturation–Value cố định, chỉ bin Hue 11 có giá trị 8. Sau làm trơn, bin 11 có giá trị 4; bin 10 có giá trị 2; bin 0 có giá trị 2. Tổng của phần đóng góp đó vẫn là 8 và không chuyển sang vùng khác.

Hai phép làm trơn của Global và Spatial có cùng hệ số, nhưng khác bước màu:

- Global dùng 18 bin, mỗi bin Hue rộng 10 đơn vị.
- Spatial dùng 12 bin, mỗi bin Hue rộng 15 đơn vị.

Do đó, cùng cách chia 50%–25%–25% nhưng mức lan theo thang Hue của Spatial rộng hơn.

#### d. Đếm số pixel chim của vùng

$$
N_r=\sum_{p\in\Omega}M_r(p).
$$

- **Giải thích ký hiệu và đại lượng:** $N_r$ là số pixel chim trong vùng $r$, một số nguyên không âm. $M_r(p)$ bằng 1 với pixel được giữ và 0 với pixel bị loại. $\Omega$ là tập vị trí của ảnh. Dấu tổng cộng các giá trị mặt nạ lại.
- **Để làm gì?** Xác định vùng có đủ pixel để tạo histogram hay không.
- **Tại sao phải làm thế?** Vùng có rất ít pixel có thể tạo một phân bố không đáng tin cậy. Một vài pixel nhiễu hoặc sai mặt nạ không nên được nâng thành một histogram đầy đủ chỉ nhờ chia tổng về 1.
- **Ví dụ:** một vùng có 7 pixel mặt nạ bằng 1 thì $N_r=7$, dù các pixel đó có màu gì. Nếu có 8 pixel được giữ thì $N_r=8$.

Ngưỡng đang dùng là **8 pixel**. Đây là ngưỡng theo **số pixel**, không phải theo tổng trọng số bão hòa.

Ví dụ, 8 pixel đều có Saturation bằng 0 vẫn đủ điều kiện, dù tổng trọng số của chúng chỉ bằng 0.80.

#### e. Chuẩn hóa riêng từng vùng

$$
f_{r,h,s,v}
=
\begin{cases}
\displaystyle
\frac{\widetilde C_{r,h,s,v}}
{\sum_{\alpha=0}^{11}
 \sum_{\beta=0}^{2}
 \sum_{\gamma=0}^{1}
 \widetilde C_{r,\alpha,\beta,\gamma}},
& N_r\ge 8,\\[1.2em]
0,&N_r<8.
\end{cases}
$$

- **Giải thích ký hiệu và đại lượng:** $f_{r,h,s,v}$ là giá trị cuối của bin trong vùng. Dấu ngoặc nhọn lớn chia công thức thành hai trường hợp. $N_r\ge8$ nghĩa là vùng có ít nhất 8 pixel chim; $N_r<8$ nghĩa là không đủ. Tử số là đóng góp của bin sau làm trơn. Mẫu số cộng đủ 72 bin của **cùng vùng $r$**. Các chỉ số $\alpha,\beta,\gamma$ chạy qua lần lượt 12 mức Hue, 3 mức Saturation và 2 mức Value. Số 0 ở trường hợp dưới được gán cho mọi bin của vùng thiếu pixel.
- **Để làm gì?** Biến vùng đủ dữ liệu thành một phân bố có tổng bằng 1; vùng thiếu dữ liệu trở thành vector 72 số 0.
- **Tại sao phải làm thế?** Chuẩn hóa riêng giúp mô tả tỷ lệ màu bên trong từng vùng, thay vì để vùng nhiều pixel tự động có khối lượng lớn hơn. Quy tắc trả 0 giúp tránh diễn giải một vùng quá nhỏ như một phân bố màu đáng tin cậy. Không chia cho tổng của cả ba vùng vì như vậy ý nghĩa chuẩn hóa riêng sẽ thay đổi.
- **Ví dụ:** một vùng đủ pixel có tổng đóng góp sau làm trơn là 4. Một bin có đóng góp 1 sẽ nhận giá trị 0.25. Nếu vùng chỉ có 7 pixel, cả 72 thành phần đều bằng 0, kể cả khi 7 pixel đó cùng một màu.

Một ví dụ khác cho thấy tác dụng của chuẩn hóa riêng:

- Vùng trái có 1.000 pixel.
- Vùng phải có 100 pixel.
- Hai vùng có phân bố màu và bão hòa giống nhau.

Sau chuẩn hóa, hai histogram có thể bằng nhau, dù số pixel khác nhau mười lần.

Đây là chủ đích của cách biểu diễn. Đổi lại, số pixel tuyệt đối của mỗi vùng không được ghi trực tiếp trong 72 tỷ lệ màu đó.

#### f. Vì sao tổng 216 chiều có thể bằng 3?

$$
\sum_{r=0}^{2}
\sum_{h=0}^{11}
\sum_{s=0}^{2}
\sum_{v=0}^{1}
f_{r,h,s,v}
=
\sum_{r=0}^{2}\mathbb{1}[N_r\ge8].
$$

- **Giải thích ký hiệu và đại lượng:** vế trái cộng đủ 216 thành phần qua bốn chỉ số: vùng $r$, Hue $h$, Saturation $s$, Value $v$. Vế phải đếm số vùng đạt ngưỡng 8 pixel bằng hàm chỉ thị. Mỗi vùng đủ dữ liệu đóng góp 1; mỗi vùng thiếu dữ liệu đóng góp 0.
- **Để làm gì?** Diễn đạt chính xác tổng của vector Spatial sau chuẩn hóa từng vùng.
- **Tại sao phải hiểu như vậy?** Vector Spatial là ba histogram được đặt nối tiếp, không phải một histogram duy nhất đã được chuẩn hóa chung. Tổng bằng 3 khi cả ba vùng hợp lệ là kết quả đúng theo định nghĩa.
- **Ví dụ:** ba vùng đều có ít nhất 8 pixel thì tổng là 3. Nếu số pixel ba vùng lần lượt là 7, 8 và 9 thì tổng ba histogram lần lượt là 0, 1 và 1; tổng Spatial bằng 2.

Vector 0 của vùng thiếu dữ liệu cần được hiểu là **không có mô tả màu vùng đủ tin cậy**, không phải “vùng này có màu đen”.

Màu đen hợp lệ vẫn phải được biểu diễn bằng các bin có độ sáng thấp và có tổng bằng 1 nếu vùng đủ pixel.

#### g. Đối chiếu số liệu trong báo cáo

Một ảnh minh họa có khung bao với:

- Biên trái tại cột 21.
- Biên phải không lấy vào vùng tại cột 224.
- Biên trên tại hàng 29.
- Biên dưới không lấy vào vùng tại hàng 206.

Bốn ranh giới ngang là **21, 88, 156 và 224**.

Kết quả:

| Vùng | Các cột được lấy | Chiều rộng | Số pixel chim |
|---|---|---:|---:|
| Trái | 21–87 | 67 | 4.283 |
| Giữa | 88–155 | 68 | 3.954 |
| Phải | 156–223 | 68 | 1.413 |

Chiều rộng dải và số pixel chim là hai đại lượng khác nhau. Một dải có thể rộng nhưng chứa nhiều nền vì hình dáng chim không phủ kín hình chữ nhật.

Cả ba vùng trong ví dụ đều vượt ngưỡng 8 pixel, nên mỗi histogram vùng có tổng bằng 1. Tổng phần Spatial vì thế bằng 3.

### 3.2.4. Kết quả cuối cùng

Bộ Spatial HSV trả về **216 số**, gồm ba đoạn 72 số theo thứ tự trái–giữa–phải.

Các tính chất:

- Mọi giá trị đều không âm và nằm trong khoảng 0–1.
- Vùng có từ 8 pixel chim trở lên được chuẩn hóa riêng về tổng bằng 1.
- Vùng có ít hơn 8 pixel chim trả 72 số 0.
- Tổng 216 số bằng số vùng đủ điều kiện; thông thường bằng 3.
- Không có bước chia tiếp toàn bộ 216 số để ép tổng về 1.
- Không áp dụng StandardScaler cho các tỷ lệ màu này.

Giống Global HSV, việc giữ histogram không âm giúp bảo toàn ý nghĩa phân bố và phù hợp với phép đo histogram đang sử dụng.

Khi hai bộ màu được đặt nối tiếp, vector màu có **504 chiều**. Nếu cả ba vùng Spatial đều đủ dữ liệu, tổng 504 số bằng 4: một đơn vị từ Global và ba đơn vị từ Spatial.

Tổng bằng 4 không có nghĩa Spatial tự động quan trọng gấp ba Global. Trong quá trình so sánh, các histogram vùng được đo riêng và tổng hợp theo cách riêng; mức ảnh hưởng còn phụ thuộc trọng số kết hợp.

Các hệ số kết hợp đó cũng khác với:

- Trọng số sàn bão hòa 0.10 của từng pixel.
- Hệ số giữ bin hiện tại 0.50 trong làm trơn Hue.

Ba loại hệ số này xuất hiện ở ba công việc khác nhau, nên không được dùng thay cho nhau.

### 3.2.5. Mục đích sử dụng và giới hạn

Bộ Spatial HSV có ích khi cần phân biệt những ảnh có **màu tổng thể gần nhau nhưng vị trí màu khác nhau**.

Ví dụ:

- Hai con chim có cùng lượng vàng và đen, nhưng vàng tập trung ở hai phía khác nhau.
- Một con chim có vùng giữa sáng hơn hai phía, trong khi con khác có màu sáng tập trung ở một đầu.
- Những ảnh cùng loài có tư thế tương tự và cách phân bố màu tương đối ổn định theo khung bao.

Những giới hạn chính:

- **Nhạy với hướng quay:** chim quay trái và quay phải có thể làm phân bố hai vùng ngoài đổi chỗ.
- **Không nhận biết bộ phận cơ thể:** vùng trái không cố định là đầu, vùng phải không cố định là đuôi.
- **Không giữ vị trí theo chiều cao bên trong dải:** màu ở phần trên và phần dưới của cùng một dải được gom chung.
- **Nhạy với tư thế và khung bao:** chim xòe cánh, nghiêng người hoặc có phần đuôi bị cắt có thể làm ranh giới vùng thay đổi.
- **Phụ thuộc mặt nạ:** một sai lệch ở đầu mỏ, chân hoặc đuôi có thể vừa thay đổi pixel được tính, vừa làm thay đổi khung bao.
- **Mất chi tiết màu do bin thô hơn:** hai sắc màu có thể bị gộp trong Spatial dù còn phân biệt được ở Global.
- **Vùng nhỏ có thể kém ổn định:** ngưỡng 8 pixel loại trường hợp quá ít dữ liệu, nhưng không bảo đảm mọi vùng vừa vượt ngưỡng đều có chất lượng cao.
- **Không giữ số lượng pixel tuyệt đối:** hai vùng có diện tích rất khác nhau vẫn có thể tạo histogram giống nhau sau chuẩn hóa.
