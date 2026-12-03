# CHƯƠNG 3. TRIỂN KHAI TRÍCH XUẤT VÀ QUẢN TRỊ CÁC ĐẶC TRƯNG ẢNH CHIM

## 3.1. Tổng quan phương pháp triển khai

Các bộ đặc trưng ở Chương 2 mô tả những khía cạnh khác nhau của một con chim: thành phần và vị trí màu sắc, sự biến thiên của kết cấu lông, hình thể tổng thể và phân bố đường nét. Để sử dụng các thông tin này trong tìm kiếm ảnh, mỗi ảnh cần được chuyển thành một tập giá trị số có cấu trúc thống nhất. Chương này trình bày cách triển khai quá trình chuyển đổi đó, các giá trị thu được trên ảnh thực tế và phương pháp quản trị chúng trong cơ sở dữ liệu.

Quy trình gồm bốn công đoạn chính: tiền xử lý để xác định vùng chim và chuẩn hóa bố cục; trích xuất bảy bộ đặc trưng; chuẩn hóa những đại lượng có thang đo khác nhau; lưu trữ các vector cùng thông tin quản lý ảnh. Nhờ thực hiện cùng quy trình, đặc trưng của ảnh trong tập lưu trữ và ảnh truy vấn có thể được so sánh trực tiếp ở Chương 4.

![Hình 3.1. Quy trình trích xuất và lưu trữ các đặc trưng ảnh chim.](figures/03_01_trich_xuat_luu_tru.png)

Trong bộ dữ liệu đang sử dụng, 1402 ảnh đã được xử lý và có đầy đủ bản ghi đặc trưng. Ảnh sau tiền xử lý có kích thước 224 × 224 pixel, chứa vùng chim ở giữa và có kênh trong suốt biểu diễn phần nền đã loại bỏ. Trong tổng số 1407 ảnh đầu vào, 5 ảnh chưa vượt qua bước phát hiện chim nên không được đưa vào tập vector. Hệ thống chỉ tạo dữ liệu đặc trưng khi vùng đối tượng đáp ứng các điều kiện sử dụng được.

Đối với tập ảnh lưu trữ ban đầu, các thống kê chuẩn hóa được xác định từ tập ảnh này. Khi xử lý ảnh truy vấn hoặc bổ sung ảnh mới, hệ thống sử dụng lại cùng các tham số đã xác định. Cách tổ chức này giữ cho các vector nằm trong cùng hệ quy chiếu; việc chuẩn hóa không được thực hiện độc lập theo từng ảnh.

## 3.2. Các công cụ và thư viện sử dụng

Python được sử dụng để tổ chức quy trình xử lý ảnh, tính toán đặc trưng và thực hiện truy vấn. Những công cụ chính cùng vai trò cụ thể được tổng hợp trong Bảng 3.1. Việc lựa chọn thư viện tập trung vào khả năng thực hiện các phép toán đã xác định ở Chương 2 và liên kết kết quả với hệ cơ sở dữ liệu.

**Bảng 3.1. Vai trò của các công cụ trong hệ thống.**


|Công cụ|Vai trò trong bài toán|
|---|---|
|Python|Tổ chức quy trình ảnh → đặc trưng → dữ liệu lưu trữ → kết quả tìm kiếm.|
|OpenCV|Giải mã/chuyển màu, đổi kích thước, xử lý mặt nạ, Gabor và Hu Moments.|
|NumPy|Tính histogram, ma trận, các thống kê và khoảng cách số học.|
|Scikit-image|Trích HOG theo ô/khối và các quy tắc chuẩn hóa.|
|Scikit-learn|StandardScaler cho GLCM, Gabor và Hu sau signed-log.|
|YOLO11l-seg|Phân đoạn vùng chim bằng mô hình đã huấn luyện trước.|
|PostgreSQL|Quản trị thông tin ảnh và ba mảng số thực đặc trưng.|
|SQLAlchemy; FastAPI/Jinja2|Liên kết cơ sở dữ liệu với quy trình truy vấn và giao diện hiển thị ảnh.|


Mô hình YOLO11l-seg đã huấn luyện trước được dùng để xác định vùng chim. Sau bước này, biểu diễn dùng tìm kiếm được xây dựng bằng các phép trích xuất đặc trưng thủ công, không sử dụng vector nhúng học sâu hoặc bộ phân loại loài. Như vậy, mô hình phân đoạn hỗ trợ chuẩn bị dữ liệu, còn thứ hạng tìm kiếm được quyết định bởi các đặc trưng màu sắc, kết cấu và hình dạng.

## 3.3. Tiền xử lý ảnh

### 3.3.1. Mục đích tiền xử lý

Ảnh thu thập có thể khác nhau về kích thước, nền, vị trí và tỷ lệ đối tượng. Nếu trích xuất trực tiếp trên toàn ảnh, màu cây cối hoặc mặt nước có thể chiếm phần lớn histogram; đường nét của cành cây cũng có thể bị ghi nhận như kết cấu của chim. Bên cạnh đó, một vùng màu có thể nằm ở những vị trí khác nhau chỉ do cách đặt đối tượng trong khung hình, làm giảm ý nghĩa của các đặc trưng có thành phần không gian.

Tiền xử lý nhằm giảm những khác biệt không thuộc nội dung cần tìm kiếm. Ảnh được giải mã thành mảng số nguyên không dấu 8 bit; ảnh màu được xử lý theo thứ tự kênh BGR và giữ riêng kênh alpha nếu có. Thông tin định hướng EXIF được áp dụng một lần để thống nhất với hướng hiển thị của ảnh. Hệ thống không suy đoán vị trí đầu hoặc đuôi từ hình thể; hướng được giữ theo ảnh đã giải mã, trừ khi người sử dụng chủ động yêu cầu lật ngang.

![Hình 3.2. Các bước tiền xử lý ảnh trước khi trích xuất đặc trưng.](figures/03_02_tien_xu_ly.png)

### 3.3.2. Xác định và phân đoạn vùng chim

Đầu vào của mô hình phân đoạn là ảnh màu đã được giải mã, còn giữ kích thước nguồn. Đầu ra gồm các đối tượng được phát hiện, mỗi đối tượng có một khung bao, nhãn đối tượng tổng quát, độ tin cậy và mặt nạ phân đoạn. Khung bao xác định vùng hình chữ nhật chứa đối tượng; mặt nạ xác định cụ thể những pixel được xem là thuộc đối tượng đó. Nhãn “bird” ở bước này chỉ phân biệt chim với các loại đối tượng khác, không xác định loài chim.

Quá trình lựa chọn sử dụng hai ngưỡng độ tin cậy. Ngưỡng 0,001 ở bước suy luận giúp thu nhận các đối tượng ứng viên; sau đó chỉ các đối tượng mang nhãn chim và có độ tin cậy từ 0,05 trở lên mới được xét. Mặt nạ được đưa về kích thước ảnh nguồn nếu cần thiết, rồi nhị phân hóa tại ngưỡng 0,5: pixel vượt ngưỡng nhận giá trị 1, các pixel còn lại nhận giá trị 0.

Nếu có nhiều vùng chim, hệ thống chọn vùng có tích giữa độ tin cậy và căn bậc hai của tỷ lệ diện tích lớn nhất:


$$
j^*=\operatorname{argmax}_j\left[c_j\sqrt{\max\left(\frac{A_j}{HW},10^{-8}\right)}\right]
$$

(3.1)


Trong đó c_j là độ tin cậy của đối tượng j; A_j là số pixel của mặt nạ nhị phân ứng viên; H và W là chiều cao, chiều rộng ảnh nguồn. Các đại lượng này đều được lấy từ ảnh và kết quả phân đoạn. Giá trị 10⁻⁸ là hằng ổn định số học. Đầu ra của phép lựa chọn là một mặt nạ nhị phân H × W, được chuyển sang công đoạn làm sạch.

Việc kết hợp độ tin cậy với diện tích giúp ưu tiên một vùng chim vừa rõ ràng vừa có quy mô đáng kể trong ảnh, thay vì chỉ chọn một vùng rất nhỏ có độ tin cậy cao. Tuy nhiên, tiêu chí này không thay thế việc kiểm tra ảnh có đúng một con chim như yêu cầu thu thập. Nếu không có ứng viên phù hợp, quá trình xử lý dừng thay vì xem toàn bộ nền là đối tượng chim.

### 3.3.3. Làm sạch và kiểm tra mặt nạ

Mặt nạ nhị phân được làm sạch bằng phần tử cấu trúc hình ellipse kích thước 3 × 3. Phép Opening thực hiện co rồi giãn, nhằm loại những đốm nhỏ và phần nhô mảnh không bền vững. Phép Closing thực hiện giãn rồi co, giúp lấp những lỗ nhỏ hoặc khe hẹp. Hai phép toán được áp dụng lần lượt, mỗi phép một lần. Kích thước nhỏ được sử dụng để hạn chế biến dạng đường bao; phần mỏ, chân hoặc đầu lông rất mảnh vẫn có thể bị ảnh hưởng.

Sau làm sạch, hệ thống tính diện tích A, tỷ lệ đối tượng ρ=A/(HW), khung bao và số thành phần liên thông đáng kể. Một thành phần chỉ được đếm khi diện tích đạt ít nhất max(4, floor(0,001A)) pixel. Mặt nạ được chấp nhận khi ρ≥0,01 và cạnh nhỏ hơn của khung bao đạt ít nhất 8 pixel. Điều kiện này giúp loại vùng quá nhỏ hoặc quá hẹp để trích xuất đặc trưng ổn định.

Chỉ số q mô tả mức độ sử dụng được của mặt nạ theo các quy tắc thiết kế:


$$
q=0.45q_A+0.25q_B+0.20q_C+0.10q_E
$$

(3.2)



$$
q_A=\min\left(1,\frac{\rho}{2\cdot0.01}\right),\quad q_B=\min\left(1,\frac{b}{2\cdot8}\right),\quad q_C=\begin{cases}1,&n=1,\\\max(0.25,1/\max(1,n)),&n\ne1.\end{cases}
$$

(3.3)


Trong các biểu thức trên, b là độ dài cạnh nhỏ hơn của khung bao; n là số thành phần liên thông đáng kể. q_E bằng 0,65 nếu tỷ lệ pixel đối tượng lớn nhất trên một trong bốn cạnh ảnh vượt 0,35, và bằng 1 trong trường hợp còn lại. q_A phản ánh quy mô vùng chim; q_B phản ánh kích thước khung bao; q_C giảm khi vùng chim bị phân mảnh; q_E giảm khi mặt nạ chiếm nhiều phần biên ảnh. q được tính trên mặt nạ sạch ở kích thước nguồn, trước khi chuẩn hóa ảnh về 224 × 224.

Các thành phần q_A, q_B, q_C, q_E có giá trị trong khoảng từ 0 đến 1; tổng có trọng số tạo q trong cùng khoảng. Mặt nạ không hợp lệ được gán q=0 và không tiếp tục trích xuất. Ở giai đoạn tìm kiếm, q được dùng để điều chỉnh ảnh hưởng của nhóm hình dạng. Đây là chỉ số theo quy tắc, không phải độ chính xác phân đoạn so với một mặt nạ chuẩn; q gần 1 vẫn có thể xuất hiện khi một phần chi tiết giải phẫu bị mất.

### 3.3.4. Chuẩn hóa kích thước và bố cục ảnh

Khung bao được xác định từ các pixel có mặt nạ bằng 1 sau làm sạch. Mỗi chiều được mở rộng thêm 10% ở hai phía, làm tròn lên số pixel nguyên và giới hạn trong ảnh nguồn. Ảnh màu và mặt nạ được cắt theo cùng khung này, bảo đảm chúng luôn khớp vị trí.

Với phần ảnh cắt có chiều rộng w và chiều cao h, hệ số thu phóng và kích thước mới được tính như sau:


$$
s=\min(T/w,T/h),\quad w^\prime=\operatorname{round}(sw),\quad h^\prime=\operatorname{round}(sh)
$$

(3.4)


T=224 là kích thước canvas đích. Kích thước w′, h′ được làm tròn và giới hạn từ 1 đến T pixel. Ảnh màu sử dụng nội suy theo diện tích khi thu nhỏ và nội suy bậc ba khi phóng lớn; mặt nạ sử dụng láng giềng gần nhất để duy trì giá trị nhị phân. Phần ảnh đã đổi kích thước được đặt giữa canvas vuông, với độ lệch mỗi chiều bằng phần nguyên của (T−kích thước mới)/2. Những pixel ngoài mặt nạ nhận màu 0; kênh alpha được tạo từ mặt nạ để lưu ảnh trong suốt.

Cách thu phóng đồng đều hai chiều bảo toàn tỷ lệ hình thể tốt hơn kéo giãn riêng chiều ngang và dọc. Phần đệm giúp các ảnh có cùng kích thước mà không buộc thân chim thon hoặc đuôi dài biến dạng thành khung vuông. Kết quả minh họa thực tế được thể hiện ở Hình 3.3.

![Hình 3.3. Ảnh gốc, mặt nạ được chọn, mặt nạ sạch và ảnh chuẩn hóa của ví dụ truy vấn.](figures/03_03_anh_tien_xu_ly.png)

Kích thước 224 × 224 thuộc bước chuẩn hóa chung. Một số bộ đặc trưng tiếp tục đưa dữ liệu về kích thước khảo sát riêng: Gabor dùng 128 × 128, Silhouette chuẩn hóa mặt nạ về 128 × 128 và HOG dùng 160 × 160. Các kích thước này có chức năng khác nhau, không phải những phiên bản mâu thuẫn của ảnh đầu vào.

## 3.4. Triển khai trích xuất các bộ đặc trưng

Đầu vào chung của các bộ đặc trưng là ảnh màu 224 × 224 × 3 có giá trị từ 0 đến 255 và mặt nạ nhị phân 224 × 224. Ảnh và mặt nạ có cùng hệ tọa độ. Mỗi bộ tạo một vector số thực có số thành phần cố định; các đại lượng trung gian có thể là ảnh, ma trận xác suất hoặc histogram. Các mục dưới đây sử dụng cùng ảnh chim đỏ ở Hình 3.3 để làm rõ đường đi từ dữ liệu ảnh đến giá trị số.

