[B0002] HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG

[B0003] KHOA CÔNG NGHỆ THÔNG TIN 1

[B0007] BÁO CÁO BÀI TẬP LỚN

[B0008] HỌC PHẦN: HỆ CƠ SỞ DỮ LIỆU ĐA PHƯƠNG TIỆN

[B0009] MÃ HỌC PHẦN: INT1418

[B0012] ĐỀ TÀI: Xây dựng hệ CSDL lưu trữ và tìm kiếm ảnh chim

[B0015] Các sinh viên thực hiện:

[B0016] B23DCCN105 Đỗ Trí Cương

[B0017] B23DCCN175 Ngô Minh Đức

[B0018] B23DCCN035 Nguyễn Nhật Anh

[B0020] Tên nhóm: 18

[B0021] Tên lớp: INT1418-20261-02

[B0024] Giảng viên hướng dẫn: TS. Nguyễn Đình Hoá

[B0025] HÀ NỘI 2026

[B0027] MỤC LỤC

[B0028] MỤC LỤC 2

[B0029] DANH MỤC CÁC TỪ VIẾT TẮT 3

[B0030] Yêu Cầu 4

[B0031] CHƯƠNG 1. Bộ Dữ liệu ảnh thu thập và Đặc điểm giống và khác  nhau giữa các con trong bộ dữ liệu đã thu thập 5

[B0032] 1.1 Tổng quan về bộ dữ liệu ảnh 5

[B0033] 1.2 Các đặc điểm giống nhau của các con chim trong bộ dữ liệu 5

[B0034] 1.2.1 Sự tương đồng về cấu trúc cơ thể 5

[B0035] 1.2.2 Sự tương đồng về tư thế và cách bố trí đối tượng trong ảnh 6

[B0036] 1.2.3 Sự tương đồng về khả năng quan sát và biểu diễn màu sắc 6

[B0037] 1.3 Những đặc điểm khác biệt giữa các con chim trong bộ dữ liệu 6

[B0038] 1.3.1 Sự khác biệt về màu sắc lông 6

[B0039] 1.3.2 Sự khác nhau về hoa văn và kết cấu bộ lông 7

[B0040] 1.3.3 Khác nhau về hình dạng và tỉ lệ tổng thể của cơ thể 8

[B0041] 1.3.4 Khác nhau về hình dạng và kích thước tương đối của các bộ phận 9

[B0042] 1.3.5 Khác nhau về tỉ lệ giữa các bộ phận cơ thể 9

[B0043] CHƯƠNG 2. Xây dựng các bộ đặc trưng nhận diện chim 10

[B0044] 2.1 Các bộ đặc trưng dựa trên màu sắc 10

[B0045] 2.1.1 Bộ đặc trưng Global HSV Histogram 10

[B0046] 2.1.2 Bộ đặc trưng Spatial HSV Histogram 13

[B0047] 2.2 Các bộ đặc trưng kết cấu 15

[B0048] 2.2.1 Bộ đặc trưng Gray-Level Co-occurrence Matrix ( GLCM ) 15

[B0049] 2.2.2 Bộ đặc trưng Gabor 19

[B0050] 2.3 Các bộ đặc trưng hình dạng 21

[B0051] 2.3.1 Bộ đặc trưng BBox Silhouette Grid 21

[B0052] 2.3.2 Bộ đặc trưng Hu Moments 23

[B0053] 2.3.3 Bộ đặc trưng Histogram of Oriented Gradients ( HOG ) 26

[B0057] Yêu Cầu

[B0058] Xây dựng hệ CSDL lưu trữ và tìm kiếm ảnh chim.

[B0059] 1. Hãy xây dựng/sưu tầm một bộ dữ liệu ảnh gồm ít nhất 1000 files ảnh về các loài chim khác nhau, các ảnh được lưu trữ với cùng kích thước, mỗi ảnh gồm 1 con chim đang đậu nằm giữa ảnh, chụp ngang, đầu hoặc đuôi hướng theo một chiều nhất định. Vật trong ảnh có tỉ lệ khung hình tương đồng nhau giữa các ảnh (Sinh viên tùy chọn định dạng ảnh). Hãy mô tả đặc điểm giống và khác nhau của các con chim trong các ảnh thu thập được.

[B0060] 2. Hãy xây dựng một hoặc vài bộ thuộc tính để nhận diện các con chim khác nhau từ bộ dữ liệu đã thu thập. Các bộ thuộc tính phải bao gồm các đặc trưng giúp tìm sự tương đồng giữa các con chim trong các ảnh và tìm sự khác biệt giữa các con chim trong các ảnh. Hãy trình bày cụ thể về từng loại đặc trưng này cùng giá trị thông tin của các đặc trưng được sử dụng.

[B0061] 3. Triển khai các thuật toán/công cụ trích rút các đặc trưng đã được xác định trong bước 2. Hãy xây dựng hệ CSDL để quản trị các đặc trưng của ảnh đã có.

[B0062] 4. Triển khai hệ thống tìm kiếm ảnh tương đồng với đầu vào là một ảnh mới về một con chim nào đó (thuộc cùng loài hoặc khác loài với các ảnh đã có trong bộ dữ liệu), đầu ra là 5 ảnh giống nhất, xếp thứ tự giảm dần về độ tương đồng nội dung với ảnh đầu vào.

[B0063] a.Trình bày sơ đồ khối của hệ thống, chức năng của từng khối/module của hệ thống cùng các dữ liệu vào/ra cho từng khối. Mô tả quy trình thực hiện yêu cầu của đề bài.

[B0064] b. Hãy minh họa các kết quả trung gian (các giá trị đặc trưng, tính toán độ tương đồng) của quá trình truy vấn ảnh.

[B0065] c. Đánh giá các kết quả đã đạt được.

[B0066] 5. Demo hệ thống.

[B0067] Bộ Dữ liệu ảnh thu thập và Đặc điểm giống và khác  nhau giữa các con trong bộ dữ liệu đã thu thập

[B0068] Tổng quan về bộ dữ liệu ảnh

[B0069] Bộ dữ liệu ảnh gồm những thông tin cơ bản sau :

[B0070] Nguồn ảnh được lấy từ bộ dataset CUB-200-2011 ( 200 loài ; 11.788 ảnh ) , NABirds ( 555 loài ; 48.000 ảnh )

[B0071] Có khoảng 200 loài với tổng số ảnh là 1400 ảnh và có khả năng sẽ tăng lên trong tương lai

[B0072] Kích thước ảnh 384x384

[B0073] Các ảnh được chuẩn hóa theo như yêu cầu đề bài với đầu nằm bên trái, đuôi nằm bên phải

[B0074] Các đặc điểm giống nhau của các con chim trong bộ dữ liệu

[B0075] Sự tương đồng về cấu trúc cơ thể

[B0076] Một trong những đặc điểm chung cơ bản nhất của các đối tượng trong bộ dữ liệu là chúng đều có cấu trúc cơ thể đặc trưng của chim

[B0077] Về mặt hình thể, cơ thể chim thường bao gồm các bộ phận chính như đầu, mỏ, cổ, thân, cánh, chân và đuôi. Đây là những bộ phận tạo nên hình dáng tổng thể và giúp ta nhận biết đối tượng trong ảnh là chim

[B0078] Phần đầu thường nằm ở phía trước cơ thể, có hình dạng tương đối tròn hoặc thuôn, là nơi tập trung các bộ phận như mắt và mỏ. Đầu nối với thân thông qua phần cổ, tuy nhiên mức độ phân biệt giữa đầu, cổ và thân có thể khác nhau tùy theo hình thể của từng con chim