### 3.4.1. Global HSV Histogram

**a. Mục đích triển khai**

Global HSV Histogram biểu diễn thành phần màu trên toàn bộ vùng chim. Hai ảnh có tỷ lệ các nhóm màu gần nhau sẽ có histogram gần nhau ngay cả khi các vùng màu không nằm đúng cùng vị trí. Bộ này hỗ trợ phân biệt các chim đỏ, vàng, xanh hoặc sẫm màu, đồng thời cung cấp thông tin về độ bão hòa và độ sáng.

**b. Dữ liệu đầu vào và tham số**

Ảnh BGR sau tiền xử lý được chuyển sang HSV bằng OpenCV. Với dạng số nguyên 8 bit, H thuộc [0,179], còn S và V thuộc [0,255]. H là sắc độ, S là độ bão hòa, V là độ sáng. Chỉ những pixel thuộc mặt nạ chim được sử dụng. Không gian được chia thành 18 × 4 × 4 khoảng giá trị, tương ứng 288 ô histogram; khoảng tính toán lần lượt là [0,180), [0,256), [0,256).

**c. Quy trình trích xuất**

Mỗi pixel p được gán trọng số phụ thuộc độ bão hòa:


$$
w(p)=a+(1-a)\frac{S(p)}{255},\quad a=0.10
$$

(3.5)


S(p) lấy từ kênh S sau chuyển đổi HSV. Phép chia 255 đưa độ bão hòa về [0,1]; a=0,10 xác định mức đóng góp nhỏ nhất. Do đó w(p) nằm trong [0,10;1,00]. Pixel có độ bão hòa cao đóng góp nhiều hơn; các pixel gần xám vẫn được giữ với trọng số nhỏ, thay vì bị loại hoàn toàn.

Giá trị w(p) được cộng vào ô có chứa bộ ba H,S,V của pixel:


$$
C_{h,s,v}=\sum_{p\in\Omega}w(p)\,\mathbf{1}[HSV(p)\in B(h,s,v)]
$$

(3.6)


Ở đây Ω là tập pixel có mặt nạ bằng 1; B(h,s,v) là ô histogram mang ba chỉ số h,s,v. Ký hiệu 1[·] bằng 1 nếu điều kiện đúng và bằng 0 nếu sai. C là mảng 18 × 4 × 4 chứa tổng trọng số, chưa phải phân bố xác suất.

Do Hue có tính tuần hoàn, hai đầu khoảng H biểu diễn những sắc đỏ gần nhau. Histogram được làm trơn theo trục Hue:


$$
\widetilde C_{h,s,v}=bC_{h,s,v}+\frac{1-b}{2}C_{(h-1)\bmod H_b,s,v}+\frac{1-b}{2}C_{(h+1)\bmod H_b,s,v}
$$

(3.7)


H_b=18, b=0,50 và hai hệ số lân cận đều bằng 0,25. Chỉ số h±1 được lấy modulo H_b để nối hai đầu vòng màu; các trục S,V không được làm trơn. Sau bước này, mảng được trải thành 288 phần tử và chuẩn hóa L1:


$$
f_i=\frac{\widetilde C_i}{\sum_j\widetilde C_j}
$$

(3.8)


Vế phải lấy từ histogram đã làm trơn; f_i là thành phần cuối dùng so sánh màu. Khi tổng dương, các giá trị không âm và tổng bằng 1 trong sai số số học. Nếu không có đủ pixel hợp lệ, vector được gán bằng 0. Chuẩn hóa này giảm sự phụ thuộc vào số pixel chim trong ảnh.

**d. Kết quả trích xuất**

Tại pixel (x,y)=(58,123) của Q1, BGR=(49, 43, 199) và HSV=(179, 200, 199), mặt nạ bằng 1. Pixel thuộc bin (17, 3, 3), có chỉ số 287 và trọng số 0.10+0.90×200/255≈0.80588239. Sau khi cộng mọi pixel, tổng trọng số tại bin này là 298.538818; sau làm trơn là 329.987640; sau L1 là 0.05163000. Giá trị cuối là tỷ lệ của bin sau xử lý toàn vùng chim, không phải riêng trọng số pixel ví dụ.

![Hình 3.4. Sự thay đổi của histogram màu trước và sau làm trơn, chuẩn hóa.](figures/03_04_mau_sac.png)

**e. Lý do lựa chọn và những đánh đổi**

HSV tách sắc độ khỏi độ sáng trực tiếp hơn RGB, thuận lợi khi mô tả màu lông; tuy nhiên không loại hoàn toàn ảnh hưởng chiếu sáng. Chia 18 mức H và 4 mức cho S,V giữ được tương đối nhiều thông tin sắc màu mà vẫn hạn chế độ dài vector. Bins ít hơn làm mất khác biệt màu gần nhau; bins nhiều hơn làm histogram thưa và nhạy nhiễu. Trọng số Saturation giảm vai trò của Hue thiếu ổn định ở vùng gần xám, nhưng cũng làm giảm tương đối thông tin màu yếu. Làm trơn Hue giảm nhạy tại ranh bin, đổi lại làm mờ một phần khác biệt giữa các sắc độ kề nhau. Đây là những cân bằng thiết kế; các thông số chưa được chứng minh tối ưu cho mọi tập ảnh.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

Đầu ra là vector 288 số thực, tương ứng Global HSV ở mục 2.1.1. Thứ tự thành phần là i=16h+4s+v với h=0..17, s,v=0..3. Vector mô tả phân bố màu toàn cục, không giữ vị trí của từng mảng màu; giới hạn này được bổ sung bằng Spatial HSV.

### 3.4.2. Spatial HSV Histogram

**a. Mục đích triển khai**

Hai chim có cùng tỷ lệ màu nhưng khác vị trí màu ở vùng đầu, thân hoặc đuôi có thể có Global HSV gần nhau. Spatial HSV bổ sung phân bố màu theo vị trí tương đối trong khung bao. Với bố cục chụp ngang tương đối nhất quán, thông tin này giúp phân biệt các kiểu bố trí màu khác nhau.

**b. Dữ liệu đầu vào và tham số**

Bộ đặc trưng sử dụng ảnh HSV và mặt nạ ở kích thước 224 × 224. Khung bao được tính từ mặt nạ cuối, rồi chia chiều ngang thành ba vùng trái, giữa, phải. Các biên được lấy bằng bốn mốc cách đều và chuyển về chỉ số nguyên, bảo đảm toàn bộ chiều rộng được phân vào vùng. Mỗi vùng dùng 12 × 3 × 2 bin, tạo histogram 72D; vùng có ít hơn 8 pixel đối tượng được thay bằng 72 giá trị 0.

**c. Quy trình trích xuất**

Mặt nạ vùng r là phần giao giữa mặt nạ chim và dải ngang thứ r. Các pixel trong đó được gán trọng số Saturation, cộng vào histogram, làm trơn Hue và chuẩn hóa L1 như Global HSV, nhưng H_b=12. Mỗi vùng được chuẩn hóa riêng trước khi ghép theo thứ tự trái → giữa → phải. Vì vậy tổng mỗi histogram bằng 1 hoặc 0; toàn Spatial có tổng tối đa 3, chứ không phải một histogram tổng bằng 1.

Các vùng là phân chia hình học, không phải kết quả nhận diện bộ phận giải phẫu. Khi chim đổi hướng hoặc đuôi vểnh, một dải có thể chứa nhiều phần cơ thể khác với ảnh còn lại. Trong phép so sánh ở Chương 4, ba khoảng cách histogram được tính riêng rồi lấy trung bình.

**d. Kết quả trích xuất**

Khung bao cuối của Q1 là (21,29,224,206). Các biên ngang là [21, 88, 156, 224]; số pixel đối tượng trong ba vùng lần lượt 4283, 3954, 1413. Cả ba vùng đạt điều kiện 8 pixel nên đều tạo phân bố L1. Hình 3.4 cho thấy các vùng có tỷ lệ bin khác nhau dù cùng một ảnh. Mọi thành phần và vị trí vùng được giữ trong phụ lục số liệu.

**e. Lý do lựa chọn và những đánh đổi**

Ba vùng giữ được vị trí màu theo trục ngang với độ dài vector còn vừa phải. Chia hai vùng thô hơn nhưng ổn định hơn trước dịch chuyển; chia nhiều vùng hoặc lưới hai chiều chi tiết hơn nhưng dễ nhạy tư thế và thiếu pixel. Bins của Spatial thô hơn Global vì mỗi vùng có ít dữ liệu hơn, giúp giảm độ thưa. Chưa có kết quả khẳng định ba vùng hoặc 12 × 3 × 2 bin là tối ưu tuyệt đối; lựa chọn này phù hợp với giả thiết chim chụp ngang có bố cục tương đối thống nhất.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

Đầu ra có 216 số thực, tương ứng Spatial HSV ở mục 2.1.2. Chỉ số trong vector Spatial là i=72r+6h+2s+v với r=0..2, h=0..11, s=0..2, v=0..1. Vector này được ghép sau Global, tạo nhóm màu sắc 504D. Global và Spatial giao nhau về thông tin màu nhưng khác cách lưu vị trí; chúng không thể được xem là hoàn toàn tương đương chỉ vì cùng sử dụng HSV.

### 3.4.3. GLCM

**a. Mục đích triển khai**

GLCM mô tả tần suất xuất hiện các cặp mức xám lân cận trong vùng chim. Các thống kê từ ma trận này phản ánh độ tương phản, mức đồng đều và tính phức tạp của kết cấu. Đây là thông tin bổ sung cho màu sắc, đặc biệt khi các vùng lông có mức sáng tối xen kẽ nhưng màu tổng thể gần nhau.

**b. Dữ liệu đầu vào và tham số**

Ảnh BGR được chuyển sang ảnh xám 8 bit; mặt nạ giữ nguyên. Để giảm kích thước ma trận và độ thưa, mức xám được lượng tử hóa từ 256 về 32 mức:


$$
Q(p)=\min\left(\left\lfloor\frac{32I_{gray}(p)}{256}\right\rfloor,31\right)
$$

(3.9)


I_gray là cường độ xám tại pixel p; Q thuộc {0,..,31}. Bốn độ lệch (dy,dx) được sử dụng là (0,1), (−1,1), (−1,0), (−1,−1). Độ dài ngang và dọc bằng 1 pixel, còn chéo bằng √2 pixel; chúng cùng là lân cận gần nhưng không cùng khoảng cách Euclidean.

**c. Quy trình trích xuất**

Với mỗi độ lệch, chỉ những cặp có cả hai pixel thuộc vùng chim mới được đếm. Một cặp mức xám (i,j) tăng cả C(i,j) và C(j,i), tạo ma trận đối xứng; với i=j, ô đường chéo cũng được tăng hai lần. Sau đó chia cho tổng số đếm:


$$
P_\delta(i,j)=\frac{C_\delta(i,j)}{\sum_{u,v}C_\delta(u,v)}
$$

(3.10)


C_δ là ma trận đã đối xứng; P_δ có kích thước 32 × 32, không âm và tổng bằng 1 khi tồn tại cặp hợp lệ. Từ P của mỗi hướng, hệ thống tính năm thống kê:


$$
\operatorname{Contrast}=\sum_{i,j}(i-j)^2P_{ij},\quad \operatorname{Energy}=\sqrt{\sum_{i,j}P_{ij}^2},\quad \operatorname{Homogeneity}=\sum_{i,j}\frac{P_{ij}}{1+(i-j)^2}
$$

(3.11)



$$
\operatorname{Correlation}=\frac{\sum_{i,j}(i-\mu_i)(j-\mu_j)P_{ij}}{\sigma_i\sigma_j},\quad \operatorname{Entropy}=-\sum_{P_{ij}>0}P_{ij}\log_2(P_{ij}+10^{-12})
$$

(3.12)


Trong đó i,j là chỉ số mức xám; μ_i,μ_j và σ_i,σ_j là trung bình, độ lệch chuẩn của hai phân bố biên của P. Contrast tăng khi cặp mức xám chênh nhau nhiều; Homogeneity tăng khi xác suất tập trung gần đường chéo. Energy là căn tổng bình phương xác suất, khác ASM ở phép lấy căn. Correlation mô tả sự phụ thuộc tuyến tính giữa hai mức xám. Entropy phản ánh độ phân tán của phân bố, sử dụng log cơ số 2 và hằng 10⁻¹² trong triển khai số học.

Nếu không có cặp hợp lệ, năm thống kê của hướng bằng 0. Nếu tích σ_iσ_j không vượt 10⁻¹², Correlation được quy ước bằng 1. Với mỗi thống kê t, bốn giá trị theo hướng được tổng hợp thành trung bình và độ lệch chuẩn tổng thể:


$$
\overline t=\frac14\sum_{r=1}^4t_r,\quad s_t=\sqrt{\frac14\sum_{r=1}^4(t_r-\overline t)^2}
$$

(3.13)


Đầu ra gồm 10 giá trị theo thứ tự: Contrast trung bình/độ lệch chuẩn, Energy trung bình/độ lệch chuẩn, Homogeneity trung bình/độ lệch chuẩn, Correlation trung bình/độ lệch chuẩn và Entropy trung bình/độ lệch chuẩn. Các giá trị tiếp tục được chuẩn hóa bằng StandardScaler.

**d. Kết quả trích xuất**

Ví dụ nguyên lý với ma trận mức xám nhỏ [[0,1],[1,1]], mặt nạ toàn 1 và độ lệch (0,1): hai cặp là (0,1) và (1,1). Sau đối xứng, C=[[0,1],[1,2]], tổng bằng 4. Bốn xác suất là P_00=0; P_01=P_10=0,25; P_11=0,50. Khi đó Contrast=0,5; Energy≈0,6124; Homogeneity=0,75; Correlation=−1/3; Entropy≈1,5. Đây là ví dụ giải thích cách đếm, tách biệt với ma trận 32 × 32 từ ảnh thật dưới đây.

![Hình 3.5. Bốn ma trận đồng xuất hiện mức xám của ảnh truy vấn.](figures/03_05_glcm.png)

**Bảng 3.2. Mười thành phần GLCM của ảnh truy vấn trước và sau chuẩn hóa.**


|Thành phần|Trước chuẩn hóa|Sau StandardScaler|
|---|---|---|
|Contrast Mean|5.055533|-0.745997|
|Contrast Std|1.861105|-0.583173|
|Energy Mean|0.116215|0.041206|
|Energy Std|0.010189|1.209959|
|Homogeneity Mean|0.534301|0.202657|
|Homogeneity Std|0.054805|1.029948|
|Correlation Mean|0.844295|-0.297558|
|Correlation Std|0.058644|0.781778|
|Entropy Mean|6.844941|-0.830802|
|Entropy Std|0.246490|0.846545|


Một cặp pixel thật ở (y,x)=(123,51) và (123,52) có mức xám 66 và 78, được lượng tử thành 8 và 9. Cả hai thuộc chim nên cặp này được cộng vào hai ô đối xứng. Bảng 3.2 tổng hợp dữ liệu từ tất cả cặp hợp lệ và bốn hướng, không chỉ cặp minh họa.

**e. Lý do lựa chọn và những đánh đổi**

32 mức làm ma trận giảm từ 65536 xuống 1024 ô, thuận lợi khi vùng chim nhỏ; đổi lại, các chênh lệch dưới một khoảng lượng tử có thể bị gộp. Năm thống kê diễn đạt các khía cạnh khác nhau của kết cấu mà không lưu toàn ma trận. Lấy trung bình qua bốn hướng giảm nhạy với hướng chụp, còn độ lệch chuẩn giữ một phần thông tin bất đẳng hướng. So với giữ riêng 20 thống kê, vector 10D ngắn hơn nhưng không còn biết hướng nào tạo giá trị lớn nhất.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

GLCM tạo 10 số thực, tương ứng mục 2.2.1. Chúng là thống kê cặp mức xám, không phải ảnh vân lông hoặc độ dài một bộ phận cụ thể. Thông tin hướng và tần số kết cấu được bổ sung bằng Gabor ở mục tiếp theo.

### 3.4.4. Gabor

**a. Mục đích triển khai**

Gabor khảo sát sự biến thiên cường độ theo nhiều thang và hướng. Vùng lông có các đường sọc hoặc lớp lông định hướng có thể tạo đáp ứng khác vùng ít hoa văn. Bộ đặc trưng giữ mức đáp ứng trung bình và sự phân tán, qua đó bổ sung thông tin kết cấu không được thể hiện đầy đủ bởi histogram màu.

**b. Dữ liệu đầu vào và tham số**

Ảnh xám được đưa về float32 trong [0,1]. Pixel ngoài mặt nạ được điền bằng trung bình cường độ của vùng chim để giảm bước nhảy nhân tạo ở đường biên. Ảnh được đổi về 128 × 128 bằng nội suy diện tích, mặt nạ bằng láng giềng gần nhất. Bộ lọc dùng ba bước sóng λ=4,8,16 pixel và sáu góc θ=0°,30°,60°,90°,120°,150°; σ=0,56λ, γ=0,5 và ψ=0.

**c. Quy trình trích xuất**

Kernel Gabor thực kết hợp bao Gaussian và dao động cosine:


$$
g(x,y)=\exp\left(-\frac{x^{\prime2}+\gamma^2y^{\prime2}}{2\sigma^2}\right)\cos\left(\frac{2\pi x^\prime}{\lambda}+\psi\right)
$$

(3.14)



$$
x^\prime=x\cos\theta+y\sin\theta,\quad y^\prime=-x\sin\theta+y\cos\theta
$$

(3.15)


x,y là tọa độ so với tâm kernel; x′,y′ là tọa độ sau xoay. Gaussian giới hạn vùng khảo sát và điều chỉnh độ trải theo hai trục; cosine tạo sự nhạy với biến thiên có chu kỳ λ. σ tăng theo λ nhằm mở rộng vùng hỗ trợ cho cấu trúc thô hơn. γ điều khiển tỷ lệ hình dạng của bao Gaussian, ψ là pha. θ biểu diễn hướng biến thiên theo trục x′; hướng kéo dài của các vân đồng pha thường vuông góc với trục này.

Cạnh kernel K được lấy bằng ceil(6σ) rồi tăng 1 nếu chẵn, cho K=15,27,55. Trước khi lọc, kernel được trừ trung bình và chuẩn hóa:


$$
\widehat g=\frac{g-\overline g}{\sqrt{\sum_{x,y}(g(x,y)-\overline g)^2}+10^{-8}}
$$

(3.16)


ḡ là trung bình các phần tử kernel; ĝ là kernel sau biến đổi. Trừ trung bình giảm thành phần đáp ứng với nền hằng; chia norm giúp mức đáp ứng giữa các kernel có thang tương đối nhất quán. 10⁻⁸ đặt ngoài căn để tránh chia 0.

OpenCV áp dụng phép tương quan hai chiều với xử lý biên phản xạ, sau đó lấy trị tuyệt đối:


$$
Q_{\lambda,\theta}(x,y)=\left|\sum_{u,v}\widehat g_{\lambda,\theta}(u,v)I_{128}(x+u,y+v)\right|
$$

(3.17)


I128 là ảnh đã chuẩn bị; u,v chạy trên tọa độ kernel. Với ψ=0, kernel đang sử dụng đối xứng qua gốc, nên phép lọc tương ứng với convolution trong điều kiện này. Trị tuyệt đối tránh triệt tiêu đáp ứng âm/dương khi lấy trung bình; đây là abs của đáp ứng thực, không phải độ lớn của Gabor phức.

Để giảm ảnh hưởng đường bao, mặt nạ thống kê được co bằng ellipse bán kính max(1,round(λ/2)), tương ứng 2,4,8 pixel. Nếu vùng sau co rỗng, hệ thống dùng lại mặt nạ 128 ban đầu. Trên tập pixel hợp lệ Ω*, hai thống kê được tính:


$$
\operatorname{Mean}=\frac1N\sum_{p\in\Omega^*}Q(p),\quad \operatorname{Std}=\sqrt{\frac1N\sum_{p\in\Omega^*}(Q(p)-\operatorname{Mean})^2}
$$

(3.18)


N=|Ω*|; Mean biểu diễn mức đáp ứng trung bình, Std phản ánh mức không đồng đều. Mỗi cặp λ,θ tạo hai giá trị, tổng cộng 18 × 2=36 thành phần. Chúng được chuẩn hóa theo tập ảnh trước khi so sánh.

**d. Kết quả trích xuất**

![Hình 3.6. Một số kernel Gabor và ảnh đáp ứng thực tế theo thang, hướng.](figures/03_06_gabor.png)

**Bảng 3.3. Mean và Std Gabor của ảnh truy vấn trước StandardScaler.**


|λ|θ (độ)|Mean|Std|
|---|---|---|---|
|4|0|0.027482|0.028627|
|4|30|0.029449|0.033873|
|4|60|0.034895|0.033517|
|4|90|0.062454|0.066254|
|4|120|0.064583|0.071758|
|4|150|0.040265|0.040658|
|8|0|0.072626|0.072893|
|8|30|0.064653|0.063633|
|8|60|0.096022|0.086639|
|8|90|0.146754|0.154237|
|8|120|0.126687|0.124846|
|8|150|0.081704|0.085104|
|16|0|0.156331|0.165398|
|16|30|0.138655|0.092160|
|16|60|0.185028|0.139777|
|16|90|0.183879|0.131170|
|16|120|0.522880|0.323991|
|16|150|0.182530|0.137885|


**e. Lý do lựa chọn và những đánh đổi**

Ba bước sóng tăng gấp đôi tạo các mức khảo sát từ chi tiết đến thô trên ảnh 128 × 128; sáu hướng phân bố đều trong nửa vòng giúp khảo sát nhiều cấu trúc có hướng. Nhiều mức hơn có thể tăng độ bao phủ nhưng làm tăng chi phí và tính trùng lặp. Bao Gaussian phụ thuộc bước sóng giữ quan hệ giữa chu kỳ và vùng hỗ trợ; bao cố định có thể quá nhỏ cho chu kỳ lớn hoặc quá rộng cho chi tiết nhỏ. Mean/Std giúp vector ngắn nhưng mất vị trí đáp ứng. Co mặt nạ chỉ giảm ảnh hưởng biên, không loại hoàn toàn vì bán kính co nhỏ hơn bán kính một số kernel. Các lợi ích này là cơ sở lý thuyết cho thiết kế, không phải kết quả chứng minh bộ thông số đang dùng tối ưu.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

Gabor tạo 36 số thực theo thứ tự λ tăng, trong mỗi λ là θ tăng, mỗi bộ lọc lưu Mean rồi Std. Bộ này tương ứng mục 2.2.2. Vector sau chuẩn hóa góp vào nhóm kết cấu cùng GLCM; nó không nhận diện trực tiếp từng sợi lông hoặc một loại hoa văn đã gán tên.

### 3.4.5. BBox Silhouette Grid

**a. Mục đích triển khai**

Silhouette Grid mô tả vùng cơ thể chiếm chỗ ở đâu trong một lưới không gian. Các khác biệt như thân gọn, thân kéo dài hoặc đuôi vươn sang phải làm thay đổi tỷ lệ chiếm diện tích của các ô, bổ sung thông tin hình thể cho màu và kết cấu.

**b. Dữ liệu đầu vào và tham số**

Đầu vào chỉ là mặt nạ nhị phân, không sử dụng màu. Mặt nạ được cắt sát khung bao, đặt giữa một canvas vuông cạnh max(h,w), sau đó đưa về 128 × 128. Phép đổi kích thước được thực hiện trên mặt nạ uint8 và chuyển lại về nhị phân tại ngưỡng 0,5, nên có bước làm tròn của kiểu số nguyên. Lưới khảo sát gồm 8 × 8 ô, mỗi ô 16 × 16 pixel.

**c. Quy trình trích xuất**

Tỷ lệ chiếm diện tích của ô hàng r, cột c được xác định bằng:


$$
f_{8r+c}=\frac1{256}\sum_{y=16r}^{16r+15}\sum_{x=16c}^{16c+15}M_{128}(y,x),\quad 0\leq r,c<8
$$

(3.19)


M128 là mặt nạ sau chuẩn hóa khung bao. Mẫu số 256 là tổng số pixel của một ô, không phải diện tích toàn chim. Giá trị bằng 0 khi ô không có chim và bằng 1 khi ô hoàn toàn thuộc chim. Duyệt lần lượt các cột trong từng hàng tạo vector 64D; chỉ số i=8r+c. Tổng 64 giá trị không bị ép bằng 1.

**d. Kết quả trích xuất**

![Hình 3.7. Mặt nạ khung bao với lưới 8 × 8 và tỷ lệ chiếm diện tích.](figures/03_07_silhouette.png)

Ô hàng 3, cột 3 có 191 pixel chim trong 256 pixel: f_27=191/256=0.74609375. Chỉ số 27 được suy từ 8×3+3. Đây là tỷ lệ trong ô của mặt nạ đã chuẩn hóa theo khung bao, không phải tỷ lệ so với toàn bộ diện tích chim.

Ma trận đầy đủ 8 × 8 cùng số liệu chính xác được giữ ở phụ lục số liệu. Những ô có tỷ lệ lớn tập trung ở vùng thân; các ô về phía đuôi phản ánh phần kéo dài của hình thể. Các vị trí này là tọa độ hình học tương đối, không phải phân đoạn bộ phận giải phẫu.

**e. Lý do lựa chọn và những đánh đổi**

Đệm vuông trước khi đổi kích thước giúp bảo toàn tỷ lệ thân/đuôi tốt hơn kéo giãn khung bao thành hình vuông. Lưới 8 × 8 giữ được phân bố không gian ở mức tương đối gọn; lưới thô hơn ít nhạy nhiễu nhưng mất vị trí, lưới dày hơn giữ chi tiết nhưng dễ thay đổi khi đuôi vểnh hoặc biên phân đoạn lệch. Silhouette vẫn nhạy với tư thế và hướng, vì vậy thông tin hình thể toàn cục được bổ sung bằng Hu Moments.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

Đầu ra là 64 số thực trong [0,1], tương ứng mục 2.3.1. Các giá trị được giữ nguyên thang tỷ lệ chiếm diện tích và so sánh bằng Euclidean, không áp StandardScaler riêng.

### 3.4.6. Hu Moments

**a. Mục đích triển khai**

Hu Moments tóm tắt hình học tổng thể bằng bảy tổ hợp mômen. Khác với lưới Silhouette có vị trí, các mômen tập trung vào phân bố khối lượng nhị phân và những quan hệ hình học có tính bất biến lý tưởng đối với dịch chuyển, tỷ lệ và xoay. Chúng hỗ trợ mô tả hình thể mà không phụ thuộc hoàn toàn từng ô lưới.

**b. Dữ liệu đầu vào và tham số**

Đầu vào là mặt nạ nhị phân 224 × 224, mỗi pixel đối tượng có trọng số 1. Các mômen được tính bằng OpenCV. Sau bảy Hu gốc, hệ thống dùng signed-log với ngưỡng 10⁻³⁰ rồi StandardScaler đã xác định từ tập ảnh lưu trữ.

**c. Quy trình trích xuất**

Từ mặt nạ M(x,y), mômen thô và trọng tâm được tính:


$$
m_{pq}=\sum_{x,y}x^py^qM(x,y),\quad \overline x=m_{10}/m_{00},\quad\overline y=m_{01}/m_{00}
$$

(3.20)


x là chỉ số cột, y là chỉ số hàng; p,q là bậc nguyên không âm. m00 là diện tích mặt nạ. Mômen thô phụ thuộc vị trí tọa độ, nên tọa độ được quy về trọng tâm để tạo mômen trung tâm, rồi chuẩn hóa theo diện tích:


$$
\mu_{pq}=\sum_{x,y}(x-\overline x)^p(y-\overline y)^qM(x,y),\quad \eta_{pq}=\frac{\mu_{pq}}{m_{00}^{1+(p+q)/2}}
$$

(3.21)


μ_pq mô tả phân bố quanh trọng tâm; η_pq giảm phụ thuộc kích thước đối tượng. Từ các η, OpenCV tính bảy tổ hợp φ_i đã nêu ở Chương 2; chẳng hạn φ1=η20+η02 và φ2=(η20−η02)²+4η11². Bảy công thức đầy đủ được giữ trong bảng đối chiếu kỹ thuật. Chúng là tổ hợp hình học, không thể diễn giải riêng từng φ thành chiều dài mỏ hay chiều rộng cánh.

Do các φ có thể chênh nhau nhiều bậc độ lớn, hệ thống biến đổi:


$$
\ell_i=\begin{cases}-\operatorname{sign}(\phi_i)\log_{10}|\phi_i|,&|\phi_i|>10^{-30},\\0,&|\phi_i|\leq10^{-30}.\end{cases}
$$

(3.22)


ℓ_i là giá trị signed-log; các moment bằng 0 hoặc rất nhỏ nhận 0 theo ngưỡng. Phép biến đổi có xét dấu của φ thay vì chỉ lấy log trị tuyệt đối; trong đó φ7 có thể đổi dấu khi phản chiếu. Sau đó ℓ được đưa về z bằng StandardScaler ở mục 3.5. Như vậy φ gốc, ℓ sau signed-log và z dùng so sánh là ba tầng giá trị khác nhau.

**d. Kết quả trích xuất**

Q1 có m00=9650, m10=983427, m01=1155039; trọng tâm bằng (101.909534, 119.693161). Ví dụ η20=0.210605300, η02=0.117942929, nên φ1=0.328548229.

**Bảng 3.4. Các tầng giá trị của bảy Hu Moments trên ảnh truy vấn.**


|i|φ gốc|ℓ signed-log|z so sánh|
|---|---|---|---|
|1|0.3285482|0.483401|-1.135887|
|2|0.06413035|1.192936|-1.172991|
|3|0.00833542|2.079072|-0.535728|
|4|0.003383875|2.470586|-1.221011|
|5|1.754484e-05|4.755851|0.408694|
|6|0.0007025131|3.153346|0.440346|
|7|3.892929e-06|5.409723|0.803940|


Các mômen thô, trung tâm và chuẩn hóa cần thiết để tái lập đầy đủ được trình bày trong phụ lục. Bảng trên cho thấy signed-log nén dải độ lớn, còn StandardScaler tiếp tục thay đổi gốc và thang từng chiều theo tập ảnh.

**e. Lý do lựa chọn và những đánh đổi**

Trừ trọng tâm giảm phụ thuộc dịch chuyển; chuẩn hóa mômen giảm ảnh hưởng scale; các tổ hợp Hu có tính bất biến xoay trong mô hình liên tục. Với ảnh raster, đổi kích thước và sai mặt nạ vẫn gây biến thiên. Signed-log giúp các giá trị rất nhỏ không bị lấn át trong tính toán và giữ dấu tốt hơn chỉ lấy log trị tuyệt đối. Đổi lại, Hu không giữ bố trí chi tiết trong từng ô và không bảo đảm bất biến phản chiếu; tư thế thay đổi hình học thật cũng làm moment thay đổi.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

Bộ đặc trưng tạo 7 giá trị signed-log, sau đó 7 giá trị z, tương ứng mục 2.3.2. Vector được ghép vào nhóm hình dạng giữa Silhouette và HOG. Việc bổ sung 7D này không đồng nghĩa đã chứng minh mức cải thiện trên mọi ảnh; vai trò của nó là cung cấp một mô tả hình học khác cách biểu diễn lưới và gradient.

### 3.4.7. HOG

**a. Mục đích triển khai**

HOG mô tả sự phân bố hướng thay đổi cường độ ở các vùng cục bộ. Những đường bao ở đầu, mỏ, cánh, thân, đuôi và các lớp lông tạo gradient khác nhau. Thông tin này bổ sung cấu trúc đường nét mà histogram màu và mômen tổng thể không giữ trực tiếp.

**b. Dữ liệu đầu vào và tham số**

Ảnh màu được chuyển sang ảnh xám, chia 255 để đưa cường độ về [0,1], gán nền ngoài mask bằng 0 rồi đổi về 160 × 160. Bộ HOG sử dụng ô (cell) 16 × 16 pixel, khối (block) 2 × 2 ô, 9 khoảng hướng không dấu và chuẩn hóa L2-Hys. Các thông số được dùng giống nhau cho ảnh lưu trữ và truy vấn.

**c. Quy trình trích xuất**

Sau đổi kích thước, cường độ được lấy căn bậc hai và gradient được xác định bằng sai phân trung tâm:


$$
J=\sqrt{\operatorname{Resize}_{160\times160}(MI_{gray}/255)}
$$

(3.23)



$$
G_x(y,x)=J(y,x+1)-J(y,x-1),\quad G_y(y,x)=J(y+1,x)-J(y-1,x)
$$

(3.24)


J là ảnh float32 sau căn bậc hai; Gx và Gy là hai ma trận gradient. Gx ở hai cột biên và Gy ở hai hàng biên được gán 0; sai phân trong cách triển khai đang sử dụng không chia 2. Độ lớn và hướng không dấu được tính:


$$
m(p)=\sqrt{G_x(p)^2+G_y(p)^2},\quad \theta(p)=\left(\operatorname{atan2}(G_y(p),G_x(p))\frac{180}{\pi}\right)\bmod180
$$

(3.25)


Hướng thuộc [0°,180°). Trục y ảnh tăng xuống dưới; gradient thường vuông góc đường biên, không phải hướng kéo dài đường biên. Mỗi ô có histogram 9 khoảng rộng 20°:


$$
H_{r,c,k}=\frac1{256}\sum_{p\in cell(r,c)}m(p)\mathbf{1}[20k\leq\theta(p)<20(k+1)]
$$

(3.26)


Với mỗi pixel, độ lớn gradient được cộng trực tiếp vào khoảng hướng tương ứng; không nội suy góc sang hai khoảng. Tổng trong một ô chia 256 là diện tích ô. Đầu ra ở bước này là mảng 10 × 10 × 9, chưa phải vector HOG cuối.

Bốn histogram ô được ghép thành vector v gồm 36 thành phần của một khối. Chuẩn hóa L2-Hys gồm ba bước:


$$
u=\frac{v}{\sqrt{\sum_i v_i^2+\epsilon^2}},\quad c_i=\min(u_i,0.2),\quad z=\frac{c}{\sqrt{\sum_i c_i^2+\epsilon^2}}
$$

(3.27)


ε=10⁻⁵; u là vector sau L2 lần đầu; c là kết quả giới hạn ở 0,2; z là vector sau chuẩn hóa lần hai. Việc giới hạn giảm sự thống trị của gradient mạnh. Sau bước cuối, một số thành phần có thể lớn hơn 0,2 vì vector đã được chuẩn hóa lại.

Khối trượt một ô theo mỗi chiều, tạo 9 × 9=81 khối. Một ô bên trong ảnh có thể tham gia bốn khối, và được chuẩn hóa theo lân cận khác nhau nên nhận các giá trị cuối khác nhau. Ghép các khối theo hàng, cột, ô trong khối và khoảng hướng tạo 2916 thành phần:


$$
i=((((9b_r+b_c)2+c_r)2+c_c)9+k),\quad N_{HOG}=9\cdot9\cdot2\cdot2\cdot9=2916
$$

(3.28)


b_r,b_c là vị trí khối từ 0 đến 8; c_r,c_c là vị trí ô trong khối từ 0 đến 1; k là khoảng hướng từ 0 đến 8. Ô tuyệt đối là (b_r+c_r,b_c+c_c). Công thức này cho phép truy ngược một thành phần về vùng khảo sát và hướng gradient của nó.

**d. Kết quả trích xuất**

![Hình 3.8. Ảnh cường độ sau căn bậc hai, độ lớn gradient và biểu diễn HOG.](figures/03_08_hog.png)

Pixel (y,x)=(62,20) có J trái=0.000000000, J phải=0.864256203, J trên=0.854758620, J dưới=0.000000000. Vì vậy Gx=0.864256203, Gy=-0.854758620, độ lớn=1.215545591, hướng=135.316557°. Hướng này thuộc bin k=6, tức [120°,140°). Bảng 3.5 lấy ô hàng 3, cột 1 của cùng ảnh, còn Hình 3.9 lấy khối hàng 3, cột 1.

**Bảng 3.5. Histogram của một ô trước chuẩn hóa khối.**


|Khoảng hướng k|Góc (độ)|Giá trị trước chuẩn hóa khối|
|---|---|---|
|0|[0, 20)|0.008849518|
|1|[20, 40)|0.013110742|
|2|[40, 60)|0.046023116|
|3|[60, 80)|0.017550495|
|4|[80, 100)|0.024069866|
|5|[100, 120)|0.027474953|
|6|[120, 140)|0.034736507|
|7|[140, 160)|0.018153325|
|8|[160, 180)|0.008941025|


![Hình 3.9. Các giai đoạn chuẩn hóa L2-Hys của một khối thực tế.](figures/03_09_hog_block.png)

Toàn bộ 36 giá trị trước và sau từng bước L2-Hys của khối minh họa được đưa vào phụ lục. Dữ liệu cho thấy việc cắt tại 0,2 là bước trung gian, không phải giới hạn cứng của vector cuối.

**e. Lý do lựa chọn và những đánh đổi**

Ảnh xám giúp tập trung vào đường nét, còn màu được biểu diễn riêng bằng HSV. Căn bậc hai giảm mức chi phối của vùng cường độ mạnh. Hướng không dấu giảm nhạy khi đổi chiều sáng–tối nhưng mất dấu tương phản. Ô 16 × 16 và 9 khoảng hướng giữ chi tiết vừa phải trên ảnh 160; ô nhỏ hơn hoặc nhiều khoảng hơn làm vector dài và nhạy dịch chuyển. Khối 2 × 2 chồng lấn giúp chuẩn hóa tương phản theo lân cận, đổi lại lặp một phần thông tin và tăng số chiều. L2-Hys hạn chế thành phần trội hơn L2 đơn thuần, nhưng các lựa chọn này vẫn cần khảo sát trên dữ liệu đánh giá độc lập khi tối ưu tiếp.

**f. Dữ liệu đầu ra và liên hệ với Chương 2**

HOG tạo 2916 số thực không âm, tương ứng mục 2.3.3. Chuẩn hóa thực hiện độc lập trên từng khối, không phải L2 cho toàn vector. Bộ này giữ thông tin vị trí của gradient, nên nhạy với tư thế, hướng đầu/đuôi và đường bao sai hơn một mô tả bất biến toàn cục.

**Bảng 3.6. Liên hệ giữa đặc trưng ở Chương 2 và triển khai ở Chương 3.**


|Bộ đặc trưng|Chương 2|Chương 3|Công cụ chính|
|---|---|---|---|
|Global HSV|2.1.1|3.4.1|OpenCV; NumPy histogramdd|
|Spatial HSV|2.1.2|3.4.2|OpenCV; NumPy histogramdd|
|GLCM|2.2.1|3.4.3|OpenCV; NumPy|
|Gabor|2.2.2|3.4.4|OpenCV getGaborKernel/filter2D|
|BBox Silhouette|2.3.1|3.4.5|OpenCV; NumPy|
|Hu Moments|2.3.2|3.4.6|OpenCV moments/HuMoments|
|HOG|2.3.3|3.4.7|Scikit-image hog|


## 3.5. Chuẩn hóa và tổ chức dữ liệu đặc trưng

Các bộ đặc trưng không có cùng thang giá trị. HSV là phân bố tần suất đã chuẩn hóa L1; Silhouette là tỷ lệ chiếm diện tích; HOG đã chuẩn hóa từng khối; GLCM, Gabor và Hu chứa các đại lượng có độ phân tán khác nhau. Nếu so sánh trực tiếp các đại lượng số chưa cân bằng, những chiều có biên độ lớn có thể chi phối Euclidean mà không phản ánh mức quan trọng mong muốn.

Hệ thống sử dụng StandardScaler riêng cho GLCM10, Gabor36 và Hu7 sau signed-log. Với N ảnh lưu trữ, thống kê của chiều j được xác định:


$$
\mu_j=\frac1N\sum_{n=1}^Nx_{nj},\quad v_j=\frac1N\sum_{n=1}^N(x_{nj}-\mu_j)^2,\quad z_j=\frac{x_j-\mu_j}{s_j}
$$

(3.29)


x_nj là giá trị trước chuẩn hóa ở ảnh n, chiều j; μ_j và v_j là trung bình và phương sai tổng thể của chiều đó. Thông thường s_j=√v_j; các chiều có phương sai bằng 0 hoặc gần hằng theo quy tắc thư viện dùng s_j=1 để tránh chia 0. z_j là giá trị dùng so sánh và có thể âm hoặc lớn hơn 1. Các tham số này được xác định trên 1402 ảnh của tập lưu trữ hiện tại, không phải một tập kiểm tra độc lập.

Khi có ảnh truy vấn, hệ thống lấy x_j từ bộ trích xuất của ảnh đó rồi áp dụng chính μ_j,s_j đã lưu. Ảnh truy vấn không được dùng để xác định lại trung bình và phương sai. Nếu mỗi ảnh tự chuẩn hóa theo một bộ tham số riêng, các vector sẽ không còn cùng hệ quy chiếu với dữ liệu trong cơ sở dữ liệu.

Chẳng hạn, Contrast Mean của Q1 có x=5.055533409; thống kê đã lưu cho chiều này là μ=10.310919580, s=7.044785807. Thay số: z=(5.055533409−10.310919580)/7.044785807=-0.745996594. Chính giá trị z này được đưa vào khoảng cách GLCM ở Chương 4.