[B0079] Phần mỏ nhô ra từ phía trước đầu, tạo thành một đường nét đặc trưng trong hình dạng tổng thể. Mặc dù hình dạng và kích thước mỏ có sự khác biệt giữa các con chim, đây vẫn là một bộ phận chung có thể quan sát trên phần lớn ảnh chụp ngang

[B0080] Phần cổ kết nối đầu với thân. Ở một số con chim, cổ ngắn khiến đầu và thân có cảm giác gần liền nhau; ở những con khác, cổ dài và nổi bật hơn. Dù hình dạng khác nhau, cổ vẫn góp phần xác định vị trí tương đối giữa đầu và thân.

[B0081] Phần thân thường là khu vực chiếm diện tích lớn nhất của cơ thể, có hình dạng tương đối bầu dục, thuôn dài hoặc tròn. Đây là phần đóng vai trò chính trong việc tạo nên hình thể tổng thể của chim

[B0082] Phần cánh nằm ở hai bên thân. Trong tư thế đậu, cánh thường gấp lại và nằm sát cơ thể, khiến đường bao cánh có xu hướng hòa vào hình dạng thân. Tuy nhiên, các đường ranh giới và hoa văn trên cánh vẫn có thể được quan sát trong nhiều ảnh

[B0083] Phần chân trong ảnh chụp ngang, chân thường xuất hiện dưới dạng các đường nét nhỏ kéo dài từ thân xuống. Tuy nhiên, một hoặc cả hai chân có thể bị che khuất bởi thân, cành cây hoặc góc chụp

[B0084] Phần đuôi thường kéo dài về phía sau thân, góp phần tạo nên hình dạng và chiều dài tổng thể của chim. Tùy từng con, đuôi có thể ngắn, dài, hẹp, rộng hoặc có các lông đuôi kéo dài nổi bật

[B0085] Sự tương đồng về tư thế và cách bố trí đối tượng trong ảnh

[B0086] Một điểm tương đồng quan trọng khác của bộ dữ liệu là các ảnh được lựa chọn theo những tiêu chí tương đối thống nhất về tư thế, hướng quan sát và bố cục

[B0087] Các ảnh chủ yếu thể hiện chim ở tư thế đậu hoặc đứng yên, thay vì đang bay. Khi đậu, phần thân chim thường ổn định, hai cánh gấp sát thân và phần đuôi kéo dài về phía sau

[B0088] Về góc quan sát, bộ dữ liệu ưu tiên góc chụp ngang hoặc gần ngang. Đây là góc chụp cho phép quan sát rõ đường viền từ đầu đến đuôi, đồng thời thể hiện tương đối đầy đủ chiều dài thân, hình dạng mỏ, vị trí cánh và phần chân

[B0089] Về bố cục, chim thường được đặt gần trung tâm khung hình và chiếm một phần diện tích đáng kể của ảnh. Việc chuẩn hóa kích thước ảnh và vị trí đối tượng giúp hạn chế ảnh hưởng của sự khác biệt về khung hình.

[B0090] Sự tương đồng về khả năng quan sát và biểu diễn màu sắc

[B0091] Mặc dù bộ lông của các con chim có màu sắc khác nhau, tất cả các ảnh màu đều chứa thông tin về sắc màu và mức độ sáng tối có thể quan sát bằng mắt thường

[B0092] Bộ lông chim có thể xuất hiện với những màu quen thuộc như đỏ, vàng, xanh, nâu, đen, trắng hoặc xám. Ngoài ra, các màu còn có thể thay đổi về mức độ sáng, tối, đậm hoặc nhạt.

[B0093] Điểm chung ở đây không phải là các con chim có cùng màu sắc, mà là màu sắc đều là một loại thông tin thị giác có thể khai thác từ các ảnh.

[B0094] Những đặc điểm khác biệt giữa các con chim trong bộ dữ liệu

[B0095] Sự khác biệt về màu sắc lông

[B0096] Khác biệt về màu lông chủ đạo : Hai con chim có thể được phân biệt bước đầu thông qua màu sắc chiếm phần lớn diện tích cơ thể. Chẳng hạn, một con chim có màu vàng chủ đạo sẽ có sự khác biệt về màu tổng thể so với một con chim chủ yếu màu xanh hoặc nâu

[B0097] TABLE
 | 

[B0099] Khác biệt về mức độ xuất hiện của các màu : Hai con chim có thể cùng sở hữu các nhóm màu đỏ và nâu, nhưng ở con thứ nhất, màu đỏ chiếm phần lớn diện tích, trong khi ở con thứ hai, màu nâu chiếm ưu thế. Như vậy, sự khác biệt không chỉ nằm ở việc có hay không có một màu mà còn nằm ở mức độ xuất hiện của màu đó. Nghe có vẻ giống với phần màu lông chủ đạo ở trên nhưng ở một mức độ nhẹ nhàng hơn chứ không phải là một màu chiếm ưu thế gần như toàn bộ chim

[B0100] TABLE
 | 

[B0102] Khác biệt về vị trí phân bố các mảng màu : Một con chim có thể có vùng phía trước cơ thể màu đỏ và phần thân màu nâu, trong khi con khác có các mảng màu tương tự nhưng phân bố ở những vị trí khác. Điều này cho thấy hai con chim có thể giống nhau về thành phần màu nhưng khác nhau về cách bố trí màu

[B0103] TABLE
 | 

[B0105] Sự khác nhau về hoa văn và kết cấu bộ lông

[B0106] Bên cạnh màu sắc, hoa văn trên bề mặt lông cũng là yếu tố tạo nên sự khác biệt giữa các con chim

[B0107] Một số con có những vùng lông tương đối trơn, với màu sắc ít thay đổi. Một số khác lại có nhiều sọc, vằn, đốm

[B0108] Các hoa văn có thể xuất hiện trên đầu, cổ, ngực, bụng, lưng, cánh hoặc đuôi

[B0109] Sự khác biệt về hoa văn có thể được xem xét ở những khía cạnh sau:

[B0110] Kiểu hoa văn : Vùng lông có thể trơn, có đốm nhỏ, các vằn hoặc những đường sọc kéo dài

[B0111] Hướng hoa văn : Những đường vân và sọc có thể chạy ngang, dọc hoặc chéo theo vùng lông

[B0112] Mức độ dày thưa : Một số vùng lông có nhiều đường vân xuất hiện liên tiếp, trong khi những vùng khác có ít đường vân hơn hoặc khoảng cách giữa các vân lớn hơn

[B0113] Ví dụ, hai con chim đều có bộ lông màu nâu và hình dáng tương tự nhau, nhưng một con có vùng ngực trơn còn con kia xuất hiện nhiều vằn đậm

[B0114] Khi đó, màu sắc và hình thể có thể cho thấy sự tương đồng, còn hoa văn lông giúp nhận biết sự khác biệt

[B0115] TABLE
 | 

[B0117] Khác nhau về hình dạng và tỉ lệ tổng thể của cơ thể

[B0118] Dù được chuẩn hóa để có kích thước hiển thị tương đối đồng đều, các con chim vẫn khác nhau về hình dáng và tỉ lệ chiều dài, chiều rộng của cơ thể

[B0119] Một số con có thân tương đối ngắn, tròn và gọn , những con khác có thân thon, kéo dài

[B0120] Sự khác biệt này thể hiện ở:

[B0121] Độ thon dài của cơ thể : Có con chim có chiều dài cơ thể nổi bật so với chiều cao, trong khi con khác có hình dáng tương đối tròn và gọn

[B0122] Độ rộng của phần thân : Một số con có phần thân rộng và đầy, trong khi những con khác có thân hẹp hơn

[B0123] Sự phân bố diện tích cơ thể : Ở một số con, phần lớn hình thể tập trung tại vùng thân. Ở những con khác, hình thể có thể kéo dài đáng kể về phía đầu hoặc đuôi