**Bảng 3.7. Phân biệt mục đích các phép chuẩn hóa.**


|Phép biến đổi|Tác dụng và đầu ra|
|---|---|
|L1 histogram HSV|Đếm có trọng số → tỷ lệ không âm, tổng 1 riêng mỗi histogram.|
|Signed-log Hu|φ → ℓ, nén độ lớn và giữ dấu; chưa là z.|
|L2-Hys HOG|Chuẩn hóa36 thành phần theo từng khối, không toàn vector.|
|StandardScaler|Cân từng chiều GLCM/Gabor/ℓ-Hu theo cùng μ,s của tập lưu trữ.|
|Chia p95 khoảng cách|Cân khoảng cách nhóm sau khi đo, trình bày ở Chương 4.|


Bảy bộ đặc trưng đang tham gia xếp hạng có tổng cộng 3537 giá trị. Cấu trúc lưu trữ thực tế còn giữ 28 vị trí của LBP để tương thích với dữ liệu đã có, nhưng trọng số LBP bằng 0. Vì vậy tổng số vị trí lưu là 3565; đây không phải tám bộ đang cùng quyết định thứ hạng. Ảnh truy vấn không tính toán LBP khi trọng số bằng 0, mà giữ 28 vị trí tương ứng bằng 0.

## 3.6. Xây dựng hệ cơ sở dữ liệu quản trị đặc trưng

### 3.6.1. Mục đích và lựa chọn hệ quản trị cơ sở dữ liệu

Cơ sở dữ liệu liên kết mỗi ảnh với thông tin quản lý và các vector đặc trưng. Nhờ đó, hệ thống có thể truy nguồn ảnh kết quả, đọc đúng biểu diễn nội dung và kiểm tra tính tương thích trước khi so sánh. Dữ liệu ảnh được lưu dưới dạng tệp PNG bên ngoài cơ sở dữ liệu; cơ sở dữ liệu quản lý đường dẫn, thông tin ảnh và các mảng số thực.

PostgreSQL được sử dụng vì hỗ trợ dữ liệu quan hệ, kiểu mảng, khóa ngoại, ràng buộc duy nhất và giao dịch. So với CSV hoặc JSON riêng lẻ, các cơ chế này thuận lợi hơn khi bổ sung dữ liệu có quan hệ. Tệp NumPy vẫn phù hợp lưu bản chụp thí nghiệm, nhưng không thay thế đầy đủ vai trò quản trị metadata và giao dịch. Lựa chọn PostgreSQL không có nghĩa hệ thống đã có chỉ mục vector hoặc mọi phép tính khoảng cách được thực hiện trong cơ sở dữ liệu.

### 3.6.2. Thiết kế lược đồ cơ sở dữ liệu

Lược đồ gồm bảng `images` quản lý ảnh và bảng `image_features` quản lý đặc trưng. Một bản ghi đặc trưng liên kết đúng một ảnh; mỗi ảnh có tối đa một bản ghi đặc trưng theo ràng buộc duy nhất ở image_id. Trong tập dữ liệu hiện tại, mọi ảnh đều có đầy đủ đặc trưng.

![Hình 3.10. Lược đồ quan hệ giữa bảng ảnh và bảng đặc trưng.](figures/03_10_erd.png)

**Bảng 3.8. Các trường trong bảng images.**


|Trường|Kiểu dữ liệu|Vai trò / ràng buộc|
|---|---|---|
|id|INTEGER|Khóa chính, mã ảnh.|
|file_name|VARCHAR(512)|Tên tệp nguồn.|
|file_path|VARCHAR(2048)|Đường dẫn nguồn, duy nhất.|
|processed_path|VARCHAR(2048)|Đường dẫn PNG đã xử lý.|
|species|VARCHAR(255)|Thông tin thư mục; cho phép rỗng.|
|width, height|INTEGER|Kích thước ảnh nguồn sau giải mã/EXIF.|
|created_at|TIMESTAMPTZ|Thời điểm ghi, mặc định now().|


**Bảng 3.9. Các trường trong bảng image_features.**


|Trường|Kiểu dữ liệu|Vai trò / ràng buộc|
|---|---|---|
|id|INTEGER|Khóa chính của bộ đặc trưng.|
|image_id|INTEGER|Khóa ngoại, duy nhất, không rỗng.|
|color_vector|REAL[]|Mảng 504 giá trị màu sắc.|
|texture_vector|REAL[]|Mảng 74 vị trí kết cấu.|
|shape_vector|REAL[]|Mảng 2987 giá trị hình dạng.|
|feature_version|VARCHAR(32)|Phiên bản biểu diễn đặc trưng.|
|created_at|TIMESTAMPTZ|Thời điểm ghi, mặc định now().|


Hai bảng có khóa chính id. image_id là khóa ngoại tham chiếu images.id, không rỗng và duy nhất; khi một hàng ảnh bị xóa ở tầng dữ liệu, các đặc trưng liên quan được xóa theo ràng buộc ON DELETE CASCADE. file_path duy nhất giúp tránh hai hàng cho cùng đường dẫn nguồn. species là trường có thể rỗng, dùng lưu thông tin thư mục nguồn chứ không phải nhãn do hệ thống dự đoán. Các trường khác không nhận NULL; created_at có giá trị mặc định là thời điểm ghi.

Chỉ mục B-tree trên ID, đường dẫn, thông tin nhóm và phiên bản hỗ trợ quản lý/lọc dữ liệu. Chúng không phải chỉ mục tìm láng giềng gần trong không gian vector. Mảng REAL[] lưu số thực 32 bit; không có kiểu pgvector trong lược đồ hiện tại.

### 3.6.3. Tổ chức lưu trữ các bộ đặc trưng

Các giá trị được tổ chức thành ba mảng tương ứng ba nhóm thuộc tính, thay vì tạo hàng nghìn cột riêng. Cách này giữ cấu trúc bảng gọn, thuận tiện khi đọc toàn vector và thể hiện rõ ranh giới các nhóm phục vụ phép kết hợp khoảng cách.

![Hình 3.11. Tổ chức các bộ đặc trưng trong ba nhóm lưu trữ.](figures/03_11_to_chuc_vector.png)

**Bảng 3.10. Ánh xạ bộ đặc trưng vào các vị trí của mảng lưu trữ.**


|Nhóm|Bộ đặc trưng|Vị trí (từ 0)|Số giá trị|
|---|---|---|---|
|Màu sắc|Global HSV|0–287|288|
|Màu sắc|Spatial HSV|288–503|216|
|Kết cấu|LBP, không tính điểm|0–27|28|
|Kết cấu|GLCM|28–37|10|
|Kết cấu|Gabor|38–73|36|
|Hình dạng|Silhouette|0–63|64|
|Hình dạng|Hu|64–70|7|
|Hình dạng|HOG|71–2986|2916|


Chỉ số trong bảng được quy ước từ 0 để thống nhất với vector trích xuất; khi truy cập mảng trực tiếp bằng SQL cần xét quy ước chỉ số của PostgreSQL. Màu sắc gồm 504 giá trị; kết cấu có 74 vị trí nhưng chỉ 46 giá trị GLCM/Gabor tham gia tính điểm; hình dạng có 2987 giá trị. Các vector GLCM, Gabor và Hu được lưu ở trạng thái đã chuẩn hóa, còn HSV, Silhouette và HOG giữ kết quả sau các phép biến đổi riêng đã mô tả.

### 3.6.4. Quy trình lưu trữ và quản trị dữ liệu

Từ mỗi ảnh hợp lệ, bộ trích xuất tạo ba vector có kích thước cố định. Hệ thống kiểm tra số phần tử và tính hữu hạn, áp dụng tham số chuẩn hóa thích hợp, gắn phiên bản đặc trưng rồi ghi bản ghi ảnh và bản ghi đặc trưng liên kết. Giao dịch cơ sở dữ liệu bảo đảm các thao tác ghi được xác nhận theo một đơn vị quản lý.

Khi tạo tập lưu trữ ban đầu, các thống kê chuẩn hóa và khoảng cách được xác định từ các ảnh hợp lệ. Khi bổ sung ảnh vào tập đã có, hệ thống giữ các tham số này và chỉ chuẩn hóa ảnh mới theo cùng quy tắc, tránh làm thay đổi ý nghĩa vector cũ. Dữ liệu trùng nguồn được kiểm tra trước khi thêm; các ảnh không xử lý thành công được ghi nhận riêng, không tạo vector thay thế tùy ý.

Những chức năng đã triển khai gồm bổ sung dữ liệu, đọc metadata/vector, kiểm tra chiều và phiên bản, khôi phục từ bản chụp dữ liệu khi cơ sở dữ liệu đích rỗng. Chương trình chưa cung cấp một giao diện quản trị đầy đủ cho mọi thao tác cập nhật, xóa hoặc di trú đặc trưng tại chỗ. Ngoài ra, các tệp ảnh và hàng dữ liệu không nằm trong cùng giao dịch, nên cần duy trì nhất quán khi sao lưu hoặc chuyển hệ thống.

### 3.6.5. Kết quả xây dựng cơ sở dữ liệu

Tập dữ liệu hiện có 1402 bản ghi ảnh và 1402 bản ghi đặc trưng, không có ảnh thiếu bộ vector hoặc đặc trưng không liên kết được với ảnh. Toàn bộ PNG đã xử lý có kích thước 224 ×224 và kênh alpha. Thông tin thư mục được ghi thành 33 giá trị metadata; đây chưa phải 33 loài đã xác minh, do vẫn có mã nhóm chưa ánh xạ.

Với 3565 số thực 32 bit trên một ảnh, dung lượng phần giá trị vector theo lý thuyết là:


$$
1402\cdot(504+74+2987)\cdot4=19992520\;\mathrm{byte}\approx19.066\;\mathrm{MiB}
$$

(3.30)


Phép tính chưa bao gồm phần quản lý mảng, metadata, chỉ mục và tệp ảnh ngoài cơ sở dữ liệu. Số đo thực tế cho bảng images là 598016 byte, bảng image_features là 13000704 byte; dung lượng toàn cơ sở dữ liệu tại lần đo là 22025919 byte. Các mảng có thể được nén khi lưu nên dung lượng bảng không nhất thiết lớn hơn tổng giá trị chưa nén. Hai loại số đo cần được phân biệt khi đánh giá lưu trữ.

Bản ghi minh họa mang mã ảnh 1, tên nguồn train_00949.jpg. GLCM Contrast Mean trích từ PNG bằng 7.181280613, sau chuẩn hóa bằng -0.444249004, trùng giá trị đọc tại vị trí 28 của mảng kết cấu. Hu sau signed-log có thành phần đầu 0.524629235, còn giá trị đã chuẩn hóa lưu trong mảng hình dạng là -0.617245674. Ví dụ này cho thấy cần đọc đúng tầng xử lý khi đối chiếu dữ liệu.

Để kiểm chứng chất lượng dữ liệu, ba ảnh PNG đã chuẩn hóa được trích xuất lại và áp dụng cùng tham số thống kê, sau đó đối chiếu từng thành phần với vector đọc từ cơ sở dữ liệu. Cả ba trường hợp cho sai số tuyệt đối lớn nhất bằng 0 ở biểu diễn float32. Kết quả xác nhận sự nhất quán của quá trình trích xuất–chuẩn hóa–lưu trữ trên những mẫu đã kiểm tra, không thay thế đánh giá tính phù hợp thị giác của toàn hệ thống.

## 3.7. Kết luận chương

Chương 3 đã chuyển các mô tả ở Chương 2 thành một quy trình cụ thể: xác định vùng chim, chuẩn hóa ảnh, trích bảy bộ đặc trưng, cân bằng các đại lượng số và quản trị chúng trong cơ sở dữ liệu. 1402 ảnh đã có biểu diễn màu sắc, kết cấu và hình dạng phù hợp để đưa vào phép so sánh. Cấu trúc lưu trữ liên kết được vector với ảnh nguồn và ảnh đã xử lý, đồng thời duy trì các tham số chuẩn hóa dùng chung.

Các bộ đặc trưng biểu diễn những khía cạnh ngoại hình có giao nhau nhưng không hoàn toàn đồng nhất. Giá trị của chúng được thể hiện bằng dữ liệu trung gian và phép so sánh cụ thể ở chương tiếp theo. Chất lượng phân đoạn, sự khác nhau về tư thế và việc lựa chọn tham số vẫn là các yếu tố ảnh hưởng trực tiếp đến biểu diễn cuối cùng.


# CHƯƠNG 4. XÂY DỰNG HỆ THỐNG TÌM KIẾM ẢNH CHIM TƯƠNG ĐỒNG

## 4.1. Phát biểu bài toán

Hệ thống nhận một ảnh chim làm truy vấn và tìm trong tập ảnh đã lưu những ảnh có nội dung gần nhất theo màu sắc, kết cấu và hình dạng. Kết quả là năm ảnh được sắp giảm dần theo điểm tương đồng. Ảnh truy vấn có thể cùng hoặc khác loài với các ảnh đang có; tên loài không được sử dụng làm điều kiện lọc hoặc thành phần tính điểm.

Sự tương đồng ở đây được xác định trên các biểu diễn số đã xây dựng ở Chương 3. Hai ảnh khác loài vẫn có thể đứng gần nhau nếu có màu lông, cấu trúc bề mặt và hình thể tương tự. Ngược lại, cùng loài nhưng khác giới tính, ánh sáng hoặc tư thế có thể có khoảng cách lớn. Mục tiêu là tìm kiếm dựa trên nội dung, không thay thế việc nhận dạng hay phân loại sinh học.

Để so sánh có ý nghĩa, ảnh truy vấn trải qua cùng quy trình tiền xử lý, trích xuất và chuẩn hóa với tập ảnh lưu trữ. Tham số thống kê đã xác định từ tập lưu trữ được sử dụng lại cho truy vấn, không được tính riêng theo mỗi ảnh mới.

## 4.2. Sơ đồ khối và quy trình hoạt động

### 4.2.1. Sơ đồ khối tổng thể

![Hình 4.1. Hai luồng chuẩn bị dữ liệu và tìm kiếm ảnh trong hệ thống.](figures/04_01_tong_the.png)

Luồng chuẩn bị dữ liệu chuyển ảnh thu thập thành các vector đã chuẩn hóa và liên kết chúng với ảnh trong cơ sở dữ liệu. Luồng tìm kiếm tạo vector của ảnh truy vấn, đọc các vector đã lưu, xác định độ tương đồng rồi xếp hạng. Cơ sở dữ liệu cung cấp dữ liệu cho khối so sánh, không tham gia dự đoán tên loài. Thống kê chuẩn hóa được xác định ở luồng chuẩn bị và dùng chung cho cả hai luồng.

### 4.2.2. Chức năng của từng khối

**Bảng 4.1. Chức năng và dữ liệu vào/ra của các khối xử lý.**


|Khối|Đầu vào → đầu ra|Chức năng|
|---|---|---|
|Tiền xử lý|Ảnh nguồn → ảnh224 và mặt nạ|Xác định vùng chim, làm sạch, giữ tỷ lệ và đặt giữa.|
|Trích xuất|Ảnh và mặt nạ → bảy vector|Biểu diễn màu sắc, kết cấu, hình học bằng giá trị số.|
|Chuẩn hóa|Vector thô + thống kê → vector so sánh|Dùng cùng tham số với tập lưu trữ.|
|Cơ sở dữ liệu|Vector/metadata → dữ liệu liên kết|Lưu, đọc và truy nguồn ảnh ứng viên.|
|So sánh|Hai bộ vector → khoảng cách|Chi-square cho HSV; Euclidean cho năm bộ còn lại.|
|Kết hợp|Khoảng cách + p95 + q → S|Cân thang và mức ảnh hưởng ba nhóm.|
|Xếp hạng|Điểm các ảnh → Top-5|Sắp giảm dần và liên kết lại ảnh hiển thị.|


Sau khi tiếp nhận ảnh hợp lệ, hệ thống tạo ảnh chuẩn hóa và mặt nạ, trích bảy bộ đặc trưng, áp dụng các thống kê đã lưu rồi so sánh với từng ảnh ứng viên. Mỗi ứng viên nhận ba khoảng cách nhóm và một điểm tổng hợp. Thông tin quản lý ảnh chỉ được liên kết lại khi trả kết quả, giúp người sử dụng xem đúng ảnh và các điểm thành phần.

## 4.3. Phương pháp đo khoảng cách giữa các ảnh

### 4.3.1. Khoảng cách Chi-square

Các histogram HSV là những vector không âm đã chuẩn hóa theo tổng trọng số pixel. Hệ thống sử dụng Chi-square để đo mức khác biệt giữa histogram của ảnh truy vấn a và ảnh ứng viên b:


$$
d_{\chi^2}(a,b)=\frac12\sum_i\frac{(a_i-b_i)^2}{a_i+b_i+\epsilon},\quad\epsilon=10^{-10}
$$

(4.1)


a_i và b_i là tỷ lệ của cùng một ô histogram ở hai ảnh. Bình phương hiệu đo độ chênh tại ô đó; chia cho a_i+b_i làm mức đóng góp phụ thuộc tương đối vào khối lượng của ô. Hệ số 1/2 thuộc định nghĩa khoảng cách đang dùng. Hằng ε=10⁻¹⁰ tránh phép chia 0 khi cả hai ô đều rỗng. Đầu ra là một số không âm; 0 biểu thị hai histogram bằng nhau theo phép đo này.

Global được tính trên đủ 288 thành phần. Spatial được tính riêng cho từng histogram vùng 72D rồi lấy trung bình ba khoảng cách. Cách làm này giữ ý nghĩa mỗi vùng đã được chuẩn hóa L1 riêng, thay vì coi toàn bộ 216 thành phần là một phân bố tổng bằng 1.

Chi-square phù hợp với cách biểu diễn phân bố của hệ thống vì xét chênh lệch tương đối theo từng ô. Euclidean hoặc Manhattan cũng có thể dùng cho histogram; Euclidean nhấn mạnh bình phương chênh lệch, còn Manhattan cộng độ lệch tuyệt đối. Chúng không sử dụng cùng cơ chế chia cho khối lượng ô như Chi-square. Lựa chọn hiện tại là một cách kết hợp phù hợp với dữ liệu histogram, không phải khẳng định ưu thế tuyệt đối trên mọi tập ảnh.

### 4.3.2. Khoảng cách Euclidean

GLCM, Gabor, Silhouette, Hu và HOG sử dụng khoảng cách Euclidean:


$$
d_2(a,b)=\sqrt{\sum_{i=1}^d(a_i-b_i)^2}
$$

(4.2)


d là số chiều của bộ đặc trưng tương ứng; a_i và b_i là hai giá trị được dùng so sánh tại cùng chỉ số. Các hiệu được bình phương, cộng trên toàn vector rồi lấy căn bậc hai. Kết quả là một số không âm, tăng khi nhiều thành phần khác nhau hoặc một số thành phần chênh lệch lớn.

Đối với GLCM/Gabor/Hu, a và b là vector sau StandardScaler. Silhouette giữ tỷ lệ chiếm diện tích; HOG giữ các giá trị sau L2-Hys. Chuẩn hóa là cần thiết để các đại lượng số khác thang không bị so sánh như thể có cùng ý nghĩa. Riêng các z có thể âm nên không được đưa vào công thức Chi-square dành cho histogram không âm.

### 4.3.3. Khoảng cách của từng nhóm thuộc tính

Các khoảng cách riêng được kết hợp thành ba đại lượng màu sắc, kết cấu và hình dạng:


$$
d_C=0.90d_{Global}+0.10\frac{d_{Spatial,0}+d_{Spatial,1}+d_{Spatial,2}}3
$$

(4.3)



$$
d_T=0.20d_{GLCM}+0.80d_{Gabor}
$$

(4.4)



$$
d_S=0.72d_{Silhouette}+0.10d_{Hu}+0.18d_{HOG}
$$

(4.5)


d_Global là Chi-square toàn cục; d_Spatial,r là Chi-square vùng r. Các d còn lại là Euclidean của bộ tương ứng. Những hệ số ở vế phải là trọng số hiện được sử dụng: Global/Spatial=0,90/0,10; GLCM/Gabor=0,20/0,80; Silhouette/Hu/HOG=0,72/0,10/0,18. LBP có trọng số 0 nên không tạo đóng góp vào d_T. Đây là các hệ số kết hợp khoảng cách, khác với trọng số Saturation của từng pixel hoặc hệ số làm trơn Hue.

Tách ba nhóm thay vì ghép toàn bộ 3537 giá trị để tính một Euclidean duy nhất giúp giữ phép đo thích hợp cho từng dạng dữ liệu và điều chỉnh rõ mức ảnh hưởng của từng nguồn thông tin. HOG có 2916 chiều, lớn hơn nhiều các bộ khác; nếu ghép trực tiếp, độ dài và thang vector có thể làm vai trò của các bộ không còn theo ý định thiết kế. Cách kết hợp từng nhóm có khả năng giải thích tốt hơn, nhưng vẫn phụ thuộc trọng số và thang khoảng cách; những trọng số hiện tại chưa được xem là tối ưu chung.

## 4.4. Xác định độ tương đồng tổng hợp

### 4.4.1. Chuẩn hóa khoảng cách

Ba khoảng cách d_C,d_T,d_S vẫn có thang giá trị khác nhau. Hệ thống xác định một mốc phân vị 95% cho mỗi nhóm từ khoảng cách giữa các cặp ảnh trong tập lưu trữ. Phân vị p95_g là mức mà xấp xỉ 95% khoảng cách mẫu của nhóm g không vượt quá nó. Các mốc được ước lượng từ tối đa 20000 cặp ảnh khác nhau, không lặp, với hạt giống ngẫu nhiên 42; chúng không dùng độ phù hợp đã gán cho ảnh truy vấn.

Khoảng cách được đưa về [0,1] bằng:


$$
\widehat d_g=\operatorname{clip}\left(\frac{d_g}{p95_g+\epsilon},0,1\right),\quad g\in\{C,T,S\}
$$

(4.6)


d_g lấy từ phép kết hợp ở mục 4.3.3; p95_g lấy từ thống kê đã xác định của tập lưu trữ; ε=10⁻¹⁰ là hằng ổn định. Hàm giới hạn nhận 0 khi đầu vào nhỏ hơn 0, giữ giá trị trong khoảng và nhận 1 khi đầu vào lớn hơn 1. Các mốc thực tế của cấu hình được trình bày ở Bảng 4.2.

**Bảng 4.2. Các mốc p95 dùng chuẩn hóa khoảng cách nhóm.**


|Nhóm|p95|
|---|---|
|Màu sắc|0.914378307|
|Kết cấu|11.478437055|
|Hình dạng|4.956060974|


Việc dùng phân vị giảm tác động của một vài khoảng cách cực lớn so với lấy giá trị lớn nhất làm mốc. Tuy nhiên, các khoảng cách từ p95 trở lên đều về 1, nên không còn phân biệt ở vùng bão hòa. Phương pháp giữ thứ tự nội nhóm trong vùng chưa bị giới hạn, không bảo toàn mọi khác biệt trên toàn miền. Mốc p5 cũng được lưu để mô tả phân bố nhưng không được trừ trong phép chuẩn hóa hiện tại, nhờ đó khoảng cách thật bằng 0 vẫn về 0 mà không tạo một vùng gần nhất cùng bị cắt về 0.

Chuẩn hóa khoảng cách khác với StandardScaler: StandardScaler cân từng chiều trước khi đo, còn p95 cân khoảng cách cấp nhóm sau khi kết hợp. Hai bước này bổ sung cho nhau để các nhóm có thể tham gia cùng một công thức tổng hợp.

### 4.4.2. Xác định trọng số các nhóm thuộc tính

Trọng số cơ sở của màu sắc, kết cấu và hình dạng lần lượt là 0,40;0,30;0,30. Chất lượng mặt nạ ảnh truy vấn q được đưa vào trọng số hình dạng rồi chuẩn hóa lại:


$$
(W_C,W_T,W_S)=\frac{(0.40,0.30,0.30q)}{0.70+0.30q}
$$

(4.7)


q lấy từ quy trình ở mục 3.3.3 và được giới hạn trong [0,1]. Khi q=1, các trọng số hiệu dụng W bằng bộ cơ sở. Khi q giảm, Shape giảm tương đối và Color/Texture tăng sau chia tổng. Quy tắc nhằm giảm ảnh hưởng hình thể khi mặt nạ có dấu hiệu nhỏ, phân mảnh hoặc chiếm nhiều phần biên; nó không dùng nhãn loài.

q chỉ là chỉ số theo quy tắc nên không bảo đảm giảm Shape luôn làm kết quả tốt hơn. Mặt nạ sai còn có thể làm biến đổi màu sắc và kết cấu. Vì vậy bộ trọng số này được mô tả như cấu hình đang sử dụng, với hiệu quả tổng quát cần được xác nhận trên dữ liệu đánh giá phù hợp.

### 4.4.3. Tính điểm tương đồng

Ba khoảng cách đã chuẩn hóa được kết hợp thành khoảng cách tổng hợp, rồi chuyển thành điểm tương đồng:


$$
D=W_C\widehat d_C+W_T\widehat d_T+W_S\widehat d_S,\quad S=\operatorname{clip}(1-D,0,1)
$$

(4.8)



$$
S_g=\operatorname{clip}(1-\widehat d_g,0,1)
$$

(4.9)


D là tổng có trọng số; S là điểm dùng xếp hạng, còn S_g là điểm riêng từng nhóm để diễn giải kết quả. Các giá trị được giới hạn trong [0,1] và hiển thị dưới dạng phần trăm. Khi khoảng cách thấp hơn, S cao hơn. Vì tổng W bằng 1, S cũng tương ứng với tổng có trọng số của ba điểm nhóm trong sai số tính toán.

Điểm này không phải xác suất hai ảnh thuộc cùng loài, cũng không phải tỷ lệ pixel giống nhau. Nó là thang điểm do những bộ đặc trưng, phép đo và tham số kết hợp đã xác định tạo ra. Ý nghĩa của việc một ảnh được xếp cao cần được đọc cùng các điểm nhóm và nội dung ảnh.

## 4.5. Xếp hạng và truy xuất kết quả

Hệ thống đọc các bản ghi đặc trưng có phiên bản phù hợp, tạo các vector số thực tương ứng rồi so sánh với ảnh truy vấn. Mỗi ảnh nhận bảy khoảng cách bộ, ba khoảng cách nhóm và một điểm tổng hợp. Các ứng viên được sắp theo S giảm dần và lấy năm ảnh đầu tiên; nếu tập lưu trữ có ít hơn năm ảnh hợp lệ thì chỉ trả số lượng hiện có.

![Hình 4.2. Quy trình tính độ tương đồng và xếp hạng từ các vector đặc trưng.](figures/04_02_tuong_dong_xep_hang.png)

Phương pháp hiện tại quét toàn bộ tập lưu trữ, không phân cụm hoặc dùng chỉ mục láng giềng gần đúng. Với N ảnh và chi phí vector xấp xỉ d, phần so sánh có độ phức tạp O(Nd), phần sắp xếp O(N log N). Cách làm này thuận lợi cho kiểm chứng từng đóng góp và phù hợp quy mô hiện tại 1402 ảnh, nhưng thời gian và lượng dữ liệu cần đọc tăng khi N lớn.

Khi mở rộng, có thể khảo sát tính toán theo lô hoặc cơ chế tạo tập ứng viên rồi xếp hạng lại. Những hướng này cần kiểm tra khả năng giữ các ảnh tốt theo hàm điểm cuối, vì một chỉ mục Euclidean trên vector ghép không tự động tương đương tổ hợp Chi-square, Euclidean, p95 và W(q) hiện có. Chúng chưa được tính là chức năng đã triển khai trong kết quả của chương này.

## 4.6. Minh họa quá trình truy vấn ảnh