[B0124] Ví dụ, hai con chim đều được đặt giữa ảnh và có chiều dài hiển thị tương đối gần nhau, nhưng một con có thân rộng và tròn, còn con kia có thân hẹp và thon.

[B0125] Sự khác biệt này vẫn có thể quan sát được dù kích thước đối tượng đã chuẩn hóa.

[B0126] TABLE
 | 

[B0128] Khác nhau về hình dạng và kích thước tương đối của các bộ phận

[B0129] Mỏ chim : Có thể khác nhau về chiều dài, chiều rộng, độ dày, độ cong và hình dạng phần đầu mỏ. Có những con chim sở hữu mỏ ngắn, dày và chắc; một số khác có mỏ dài, nhỏ và nhọn. Một số con có mỏ cong xuống, trong khi những con khác có mỏ tương đối thẳng hoặc bè rộng

[B0130] Đuôi chim : Các con chim có thể có đuôi ngắn, dài, hẹp, rộng, nhọn, xòe hoặc chẻ đôi. Một số con có phần đuôi chỉ kéo dài một đoạn ngắn phía sau thân, trong khi những con khác có đuôi dài hơn đáng kể so với chiều dài thân. Ở một số con chim, phần đuôi hẹp và thuôn về phía cuối, ở những con khác, đuôi có thể rộng hoặc có các lông dài

[B0131] Chân chim : Chân chim có thể khác nhau về chiều dài tương đối, độ dày và màu sắc. Một số con chim có chân ngắn, trong khi những con khác có chân dài và mảnh. Chân cũng có thể tương đối chắc, to hoặc nhỏ tùy vào cấu tạo cơ thể. Màu sắc chân có thể là đen, xám, vàng, cam, đỏ hoặc nâu

[B0132] Đầu chim: Các con chim có thể khác nhau về hình dạng và kích thước tương đối của phần đầu. Một số con có đầu tròn, tương đối lớn so với thân; những con khác có đầu nhỏ hoặc thuôn dài hơn. Đường viền từ đỉnh đầu đến vùng mỏ cũng có thể khác nhau, góp phần tạo nên những hình dáng đặc trưng của từng con chim

[B0133] Cổ chim: Cổ chim có thể khác nhau về chiều dài, độ dày và hình dạng. Một số con có cổ ngắn và dày, khiến phần đầu gần như nối liền với thân; trong khi những con khác có cổ dài, thon và dễ phân biệt. Sự khác biệt về cổ làm thay đổi hình dáng tổng thể cũng như đường viền nối giữa đầu và than

[B0134] Cánh chim: Trong tư thế đậu, cánh chim thường gấp lại và nằm sát thân. Tuy nhiên, các con chim vẫn có thể khác nhau về hình dạng, độ rộng và mức kéo dài của cánh trên thân. Một số con có phần cánh tương đối rộng, phủ phần lớn thân; những con khác có cánh hẹp, thuôn và kéo dài về phía đuôi. Những khác biệt này có thể được quan sát thông qua đường viền và ranh giới cánh trên ảnh

[B0135] Khác nhau về tỉ lệ giữa các bộ phận cơ thể

[B0136] Mặc dù các con chim đều có các bộ phận như đầu, cổ, thân, cánh, chân và đuôi, tỉ lệ giữa những bộ phận này có thể khác nhau đáng kể

[B0137] Tỉ lệ giữa đầu và thân: Có những con chim có đầu tương đối lớn so với thân, trong khi một số khác có đầu nhỏ hơn

[B0138] Tỉ lệ giữa cổ và thân: Một số con có cổ ngắn khiến đầu nằm gần thân, trong khi những con khác có cổ dài và dễ nhận biết

[B0139] Tỉ lệ giữa cánh và thân: Khi cánh gấp sát cơ thể, phần cánh có thể kéo dài gần hết chiều dài thân hoặc chỉ chiếm một khu vực tương đối nhỏ

[B0140] Tỉ lệ giữa đuôi và thân: Có con có đuôi ngắn hơn nhiều so với thân, trong khi những con khác có đuôi kéo dài đáng kể

[B0141] Tỉ lệ giữa chân và thân: Chiều dài chân so với thân có thể khác nhau, góp phần tạo nên sự khác biệt về hình thể

[B0142] Tỉ lệ giữa mỏ và đầu: Mỏ có thể dài, ngắn, rộng hoặc hẹp tương đối so với kích thước vùng đầu

[B0143] Ví dụ, hai con chim có kích thước hiển thị gần giống nhau nhưng một con có đầu nhỏ, cổ ngắn và đuôi dài; con còn lại có đầu lớn hơn, cổ dài và đuôi ngắn

[B0144] TABLE
 | 

[B0146] Xây dựng các bộ đặc trưng nhận diện chim

[B0147] Các bộ đặc trưng dựa trên màu sắc

[B0148] Bộ đặc trưng Global HSV Histogram

[B0149] a. Mục đích và lí do lựa chọn

[B0150] Global HSV Histogram được sử dụng để mô tả phân bố màu sắc trên toàn bộ vùng cơ thể chim.

[B0151] Không gian màu HSV gồm ba thành phần:

[B0152] H (Hue): Biểu diễn sắc màu.

[B0153] S (Saturation): Biểu diễn độ bão hòa.

[B0154] V (Value): Biểu diễn độ sáng.

[B0155] Việc sử dụng đồng thời ba thành phần giúp phân biệt những màu có sắc thái khác nhau. Chẳng hạn, hai vùng lông cùng thuộc một sắc màu cơ bản nhưng khác nhau về độ sáng hoặc độ bão hòa vẫn có thể được biểu diễn bởi những nhóm giá trị khác nhau.

[B0156] Global HSV được lựa chọn vì có khả năng mô tả thành phần màu tổng thể, từ đó hỗ trợ tìm những ảnh chim có màu lông tương đồng.

[B0157] b. Cấu trúc của bộ đặc trưng

[B0158] Không gian HSV được lượng tử thành 18 khoảng H, 4 khoảng S và 4 khoảng V. Mỗi tổ hợp tương ứng một thành phần, tạo thành bộ đặc trưng 288 giá trị . Các thành phần được đánh chỉ số từ 0 theo thứ tự H → S → V, với V thay đổi nhanh nhất.

[B0159] ⟦EQ001: D_{GlobalHSV}=18×4×4=288⟧

[B0160] ⟦EQ002: i=16h+4s+v (0≤h<18, 0≤s<4, 0≤v<4)⟧

[B0161] c. Công thức toán học

[B0162] Gọi M(p) là mask nhị phân của vùng chim, B(h,s,v) là bin HSV và 𝟙[·] là hàm chỉ thị. Khác với histogram đếm pixel đồng trọng số, chương trình tăng/giảm mức đóng góp của pixel dựa trên Saturation, làm trơn vòng theo Hue và chuẩn hóa L1.

[B0163] ⟦EQ003: w(p)=a+(1-a)(S(p))/(255)    0≤ a≤1⟧

[B0164] ⟦EQ004: C_{h,s,v}=∑_{p∈Ω}^{​}(M)(p) w(p) 1[HSV(p)∈B(h,s,v)]⟧

[B0165] ⟦EQ005: accent(C)_{h,s,v}=bC_{h,s,v}+(1-b)/(2)C_{(h-1) mod 18,s,v}+(1-b)/(2)C_{(h+1) mod 18,s,v}    0≤ b≤1⟧

[B0166] ⟦EQ006: f_{h,s,v}=(accent(C)_{h,s,v})/(∑_{a,b,c}^{​}(accent(C)_{a,b,c}))⟧

[B0168] Nếu vùng chim và tổng trọng số hợp lệ, mỗi thành phần không âm và tổng 288 thành phần bằng 1. Việc làm trơn theo Hue xét đến tính tuần hoàn của sắc màu, kể cả hai khoảng đầu và cuối miền Hue.