### 4.6.1. Ảnh truy vấn và kết quả tiền xử lý

Ví dụ xuyên suốt là ảnh chim đỏ có mào, ký hiệu Q1. Ảnh được lấy từ hình minh họa trong tài liệu nguồn; không có tệp trùng byte với ảnh nguồn hoặc PNG của tập lưu trữ tại lần đối chiếu. Tuy nhiên chưa loại trừ mọi biến thể cắt ảnh hoặc nén lại, và ảnh này từng được xem trong quá trình xây dựng. Vì vậy đây là minh họa quy trình, không phải mẫu kiểm tra độc lập để ước lượng độ chính xác.

Ảnh nguồn có kích thước 492 × 322 pixel. Vùng bird được chọn có độ tin cậy khoảng 0,9569; mặt nạ sạch có 27376 pixel, tỷ lệ 0,1728 và một thành phần liên thông đáng kể. q gần bằng 1. Khung cắt có đệm là (115,0,492,322), thu phóng theo hệ số khoảng 0,5942 thành 224 × 191 rồi đặt vào canvas 224 × 224 tại độ lệch (0,16). Mặt nạ cuối có 9650 pixel, giữ hướng ảnh không lật ngang.

Hình 3.3 thể hiện ảnh gốc, mặt nạ và ảnh chuẩn hóa của Q1. q cao cho biết các điều kiện quy mô, liên thông và tỷ lệ biên đạt mức thuận lợi theo quy tắc; nó không xác nhận rằng mọi phần đuôi hoặc chân đều được phân đoạn hoàn hảo.

### 4.6.2. Kết quả trích xuất đặc trưng

**Bảng 4.3. Những kết quả trung gian đại diện của bảy bộ trên Q1.**


|Bộ|Dữ liệu đại diện|Số thành phần|
|---|---|---|
|Global HSV|Bin 287 sau L1≈0.051630|288|
|Spatial HSV|Ba vùng có4283,3954,1413 pixel chim|216|
|GLCM|Contrast Mean thô≈5.055533|10|
|Gabor|18 cặp Mean/Std tại ba λ và sáu θ|36|
|Silhouette|Ô(3,3)=0.74609375|64|
|Hu|φ1≈0.328548229; z1≈-1.135887|7|
|HOG|81 khối; pixel minh họa thuộc bin 6|2916|


Những giá trị này liên hệ trực tiếp với các bảng và hình Chương 3. Toàn bộ 3537 thành phần dùng so sánh được lưu trong bảng số liệu kèm theo; ở mục này, chúng được dùng cùng vector thực của ảnh hạng 1, mã 478, để minh họa phép tính. GLCM, Gabor và Hu dưới đây là giá trị z sau chuẩn hóa, không trộn với các giá trị thô trong bảng trích xuất.

### 4.6.3. Minh họa tính khoảng cách trực tiếp từ hai vector

**a. GLCM: sử dụng đầy đủ mười thành phần**

Gọi a_i là GLCM của Q1 và b_i là GLCM của ảnh 478, cùng sau StandardScaler. Mỗi hàng ở Bảng 4.4 tạo hiệu δ_i=a_i−b_i và bình phương δ_i². Các giá trị trình bày đã làm tròn; phép cộng trong chương trình dùng độ chính xác đầy đủ.

**Bảng 4.4. Tính Euclidean từ hai vector GLCM thực tế.**


|Thành phần|Q1: a_i|Ảnh 478: b_i|δ_i=a_i−b_i|δ_i²|
|---|---|---|---|---|
|Contrast Mean|-0.745997|-0.935112|0.189115|0.035765|
|Contrast Std|-0.583173|-1.037811|0.454638|0.206696|
|Energy Mean|0.041206|0.470448|-0.429242|0.184249|
|Energy Std|1.209959|2.576329|-1.366370|1.866968|
|Homogeneity Mean|0.202657|0.387804|-0.185147|0.034279|
|Homogeneity Std|1.029948|1.912486|-0.882538|0.778873|
|Correlation Mean|-0.297558|-0.555748|0.258190|0.066662|
|Correlation Std|0.781778|0.314317|0.467461|0.218520|
|Entropy Mean|-0.830802|-1.504633|0.673831|0.454048|
|Entropy Std|0.846545|1.040786|-0.194241|0.037730|



$$
A_G=(0.1891150)^2+(0.4546379)^2+(-0.4292425)^2+(-1.3663704)^2 \\ +(-0.1851468)^2+(-0.8825381)^2+(0.2581898)^2+(0.4674609)^2 \\ +(0.6738310)^2+(-0.1942413)^2 \\ A_G=3.8837897487 \\ d_{GLCM}=\sqrt{A_G}=\sqrt{3.8837897487}=1.970733302
$$

(4.10)


Tổng bình phương của mười hiệu là A_G=3.8837897487; lấy căn thu d_GLCM=1.970733302. Trong công thức thay số, các hiệu được giữ 7 chữ số thập phân để nhìn rõ phép tính; tổng chính xác lấy từ các giá trị đầy đủ trong bảng dữ liệu số.

**b. Hu Moments: sử dụng đầy đủ bảy thành phần**

Ở đây các a_i,b_i là bảy giá trị Hu sau signed-log và StandardScaler. Bảng 4.5 minh họa lại từng phép trừ, bình phương và tổng, tránh nhầm với khoảng cách giữa các φ gốc rất khác thang.

**Bảng 4.5. Tính Euclidean từ hai vector Hu thực tế.**


|Thành phần|Q1: a_i|Ảnh 478: b_i|δ_i=a_i−b_i|δ_i²|
|---|---|---|---|---|
|Hu 1|-1.135887|-1.092308|-0.043579|0.001899|
|Hu 2|-1.172991|-0.886335|-0.286656|0.082172|
|Hu 3|-0.535728|-1.546340|1.010612|1.021338|
|Hu 4|-1.221011|-1.811051|0.590040|0.348147|
|Hu 5|0.408694|0.261140|0.147554|0.021772|
|Hu 6|0.440346|0.376383|0.063964|0.004091|
|Hu 7|0.803940|0.648357|0.155584|0.024206|



$$
A_H=(-0.0435786)^2+(-0.2866560)^2+(1.0106125)^2+(0.5900402)^2 \\ +(0.1475542)^2+(0.0639636)^2+(0.1555835)^2 \\ A_H=1.5036256105 \\ d_{HU}=\sqrt{A_H}=\sqrt{1.5036256105}=1.226224127
$$

(4.11)


**c. Global HSV và Spatial HSV**

Với histogram, đóng góp của mỗi thành phần là 0,5(a_i−b_i)²/(a_i+b_i+10⁻¹⁰), không chỉ bình phương hiệu. Bảng 4.6 chọn một số thành phần có đóng góp rõ để minh họa; khoảng cách cuối vẫn được tính từ toàn bộ vector.

**Bảng 4.6. Một số thành phần Global HSV của Q1 và ảnh 478.**


|i|a_i|b_i|δ_i|Đóng góp Chi-square|
|---|---|---|---|---|
|22|0.0289723|0.0032533|0.0257191|0.010263117|
|266|0.0037666|0.0253566|-0.0215900|0.008002665|
|9|0.0322268|0.0723345|-0.0401077|0.007692264|
|6|0.0528680|0.0200344|0.0328336|0.007393778|



$$
t_{22}=\frac12\frac{(0.028972326-0.003253266)^2}{0.028972326+0.003253266+10^{-10}}=0.010263117 \\ d_{Global}=\sum_{i=0}^{287}t_i=0.109904166
$$

(4.12)


**Bảng 4.7. Thành phần Spatial HSV đại diện ở ba vùng.**


|Vùng|i trong vùng|a_i|b_i|Đóng góp Chi-square|
|---|---|---|---|---|
|0|63|0.0021115|0.0345238|0.014338098|
|0|69|0.0487089|0.0886217|0.005799984|
|1|3|0.2445682|0.0782666|0.042833390|
|1|9|0.1238706|0.0235353|0.034147790|
|2|4|0.1244946|0.0033358|0.057417740|
|2|69|0.0682420|0.2203518|0.040086443|



$$
d_{Spatial}=\frac{0.041058897+0.222154376+0.382331586}3=0.215181620
$$

(4.13)


Chỉ số vùng được quy ước 0,1,2 theo trái, giữa, phải. Mỗi khoảng cách vùng sử dụng đủ 72 thành phần; phép lấy trung bình diễn ra sau khi đã cộng Chi-square riêng từng vùng. Các hàng đại diện trong bảng không đủ để tự thay thế ba phép tính đầy đủ.

**d. Gabor, Silhouette và HOG**

**Bảng 4.8. Một số thành phần Euclidean của ba bộ còn lại.**


|Bộ / chỉ số|a_i|b_i|δ_i²|
|---|---|---|---|
|Gabor / 30|-1.0858977|-0.0817685|1.008275423|
|Gabor / 31|-1.1831244|-0.2698162|0.834131820|
|Gabor / 9|-0.6908962|-1.3539319|0.439616406|
|Gabor / 8|-0.6052319|-1.2568575|0.424615966|
|Silhouette / 45|0.6015625|0.0000000|0.361877441|
|Silhouette / 44|0.6132812|0.0234375|0.347915649|
|Silhouette / 9|0.7421875|0.1601562|0.338760376|
|Silhouette / 37|0.9023438|0.3945312|0.257873535|
|HOG / 1602|1.0000000|0.0089569|0.982166351|
|HOG / 27|0.7071068|0.0000000|0.499999983|
|HOG / 28|0.7071068|0.0000000|0.499999983|
|HOG / 2859|0.6882758|0.0000000|0.473723514|


Gabor: tổng δ²=5.005948466, d=√(5.005948466)=2.237397700. Silhouette: tổng δ²=2.106048584, d=√(2.106048584)=1.451223134. HOG: tổng δ²=38.337623539, d=√(38.337623539)=6.191738329.

Các số bình phương trong bảng chỉ là một phần của tổng. Gabor dùng đủ 36 thành phần sau StandardScaler; Silhouette dùng 64 tỷ lệ; HOG dùng 2916 giá trị sau chuẩn hóa khối. Chỉ số HOG có thể được truy ngược về khối, ô và hướng bằng công thức ở mục 3.4.7. Việc tính lại độc lập từ toàn bộ vector cho khoảng cách trùng kết quả của hệ thống trong sai số số học.

### 4.6.4. Minh họa tính độ tương đồng tổng hợp

Từ các khoảng cách vừa xác định, quá trình tính cho ảnh 478 gồm các bước liên tiếp dưới đây.


$$
d_C=0.90\cdot0.109904166+0.10\cdot0.215181620=0.120431912 \\ d_T=0.20\cdot1.970733302+0.80\cdot2.237397700=2.184064820 \\ d_S=0.72\cdot1.451223134+0.10\cdot1.226224127+0.18\cdot6.191738329=2.282015968
$$

(4.14)



$$
\widehat d_{C}=\frac{0.120431912}{0.914378307+10^{-10}}=0.131709065 \\ \widehat d_{T}=\frac{2.184064820}{11.478437055+10^{-10}}=0.190275454 \\ \widehat d_{S}=\frac{2.282015968}{4.956060974+10^{-10}}=0.460449534
$$

(4.15)



$$
q\approx1,\quad (W_C,W_T,W_S)=\frac{(0.40,0.30,0.30\cdot1)}{0.70+0.30\cdot1}=(0.40,0.30,0.30)
$$

(4.16)



$$
D=0.40\cdot0.131709065+0.30\cdot0.190275454+0.30\cdot0.460449534=0.247901122 \\ S=1-0.247901122=0.752098878\approx75.21\%
$$

(4.17)


Cả ba khoảng cách chưa vượt p95 nên không bị bão hòa. Các đóng góp vào D lần lượt là màu sắc 0.052683626, kết cấu 0.057082636, hình dạng 0.138134860; tổng bằng 0.247901122. q có sai số số học rất nhỏ quanh 1 nên W được biểu diễn theo giá trị 0.40/0.30/0.30.

Giá trị cuối S≈75,21% là điểm dùng so sánh ảnh 478 với các ứng viên khác. Số hiển thị được làm tròn sau khi xếp hạng, không làm tròn khoảng cách ở các bước trung gian. Nó chỉ có ý nghĩa theo hàm điểm của hệ thống, không phải xác suất nhận dạng đúng loài.

### 4.6.5. Kết quả truy xuất Top 5

![Hình 4.3. Ảnh truy vấn Q1 và năm kết quả theo thứ hạng thực tế.](figures/ket_qua_Q1.png)

**Bảng 4.9. Điểm thành phần và điểm tổng hợp của Top-5 đối với Q1.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 478|86.83|80.97|53.96|75.21|
|2 / 487|80.45|82.22|50.66|72.04|
|3 / 493|82.26|81.66|46.23|71.27|
|4 / 483|82.14|76.22|48.57|70.29|
|5 / 1049|72.90|79.59|54.44|69.37|


Để giải thích ảnh 478 đứng trên ảnh 487, cần xem mức chênh lệch có trọng số chứ không chỉ một điểm riêng. Ảnh hạng 2 có điểm kết cấu cao hơn một chút, nhưng hạng 1 thuận lợi hơn về màu sắc và hình dạng. Bảng 4.10 trình bày đóng góp vào chênh lệch điểm tổng, đơn vị điểm phần trăm.

**Bảng 4.10. Đóng góp của từng nhóm vào lợi thế của hạng 1 so với hạng 2.**


|Nhóm|W × (S_hạng1 − S_hạng2)|Đóng góp (điểm %)|
|---|---|---|
|Màu sắc|0.025528778|+2.552878|
|Kết cấu|-0.003728003|-0.372800|
|Hình dạng|0.009880218|+0.988022|
|Tổng|0.031680993|+3.168099|


Màu sắc tạo lợi thế 2.5529 điểm %, hình dạng 0.9880 điểm %, trong khi kết cấu làm giảm 0.3728 điểm %. Tổng chênh lệch bằng 3.1681 điểm %, đúng bằng 75.2099−72.0418. Như vậy ảnh 478 đứng đầu không phải vì cao hơn ở mọi thuộc tính, mà vì tổng có trọng số thuận lợi hơn.