[B0169] Bảng giải thích đại lượng

[B0170] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
H(p) | Giá trị Hue | Sắc màu của pixel
S(p) | Giá trị Saturation | Độ bão hòa của pixel
V(p) | Giá trị Value | Độ sáng của pixel
w(p) | Hệ số trọng số | Điều chỉnh đóng góp của pixel theo độ bão hòa
C(h,s,v) | Tổng có trọng số | Tổng đóng góp của các pixel thuộc một tổ hợp HSV
C̃(h,s,v) | Tổng sau làm trơn | Giá trị kết hợp từ bin Hue hiện tại và các bin lân cận
f(h,s,v) | Tỷ trọng đã chuẩn hóa | Mức đóng góp tương đối của tổ hợp HSV vào histogram
b | Tham số vô hướng, có giá trị trong khoảng 0 ≤ b ≤ 1, là hệ số trung tâm của bộ lọc làm trơn vòng Hue | Điều khiển mức giữ lại đóng góp tại bin Hue hiện tại so với hai bin lân cận

[B0172] d. Giá trị thông tin của từng đặc trưng thành phần

[B0173] Mỗi feature phản ánh tỷ trọng có trọng số của đúng một tổ hợp H–S–V trong toàn bộ vùng chim, sau làm trơn và chuẩn hóa. Ví dụ, f₀ tương ứng khoảng H₁–S₁–V₁; f₁ tương ứng H₁–S₁–V₂; f₁₆ tương ứng H₂–S₁–V₁ và f₂₈₇ là H₁₈–S₄–V₄.

[B0174] Giá trị 0,20 có nghĩa bin đóng góp 20% tổng histogram sau xử lý, không phải chính xác 20% pixel chim. Giá trị dương cũng có thể nhận đóng góp từ các bin Hue lân cận. Thành phần có giá trị lớn phản ánh tổ hợp màu đóng góp mạnh; một khoảng H đi kèm các S, V khác nhau phân biệt những sắc thái đậm/nhạt và sáng/tối.

[B0175] e. Khả năng tìm sự tương đồng và khác biệt

[B0176] Giả sử ảnh A và ảnh B đều có bộ lông chủ yếu màu nâu, kết hợp một phần màu đỏ với mức độ xuất hiện gần giống nhau

[B0177] Khi đó, những giá trị tương ứng với các tổ hợp màu nâu và đỏ trong hai bộ đặc trưng có thể gần nhau

[B0178] Điều này cho thấy hai ảnh có sự tương đồng về thành phần màu tổng thể

[B0179] Ngược lại, nếu ảnh C có phần lớn lông màu xanh và vàng, nhiều giá trị thuộc các tổ hợp màu của ảnh C có thể khác đáng kể so với ảnh A

[B0180] Nhờ đó, hệ thống có thể nhận biết sự khác nhau về màu sắc giữa các ảnh

[B0181] Tuy nhiên, nếu hai con chim có cùng các nhóm màu với tỉ lệ tương tự nhưng vị trí phân bố màu khác nhau, bộ đặc trưng phân bố màu toàn cục có thể chưa phản ánh rõ sự khác biệt đó

[B0182] Bộ đặc trưng Spatial HSV Histogram

[B0183] a. Mục đích và lí do lựa chọn

[B0184] Spatial HSV Histogram mở rộng Global HSV bằng cách xem xét màu sắc tại những khu vực khác nhau của ảnh

[B0185] Hai con chim có thể có cùng các nhóm màu với tỉ lệ tương tự nhau nhưng màu sắc lại xuất hiện tại những vị trí khác nhau

[B0186] Ví dụ, một con chim có màu đỏ tập trung ở vùng trước của ảnh, trong khi một con khác có màu đỏ tập trung ở vùng giữa

[B0187] Thông tin về vị trí phân bố màu giúp phân biệt những trường hợp mà Global HSV khó thể hiện đầy đủ

[B0188] Do các ảnh đã được chuẩn hóa về bố cục và hướng quan sát, việc so sánh những khu vực tương ứng có cơ sở hơn so với ảnh được chụp từ nhiều hướng không thống nhất

[B0189] b. Cấu trúc bộ đặc trưng

[B0190] Chiều ngang bounding box chim được chia thành ba vùng trái, giữa và phải. Mỗi vùng được lượng tử thành 12H × 3S × 2V = 72 feature, tổng cộng 216 feature. Đây là các vùng hình học của bbox, không phải nhãn giải phẫu đầu, thân, đuôi.

[B0191] ⟦EQ007: D_{SpatialHSV}=3×12×3×2=216⟧

[B0192] ⟦EQ008: i=72r+6h+2s+v (0≤r<3, 0≤h<12, 0≤s<3, 0≤v<2)⟧

[B0193] c. Công thức toán học

[B0194] Gọi Ωᵣ là vùng bbox thứ r, Mᵣ(p) = M(p)·𝟙[p∈Ωᵣ] là mask tại vùng. Mỗi vùng dùng lại trọng số Saturation và làm trơn Hue như Global HSV, nhưng với 12 khoảng Hue; sau đó chuẩn hóa riêng từng vùng.

[B0195] ⟦EQ009: M_{r}(p)=M(p) 1[p∈Ω_{r}]⟧

[B0196] ⟦EQ010: C_{r,h,s,v}=∑_{p∈Ω}^{​}(M_{r})(p) w(p) 1[HSV(p)∈B(h,s,v)]⟧

[B0197] ⟦EQ011: accent(C)_{r,h,s,v}=bC_{r,h,s,v}+(1-b)/(2)C_{r,(h-1) mod 12,s,v}+(1-b)/(2)C_{r,(h+1) mod 12,s,v}   0≤ b≤1⟧

[B0198] ⟦EQ012: f_{r,h,s,v}=(accent(C)_{r,h,s,v})/(∑_{a,b,c}^{​}(accent(C)_{r,a,b,c}))⟧

[B0199] Vùng quá ít pixel chim được xử lý bằng vector zero theo quy tắc triển. Mỗi vùng hợp lệ có tổng histogram bằng 1; không được kết luận cả 216 thành phần Spatial HSV, hoặc toàn bộ nhóm màu 504 chiều, có tổng bằng 1.

[B0200] Bảng giải thích đại lượng

[B0201] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
r | Chỉ số vùng | Xác định vùng trái, giữa hoặc phải của bbox
Ωᵣ | Tập hợp pixel | Những pixel nằm trong vùng thứ r
Mᵣ(p) | Mask giới hạn theo vùng | Cho biết pixel có thuộc chim và vùng r hay không
C(r,h,s,v) | Tổng trọng số theo vùng | Mức đóng góp của tổ hợp HSV tại vùng r
f(r,h,s,v) | Tỷ trọng màu chuẩn hóa theo vùng | Mức đóng góp tương đối của tổ hợp màu tại vùng đang xét
b | Tham số vô hướng, có giá trị từ 0 đến 1 (0 ≤ b ≤ 1), xác định hệ số trung tâm của bộ lọc làm trơn Hue: [(1 − b)/2; b; (1 − b)/2] | Điều khiển mức giữ lại giá trị histogram tại bin Hue hiện tại so với hai bin lân cận. b càng lớn thì trọng số của bin trung tâm càng cao; khi b = 1, histogram không bị làm trơn

[B0203] d. Giá trị thông tin của từng đặc trưng thành phần

[B0204] Mỗi thành phần biểu diễn hai yếu tố: tổ hợp HSV và vùng tương đối của bbox. Chẳng hạn f₀ và f₇₂ khảo sát cùng tổ hợp màu ở vùng trái và giữa. Giá trị 0,60 là 60% tổng trọng số histogram của vùng sau xử lý, không phải 60% pixel chim vùng đó. Các vùng khác nhau giúp phát hiện sự thay đổi vị trí phân bố màu.

[B0205] e. Khả năng tìm sự tương đồng và khác biệt

[B0206] Giả sử hai ảnh chim có tỉ lệ màu đỏ và nâu gần giống nhau

[B0207] Ở ảnh A, màu đỏ xuất hiện nhiều tại vùng trái, còn màu nâu xuất hiện nhiều tại vùng giữa

[B0208] Ở ảnh B, màu nâu lại xuất hiện nhiều tại vùng trái và màu đỏ tập trung ở vùng giữa.

[B0209] Khi xét màu tổng thể, hai ảnh có thể tương đối gần nhau. Tuy nhiên, các giá trị phân bố màu theo vị trí sẽ khác nhau tại những vùng tương ứng

[B0210] Ngược lại, hai ảnh có cùng nhóm màu xuất hiện nhiều ở cùng khu vực sẽ có thêm sự tương đồng về cách bố trí màu

[B0211] Các bộ đặc trưng kết cấu

[B0212] Bộ đặc trưng Gray-Level Co-occurrence Matrix ( GLCM )

[B0213] a. Mục đích và lí do lựa chọn

[B0214] GLCM được sử dụng để mô tả quan hệ thống kê giữa các mức xám của những pixel có vị trí tương đối xác định

[B0215] GLCM xem xét tần suất xuất hiện của các cặp mức xám trong một khoảng cách và hướng khảo sát

[B0216] Những quan hệ này cho phép biểu diễn các tính chất kết cấu như mức tương phản, độ đồng đều, mức tập trung và sự đa dạng của hoa văn

[B0217] b. Cấu trúc bộ đặc trưng

[B0218] Năm thống kê Contrast, Energy, Homogeneity, Correlation, Entropy được tính tại bốn hướng và lấy Mean, Std theo hướng, tạo ra 10 feature. Thứ tự thành phần: Contrast Mean/Std; Energy Mean/Std; Homogeneity Mean/Std; Correlation Mean/Std; Entropy Mean/Std.

[B0219] ⟦EQ013: D_{GLCM}=5×2=10⟧

[B0220] c. Công thức toán học

[B0221] Ảnh xám được lượng tử hóa về 32 mức. Ma trận đồng xuất hiện chỉ đếm cặp pixel khi cả hai điểm thuộc mask chim, theo bốn offset định hướng; ma trận được đối xứng hóa trước khi chuẩn hóa. Gọi Cδ(i,j) là số cặp ở hướng δ; ma trận xác suất được định nghĩa:

[B0222] ⟦EQ014: P_{δ}(i,j)=(C_{δ}(i,j))/(∑_{a,b}^{​}(C_{δ})(a,b))⟧

[B0223] Các thống kê cơ sở tính trên từng ma trận xác suất P:

[B0224] ⟦EQ015: Contrast=∑_{i,j}^{​}((i-j)^{2})P(i,j)⟧

[B0225] ⟦EQ016: Homogeneity=∑_{i,j}^{​}((P(i,j))/(1+(i-j)^{2}))⟧

[B0226] ⟦EQ017: Energy=sqrt(∑_{i,j}^{​}(P)(i,j)^{2})⟧

[B0227] ⟦EQ018: Correlation=(∑_{i,j}^{​}((i-μ_{x}))(j-μ_{y})P(i,j))/(σ_{x}σ_{y})⟧

[B0228] ⟦EQ019: Entropy=-∑_{i,j:P(i,j)>0}^{​}(P)(i,j)log_{2}P(i,j)⟧

[B0229] Energy ở đây là căn bậc hai của ASM. Với Correlation, μₓ, μᵧ và σₓ, σᵧ là trung bình và độ lệch chuẩn của hai phân bố biên. Khi phương sai quá nhỏ hoặc không có cặp hợp lệ, chương trình áp dụng quy ước ngoại lệ riêng nêu ở Yêu cầu 3; với Entropy dùng xử lý số học ổn định.

[B0230] Giá trị Mean và Std của mỗi thống kê T qua bốn hướng được xác định:

[B0231] ⟦EQ020: bar(T)=(1)/(4)∑_{k=1}^{4}(T_{k})⟧

[B0232] ⟦EQ021: Std(T)=sqrt((1)/(4)∑_{k=1}^{4}((T_{k}-bar(T))^{2}))⟧

[B0234] Bảng giải thích đại lượng

[B0235] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
i, j | Hai mức xám đã lượng tử hóa | Giá trị mức xám của hai pixel trong cặp
Cδ(i,j) | Số lần xuất hiện | Số cặp pixel mang mức xám i, j tại offset δ
Pδ(i,j) | Xác suất thực nghiệm | Tỷ lệ của cặp mức xám trong tổng số cặp hợp lệ
μₓ, μᵧ | Giá trị kỳ vọng | Trung bình mức xám của hai phân bố biên
σₓ, σᵧ | Độ lệch chuẩn | Mức phân tán của hai phân bố mức xám

[B0237] d. Giá trị thông tin của từng đặc trưng thành phần

[B0238] Contrast Mean biểu diễn mức chênh lệch xám trung bình; Contrast Std biểu diễn mức khác nhau của tương phản theo hướng. Vùng lông có nhiều ranh giới tối/sáng rõ thường tạo khác biệt ở nhóm này.

[B0239] Energy Mean phản ánh mức tập trung phân bố cặp xám; Energy Std phản ánh sự thay đổi mức tập trung theo hướng. Mức Energy cao nói về xác suất tập trung, không trực tiếp đếm số vân lông.

[B0240] Homogeneity Mean biểu diễn xu hướng các cặp pixel có mức xám gần nhau; Homogeneity Std chỉ mức đồng đều thay đổi theo các hướng. Vùng lông tương đối trơn có thể khác vùng lông nhiều sọc tương phản.

[B0241] Correlation Mean mô tả quan hệ tuyến tính của cặp mức xám; Correlation Std phản ánh mức thay đổi quan hệ đó theo hướng. Correlation không có quy tắc đơn giản rằng giá trị cao đồng nghĩa nhiều hoa văn.

[B0242] Entropy Mean mô tả mức đa dạng của phân bố cặp xám; Entropy Std mô tả sự khác biệt về độ đa dạng theo hướng. Giá trị Entropy cao thường gắn với phân bố cặp xám phong phú hơn, không trực tiếp đo một kiểu hoa văn cụ thể.

[B0243] e. Khả năng tìm sự tương đồng và khác biệt

[B0244] Giả sử ảnh A có vùng lông ngực tương đối trơn, còn ảnh B có nhiều đường vằn tối.

[B0245] Ảnh B có thể xuất hiện nhiều cặp điểm chênh lệch sáng tối mạnh hơn, làm thay đổi những đại lượng như Contrast và Homogeneity

[B0246] Nếu các đường vằn tập trung theo một hướng rõ rệt, các giá trị độ lệch chuẩn qua hướng cũng có thể khác

[B0247] Nhờ đó, bộ đặc trưng có khả năng phân biệt những vùng lông có mức đồng đều, tương phản và sự đa dạng kết cấu khác nhau

[B0248] Ngược lại, hai ảnh có các thống kê quan hệ mức xám gần nhau có thể được xem là tương đồng theo những tính chất kết cấu tương ứng

[B0249] Bộ đặc trưng Gabor

[B0250] a. Mục đích và lí do lựa chọn

[B0251] Gabor được sử dụng để mô tả sự hiện diện và mức độ nổi bật của các cấu trúc vân theo hướng và quy mô khác nhau