Quan sát hình cho thấy các ảnh đầu có tông đỏ/nâu đỏ, vùng mặt sẫm và cấu trúc mào–thân–đuôi tương đối gần Q1, nhưng khác độ nghiêng thân và hướng đuôi. Ảnh thứ năm có vùng đỏ/cam và cánh sẫm, dù mang metadata khác nhóm bốn ảnh đầu. Đây là nhận xét thị giác mô tả, không phải kết quả chấm mức phù hợp độc lập. Thuật toán tính trực tiếp phân bố màu, đáp ứng kết cấu và hình học, chứ chưa đo riêng màu mỏ hoặc độ dài từng bộ phận giải phẫu.

## 4.7. Đánh giá kết quả đạt được

### 4.7.1. Đánh giá khả năng đáp ứng bài toán

Hệ thống đã thực hiện được chuỗi xử lý từ ảnh đầu vào đến năm ảnh kết quả: xác định vùng chim, chuẩn hóa bố cục, trích bảy bộ đặc trưng, quản trị vector cùng thông tin ảnh, tính độ tương đồng và xếp hạng giảm dần. Các ảnh không có vùng chim hợp lệ được ghi nhận lỗi thay vì tạo mặt nạ hoặc vector tùy ý.

Bộ kiểm thử phần mềm gồm 82 trường hợp đã đạt trong vòng kiểm chứng dữ liệu trước. Ba ảnh được trích lại cho vector trùng dữ liệu đã lưu ở độ chính xác float32. Với Q1, phép tính độc lập trên toàn tập 1402 ảnh và truy vấn thực tế cùng cho Top-5 [478,487,493,483,1049]; sai số khoảng cách nhóm lớn nhất khoảng 3,6×10⁻¹⁵. Những kết quả này xác nhận tính nhất quán triển khai và lưu trữ, không phải 82 đánh giá chất lượng thị giác.

### 4.7.2. Đánh giá chất lượng truy xuất

Để quan sát hành vi trên những ngoại hình khác nhau, năm trường hợp Q1–Q5 được minh họa bằng ảnh lấy từ tài liệu nguồn, giữ cùng tập lưu trữ, trọng số và thống kê. Các trường hợp gồm chim đỏ có mào, chim màu xanh nổi bật, chim nhiều mảng màu, chim có hoa văn sọc và chim cổ/chân dài. Q1 đã phân tích đầy đủ ở mục 4.6; các trường hợp còn lại được thể hiện dưới đây.

Những ví dụ này không được chọn ngẫu nhiên, ảnh từng xuất hiện trong tài liệu và chưa có người chấm mức phù hợp độc lập. Do đó chúng được dùng để nhận xét định tính, không dùng để tính Precision, Recall, mAP hoặc nDCG. Sự khác nhau về metadata loài không được coi là nhãn không phù hợp. Một trường hợp bổ sung Q6 cho vector tự khớp với ảnh đang lưu được tách sang phụ lục kiểm chứng, không đưa vào năm ví dụ chất lượng ảnh mới.

**Trường hợp Q2: Chim có màu xanh nổi bật.**

![Hình 4.4. Ảnh truy vấn Q2 và Top-5 thực tế.](figures/ket_qua_Q2.png)

**Bảng 4.11. Điểm tương đồng của trường hợp Q2.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 1192|72.34|57.05|39.88|58.01|
|2 / 1169|66.06|65.68|27.55|54.39|
|3 / 997|63.37|60.35|31.18|52.81|
|4 / 979|51.57|56.18|51.06|52.80|
|5 / 1344|58.14|56.37|38.41|51.69|


Các ảnh đầu có vùng xanh hoặc xanh sẫm trên lưng/cánh, nhưng phần bụng, chiều dài đuôi và kiểu mỏ khác ảnh truy vấn. Với ảnh 1192, điểm màu khoảng 72,34% lớn hơn điểm hình dạng 39,88%; kết cấu 57,05% nằm giữa. Có thể quan sát hệ thống giữ được một phần tông xanh nhưng chưa tạo một danh sách đồng nhất về hình thể.

**Trường hợp Q3: Chim có nhiều mảng màu.**

![Hình 4.5. Ảnh truy vấn Q3 và Top-5 thực tế.](figures/ket_qua_Q3.png)

**Bảng 4.12. Điểm tương đồng của trường hợp Q3.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 1035|34.43|80.28|60.31|55.95|
|2 / 1031|45.68|78.19|45.29|55.31|
|3 / 1231|39.36|74.00|56.54|54.91|
|4 / 1025|36.44|74.02|56.92|53.86|
|5 / 1010|33.84|76.28|58.13|53.86|


Ảnh truy vấn có đầu xanh, lưng xanh/vàng và bụng đỏ. Các kết quả đầu giữ một phần vùng bụng đỏ/hồng và thân có tương phản, nhưng nhiều ảnh thiếu mảng xanh/vàng. Ảnh 1035 chỉ có điểm màu 34,43%, trong khi kết cấu 80,28% và hình dạng 60,31% đưa điểm tổng lên 55,95%. Đây là ví dụ màu tổng hợp và cấu trúc gần nhau chưa đủ giữ đúng bố trí nhiều mảng màu.

**Trường hợp Q4: Chim có hoa văn sọc.**

![Hình 4.6. Ảnh truy vấn Q4 và Top-5 thực tế.](figures/ket_qua_Q4.png)

**Bảng 4.13. Điểm tương đồng của trường hợp Q4.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 558|74.32|35.09|35.04|50.77|
|2 / 821|71.77|29.30|41.27|49.88|
|3 / 451|77.17|36.14|22.27|48.39|
|4 / 444|74.38|29.08|32.18|48.13|
|5 / 1241|55.17|48.27|38.34|48.05|


Ảnh truy vấn có các sọc đen/trắng khá rõ. Nhiều kết quả có tông nâu/xám hoặc hoa văn dạng vảy, không trùng đúng kiểu sọc. Ở ảnh 558, màu 74,32% nhưng kết cấu 35,09% và hình dạng 35,04%, nên tổng chỉ 50,77%. Sự khác biệt giữa sọc và vảy cho thấy các thống kê tổng hợp chưa bảo đảm phân biệt đầy đủ kiểu vân lông.

**Trường hợp Q5: Chim cổ và chân dài.**

![Hình 4.7. Ảnh truy vấn Q5 và Top-5 thực tế.](figures/ket_qua_Q5.png)

**Bảng 4.14. Điểm tương đồng của trường hợp Q5.**


|Hạng / mã ảnh|Màu sắc (%)|Kết cấu (%)|Hình dạng (%)|Tổng (%)|
|---|---|---|---|---|
|1 / 377|63.82|63.16|36.93|55.55|
|2 / 93|62.47|59.99|39.90|54.96|
|3 / 15|64.61|59.98|36.99|54.94|
|4 / 130|61.52|60.07|38.07|54.05|
|5 / 1206|60.14|57.71|42.24|54.04|


Ảnh truy vấn có cổ dài, mỏ dài và chân mảnh; các kết quả có phần tông xám/nâu tương tự nhưng nhiều ảnh thân ngắn, cổ gọn. Ảnh 377 đứng đầu với màu 63,82%, kết cấu 63,16%, hình dạng 36,93%, tổng 55,55%. Đây là trường hợp truy xuất chưa tốt theo đặc điểm hình thể nổi bật: các điểm màu/kết cấu đã bù cho sai khác lớn về cổ và thân. Khác tư thế so với tập ảnh chụp ngang cũng làm việc đối chiếu khó hơn.

Qua các ví dụ, hệ thống có khả năng tìm những ảnh gần về thành phần màu và một phần cấu trúc, nhưng các yếu tố này chưa luôn cân bằng theo cảm nhận người xem. Kết quả với chim cổ dài hoặc nhiều mảng màu cho thấy việc dùng thống kê tổng hợp có thể đánh mất những quan hệ bộ phận nổi bật. Tỷ lệ kết quả quan sát phù hợp không được suy thành độ chính xác tổng quát khi chưa có tiêu chuẩn và tập đánh giá độc lập.

Các thí nghiệm của bộ dữ liệu và cấu hình cũ được lưu ở phụ lục kỹ thuật với điều kiện thực nghiệm riêng. Chúng không được dùng thay cho số đo chất lượng của tập 1402 ảnh hiện tại. Đặc biệt, mức phù hợp dựa trên cùng loài và mức tương đồng ngoại hình là hai tiêu chí khác nhau.

### 4.7.3. Đánh giá hiệu năng

**Bảng 4.15. Thời gian xử lý được ghi nhận với truy vấn minh họa Q1.**


|Công đoạn|Thời gian (ms)|Phạm vi|
|---|---|---|
|Nạp mô hình|1993.28|Khởi tạo, chưa gồm suy luận.|
|Phân đoạn lần đầu|2666.03|Có khởi tạo bộ suy luận của lần chạy.|
|Làm sạch/cắt/chuẩn hóa ảnh|18.51|Sau khi có mặt nạ, chưa trích đặc trưng.|
|Trích bảy bộ đặc trưng|20.38|Trên ảnh đã chuẩn hóa, LBP tắt.|
|Chuẩn hóa các đại lượng số|9.84|Áp tham số đã xác định, không fit.|
|Đọc tập vector|870.55|Đọc 1402 ảnh/vector, chưa tính khoảng cách.|
|So sánh/xếp hạng|92.49|Trung bình 5 lần trên vector đã nạp.|
|Toàn truy vấn minh họa|7262.67|Có tiếp nhận, các khối xử lý, DB và lưu ảnh kết quả.|


Phân đoạn và khởi tạo mô hình chiếm thời gian đáng kể so với trích xuất đặc trưng trên ảnh đã chuẩn hóa. Việc đọc toàn bộ vector từ cơ sở dữ liệu cũng lớn hơn riêng phần so sánh trong lần đo. Khi tăng số ảnh, quét toàn bộ và truyền dữ liệu là các thành phần cần chú ý; khi tăng số người dùng, chi phí phân đoạn và chia sẻ mô hình cũng cần được khảo sát.

Các thời gian thuộc những phạm vi đo được ghi rõ: trích xuất không bao gồm YOLO, so sánh không bao gồm đọc cơ sở dữ liệu, còn số đo toàn truy vấn có cả các công đoạn và lưu ảnh minh họa. Không cộng các phép đo từ lần chạy khác nhau để suy ra một thời gian tổng mới. Trung bình năm lần so sánh trên cùng dữ liệu không phải phân vị 95% thời gian đáp ứng hay thông lượng nhiều người dùng. Chưa có cơ sở thống kê để coi chênh lệch vài mili giây là cải thiện chắc chắn.

### 4.7.4. Ưu điểm và hạn chế

Ưu điểm của phương pháp là biểu diễn được nhiều khía cạnh nội dung và có khả năng giải thích. Có thể truy ngược một histogram về vùng màu, một giá trị Gabor về thang/hướng, một ô Silhouette về vùng chiếm diện tích, hoặc một thành phần HOG về khối/ô/hướng. Ba nhóm khoảng cách và trọng số cho phép giải thích vì sao một ảnh đứng trên ảnh khác, thay vì chỉ đưa ra một điểm không rõ nguồn gốc. Cơ sở dữ liệu liên kết được ảnh với các biểu diễn và hỗ trợ bổ sung, kiểm tra, khôi phục dữ liệu.

Hạn chế đầu tiên là phụ thuộc phân đoạn: nền sót, chân hoặc đuôi bị cắt sẽ thay đổi nhiều bộ đặc trưng cùng lúc. Tư thế chụp chéo, hướng đầu và đuôi vểnh làm các vị trí màu, lưới và gradient thay đổi dù cùng một kiểu ngoại hình. EXIF được xử lý để giữ hướng hiển thị, nhưng hệ thống chưa tự phân đoạn riêng đầu, mỏ, cánh hoặc đuôi nhằm so sánh từng bộ phận.

Ánh sáng có thể làm thay đổi H,S,V và độ tương phản; giảm độ phân giải hoặc thống kê toàn vùng có thể làm mất vân lông nhỏ. Các bộ có phần giao nhau về thông tin: GLCM/Gabor cùng mô tả kết cấu; Silhouette/Hu/HOG cùng chịu ảnh hưởng đường bao nhưng giữ các cấu trúc khác nhau. Sự giao nhau không tự chứng minh một bộ vô ích, song cần được khảo sát bằng thí nghiệm loại thành phần trên tập đánh giá thích hợp.

Cuối cùng, trọng số và tham số hiện tại chưa được xác nhận tối ưu trên tập độc lập. Phương pháp quét toàn bộ hạn chế khi số lượng ảnh tăng. Các minh họa định tính và kiểm thử nhất quán chưa cung cấp một ước lượng đầy đủ về mức phù hợp thị giác trong mọi tình huống. Đây là những giới hạn cần được xem xét trước khi mở rộng kết luận hoặc chốt loại đặc trưng.

## 4.8. Kết luận chương

Chương 4 đã xây dựng quy trình tìm kiếm ảnh chim dựa trên các đặc trưng được trích xuất và lưu trữ ở Chương 3. Sơ đồ khối cùng dữ liệu vào/ra làm rõ yêu cầu 4a; ví dụ Q1 với các vector thực, phép đo và công thức thay số đáp ứng yêu cầu 4b; các minh họa đa dạng, kết quả kiểm chứng, thời gian và phân tích giới hạn cung cấp cơ sở đánh giá theo yêu cầu 4c.

Kết quả cho thấy hệ thống hoạt động nhất quán từ ảnh mới đến Top-5 và giải thích được đóng góp của các nhóm nội dung. Mức tương đồng theo cảm nhận trên toàn bộ các tình huống vẫn cần tập đánh giá độc lập. Vì vậy, kết luận tập trung vào khả năng triển khai, quản trị và diễn giải truy xuất, không khẳng định hiệu quả tối ưu hoặc độ chính xác cao khi chưa có số đo phù hợp.