[B0252] Trên lông chim có thể xuất hiện những đường sọc ngang, dọc hoặc chéo. Các đường vân cũng có thể nhỏ, mảnh hoặc tạo thành những dải rộng

[B0253] Gabor phù hợp để khai thác những thông tin này vì bộ lọc có thể được điều chỉnh theo hướng và tần số không gian

[B0254] b. Cấu trúc bộ đặc trưng

[B0255] Bộ lọc được tổ chức theo ba bước sóng (λ = 4, 8, 16), sáu góc (0°, 30°, 60°, 90°, 120°, 150°), mỗi tổ hợp lấy Mean và Std, tổng 36 chiều.

[B0256] ⟦EQ022: D_{Gabor}=3×6×2=36⟧

[B0257] c. Công thức toán học

[B0258] Một kernel Gabor thực được mô tả bằng sóng cosin điều biến bởi bao Gaussian hai chiều:

[B0259] ⟦EQ023: g(x,y)=exp[-(x'​^{2}+γ^{2}y'​^{2})/(2σ^{2})]cos((2πx')/(λ)+ψ)⟧

[B0260] ⟦EQ024: x'=xcosθ+ysinθ,  y'=-xsinθ+ycosθ⟧

[B0261] θ là hướng bộ lọc; λ là bước sóng tính trên ảnh Gabor 128 × 128 pixel; σ xác định độ rộng Gaussian; γ là tỉ lệ hình; ψ là pha. Tham số xác định bộ lọc được cố định như sau:

[B0262] ⟦EQ025: σ=0.56λ,  γ=0.5,  ψ=0⟧

[B0263] Kernel dùng trong chương trình được trừ trung bình và chuẩn hóa trước khi tích chập. Phương pháp thống kê trị tuyệt đối của đáp ứng Gabor THỰC, không phải độ lớn Gabor phức.

[B0264] ⟦EQ026: accent(g)=(g-bar(g))/(sqrt(∑(g-bar(g))^{2})+10^{-8})⟧

[B0265] ⟦EQ027: Q_{θ,λ}(p)=|(I*accent(g)_{θ,λ})(p)|⟧

[B0266] ⟦EQ028: μ_{θ,λ}=(1)/(N)∑_{p∈Ω^{*}}^{​}(Q_{θ,λ})(p)⟧

[B0267] ⟦EQ029: σ_{θ,λ}=sqrt((1)/(N)∑_{p∈Ω^{*}}^{​}([Q_{θ,λ}(p)-μ_{θ,λ}]^{2}))⟧

[B0268] Ω* là tập pixel hợp lệ dùng để thống kê đáp ứng; N = |Ω*| là số pixel hợp lệ. Vì mask được co phụ thuộc bước sóng λ nên tập Ω* có thể thay đổi theo λ. Phần trích xuất Gabor được tính trên ảnh 128 × 128 pixel;

[B0269] ⟦EQ030: N=|Ω^{*}|⟧

[B0276] Bảng giải thích đại lượng

[B0278] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
θ | Tham số góc | Hướng của bộ lọc
λ | Bước sóng không gian | Chu kỳ dao động của thành phần cosin, tính theo pixel trên ảnh xử lý
σ | Độ rộng Gaussian | Điều khiển độ trải không gian của kernel
γ | Tỷ lệ hình dạng | Điều khiển mức kéo dài của kernel theo các phương
ψ | Góc pha | Quy định pha của sóng cosin
g(x,y) | Giá trị kernel | Hệ số bộ lọc tại vị trí (x,y)
R(p) | Đáp ứng tích chập | Phản ứng có dấu của ảnh với bộ lọc
Q(p) = |R(p)| | Độ lớn đáp ứng thực | Cường độ phản ứng không xét dấu
Ω* | Tập pixel hợp lệ | Những vị trí được sử dụng để thống kê đáp ứng
N = |Ω*| | Số lượng pixel hợp lệ | Mẫu số để tính Mean và Std

[B0280] d. Giá trị thông tin của từng đặc trưng thành phần

[B0281] Mean là độ lớn đáp ứng trung bình theo một hướng và bước sóng; Mean cao thể hiện phản ứng mạnh hơn của ảnh với bộ lọc đó. Std cho biết mức độ không đồng đều của đáp ứng trên các vị trí. Các giá trị không trực tiếp là số sọc hoặc kích thước vật lý của lông. Hướng của bộ lọc cũng không luôn đồng nghĩa hướng chạy của nét sọc nhìn thấy.

[B0282] e. Khả năng tìm sự tương đồng và khác biệt

[B0283] Giả sử chim A có nhiều vân nhỏ trên cánh, trong khi chim B có những dải vân rộng hơn

[B0284] Dù hướng các vân tương đối giống nhau, mức phản ứng tại các tỉ lệ khảo sát có thể khác nhau

[B0285] Tương tự, hai con chim có cùng màu lông và mức tương phản gần giống nhau nhưng các vân trên cánh chạy theo hướng khác nhau có thể tạo ra các nhóm phản ứng khác nhau.

[B0286] Nhờ đó, bộ đặc trưng bổ sung thông tin về hướng và quy mô hoa văn cho quá trình tìm kiếm ảnh

[B0288] Các bộ đặc trưng hình dạng

[B0289] Bộ đặc trưng BBox Silhouette Grid

[B0290] a. Mục đích và lí do lựa chọn

[B0291] BBox Silhouette Grid được sử dụng để mô tả sự phân bố diện tích cơ thể chim trong khung bao

[B0292] Một con chim có thân rộng và đuôi ngắn có thể chiếm diện tích khác nhau ở những khu vực nhất định so với một con chim có thân hẹp và đuôi kéo dài

[B0293] Bộ đặc trưng này giữ lại thông tin hình dạng theo vị trí, thay vì chỉ đo các tính chất tổng thể

[B0294] b. Cấu trúc bộ đặc trưng

[B0295] Mask được crop theo bbox vùng chim, đệm thành canvas vuông để giữ tỷ lệ hình, chuẩn hóa về 128 × 128 và chia lưới 8 × 8; mỗi ô 16 × 16 pixel và tạo một feature. Chỉ số ô theo hàng từ trên xuống và cột từ trái sang.

[B0296] ⟦EQ031: D_{Silhouette}=8×8=64,  i=8r+c⟧

[B0297] c. Công thức toán học

[B0298] Gọi M*(p) là mask nhị phân sau chuẩn hóa hình học, Cᵢ là tập pixel trong ô i. Feature được tính bằng tỷ lệ pixel thuộc vùng chim trong ô.

[B0299] ⟦EQ032: f_{i}=(∑_{p∈C_{i}}^{​}(M^{*})(p))/(|C_{i}|)=(∑_{p∈C_{i}}^{​}(M^{*})(p))/(256)⟧

[B0300] Mỗi feature nằm trong [0,1]. Tổng 64 feature không cần bằng 1 vì đây là tỷ lệ chiếm diện tích độc lập theo từng ô, không phải histogram tần suất chuẩn hóa toàn cục.

[B0301] Bảng giải thích đại lượng

[B0302] TABLE
Đại lượng | Ý nghĩa
M*(p) | Mask nhị phân sau chuẩn hóa hình học
Cᵢ | Tập pixel trong ô thứ i
|Cᵢ| | Số pixel trong ô, bằng 256 với lưới hiện tại
Σ M*(p) | Số pixel thuộc chim trong ô
fᵢ | Tỷ lệ diện tích ô được vùng chim chiếm

[B0304] d. Giá trị thông tin của từng đặc trưng thành phần

[B0305] fᵢ = 0 cho biết ô trống; fᵢ = 0,75 cho biết chim chiếm 75% diện tích ô i; fᵢ = 1 là toàn ô thuộc mask chim. Các ô gần trung tâm thường mô tả diện tích thân; các ô ngoài rìa phản ánh phần hình thể kéo dài, nhưng không có nhãn chính xác cho đầu, cánh hay đuôi.

[B0306] e. Khả năng tìm sự tương đồng và khác biệt

[B0307] Giả sử hai con chim đã được chuẩn hóa về hướng và vị trí

[B0308] Chim A có thân rộng, bụng tròn và đuôi ngắn

[B0309] Chim B có thân thon hơn và đuôi kéo dài

[B0310] Khi chia khung bao thành các ô tương ứng, sự phân bố diện tích cơ thể có thể khác nhau rõ rệt

[B0311] Những ô thuộc vùng thân của chim A có thể có tỉ lệ diện tích cao hơn, trong khi chim B có thể tạo ra các ô chứa vùng hình thể kéo dài về phía sau

[B0312] Do đó, hai bộ đặc trưng có thể khác nhau dù khung bao tổng thể tương đối giống nhau.

[B0313] Ngược lại, hai hình chim có cách phân bố diện tích theo các ô gần nhau có thể được xem là tương đồng về sự chiếm chỗ của hình thể

[B0314] Bộ đặc trưng Hu Moments

[B0315] a. Mục đích và lí do lựa chọn

[B0316] Hu Moments được sử dụng để mô tả các tính chất hình học tổng thể của vùng cơ thể chim

[B0317] Khác với Silhouette Grid biểu diễn hình thể theo các ô, Hu Moments tổng hợp các quan hệ phân bố diện tích của hình thông qua những mômen hình học

[B0318] Những mômen này được xây dựng để có tính bất biến đối với phép tịnh tiến, thay đổi tỉ lệ và phép quay trong điều kiện lý tưởng.

[B0319] Vì vậy, chúng có thể hỗ trợ so sánh hình dạng tổng thể mà ít phụ thuộc hơn vào một số biến đổi hình học

[B0320] b. Cấu trúc bộ đặc trưng

[B0321] Bộ gồm bảy giá trị Hu φ₁…φ₇. Chương trình biến đổi các mômen sang dạng signed-log trước khi xử lý chuẩn hóa dùng cho so sánh.

[B0322] ⟦EQ033: D_{Hu}=7,  Φ=[ϕ_{1},ϕ_{2},…,ϕ_{7}]⟧

[B0323] Ký hiệu Φ là vector mômen Hu thô; L là vector đầu ra của bộ trích xuất sau phép signed-log; Z là vector Hu đã chuẩn hóa từng chiều dùng trong so sánh. Cả ba biểu diễn đều có bảy thành phần, nhưng không cùng thang giá trị.

[B0324] ⟦EQ034: L=[l_{1},l_{2},…,l_{7}],  Z=[z_{1},z_{2},…,z_{7}]⟧

[B0325] c. Công thức toán học

[B0326] Mômen thô, trọng tâm, mômen trung tâm và mômen trung tâm chuẩn hóa lần lượt được xác định:

[B0327] ⟦EQ035: m_{pq}=∑_{x,y}^{​}(x^{p})y^{q}M(x,y)⟧

[B0328] ⟦EQ036: bar(x)=(m_{10})/(m_{00}),  bar(y)=(m_{01})/(m_{00})⟧

[B0329] ⟦EQ037: μ_{pq}=∑_{x,y}^{​}((x-bar(x))^{p})(y-bar(y))^{q}M(x,y)⟧

[B0330] ⟦EQ038: η_{pq}=(μ_{pq})/(μ_{00}^{1+(p+q)/2})⟧

[B0331] Đặt A, B, C, D là các tổ hợp bậc ba:

[B0332] ⟦EQ039: A=η_{30}+η_{12},  B=η_{21}+η_{03}⟧

[B0333] ⟦EQ040: C=η_{30}-3η_{12},  D=3η_{21}-η_{03}⟧

[B0334] Bảy mômen Hu gốc được định nghĩa:

[B0335] ⟦EQ041: ϕ_{1}=η_{20}+η_{02}⟧

[B0336] ⟦EQ042: ϕ_{2}=(η_{20}-η_{02})^{2}+4η_{11}^{2}⟧

[B0337] ⟦EQ043: ϕ_{3}=C^{2}+D^{2}⟧

[B0338] ⟦EQ044: ϕ_{4}=A^{2}+B^{2}⟧

[B0339] ⟦EQ045: ϕ_{5}=CA(A^{2}-3B^{2})+DB(3A^{2}-B^{2})⟧

[B0340] ⟦EQ046: ϕ_{6}=(η_{20}-η_{02})(A^{2}-B^{2})+4η_{11}AB⟧

[B0341] ⟦EQ047: ϕ_{7}=DA(A^{2}-3B^{2})-CB(3A^{2}-B^{2})⟧

[B0342] Cần chú ý công thức φ₆ có tích của ba thừa số η₁₁·A·B, không phải η với chỉ số “11AB”. Để giảm dải động của các mômen có độ lớn rất khác nhau, chương trình biến đổi signed-log:

[B0343] ⟦EQ048: l_{i}={[-sign(ϕ_{i})log_{10}|ϕ_{i}|,,|ϕ_{i}|>10^{-30}; 0,,|ϕ_{i}|≤10^{-30}]⟧

[B0344] Kết quả extractor là L gồm bảy giá trị ℓᵢ; trước phép so sánh, L được chuyển thành Z bằng StandardScaler fit trên tập hiệu chuẩn/huấn luyện. Các tham số fit cần áp dụng thống nhất cho gallery và query. Ý nghĩa hình học cần hiểu từ các mômen φᵢ gốc, không diễn giải trực tiếp ℓᵢ hay zᵢ như tỷ lệ diện tích.

[B0345] Bảng giải thích đại lượng

[B0346] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
m(p,q) | Mômen thô bậc (p,q) | Tổng có trọng số theo tọa độ pixel
x̄, ȳ | Tọa độ trọng tâm | Vị trí trung tâm khối lượng hình học của mask
μ(p,q) | Mômen trung tâm | Mô tả phân bố diện tích tương đối so với trọng tâm
η(p,q) | Mômen trung tâm chuẩn hóa | Mômen đã loại bỏ ảnh hưởng tỉ lệ theo công thức chuẩn hóa
φ₁, …, φ₇ | Bảy bất biến Hu | Các tổ hợp mômen mô tả quan hệ hình học tổng thể
ℓᵢ | Giá trị signed-log | Mômen Hu sau biến đổi logarithm có xét dấu
zᵢ | Giá trị StandardScaler | Giá trị đã chuẩn hóa theo thống kê của tập fit

[B0348] d. Giá trị thông tin của từng đặc trưng thành phần

[B0349] φ₁ có quan hệ với độ phân tán diện tích quanh trọng tâm; φ₂ liên quan sự phân bố không đẳng hướng; φ₃, φ₄ kết hợp mômen bậc ba; φ₅, φ₆ thể hiện các quan hệ hình học phi tuyến phức tạp; φ₇ thay đổi dấu dưới phép phản chiếu gương đối với mômen gốc. Một giá trị Hu lớn hơn không nhất thiết là thân dài hơn hay đuôi rộng hơn.

[B0350] e. Khả năng tìm sự tương đồng và khác biệt

[B0351] Giả sử hai con chim có hình dáng tổng thể tương đối giống nhau nhưng được đặt lệch vị trí hoặc có khác biệt nhỏ về kích thước hiển thị

[B0352] Các mômen Hu được xây dựng để có tính bất biến đối với phép tịnh tiến, thay đổi tỉ lệ và phép quay trong điều kiện lý tưởng. Vì vậy, chúng có thể giúp so sánh hình thể mà ít phụ thuộc hơn vào một số phép biến đổi hình học

[B0353] Ngược lại, hai con chim có vùng thân, đường bao và cách phân bố diện tích khác nhau có thể tạo ra các bộ giá trị Hu khác nhau

[B0354] Tuy nhiên, kết quả còn phụ thuộc vào chất lượng vùng hình chim được xác định. Những sai lệch trong đường biên hoặc vùng mask có thể ảnh hưởng đến các giá trị mômen

[B0355] Bộ đặc trưng Histogram of Oriented Gradients ( HOG )

[B0356] a. Đặc điểm thị giác được mô tả

[B0357] HOG được sử dụng để mô tả sự phân bố hướng của các biến đổi cường độ sáng trên ảnh

[B0358] Những biến đổi này thường xuất hiện tại đường viền cơ thể và các đường nét bên trong vùng chim

[B0359] Ví dụ, ranh giới giữa đầu và nền, đường viền lưng, bụng, đuôi hoặc những đường nét trên cánh có thể tạo ra các gradient theo nhiều hướng khác nhau

[B0360] Do HOG giữ lại thông tin hướng gradient theo từng khu vực, bộ đặc trưng này có khả năng biểu diễn những khác biệt về cấu trúc đường nét của ảnh

[B0361] b. Cấu trúc đặc trưng

[B0362] Ảnh dùng tính HOG được đưa về 160 × 160 pixel. Cell 16 × 16 pixel tạo 10 × 10 cell; block 2 × 2 cell trượt 1 cell tạo 9 × 9 block; mỗi cell có 9 bin hướng trong miền [0°,180°). Bộ đặc trưng dùng chuẩn hóa L2-Hys.

[B0363] ⟦EQ049: D_{HOG}=9×9×2×2×9=2916⟧

[B0364] ⟦EQ050: i=([(9b_{r}+b_{c})×2+c_{r}]×2+c_{c})×9+k⟧

[B0365] Trong đó bᵣ, b꜀ ∈ {0,…,8}, cᵣ, c꜀ ∈ {0,1}, k ∈ {0,…,8}. Như vậy từng feature được ánh xạ tới một block, một cell trong block và một bin hướng; số chiều không tự nó là một mức quan trọng hay trọng số.

[B0366] c. Công thức toán học

[B0367] Trước khi tính gradient, chương trình chuyển ảnh sang mức xám, chia cho 255, đặt nền ngoài mask về 0, resize thành 160 × 160 pixel và lấy căn bậc hai cường độ. Gọi J là ảnh cường độ sau đúng thứ tự biến đổi đó:

[B0368] ⟦EQ051: J=sqrt(Resize_{160×160}(M⋅(I_{gray})/(255)))⟧

[B0369] Trong đó M là mask chim, I_gray là ảnh mức xám; nền ngoài mask được đặt bằng 0 trước resize, phép căn bậc hai được áp dụng sau resize và trước khi tính gradient. Các gradient theo hai phương và độ lớn tương ứng:

[B0370] ⟦EQ052: G_{x}(x,y)=J(x+1,y)-J(x-1,y)⟧

[B0371] ⟦EQ053: G_{y}(x,y)=J(x,y+1)-J(x,y-1)⟧

[B0372] ⟦EQ054: m(x,y)=sqrt(G_{x}(x,y)^{2}+G_{y}(x,y)^{2})⟧

[B0373] ⟦EQ055: θ(p)=[(180)/(π)atan2(G_{y}(p),G_{x}(p))] mod 180⟧

[B0374] Hướng θ(p) được biểu diễn theo đơn vị độ trên miền [0°, 180°). Theo implementation scikit-image đã đối chiếu, mỗi pixel đóng góp toàn bộ độ lớn gradient vào một bin hướng chứa góc của pixel; không nội suy đóng góp giữa các bin. Histogram cell được chia cho diện tích cell 16 × 16 = 256 pixel:

[B0375] ⟦EQ056: H_{c,k}=(1)/(256)∑_{p∈c}^{​}(m)(p) 1[20k≤θ(p)<20(k+1)]⟧

[B0376] Ở đây k nhận các giá trị từ 0 đến 8; 𝟙[·] là hàm chỉ thị. Công thức thể hiện phép chia bin cứng theo hướng và chuẩn hóa diện tích cell trước bước L2-Hys theo block.

[B0377] Các histogram của bốn cell trong một block được ghép thành vector v; L2-Hys thực hiện chuẩn hóa L2, giới hạn giá trị và chuẩn hóa lại:

[B0378] ⟦EQ057: u=(v)/(sqrt(∥v∥_{2}^{2}+ε^{2}))⟧

[B0379] ⟦EQ058: t_{j}=min(u_{j},0.2)⟧

[B0380] ⟦EQ059: b=(t)/(sqrt(∥t∥_{2}^{2}+ε^{2}))⟧

[B0381] Ngưỡng 0,2 được áp dụng trước bước chuẩn hóa cuối nên giá trị HOG cuối cùng không nhất thiết ≤ 0,2.

[B0382] Bảng giải thích đại lượng

[B0383] TABLE
Đại lượng | Bản chất toán học | Ý nghĩa
J(x,y) | Cường độ ảnh sau tiền xử lý | Giá trị dùng để tính gradient
Gₓ, Gᵧ | Đạo hàm rời rạc theo hai trục | Mức thay đổi cường độ theo ngang và dọc
m(p) | Độ lớn gradient | Cường độ biến đổi sáng tối tại pixel
θ(p) | Hướng gradient | Góc của vector gradient, quy về miền 0°–180°
c | Cell | Khu vực 16 × 16 pixel
k | Chỉ số bin hướng | Một trong chín khoảng hướng, mỗi khoảng 20°
H(c,k) | Histogram gradient tại cell | Tổng độ lớn gradient thuộc bin k, chia diện tích cell
v | Vector block trước chuẩn hóa | Ghép histogram của bốn cell
b | Vector block sau L2-Hys | Các giá trị HOG được sử dụng trong descriptor cuối

[B0385] d. Giá trị thông tin của từng đặc trưng thành phần

[B0386] Mỗi thành phần thể hiện mức đóng góp gradient thuộc một nhóm hướng tại vị trí block/cell xác định. Hướng gradient thường là pháp tuyến của đường biên cục bộ, không phải hướng kéo dài của đường biên. Feature fᵢ = 0,30 không biểu diễn góc 30° hay 30% diện tích. Các block chồng lấn có thể cùng chứa một cell nhưng chuẩn hóa khác nhau.

[B0387] e. Khả năng tìm sự tương đồng và khác biệt

[B0388] Giả sử hai con chim có màu lông tương đối giống nhau nhưng hình dạng phần lưng, bụng hoặc đuôi khác nhau

[B0389] Sự khác biệt về hình thể có thể tạo ra những đường viền với hướng và vị trí khác nhau

[B0390] Khi đó, các giá trị hướng gradient tại những khu vực tương ứng có thể khác nhau

[B0391] Ngược lại, hai ảnh có các đường nét xuất hiện tại những vị trí và hướng tương tự nhau có thể tạo ra những phân bố hướng gradient gần nhau

[B0392] Tuy nhiên, cần lưu ý rằng các hướng gradient còn xuất hiện tại những ranh giới sáng tối bên trong cơ thể, chẳng hạn hoa văn trên cánh hoặc các mảng lông khác màu

[B0393] Vì vậy, bộ đặc trưng này không chỉ mô tả đường viền ngoài của con chim mà còn chứa một phần thông tin về kết cấu và các đường nét bên trong

[B0394] Tổng hợp các bộ đặc trưng

[B0395] TABLE
Bộ đặc trưng | Số chiều
Global HSV | 288
Spatial HSV | 216
GLCM | 10
Gabor | 36
BBox Silhouette | 64
Hu Moments | 7
HOG | 2916
7 bộ đặc trưng | 3537
