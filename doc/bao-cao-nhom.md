<!--
Bao cao nhom, de tai 13. Dung Word bang: node scripts/build_bao_cao_nhom.cjs
Quet dau cau bang: python scripts/check_report_style.py
So lieu lay tu plans/261205-1552-hoan-thien-theo-de-bai/so-lieu-bao-cao.md

Cu phap md ma script hieu (moi dong mot khoi, dong trong bo qua, khoi chu thich dau file bi bo):
  ::cover  ::toc  ::lot  ::lof  ::abbr  ::refs          bia, muc luc, danh muc bang, hinh, chu viet tat, tai lieu
  ::sign Dong dau dam; Ten; _dong nghieng                  khoi ky ten lech phai, dau cham phay chi la dau tach
  #* Tieu de                                             tieu de phan dau hoac chuong khong so
  # CHƯƠNG 1. ...   ## 1.1 ...   ### 1.1.1 ...            chuong va muc
  - y                                                     danh sach, Word ve ky hieu cham tron
  $$ cong thuc || (2.1)                                   dong cong thuc, style CongThuc, vung ngoai le 1
  ```sql ... ```                                          khoi Spark SQL nguyen van, style SqlCode, vung ngoai le 2
  ![Hình 3.1. Chu thich](images/x.png)                    hinh va chu thich duoi hinh
  TABLE Bảng 3.1. Chu thich  roi cac dong | a | b |        bang, o nhieu y viet <br>, y bat dau bang gach va cach thanh cham tron
  [@key] hoac [@a; @b]                                    trich dan, in ra [1], [2]
Muc tai lieu tham khao dung style TaiLieu, vung ngoai le 3.
-->

::cover

#* LỊCH LÀM VIỆC NHÓM HẰNG TUẦN

Nhóm thực hiện đề tài trong 12 tuần, từ ngày 14/09/2026 đến ngày 06/12/2026. Các tuần có nội dung lập trình được đối chiếu với lịch sử commit trong kho mã nguồn. Các tuần không có commit là thời gian nhóm tìm hiểu lý thuyết, thiết kế và viết tài liệu. Cột người thực hiện ghi theo phân công của nhóm.

TABLE -
| Tuần | Thời gian | Nội dung | Người thực hiện | Kết quả |
| 1 | 14/09 đến 20/09/2026 | Như dựng hạ tầng Spark, HDFS, Elasticsearch và Kibana bằng Docker Compose. Định xây dựng hợp đồng log, bộ sinh log mô phỏng có nhãn và job ingest từ tầng bronze sang tầng silver | Như, Định | Cụm chạy được trên một máy, sinh được log mô phỏng có nhãn và ghi được tầng silver |
| 2 | 21/09 đến 27/09/2026 | Tìm hiểu lý thuyết access log, mã trạng thái HTTP và mô hình tổ chức dữ liệu bronze, silver, gold | Cả nhóm | Thống nhất cách tổ chức hồ dữ liệu |
| 3 | 28/09 đến 04/10/2026 | Tìm hiểu Spark DataFrame, Spark SQL, định dạng Parquet và cách phân vùng dữ liệu | Cả nhóm | Chọn Parquet phân vùng theo ngày và giờ cho tầng silver |
| 4 | 05/10 đến 11/10/2026 | Tìm hiểu KMeans, hệ số silhouette, CBLOF và Structured Streaming | Cả nhóm | Chọn hướng phân cụm kết hợp điểm CBLOF |
| 5 | 12/10 đến 18/10/2026 | Định xây dựng phần dùng chung cho xử lý lô và thời gian thực, ingest log NASA, trích đặc trưng theo cửa sổ, huấn luyện KMeans và CBLOF với ngưỡng phân vị 99. Như xây dựng nhánh streaming, đưa dữ liệu sang Elasticsearch, dựng dashboard Kibana và kiểm thử thời gian thực | Định, Như | Model được chốt ngày 13/10/2026, hai nhánh được gộp vào nhánh chính |
| 6 | 19/10 đến 25/10/2026 | Tìm hiểu cách thiết kế trang giám sát và luật cảnh báo của Kibana | Như | Phác thảo giao diện trang giám sát |
| 7 | 26/10 đến 01/11/2026 | Xây dựng trang giám sát tiếng Việt, cảnh báo trực tiếp có giải thích, mô phỏng tấn công và kiểm tra tự động | Như | Trang giám sát chạy được các kịch bản tấn công |
| 8 | 02/11 đến 08/11/2026 | Tìm hiểu cách đánh giá mô hình không giám sát, viết tài liệu kỹ thuật | Cả nhóm | Bản nháp tài liệu kỹ thuật |
| 9 | 09/11 đến 15/11/2026 | Chuẩn bị báo cáo và slide | Cả nhóm | Bản nháp báo cáo và slide |
| 10 | 16/11 đến 22/11/2026 | Mỗi thành viên viết báo cáo phần việc của mình. Như làm trang kết quả tĩnh và giao diện mới cho trang giám sát. Định rà soát và gộp nhánh trang giám sát vào nhánh chính | Như, Định | Báo cáo phần riêng, trang giám sát hoàn chỉnh |
| 11 | 23/11 đến 29/11/2026 | Rà soát sản phẩm theo đề bài và tiêu chí chấm, lập kế hoạch hoàn thiện | Cả nhóm | Kế hoạch hoàn thiện |
| 12 | 30/11 đến 06/12/2026 | Kiểm chứng bước làm sạch bằng dữ liệu bẩn có đáp án, chạy toàn bộ pipeline trên HDFS, thống kê lỗi bằng Spark SQL, đo hiệu năng lưu trữ, viết lại báo cáo | Như | Pipeline chạy trên HDFS, báo cáo hoàn chỉnh |

#* CÔNG VIỆC CỦA TỪNG THÀNH VIÊN

TABLE -
| Thành viên | MSSV | Công việc | Mức độ hoàn thành | Tỷ lệ đóng góp |
| Nguyễn Xuân Định | 2001230178 | - Bộ sinh log mô phỏng có nhãn<br>- Làm sạch dữ liệu NASA và dữ liệu mô phỏng<br>- Trích xuất đặc trưng theo cửa sổ<br>- Huấn luyện và đánh giá mô hình KMeans, CBLOF | 100 % | 50 % |
| Hồ Ngọc Phương Như | 2001230629 | - Hạ tầng HDFS, Spark, Elasticsearch, Kibana<br>- Phát hiện thời gian thực bằng Structured Streaming<br>- Đưa dữ liệu sang Elasticsearch, dashboard và luật cảnh báo<br>- Trang giám sát<br>- Hoàn thiện tháng 12 gồm pipeline trên HDFS, kiểm chứng làm sạch, thống kê lỗi bằng Spark SQL, đo hiệu năng | 100 % | 50 % |

#* LỜI CAM ĐOAN

Nhóm xin cam đoan báo cáo đề tài Phân tích dữ liệu nhật ký hệ thống để phát hiện bất thường là kết quả làm việc của nhóm dưới sự hướng dẫn của Thầy Ngô Dương Hà. Các số liệu và kết quả trình bày trong báo cáo được lấy từ các lần chạy thực tế của hệ thống và có tệp kết quả lưu cùng mã nguồn. Các tài liệu tham khảo được trích dẫn đầy đủ trong danh mục tài liệu tham khảo.

Nhóm xin chịu hoàn toàn trách nhiệm về nội dung của báo cáo.

::sign Nhóm thực hiện; Nguyễn Xuân Định; Hồ Ngọc Phương Như

#* LỜI CẢM ƠN

Nhóm xin chân thành cảm ơn Thầy Ngô Dương Hà đã giảng dạy môn Nhập môn Big Data và hướng dẫn nhóm trong suốt quá trình thực hiện đề tài. Những kiến thức về hệ thống lưu trữ phân tán, xử lý dữ liệu bằng Spark và cách trình bày một báo cáo kỹ thuật là nền tảng để nhóm hoàn thành sản phẩm này.

Nhóm cũng xin cảm ơn Khoa Công nghệ Thông tin, Trường Đại học Công Thương Thành phố Hồ Chí Minh đã tạo điều kiện học tập. Do thời gian và kinh nghiệm còn hạn chế, báo cáo khó tránh khỏi thiếu sót. Nhóm rất mong nhận được góp ý để hoàn thiện đề tài.

::toc

::abbr

::lot

::lof

# CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI

## 1.1 Bối cảnh và bài toán

Mỗi request gửi tới máy chủ web được ghi thành một dòng trong access log. Dòng log cho biết địa chỉ client, thời điểm, phương thức, đường dẫn được yêu cầu, mã trạng thái và kích thước phản hồi. Log là nguồn dữ liệu chính để theo dõi độ tin cậy của hệ thống và điều tra sự cố [@he2021].

Các kiểu tấn công phổ biến vào ứng dụng web đều để lại dấu vết trong access log. Tấn công dò mật khẩu tạo nhiều request đăng nhập thất bại liên tiếp từ cùng một nguồn [@owasp_brute]. Tấn công chèn SQL đưa câu lệnh vào tham số của đường dẫn để can thiệp vào truy vấn cơ sở dữ liệu [@owasp_sqli]. Tấn công dò quét gửi request tới hàng loạt đường dẫn không được công bố nhằm tìm tài nguyên bị lộ, phần lớn nhận mã 404 [@owasp_forced]. Tấn công từ chối dịch vụ gửi khối lượng request lớn trong thời gian ngắn để làm cạn tài nguyên của máy chủ [@owasp_dos].

Khi log tăng lên hàng triệu dòng, người quản trị không thể đọc thủ công để tìm các dấu vết này. Phát hiện bất thường là bài toán tìm các mẫu dữ liệu không khớp với hành vi được xem là bình thường [@chandola2009]. Với access log thực tế, nhãn tấn công thường không có sẵn, nên phương pháp không giám sát phù hợp hơn các phương pháp phân loại cần nhãn.

Bài toán của đề tài được phát biểu như sau. Từ access log HTTP, hệ thống xác định các cặp địa chỉ IP và khung thời gian 5 phút có hành vi lệch khỏi số đông, thống kê lỗi HTTP theo thời gian, đưa kết quả lên dashboard và phát cảnh báo khi xuất hiện sự kiện bất thường mới.

## 1.2 Mục tiêu, phạm vi, đầu vào và đầu ra

Mục tiêu của đề tài bám theo năm yêu cầu của đề bài.

- Thu thập access log từ máy chủ web thật và từ bộ sinh log có nhãn.
- Lưu trữ dữ liệu trên HDFS theo các tầng bronze, silver, gold và phục vụ truy vấn trên Elasticsearch.
- Dùng Spark để làm sạch, trích xuất đặc trưng và thống kê lỗi, trong đó phần thống kê lỗi viết bằng Spark SQL.
- Phát hiện bất thường bằng phân cụm KMeans kết hợp điểm CBLOF, chạy được cả theo lô và trong thời gian thực.
- Xây dựng dashboard thống kê lỗi trên Kibana, luật cảnh báo sự kiện bất thường và trang giám sát.

Phạm vi của đề tài giới hạn ở access log HTTP. Log của hệ điều hành và log thiết bị mạng không thuộc phạm vi xử lý. Toàn bộ hệ thống chạy trên một máy tính cá nhân, gồm một cụm Docker có một Spark worker và một DataNode.

Đầu vào của hệ thống gồm ba loại. Loại thứ nhất là log của máy chủ NASA ở định dạng CLF, nén gzip. Loại thứ hai là log mô phỏng ở định dạng JSONL có nhãn tấn công. Loại thứ ba là luồng log mô phỏng được phát liên tục để kiểm thử phát hiện trong thời gian thực.

Đầu ra của hệ thống gồm dữ liệu silver đã làm sạch ở định dạng Parquet, bảng đặc trưng theo cửa sổ, điểm bất thường của từng cửa sổ, danh sách cảnh báo, các bảng thống kê lỗi, hai dashboard Kibana, một luật cảnh báo và một trang giám sát bằng tiếng Việt.

Sản phẩm có ba giá trị chính đối với người quản trị. Mô hình phát hiện không cần nhãn nên áp dụng được cho log thật. Mỗi cảnh báo kèm theo đặc trưng lệch nhiều nhất so với hành vi bình thường, giúp người đọc hiểu lý do bị cảnh báo. Cùng một mô hình được dùng cho phân tích theo lô và cho phát hiện trong thời gian thực.

## 1.3 Hai nguồn dữ liệu

Nguồn thứ nhất là log của máy chủ web thuộc Trung tâm Vũ trụ Kennedy của NASA trong tháng 7 năm 1995, do Internet Traffic Archive công bố [@nasa]. Bộ log có 1.891.715 dòng, kéo dài từ 4 giờ 00 phút 01 giây ngày 01/07/1995 đến 17 giờ 32 phút 25 giây ngày 28/07/1995 theo giờ UTC, với khoảng 79.433 host khác nhau. Đây là log thật nên phản ánh đúng sự lộn xộn của dữ liệu thực tế, nhưng không có nhãn tấn công. Mỗi dòng chỉ có các trường của định dạng CLF gồm host, thời điểm, dòng request, mã trạng thái và số byte trả về.

Nguồn thứ hai là log mô phỏng một trang đọc bài viết có tầng cache đặt trước cơ sở dữ liệu. Bộ sinh log do nhóm viết bằng Python chỉ dùng thư viện chuẩn, mọi giá trị ngẫu nhiên đi qua một bộ sinh số có seed nên kết quả tái lập được. Traffic bình thường được sinh theo phiên của người đọc, mỗi request có trạng thái cache HIT hoặc MISS. Bốn bộ chèn tấn công sinh các chiến dịch dò mật khẩu, chèn SQL, dò quét và DDoS phá cache. Mỗi bản ghi có trường đánh dấu bất thường và nhãn loại tấn công, dùng để đánh giá mô hình.

Bộ dữ liệu mô phỏng chính được sinh trong 1.440 phút bắt đầu từ ngày 10/01/2026, tốc độ 12 request mỗi giây, 30 chiến dịch cho mỗi loại tấn công, seed 42. Kết quả gồm 1.065.283 dòng, trong đó 1.036.301 request bình thường và 28.982 request tấn công, chiếm 2,72 %. Theo loại, DDoS có 25.461 request từ 1.162 IP, dò mật khẩu có 1.484 request, dò quét có 1.230 request, chèn SQL có 807 request, mỗi loại này đến từ 30 IP. Traffic bình thường đến từ 107.783 IP. Bảng 1.1 so sánh đặc điểm của hai nguồn dữ liệu.

TABLE Bảng 1.1. So sánh hai nguồn dữ liệu
| Tiêu chí | Log NASA | Log mô phỏng |
| Nguồn | Internet Traffic Archive | Bộ sinh log của nhóm |
| Định dạng | CLF, văn bản nén gzip | JSONL |
| Số dòng | 1.891.715 | 1.065.283 |
| Thời gian | 01/07/1995 đến 28/07/1995 | 1.440 phút từ ngày 10/01/2026 |
| Nhãn tấn công | Không có | Có cho từng bản ghi |
| Trường riêng | Không có | Độ trễ, trạng thái cache, mã bài viết, user agent, mã truy vết |

## 1.4 Đặc điểm dữ liệu lớn theo 5V

Bảng 1.2 trình bày cách năm đặc điểm của dữ liệu lớn thể hiện trong đề tài.

TABLE Bảng 1.2. Đặc điểm dữ liệu lớn của đề tài theo 5V
| Đặc điểm | Biểu hiện trong đề tài |
| Volume | Gần 3 triệu dòng log từ hai nguồn. Trên HDFS, thư mục bronze của dữ liệu mô phỏng chiếm 529,6 MB, silver mô phỏng 77,3 MB, silver NASA 27,3 MB |
| Velocity | Luồng log thời gian thực được xử lý theo lô vi mô 10 giây một lần. Cảnh báo đầu tiên xuất hiện sau 14,4 giây với DDoS và 16,4 giây với dò quét |
| Variety | Log NASA là văn bản bán cấu trúc cần tách trường bằng biểu thức chính quy. Log mô phỏng là JSONL có cấu trúc với nhiều trường hơn |
| Veracity | Log NASA có 6 dòng hỏng, 835 dòng trùng tuyệt đối, 19.721 dòng thiếu số byte, 3.732 request HTTP/0.9 thiếu phiên bản giao thức. Bước làm sạch được kiểm chứng trên tập dữ liệu bẩn 8.121 dòng có đáp án |
| Value | Tỷ lệ lỗi HTTP 0,58 % trên NASA và 9,55 % trên mô phỏng, 9 giờ lỗi tăng đột biến trên NASA, 2.069 cảnh báo trên dữ liệu mô phỏng và 2.423 cảnh báo trên NASA |

Quy mô dữ liệu của đề tài ở mức vừa phải so với hệ thống thật, vốn có thể sinh hàng chục gigabyte log mỗi ngày. Nhóm vẫn chọn công cụ phân tán gồm HDFS, Spark và Elasticsearch vì các công cụ này mở rộng được bằng cách thêm nút mà không phải viết lại chương trình.

## 1.5 Đối chiếu yêu cầu của đề tài

Bảng 1.3 đối chiếu năm yêu cầu của đề tài với thành phần đáp ứng trong hệ thống và vị trí trình bày trong báo cáo.

TABLE Bảng 1.3. Đối chiếu yêu cầu của đề tài với thành phần đáp ứng
| Yêu cầu | Thành phần đáp ứng | Mục |
| Dữ liệu log từ máy chủ, ứng dụng hoặc mạng | Access log thật của máy chủ NASA và log mô phỏng có nhãn | 1.3, 3.2 |
| Lưu trữ trên HDFS hoặc Elasticsearch | Hồ dữ liệu bronze, silver, gold trên HDFS. Log, đặc trưng và cảnh báo trên Elasticsearch | 3.3, 3.9 |
| Dùng Spark để xử lý và trích xuất đặc trưng | Job làm sạch, trích đặc trưng theo cửa sổ, thống kê lỗi bằng Spark SQL | 3.2, 3.4, 3.5 |
| Phân cụm hoặc phát hiện bất thường | KMeans kết hợp điểm CBLOF theo lô và trong thời gian thực, phát hiện giờ lỗi đột biến bằng z score | 3.5, 3.6, 3.7 |
| Dashboard thống kê lỗi và cảnh báo sự kiện bất thường | Hai dashboard Kibana, luật cảnh báo của Kibana, trang giám sát | 3.10, 3.11 |

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

## 2.1 Access log và mã trạng thái HTTP

Access log ghi lại mỗi request mà máy chủ web đã xử lý. Định dạng CLF của máy chủ Apache gồm các trường theo thứ tự host của client, định danh người dùng, tên người dùng đã xác thực, thời điểm nhận request kèm múi giờ, dòng request gồm phương thức, đường dẫn và phiên bản giao thức, mã trạng thái và số byte trả về [@httpd_logs]. Trường không có giá trị được ghi bằng một ký hiệu thay thế, ví dụ phản hồi không có nội dung thì trường số byte để trống.

Mã trạng thái HTTP có ba chữ số, chữ số đầu xác định nhóm phản hồi [@rfc9110]. Bảng 2.1 tóm tắt các nhóm mã. Trong báo cáo, một request được tính là lỗi khi mã trạng thái từ 400 trở lên.

TABLE Bảng 2.1. Các nhóm mã trạng thái HTTP
| Nhóm | Ý nghĩa | Ví dụ trong dữ liệu của đề tài |
| 1xx | Thông tin, request đang được xử lý | Không xuất hiện |
| 2xx | Request thành công | 200 trả về nội dung |
| 3xx | Chuyển hướng hoặc dùng bản lưu ở client | 302 chuyển hướng, 304 nội dung không đổi |
| 4xx | Lỗi phía client | 401 chưa xác thực, 403 bị từ chối, 404 không tìm thấy |
| 5xx | Lỗi phía máy chủ | 500 lỗi nội bộ, 501 phương thức không được hỗ trợ |

## 2.2 HDFS và mô hình tổ chức dữ liệu bronze, silver, gold

HDFS là hệ thống tệp phân tán của Hadoop, thiết kế cho các tệp lớn được ghi một lần và đọc nhiều lần [@hdfs_arch; @shvachko2010]. Một cụm HDFS có một NameNode quản lý không gian tên và vị trí các block, cùng nhiều DataNode lưu dữ liệu thật. Mỗi tệp được chia thành các block có kích thước lớn. Mỗi block được nhân bản trên nhiều DataNode theo hệ số nhân bản, nên dữ liệu vẫn đọc được khi một nút bị hỏng. Ứng dụng đọc và ghi HDFS qua đường dẫn có tiền tố hdfs, Spark xử lý mỗi block như một phần dữ liệu có thể xử lý song song.

Mô hình bronze, silver, gold tổ chức hồ dữ liệu thành các tầng có chất lượng tăng dần [@medallion]. Tầng bronze giữ dữ liệu thô đúng như khi thu thập, nhờ đó có thể xử lý lại từ đầu khi quy tắc làm sạch thay đổi. Tầng silver chứa dữ liệu đã làm sạch, chuẩn hóa kiểu và loại bỏ dòng lỗi. Tầng gold chứa dữ liệu đã tổng hợp phục vụ trực tiếp cho phân tích, ví dụ bảng đặc trưng, điểm bất thường, cảnh báo và bảng thống kê. Đề tài đặt thêm một tầng raw để giữ tệp log NASA nén gốc trước khi đọc.

## 2.3 Định dạng Parquet và phân vùng dữ liệu

Parquet là định dạng lưu trữ theo cột [@parquet]. Dữ liệu được chia thành các row group, trong mỗi row group các giá trị của cùng một cột được lưu liền nhau và nén riêng. Cách lưu này có hai lợi ích cho truy vấn phân tích. Truy vấn chỉ đọc các cột cần dùng thay vì đọc cả dòng. Các giá trị cùng kiểu đứng cạnh nhau nên nén tốt hơn định dạng theo dòng như JSON. Parquet còn ghi giá trị nhỏ nhất và lớn nhất của từng cột trong mỗi row group, nhờ đó bộ đọc bỏ qua được các row group chắc chắn không thỏa điều kiện lọc.

Phân vùng kiểu Hive chia dữ liệu thành các thư mục con theo giá trị của cột phân vùng. Trong đề tài, dữ liệu được phân vùng theo cột ngày dt và cột giờ hour, ví dụ thư mục hour=00 chứa dữ liệu của giờ đầu tiên trong ngày. Khi truy vấn lọc theo cột phân vùng, Spark chỉ liệt kê và đọc các thư mục khớp điều kiện. Cách phân vùng này còn cho phép xử lý lại đúng một số giờ mà không ghi đè cả bảng.

## 2.4 Apache Spark

Spark là nền tảng xử lý dữ liệu phân tán trong bộ nhớ [@zaharia2016]. Một ứng dụng Spark gồm chương trình driver lập kế hoạch thực thi và các executor chạy trên worker để xử lý từng phần dữ liệu. Trình quản lý cụm standalone đi kèm Spark cấp phát lõi và bộ nhớ của worker cho các ứng dụng.

RDD là trừu tượng nền tảng của Spark, biểu diễn một tập phần tử bất biến được chia thành nhiều partition trên cụm. Các phép biến đổi như map hay reduceByKey được thực hiện lười, Spark chỉ chạy khi gặp một hành động cần kết quả. Mỗi RDD ghi lại chuỗi phép biến đổi đã tạo ra nó, nên khi một partition bị mất, Spark tính lại partition đó từ dữ liệu nguồn.

DataFrame bổ sung schema cho dữ liệu phân tán, mỗi cột có tên và kiểu xác định. Spark SQL cho phép truy vấn DataFrame bằng câu lệnh SQL. Câu lệnh SQL và chương trình viết bằng DataFrame API đều được bộ tối ưu Catalyst chuyển thành cùng một dạng kế hoạch logic, tối ưu bằng các luật như đẩy điều kiện lọc xuống nguồn đọc và chỉ đọc cột cần dùng, rồi sinh kế hoạch vật lý để thực thi [@zaharia2016]. Vì vậy hai cách viết cho cùng một phép tính có hiệu năng gần như nhau.

Structured Streaming xem luồng dữ liệu như một bảng không giới hạn liên tục được thêm dòng [@spark_ss; @armbrust2018]. Người lập trình viết truy vấn giống truy vấn trên dữ liệu tĩnh, Spark thực thi truy vấn theo từng lô vi mô, mỗi lô được kích hoạt sau một khoảng thời gian cố định gọi là trigger. Phép gom theo cửa sổ thời gian sự kiện cần giữ trạng thái của các cửa sổ chưa đóng. Watermark quy định độ trễ tối đa của dữ liệu đến muộn, cửa sổ cũ hơn watermark bị đóng và trạng thái được giải phóng. Checkpoint lưu vị trí dữ liệu đã đọc và trạng thái trung gian, nên khi khởi động lại, truy vấn tiếp tục từ chỗ đã dừng. Ở chế độ update, mỗi lô chỉ xuất các cửa sổ có thay đổi. Hàm foreachBatch cho phép xử lý kết quả của mỗi lô vi mô như một DataFrame tĩnh, ví dụ chấm điểm bằng mô hình rồi ghi sang Elasticsearch.

## 2.5 Chất lượng dữ liệu

Log thu thập từ hệ thống thật thường có lỗi. Các vấn đề thường gặp gồm thiếu trường bắt buộc, giá trị sai định dạng, giá trị nằm ngoài danh mục cho phép, giá trị nằm ngoài miền hợp lệ, bản ghi trùng lặp và vi phạm ràng buộc giữa các trường. Với dữ liệu có nhãn, ràng buộc quan trọng nhất là cờ bất thường và nhãn loại tấn công phải nhất quán với nhau.

Nguyên tắc xử lý của đề tài là cách ly thay vì xóa. Dòng lỗi được ghi vào một khu cách ly cùng lý do bị loại và nội dung gốc, nhờ đó có thể truy vết và thống kê theo từng lý do. Mỗi dòng chỉ nhận một lý do theo thứ tự kiểm tra cố định, để tổng số dòng bị loại bằng tổng của các lý do. Các giá trị có thể sửa mà không làm sai lệch ý nghĩa, như khoảng trắng thừa hay chữ hoa chữ thường, được chuẩn hóa và giữ lại.

## 2.6 Đặc trưng theo cửa sổ thời gian

Một request riêng lẻ hiếm khi đủ để kết luận là tấn công. Hành vi bất thường chỉ thể hiện khi xét nhiều request của cùng một nguồn trong một khoảng thời gian. Vì vậy request được gom theo khóa gồm địa chỉ IP và cửa sổ thời gian, mỗi nhóm cho ra một vectơ đặc trưng. Cửa sổ cố định chia trục thời gian thành các đoạn liền nhau không chồng lấn, phù hợp cho xử lý theo lô. Cửa sổ trượt có độ dài cố định nhưng bắt đầu sau mỗi bước trượt ngắn hơn độ dài cửa sổ, nên các cửa sổ chồng lên nhau và kết quả được cập nhật thường xuyên hơn, phù hợp cho xử lý thời gian thực.

Đặc trưng được chia thành ba nhóm. Nhóm đếm gồm số request và số đường dẫn khác nhau. Nhóm tỷ lệ gồm tỷ lệ request có mã 4xx, 5xx, 404, tỷ lệ request POST, tỷ lệ đường dẫn đáng ngờ và tỷ lệ tài nguyên tĩnh. Nhóm kích thước gồm số byte trung bình và lớn nhất. Riêng tốc độ request được tính theo công thức 2.1, trong đó thời gian tính bằng giây và việc cộng thêm một giây tránh chia cho không khi mọi request rơi vào cùng một thời điểm.

$$ burst_rate = n_req / (t_last − t_first + 1) || (2.1)

Các đặc trưng đếm và đặc trưng byte có phân bố lệch mạnh, một số cửa sổ có số request lớn hơn hàng nghìn lần so với số đông. Nếu đưa trực tiếp vào mô hình, các giá trị cực lớn này lấn át những đặc trưng còn lại. Hệ thống biến đổi các đặc trưng này cùng tốc độ request theo công thức 2.2 trước khi chuẩn hóa, các đặc trưng tỷ lệ vốn nằm trong đoạn từ 0 đến 1 được giữ nguyên.

$$ x' = ln(1 + x) || (2.2)

## 2.7 Chuẩn hóa, thuật toán KMeans và hệ số silhouette

KMeans đo khoảng cách Euclid nên đặc trưng có thang đo lớn sẽ chi phối kết quả. Chuẩn hóa theo công thức 2.3 đưa mỗi đặc trưng về trung bình 0 và độ lệch chuẩn 1, trong đó μ và σ là trung bình và độ lệch chuẩn tính trên tập huấn luyện [@spark_features].

$$ z = (x − μ) / σ || (2.3)

KMeans chia n điểm thành k cụm sao cho tổng bình phương khoảng cách từ mỗi điểm tới tâm cụm của nó nhỏ nhất, theo công thức 2.4 với c_j là tâm của cụm C_j [@lloyd1982]. Thuật toán lặp hai bước gán mỗi điểm vào cụm có tâm gần nhất và tính lại tâm cụm bằng trung bình các điểm trong cụm, cho tới khi tâm cụm không còn thay đổi đáng kể. Spark MLlib khởi tạo tâm cụm bằng phương pháp song song dựa trên KMeans++, giúp kết quả ổn định hơn khởi tạo ngẫu nhiên khi dữ liệu lớn [@bahmani2012; @spark_clustering].

$$ J = Σ_j Σ_{x ∈ C_j} ‖x − c_j‖² || (2.4)

Hệ số silhouette đánh giá chất lượng phân cụm mà không cần nhãn [@rousseeuw1987]. Với mỗi điểm i, a_i là khoảng cách trung bình tới các điểm cùng cụm, b_i là khoảng cách trung bình nhỏ nhất tới các điểm của một cụm khác. Hệ số của một điểm tính theo công thức 2.5, nhận giá trị từ âm một đến một. Giá trị gần một cho biết điểm nằm gọn trong cụm của nó và tách xa cụm khác. Hệ số của cả tập là trung bình trên mọi điểm và được dùng để chọn số cụm k.

$$ s_i = (b_i − a_i) / max(a_i, b_i) || (2.5)

## 2.8 CBLOF, ngưỡng phân vị và các độ đo đánh giá

CBLOF xác định điểm bất thường dựa trên kết quả phân cụm [@he2003]. Các cụm được chia thành cụm lớn và cụm nhỏ, giả định rằng hành vi bình thường chiếm số đông nên tạo thành các cụm lớn. Trong đề tài, cụm lớn là cụm chứa từ 5 % số điểm trở lên. Điểm bất thường của một cửa sổ x được tính theo công thức 2.6 nếu x thuộc cụm lớn và theo công thức 2.7 nếu x thuộc cụm nhỏ, trong đó c_x là tâm cụm chứa x, L là tập tâm của các cụm lớn và d là khoảng cách Euclid trên dữ liệu đã chuẩn hóa.

$$ score(x) = d(x, c_x) || (2.6)

$$ score(x) = min_{c ∈ L} d(x, c) || (2.7)

Lý do không dùng khoảng cách tới tâm cụm của chính điểm đó cho mọi trường hợp là các cửa sổ tấn công giống nhau thường tự gom thành một cụm nhỏ. Khi đó khoảng cách từ cửa sổ tấn công tới tâm cụm của nó lại nhỏ và điểm bất thường bị đánh giá thấp. Đo khoảng cách tới cụm lớn gần nhất phản ánh đúng mức độ lệch của cửa sổ so với hành vi bình thường.

Ngưỡng θ được chọn bằng phân vị 99 của điểm trên tập huấn luyện. Cửa sổ có điểm lớn hơn θ bị gắn là bất thường. Cách chọn này không dùng nhãn, tương ứng giả định khoảng một phần trăm cửa sổ của dữ liệu huấn luyện là bất thường.

Khi có nhãn để đánh giá, kết quả dự đoán được so với nhãn thật thành bốn đại lượng TP, FP, FN, TN. Các độ đo dùng trong báo cáo tính theo công thức 2.8 đến 2.11. Với dữ liệu mất cân bằng như log, trong đó cửa sổ bất thường chỉ chiếm phần nhỏ, đường precision recall và diện tích dưới đường này phản ánh chất lượng xếp hạng tốt hơn đường ROC [@davis2006].

$$ Precision = TP / (TP + FP) || (2.8)

$$ Recall = TP / (TP + FN) || (2.9)

$$ F1 = 2 · Precision · Recall / (Precision + Recall) || (2.10)

$$ FPR = FP / (FP + TN) || (2.11)

## 2.9 Phát hiện giờ lỗi tăng đột biến bằng z score

Bên cạnh mô hình theo IP, đề tài phát hiện các giờ có tỷ lệ lỗi tăng bất thường trên toàn máy chủ. Gọi r_h là tỷ lệ request lỗi trong giờ h. Điểm z của giờ h được tính theo công thức 2.12, trong đó trung bình và độ lệch chuẩn mẫu tính trên mọi giờ của cùng một nguồn dữ liệu.

$$ z_h = (r_h − mean(r)) / std(r) || (2.12)

Một giờ được xem là đột biến khi z từ 3 trở lên và giờ đó có ít nhất 50 request. Điều kiện số request tối thiểu loại bỏ các giờ có rất ít request, vốn có tỷ lệ lỗi dao động mạnh do ngẫu nhiên.

## 2.10 Elasticsearch và Kibana

Elasticsearch là hệ thống lưu trữ và tìm kiếm phân tán. Dữ liệu được lưu thành các document JSON trong index, mỗi document có một mã định danh [@es_index]. Mapping khai báo kiểu của từng trường [@es_mapping]. Trường kiểu keyword lưu nguyên giá trị, dùng cho lọc chính xác và gom nhóm như mã trạng thái hay địa chỉ IP [@es_keyword]. Thư viện Elasticsearch for Apache Hadoop cung cấp connector để Spark ghi DataFrame vào Elasticsearch song song từ các executor [@es_hadoop].

Kibana là công cụ trực quan hóa dữ liệu của Elasticsearch. Data view xác định tập index và trường thời gian mà dashboard truy vấn [@kb_dataview]. Lens dựng biểu đồ bằng cách kéo thả trường dữ liệu [@kb_lens]. Luật truy vấn Elasticsearch chạy một truy vấn theo chu kỳ và kích hoạt hành động khi số document thỏa điều kiện [@kb_esquery]. Cơ chế alerting của Kibana quản lý lịch chạy, trạng thái và lịch sử của các luật [@kb_alerting].

# CHƯƠNG 3. XÂY DỰNG ỨNG DỤNG, TRỰC QUAN HÓA DỮ LIỆU

## 3.1 Kiến trúc tổng thể và môi trường

Hình 3.1 trình bày kiến trúc tổng thể của hệ thống. Log NASA và log của bộ sinh được đưa vào HDFS. Spark đọc dữ liệu thô, làm sạch rồi ghi tầng silver. Từ silver, Spark trích đặc trưng theo cửa sổ và thống kê lỗi bằng Spark SQL, kết quả ghi vào tầng gold. Mô hình KMeans và CBLOF đọc đặc trưng ở gold, ghi lại điểm và cảnh báo vào gold. Job xuất dữ liệu đọc gold và silver trên HDFS rồi ghi sang Elasticsearch để Kibana và trang giám sát truy vấn. Nhánh thời gian thực nhận luồng log từ bộ phát log, dùng Structured Streaming tính đặc trưng trên cửa sổ trượt, nạp mô hình đã chốt để chấm điểm và ghi cảnh báo thẳng sang Elasticsearch.

![Hình 3.1. Kiến trúc tổng thể của hệ thống](images/kien_truc_2026-12-05.png)

Toàn bộ hạ tầng chạy bằng Docker Compose trên một máy tính, gồm các container Spark master, Spark worker, NameNode, DataNode, Elasticsearch và Kibana. Ảnh Docker của Spark được bổ sung thư viện NumPy, pandas, PyArrow và connector Elasticsearch để mọi job chạy được trên cụm. Mọi job đều được gửi lên cụm Spark standalone qua Spark master, không chạy ở chế độ local. Bảng 3.1 liệt kê phiên bản và cấu hình của từng thành phần.

TABLE Bảng 3.1. Môi trường thực hiện
| Thành phần | Phiên bản | Cấu hình |
| Apache Spark | 3.5.8, Java 17, Python 3 | Một master, một worker 2 lõi và 2 GB bộ nhớ, 16 partition khi shuffle |
| Hadoop HDFS | 3.2.1 | Một NameNode, một DataNode, hệ số nhân bản 1 |
| Elasticsearch | 8.19.14 | Một nút |
| Kibana | 8.19.14 | Hai dashboard, một luật cảnh báo |
| Trang giám sát | Python 3, thư viện chuẩn | Chạy trên máy cục bộ |

Hình 3.2 là giao diện Spark master sau lần chạy toàn bộ pipeline ngày 05/12/2026. Cụm có một worker với 2 lõi và 2 GB bộ nhớ, danh sách bên dưới là các ứng dụng đã hoàn thành.

![Hình 3.2. Giao diện Spark master với một worker và các ứng dụng đã chạy](images/spark_apps_2026-12-05.png)

## 3.2 Thu thập và làm sạch dữ liệu

### 3.2.1 Log NASA

Tệp log NASA nén gzip được đưa lên tầng raw của HDFS. Job ingest log NASA đọc tệp trực tiếp từ HDFS. Tệp gzip không chia nhỏ được nên Spark chỉ đọc bằng một partition, job chia lại dữ liệu thành 16 partition trước các bước xử lý tiếp theo để tận dụng các lõi của worker.

Mỗi dòng được tách trường bằng biểu thức chính quy theo định dạng CLF. Dòng không hợp lệ được gán đúng một lý do loại theo thứ tự kiểm tra cố định. Đầu tiên là dòng không khớp mẫu CLF. Tiếp theo là dòng request không bắt đầu bằng một phương thức HTTP hợp lệ hoặc thiếu đường dẫn. Cuối cùng là thời điểm không đọc được. Trong 1.891.715 dòng đọc vào, 6 dòng bị loại và ghi vào khu cách ly, gồm 5 dòng có request sai dạng và 1 dòng không khớp mẫu CLF. Tầng silver nhận 1.891.709 dòng.

Một số dòng có điểm khác thường nhưng vẫn là request thật, nên được giữ lại và đánh dấu thay vì loại bỏ. Có 3.732 request kiểu HTTP/0.9 không ghi phiên bản giao thức, 974 request có đường dẫn chứa dấu cách, 19.721 dòng không có số byte và được gán số byte bằng 0. Có 835 dòng trùng tuyệt đối với một dòng khác. Log NASA chỉ ghi thời điểm đến từng giây nên nhiều request giống nhau trong cùng một giây là traffic thật, vì vậy các dòng này được giữ lại và chỉ được đếm. Phản hồi lớn nhất là 6.823.936 byte, không có phản hồi nào trên 10 MB.

Thời điểm của mỗi request được chuyển về giờ UTC, sau đó dữ liệu được phân vùng theo ngày và giờ. Silver NASA có 662 phân vùng, ứng với 662 giờ có dữ liệu. Bảng 3.2 tổng hợp kết quả làm sạch log NASA.

TABLE Bảng 3.2. Kết quả làm sạch log NASA
| Chỉ số | Số dòng | Cách xử lý |
| Dòng đọc từ HDFS | 1.891.715 | |
| Request sai dạng | 5 | Loại, ghi vào khu cách ly |
| Dòng không khớp mẫu CLF | 1 | Loại, ghi vào khu cách ly |
| Dòng vào tầng silver | 1.891.709 | |
| Request HTTP/0.9 không ghi phiên bản giao thức | 3.732 | Giữ, đánh dấu |
| Đường dẫn chứa dấu cách | 974 | Giữ, đánh dấu |
| Thiếu số byte | 19.721 | Giữ, gán số byte bằng 0 |
| Dòng trùng tuyệt đối | 835 | Giữ, chỉ đếm |

Về phân bố, log NASA có 1.887.646 request GET, 3.952 request HEAD và 111 request POST. Mã 200 chiếm 1.701.534 request, mã 304 có 132.627 request và mã 302 có 46.573 request. Các mã lỗi gồm 10.845 request mã 404, 54 request mã 403, 62 request mã 500 và 14 request mã 501. Hình 3.3 cho thấy số request mỗi giờ theo từng nhóm mã trạng thái trong cả tháng.

![Hình 3.3. Số request mỗi giờ theo nhóm mã trạng thái của log NASA](../data/reports/figures/nasa_requests_per_hour.png)

### 3.2.2 Log mô phỏng

Job ingest log mô phỏng đọc tệp JSONL ở tầng bronze với schema cố định theo hợp đồng log, không để Spark tự suy schema. Nhờ vậy một dòng sai kiểu không làm thay đổi kiểu của cả cột. Mỗi dòng đi qua các bước kiểm tra theo thứ tự dưới đây và chỉ nhận một lý do loại.

- Bước 1. Loại dòng JSON hỏng, nhận ra qua cột chứa bản ghi không đọc được.
- Bước 2. Chuẩn hóa cách viết, gồm cắt khoảng trắng thừa ở thời điểm và địa chỉ IP, viết hoa phương thức và trạng thái cache, viết thường loại sự kiện và nhãn tấn công. Đường dẫn và user agent không bị sửa vì đó là bằng chứng của tấn công.
- Bước 3. Loại dòng thiếu trường bắt buộc.
- Bước 4. Loại dòng có thời điểm sai định dạng ISO 8601 theo giờ UTC với độ chính xác mili giây.
- Bước 5. Loại dòng có giá trị ngoài danh mục cho phép, ví dụ phương thức hoặc trạng thái cache lạ.
- Bước 6. Loại dòng có giá trị ngoài miền, gồm mã trạng thái ngoài khoảng từ 100 đến 599, độ trễ hoặc số byte âm.
- Bước 7. Loại dòng vi phạm ràng buộc nhãn. Cờ bất thường bật khi và chỉ khi nhãn là một trong bốn loại tấn công.
- Bước 8. Khử trùng theo mã truy vết của request.
- Bước 9. Kiểm tra lại tập dữ liệu sạch. Nếu còn vi phạm, job dừng và không ghi tầng silver.

Dòng bị loại được ghi vào khu cách ly kèm lý do và nội dung gốc trước khi chuẩn hóa. Với bộ dữ liệu mô phỏng chính, job đọc 1.065.283 dòng từ HDFS và ghi đủ 1.065.283 dòng vào silver. Không có dòng nào bị loại, bị trùng hay phải chuẩn hóa. Bước kiểm tra lại cho kết quả 0 vi phạm, 0 dòng thiếu thời điểm sự kiện và 0 mã truy vết bị trùng. Silver mô phỏng có 25 phân vùng ngày và giờ.

### 3.2.3 Kiểm chứng bước làm sạch bằng dữ liệu bẩn có đáp án

Bộ dữ liệu mô phỏng chính không có dòng lỗi, nên kết quả ở mục 3.2.2 chưa chứng minh được bước làm sạch hoạt động đúng. Nhóm bổ sung một bộ chèn lỗi có kiểm soát vào bộ sinh log. Bộ này chèn vào một tập log nhỏ các dòng lỗi thuộc từng loại, mỗi dòng chỉ mang một lỗi, đồng thời xuất một tệp đáp án ghi số dòng lỗi đã chèn theo từng loại. Tập dữ liệu bẩn có 8.121 dòng. Bảng 3.3 trình bày số dòng sau từng bước của job ingest.

TABLE Bảng 3.3. Số dòng sau từng bước làm sạch trên tập dữ liệu bẩn
| Bước | Số dòng bị loại | Số dòng còn lại |
| Đọc tầng bronze | 0 | 8.121 |
| Loại dòng JSON hỏng | 30 | 8.091 |
| Chuẩn hóa cách viết | 0 | 8.091 |
| Loại dòng thiếu trường bắt buộc | 30 | 8.061 |
| Loại dòng có thời điểm sai định dạng | 30 | 8.031 |
| Loại dòng có giá trị ngoài danh mục | 30 | 8.001 |
| Loại dòng có giá trị ngoài miền | 30 | 7.971 |
| Loại dòng vi phạm ràng buộc nhãn | 29 | 7.942 |
| Khử trùng theo mã truy vết | 29 | 7.913 |
| Kiểm tra lại tập sạch | 0 | 7.913 |
| Ghi tầng silver | 0 | 7.913 |

Tổng cộng 179 dòng bị loại vào khu cách ly và 29 bản trùng bị bỏ. Có 29 dòng sai cách viết được chuẩn hóa và giữ lại, tầng silver nhận 7.913 dòng. Một script đối chiếu so sánh báo cáo chất lượng dữ liệu của job với tệp đáp án. Cả 13 phép so khớp đều trùng, gồm số dòng loại theo từng lý do, số bản trùng, số dòng chuẩn hóa, số dòng đọc, số dòng silver và ba chỉ số của bước kiểm tra lại. Kết quả đối chiếu là đạt.

## 3.3 Lưu trữ và xử lý trên HDFS

Hồ dữ liệu trên HDFS nằm dưới một thư mục gốc chung, chia thành bốn tầng raw, bronze, silver và gold như Hình 3.4. Tầng gold chứa bảng đặc trưng, điểm, cảnh báo, kết quả thống kê lỗi và mô hình đã chốt như Hình 3.5. Các thư mục có tên bắt đầu bằng dấu gạch dưới là bản lưu của lần chạy trước và vùng tạm.

![Hình 3.4. Các tầng của hồ dữ liệu trên HDFS](images/hdfs_lake_2026-12-05.png)

![Hình 3.5. Nội dung tầng gold trên HDFS](images/hdfs_gold_2026-12-05.png)

Toàn bộ job xử lý theo lô đọc và ghi trực tiếp đường dẫn HDFS. Một script điều phối chạy lần lượt các bước, từ đưa dữ liệu thô lên HDFS tới chấm điểm. Khi đưa dữ liệu thô và mô hình lên HDFS, script chép vào vùng tạm trước, chuyển bản cũ sang thư mục lịch sử rồi mới đổi tên vùng tạm thành thư mục chính thức. Trước khi các job Spark ghi kết quả, thư mục kết quả cũ cũng được chuyển sang thư mục lịch sử thay vì bị xóa. Nhờ vậy một lần chạy lỗi giữa chừng không làm mất dữ liệu cũ, dữ liệu này vẫn khôi phục được từ thư mục lịch sử. Sau khi chạy xong, script so số dòng của từng tầng với bộ số liệu chính thức. Lần chạy ngày 05/12/2026 khớp toàn bộ, không có dòng lệch. Nếu có dòng lệch, script dừng trước bước xuất sang Elasticsearch. Bảng 3.4 trình bày số dòng ở từng tầng.

TABLE Bảng 3.4. Số dòng và số phân vùng ở từng tầng trên HDFS
| Dữ liệu | Log NASA | Log mô phỏng |
| Dòng đọc vào | 1.891.715 | 1.065.283 |
| Dòng trong khu cách ly | 6 | 0 |
| Dòng ở tầng silver | 1.891.709 | 1.065.283 |
| Phân vùng ngày và giờ ở silver | 662 | 25 |
| Cửa sổ đặc trưng ở tầng gold | 358.687 | 238.295 |
| Phân vùng ngày của bảng đặc trưng | 28 | 2 |
| Cảnh báo ở tầng gold | 2.423 | 2.069 |

Bảng 3.5 trình bày thời gian của chín bước trong lần chạy toàn bộ pipeline. Tổng thời gian là 440,0 giây. Bước ingest NASA chiếm lâu nhất vì phải giải nén tệp gzip bằng một luồng đọc và tách trường bằng biểu thức chính quy trên 1.891.715 dòng.

TABLE Bảng 3.5. Thời gian từng bước của pipeline trên HDFS
| Bước | Nội dung | Thời gian, giây |
| 1 | Đưa log NASA thô lên HDFS | 12,8 |
| 2 | Đưa bronze mô phỏng lên HDFS | 64,9 |
| 3 | Ingest log NASA | 168,0 |
| 4 | Ingest log mô phỏng | 56,6 |
| 5 | Trích đặc trưng NASA | 33,0 |
| 6 | Chấm điểm NASA | 39,5 |
| 7 | Trích đặc trưng mô phỏng | 27,4 |
| 8 | Chấm điểm mô phỏng | 26,4 |
| 9 | Đưa mô hình đã chốt lên HDFS | 11,4 |
| | Tổng | 440,0 |

Về dung lượng, thư mục bronze của dữ liệu mô phỏng chiếm 529,6 MB, silver mô phỏng 77,3 MB và silver NASA 27,3 MB. Kết quả kiểm tra hệ thống tệp sau khi chạy cho trạng thái HEALTHY, thư mục hồ dữ liệu có 1.762 tệp và 1.732 block, không có block thiếu, block hỏng hay block thiếu bản sao. Cụm có một DataNode với hệ số nhân bản 1.

Các job xử lý theo lô tuân theo ba quy ước để chạy lại an toàn. Thứ nhất, job tắt chức năng tự suy kiểu của cột phân vùng, nếu không Spark đọc thư mục giờ 00 thành số 0 và làm lệch đường dẫn khi ghi lại. Thứ hai, job dùng chế độ ghi đè phân vùng động, nên khi xử lý lại một vài giờ chỉ các phân vùng đó bị thay thế. Thứ ba, dữ liệu được chia lại theo ngày và giờ trước khi ghi để mỗi phân vùng có ít tệp, tránh tạo nhiều tệp nhỏ làm tăng tải cho NameNode.

## 3.4 Trích xuất đặc trưng

Job trích đặc trưng đọc silver trên HDFS, gom request theo địa chỉ IP và cửa sổ cố định 5 phút, rồi tính đặc trưng cho mỗi cặp IP và cửa sổ. Phần tính đặc trưng nằm trong một hàm dùng chung cho cả nhánh xử lý theo lô và nhánh thời gian thực, nên mô hình huấn luyện trên dữ liệu lô nhận đúng cùng loại đặc trưng khi chạy trên luồng. Kết quả gồm 238.295 cửa sổ của dữ liệu mô phỏng và 358.687 cửa sổ của log NASA.

Mô hình dùng 11 đặc trưng cốt lõi, gọi là bộ CORE, chỉ cần các trường có ở cả hai nguồn dữ liệu nên áp dụng được cho log NASA. Bảng 3.6 mô tả bộ đặc trưng này. Dữ liệu mô phỏng có thêm năm đặc trưng gồm tỷ lệ mã 401, tỷ lệ cache MISS, độ trễ trung bình, độ trễ phân vị 95 và tỷ lệ user agent của công cụ tự động. Bộ mười sáu đặc trưng này gọi là EXTENDED, chỉ dùng để so sánh ở mục 3.6.

TABLE Bảng 3.6. Mười một đặc trưng CORE theo cửa sổ
| Đặc trưng | Ý nghĩa | Hành vi nhắm tới |
| n_req | Số request trong cửa sổ | DDoS, dò mật khẩu |
| burst_rate | Số request mỗi giây trong khoảng có request, theo công thức 2.1 | DDoS |
| n_distinct_paths | Số đường dẫn khác nhau | Dò quét |
| ratio_4xx | Tỷ lệ request có mã 4xx | Dò quét, dò mật khẩu |
| ratio_5xx | Tỷ lệ request có mã 5xx | Chèn SQL, DDoS |
| ratio_404 | Tỷ lệ request có mã 404 | Dò quét |
| ratio_post | Tỷ lệ request POST | Dò mật khẩu |
| ratio_sus_path | Tỷ lệ đường dẫn chứa mẫu chèn SQL hoặc trỏ tới tệp nhạy cảm | Chèn SQL, dò quét |
| ratio_static | Tỷ lệ request tới tài nguyên tĩnh như CSS, JavaScript, ảnh | Công cụ tự động không tải tài nguyên tĩnh |
| mean_bytes | Số byte trả về trung bình | Phản hồi bất thường |
| max_bytes | Số byte trả về lớn nhất | Phản hồi bất thường |

Số đường dẫn khác nhau được tính bằng hàm đếm phân biệt xấp xỉ, vì Structured Streaming không hỗ trợ đếm phân biệt chính xác trong phép gom có trạng thái. Dùng cùng một hàm cho cả hai nhánh giúp đặc trưng của lô và luồng không lệch nhau. Cửa sổ có ít hơn 3 request không được chấm điểm, vì các tỷ lệ tính trên một hoặc hai request dao động quá mạnh.

## 3.5 Thống kê lỗi bằng Spark SQL

Job thống kê lỗi đọc silver của hai nguồn trên HDFS, gộp thành một view tạm chung rồi chạy 7 câu lệnh Spark SQL. Kết quả được ghi thành Parquet ở tầng gold trên HDFS và thành tệp CSV trong thư mục báo cáo để vẽ hình. Câu lệnh thứ nhất đếm request theo nhóm mã trạng thái và tính tỷ lệ lỗi của từng nguồn.

```sql
SELECT source,
       COUNT(*)                                                   AS requests,
       SUM(CASE WHEN status_code BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS status_2xx,
       SUM(CASE WHEN status_code BETWEEN 300 AND 399 THEN 1 ELSE 0 END) AS status_3xx,
       SUM(CASE WHEN status_code BETWEEN 400 AND 499 THEN 1 ELSE 0 END) AS status_4xx,
       SUM(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)              AS status_5xx,
       SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) / COUNT(*)   AS error_rate
FROM logs_all
GROUP BY source
ORDER BY source
```

Kết quả ở Bảng 3.7 và Hình 3.6. Tỷ lệ lỗi của log NASA chỉ 0,58 %, chủ yếu là mã 404. Log mô phỏng có tỷ lệ lỗi 9,55 %, cao hơn vì bộ sinh chủ động tạo lỗi cho cả traffic bình thường và traffic tấn công.

TABLE Bảng 3.7. Số request theo nhóm mã trạng thái và tỷ lệ lỗi của hai nguồn
| Nguồn | Request | 2xx | 3xx | 4xx | 5xx | Tỷ lệ lỗi |
| NASA | 1.891.709 | 1.701.534 | 179.200 | 10.899 | 76 | 0,58 % |
| Mô phỏng | 1.065.283 | 932.824 | 30.725 | 74.689 | 27.045 | 9,55 % |

![Hình 3.6. Tỷ lệ request theo nhóm mã trạng thái của hai nguồn](../data/reports/figures/errors_status_by_source.png)

Câu lệnh thứ hai tính tỷ lệ lỗi theo từng giờ và điểm z theo công thức 2.12, dùng hàm cửa sổ của SQL để tính trung bình và độ lệch chuẩn trong cùng nguồn. Một giờ được đánh dấu đột biến khi z từ 3 trở lên và có ít nhất 50 request.

```sql
WITH hourly AS (
    SELECT source,
           date_trunc('hour', event_time)                                   AS hour_ts,
           COUNT(*)                                                         AS requests,
           SUM(CASE WHEN status_code BETWEEN 400 AND 499 THEN 1 ELSE 0 END) AS errors_4xx,
           SUM(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)              AS errors_5xx
    FROM logs_all
    GROUP BY source, date_trunc('hour', event_time)
),
rated AS (
    SELECT *, (errors_4xx + errors_5xx) / requests AS error_rate
    FROM hourly
),
scored AS (
    SELECT *,
           (error_rate - AVG(error_rate) OVER w) / STDDEV(error_rate) OVER w AS z_score
    FROM rated
    WINDOW w AS (PARTITION BY source)
)
SELECT *, (z_score >= 3.0 AND requests >= 50) AS is_spike
FROM scored
ORDER BY source, hour_ts
```

Log NASA có 9 giờ đột biến trong 662 giờ. Hình 3.7 biểu diễn tỷ lệ lỗi theo giờ và đánh dấu các giờ đột biến. Bảng 3.8 liệt kê bốn giờ đột biến tiêu biểu. Hai giờ có z cao nhất đều rơi vào 7 giờ UTC của hai ngày liên tiếp 23/07 và 24/07/1995, khi lượng request thấp, chỉ 915 và 947 request, nên 27 và 29 lỗi 4xx đã đủ đẩy tỷ lệ lỗi lên 2,95 % và 3,06 %. Giờ 19 ngày 18/07/1995 có nhiều request nhất trong các giờ đột biến và là giờ duy nhất trong bảng có lỗi 5xx. Giờ đột biến có z thấp nhất là 6 giờ ngày 08/07/1995 với z = 3,04 và tỷ lệ lỗi 1,72 %.

TABLE Bảng 3.8. Một số giờ lỗi tăng đột biến của log NASA
| Giờ UTC | Request | Lỗi | Tỷ lệ lỗi | z |
| 7 giờ ngày 24/07/1995 | 947 | 29 lỗi 4xx | 3,06 % | 6,65 |
| 7 giờ ngày 23/07/1995 | 915 | 27 lỗi 4xx | 2,95 % | 6,35 |
| 5 giờ ngày 11/07/1995 | 1.536 | 36 lỗi 4xx | 2,34 % | 4,72 |
| 19 giờ ngày 18/07/1995 | 5.431 | 102 lỗi 4xx, 5 lỗi 5xx | 1,97 % | 3,71 |

![Hình 3.7. Tỷ lệ lỗi theo giờ và các giờ lỗi tăng đột biến của log NASA](../data/reports/figures/errors_hourly_nasa.png)

Dữ liệu mô phỏng không có giờ đột biến nào trong 25 giờ. Số giờ ít khiến trung bình và độ lệch chuẩn được ước lượng trên mẫu nhỏ, đồng thời traffic bình thường của mô phỏng đã có 6,3 % request 4xx và 2,0 % request 5xx, nên request tấn công không đẩy tỷ lệ lỗi của cả giờ vượt ngưỡng. Tấn công trên dữ liệu mô phỏng được phát hiện ở mức IP bằng mô hình ở mục 3.6.

Các câu lệnh còn lại xếp hạng đường dẫn và host gây lỗi. Trên log NASA, đường dẫn 404 nhiều nhất là /pub/winvn/readme.txt với 667 lần, tiếp theo là /pub/winvn/release.txt với 547 lần. Host gặp lỗi nhiều nhất là hoohoo.ncsa.uiuc.edu với 251 lỗi trên 367 request, tức 68,4 %. Trên dữ liệu mô phỏng, thống kê theo nhãn ở Bảng 3.9 và Hình 3.8 cho thấy mỗi kiểu tấn công để lại dấu hiệu lỗi riêng.

TABLE Bảng 3.9. Thống kê lỗi theo nhãn của dữ liệu mô phỏng
| Nhãn | Request | IP | Dấu hiệu nổi bật |
| Bình thường | 1.036.301 | 107.783 | 4xx 6,3 %, 5xx 2,0 %, cache MISS 28,5 %, độ trễ trung bình 181 ms |
| DDoS | 25.461 | 1.162 | 4xx 25,0 %, 5xx 25,0 %, cache MISS 100 %, độ trễ trung bình 1.674 ms |
| Dò mật khẩu | 1.484 | 30 | Mã 401 chiếm 99,7 %, cache MISS 100 % |
| Dò quét | 1.230 | 30 | 4xx 91,5 %, cache MISS 100 % |
| Chèn SQL | 807 | 30 | 5xx 18,2 %, cache MISS 100 % |

![Hình 3.8. Tỷ lệ lỗi và cache MISS theo nhãn của dữ liệu mô phỏng](../data/reports/figures/errors_by_label_sim.png)

Để kiểm tra tính đúng của Spark SQL, phép thống kê lỗi theo giờ được viết lại bằng DataFrame API. Hai cách cho cùng 687 dòng kết quả, không có dòng nào khác nhau. Phép đếm request theo mã trạng thái của log NASA được viết thêm bằng RDD với các phép map và reduceByKey. Kết quả RDD và SQL cùng có 7 mã trạng thái, cùng tổng 1.891.709 request, không có mã nào lệch.

## 3.6 Mô hình phát hiện bất thường và kết quả đánh giá

### 3.6.1 Xây dựng mô hình

Mô hình được xây dựng bằng Spark MLlib dưới dạng một pipeline gồm bốn bước. Bước biến đổi bằng SQLTransformer áp dụng công thức 2.2 cho các đặc trưng đếm, tốc độ request và byte. VectorAssembler gộp 11 đặc trưng CORE thành một vectơ. StandardScaler chuẩn hóa theo công thức 2.3, có trừ trung bình và chia độ lệch chuẩn. Bước cuối là KMeans với seed 42. Vì phép biến đổi và chuẩn hóa nằm trong pipeline, nhánh thời gian thực chỉ cần nạp pipeline đã lưu là áp dụng đúng các bước như lúc huấn luyện.

Dữ liệu mô phỏng được chia theo thời gian. Khoảng 70 % thời gian đầu, tính tới 16 giờ 48 phút ngày 10/01/2026, dùng để huấn luyện, phần còn lại dùng để kiểm tra. Cách chia theo thời gian tránh việc mô hình nhìn thấy dữ liệu tương lai khi học. Nhãn tấn công không được dùng khi huấn luyện mà chỉ dùng để đánh giá.

Số cụm k được chọn theo hệ số silhouette tính trên một mẫu của tập huấn luyện, với k từ 2 đến 10. Kết quả ở Hình 3.9, hệ số lần lượt là 0,3656, 0,2796, 0,3277, 0,2701, 0,3372, 0,2622, 0,3450, 0,3056 và 0,3546. Giá trị cao nhất đạt tại k = 2 nên mô hình dùng hai cụm.

![Hình 3.9. Hệ số silhouette theo số cụm k trên tập huấn luyện](../data/reports/figures/model_silhouette_by_k.png)

Trên tập huấn luyện, cụm 0 có 121.608 cửa sổ và cụm 1 có 796 cửa sổ. Theo tiêu chí cụm chứa từ 5 % số điểm trở lên, chỉ cụm 0 là cụm lớn. Hồ sơ cụm cho thấy hai cụm tách đúng theo hành vi. Cụm 0 gồm 173.049 cửa sổ với trung bình 5,436 request mỗi cửa sổ và tỷ lệ cửa sổ tấn công bằng 0. Cụm 1 gồm 1.363 cửa sổ với trung bình 21,227 request, tốc độ trung bình 2,310 request mỗi giây, tỷ lệ 5xx trung bình 0,237 và toàn bộ là cửa sổ tấn công. Hình 3.10 chiếu các cửa sổ xuống hai thành phần chính bằng PCA. Mỗi loại tấn công nằm ở một vùng riêng, tách khỏi khối cửa sổ bình thường.

![Hình 3.10. Vị trí từng loại tấn công so với traffic bình thường trên hai thành phần chính](../data/reports/figures/model_pca_attacks.png)

Điểm bất thường tính theo CBLOF ở công thức 2.6 và 2.7. Ngưỡng θ là phân vị 99 của điểm trên tập huấn luyện, bằng 7,4929. Hình 3.11 cho thấy phân bố điểm theo nhãn thật. Các cửa sổ tấn công đều nằm bên phải ngưỡng, trong khi phần lớn cửa sổ bình thường nằm bên trái, chỉ một phần nhỏ vượt ngưỡng và trở thành báo nhầm.

![Hình 3.11. Phân bố điểm bất thường theo nhãn thật và ngưỡng θ](../data/reports/figures/model_score_distribution.png)

### 3.6.2 Kết quả trên dữ liệu mô phỏng

Tập kiểm tra có 71.080 cửa sổ, trong đó 568 cửa sổ tấn công. Bảng 3.10 trình bày ma trận nhầm lẫn của mô hình triển khai.

TABLE Bảng 3.10. Ma trận nhầm lẫn của KMeans và CBLOF trên tập kiểm tra
| | Dự đoán bất thường | Dự đoán bình thường |
| Thực tế tấn công | TP 567 | FN 1 |
| Thực tế bình thường | FP 221 | TN 70.291 |

Mô hình đạt precision 0,720, recall 0,998 và F1 0,836. Tỷ lệ báo nhầm FPR là 0,313 %. Diện tích dưới đường precision recall đạt 0,998 và diện tích dưới đường ROC đạt 0,9985, nghĩa là điểm CBLOF xếp cửa sổ tấn công lên trên cửa sổ bình thường gần như tuyệt đối. Nếu chọn ngưỡng tốt nhất trực tiếp trên tập kiểm tra, F1 đạt 0,9991 tại ngưỡng 12,9892. Con số này chỉ dùng để tham khảo, vì việc chọn ngưỡng bằng nhãn của tập kiểm tra không khả thi khi triển khai. Ngưỡng phân vị 99 được chọn không dùng nhãn nên thấp hơn, chấp nhận thêm báo nhầm để không bỏ sót tấn công.

Nhóm so sánh mô hình triển khai với năm phương pháp khác trên cùng tập kiểm tra. Kết quả ở Bảng 3.11 và Hình 3.12.

TABLE Bảng 3.11. So sánh các phương pháp phát hiện trên tập kiểm tra
| Phương pháp | Precision | Recall | F1 |
| Luật ngưỡng viết tay | 1,000 | 0,368 | 0,538 |
| KMeans CORE, điểm theo tâm cụm của chính cửa sổ | 0,221 | 0,211 | 0,216 |
| KMeans CORE và CBLOF, mô hình triển khai | 0,720 | 0,998 | 0,836 |
| BisectingKMeans CORE và CBLOF | 0,752 | 0,998 | 0,858 |
| KMeans EXTENDED và CBLOF | 0,751 | 0,998 | 0,857 |
| BisectingKMeans EXTENDED và CBLOF | 0,736 | 0,998 | 0,848 |

![Hình 3.12. So sánh precision, recall và F1 của các phương pháp](../data/reports/figures/model_comparison.png)

Luật ngưỡng viết tay không báo nhầm, FPR bằng 0, nhưng chỉ bắt được 0,368 số cửa sổ tấn công. Luật bắt đủ dò quét với recall 1,0, chèn SQL với recall 1,0, dò mật khẩu với recall 0,9, nhưng chỉ bắt được 0,337 số cửa sổ DDoS. Nguyên nhân là DDoS phá cache dàn request ra nhiều IP, nên nhiều cửa sổ của từng IP không đạt ngưỡng cố định về số request và tốc độ của luật. Phương pháp KMeans chấm điểm theo khoảng cách tới tâm cụm của chính cửa sổ cho kết quả kém nhất, F1 chỉ 0,216 và recall DDoS 0,172. Kết quả này xác nhận lập luận ở mục 2.8, các cửa sổ DDoS tự tạo thành một cụm nên khoảng cách tới tâm cụm của chính chúng rất nhỏ.

Các biến thể dùng CBLOF có recall như nhau và F1 chênh lệch nhỏ. BisectingKMeans CORE có F1 cao nhất là 0,858. Nhóm vẫn chọn KMeans CORE vì hai lý do. Bộ CORE chỉ dùng trường có ở cả hai nguồn nên áp dụng được cho log NASA, trong khi bộ EXTENDED cần độ trễ và trạng thái cache vốn chỉ có ở dữ liệu mô phỏng. KMeans cho tâm cụm cố định, dễ nạp và chấm điểm trong nhánh thời gian thực. Hình 3.13 trình bày recall theo từng loại tấn công của các phương pháp. Mô hình triển khai bắt đủ dò mật khẩu, DDoS và dò quét với recall 1,0, chèn SQL đạt 0,9.

![Hình 3.13. Recall theo loại tấn công của các phương pháp](../data/reports/figures/model_recall_by_attack.png)

Trên toàn bộ dữ liệu mô phỏng, mô hình sinh 2.069 cảnh báo. Mỗi cảnh báo kèm đặc trưng lệch nhiều nhất so với tâm cụm tham chiếu và mức nghiêm trọng. Mức cao khi điểm từ 2 lần ngưỡng trở lên, mức trung bình khi điểm từ 1,5 lần ngưỡng, còn lại là mức thấp.

### 3.6.3 Áp dụng trên log NASA

Log NASA không có nhãn nên không tính được precision hay recall. Mô hình cho NASA được huấn luyện riêng trên đặc trưng CORE của chính log NASA, cùng pipeline và cùng cách chọn ngưỡng. Theo hệ số silhouette, số cụm phù hợp với NASA là k = 3, hệ số đạt 0,9559. Lần chạy chính thức ngày 05/12/2026 sinh 2.423 cảnh báo. Đánh giá trên NASA chỉ mang tính định tính. Hồ sơ cụm cho thấy cụm 1 gồm 1.215 cửa sổ có tỷ lệ 404 trung bình 0,532, tức các host trong cụm này truy cập nhiều đường dẫn không tồn tại, phù hợp với hành vi dò quét hoặc liên kết hỏng.

## 3.7 Phát hiện trong thời gian thực và kết quả kiểm thử

Nhánh thời gian thực dùng Structured Streaming đọc thư mục nhận tệp JSONL do bộ phát log ghi liên tục, với schema cố định như nhánh lô. Đặc trưng được tính bằng cùng hàm dùng chung ở mục 3.4 nhưng trên cửa sổ trượt dài 5 phút, bước trượt 1 phút. Watermark là 2 phút và mỗi lô vi mô được kích hoạt sau 10 giây. Truy vấn chạy ở chế độ update và chỉ có một phép gom có trạng thái.

Mỗi lô vi mô được xử lý trong foreachBatch. Đặc trưng của lô được chấm điểm bằng mô hình đã chốt ở mục 3.6 với cùng ngưỡng θ, sau đó đặc trưng và cảnh báo được ghi sang Elasticsearch. Mã document được tạo cố định từ nguồn, địa chỉ IP và thời điểm bắt đầu cửa sổ, nên khi một cửa sổ được cập nhật hoặc stream chạy lại, document cũ bị ghi đè chứ không nhân đôi. Checkpoint ghi lại các tệp đã đọc và trạng thái của phép gom. Khi không tìm thấy mô hình, stream chuyển sang luật dự phòng, có thêm tín hiệu nhận biết DDoS phá cache theo IP.

Nhóm kiểm thử nhánh thời gian thực bằng một script tự động. Script phát traffic bình thường kèm một kiểu tấn công đã biết trước danh sách IP, đo thời gian từ lúc tấn công bắt đầu tới khi cảnh báo đầu tiên xuất hiện trong Elasticsearch, đếm cảnh báo theo IP, rồi dừng và khởi động lại stream để kiểm tra cảnh báo không bị nhân đôi. Bài traffic thường chỉ phát traffic bình thường trong 180 giây và cho phép tối đa 2 cửa sổ báo nhầm. Ba bài chạy ngày 05/12/2026 bằng mô hình KMeans và CBLOF, mỗi bài chạy đúng một lần. Kết quả ở Bảng 3.12.

TABLE Bảng 3.12. Kết quả kiểm thử thời gian thực bằng mô hình KMeans và CBLOF
| Bài kiểm thử | Bản ghi phát ra | Độ trễ tới cảnh báo đầu | Cửa sổ bị cảnh báo | IP tấn công bị cảnh báo | Cửa sổ báo nhầm | Kết quả |
| DDoS | 893 tấn công, 159 bình thường | 14,4 giây | 105 | 21 trên 21 | 0 | Đạt |
| Dò quét | 30 tấn công, 159 bình thường | 16,4 giây | 5 | 1 trên 1 | 0 | Đạt |
| Traffic thường | 346 bình thường trong 180 giây | Không áp dụng | 5 | Không áp dụng | 5 | Không đạt |

Hai bài tấn công đều đạt. Mọi IP tấn công đều bị cảnh báo và không có cửa sổ bình thường nào bị báo nhầm. Sau khi khởi động lại stream, số document cảnh báo vẫn là 105 với DDoS và 5 với dò quét, đúng bằng số trước khi khởi động lại. Luật cảnh báo của Kibana ghi thêm một mục vào lịch sử sau mỗi bài, từ 13 lên 14 sau bài DDoS và từ 14 lên 15 sau bài dò quét, lượt chạy của luật đều thành công. Số cửa sổ đặc trưng mà stream ghi sang Elasticsearch là 200 trong bài DDoS, 99 trong bài dò quét và 255 trong bài traffic thường.

Bài traffic thường không đạt vì có 5 cửa sổ báo nhầm, vượt giới hạn 2 của bài kiểm thử. Nhóm giữ nguyên kết quả này và không chạy lại. Cả 5 cửa sổ báo nhầm đến từ cùng một IP bình thường và là các cửa sổ trượt chồng lên nhau. Mỗi cửa sổ chỉ có từ 3 đến 4 request, trong đó tỷ lệ request 5xx từ 0,5 đến 0,67. Điểm của các cửa sổ này là 7,53 và 10,76, vượt không nhiều so với ngưỡng 7,49, nên cảnh báo đều ở mức thấp. Nguyên nhân có hai phần. Cửa sổ dài 5 phút trượt mỗi phút nên một nhóm request lỗi nằm trong tối đa năm cửa sổ và sinh nhiều cảnh báo cho cùng một sự việc. Ngưỡng θ được chọn trên cửa sổ cố định của dữ liệu lô, chưa được hiệu chỉnh cho cửa sổ trượt có ít request.

Trước khi có mô hình, nhánh thời gian thực đã được kiểm thử bằng luật dự phòng ngày 13/10/2026. Với luật dự phòng, độ trễ là 18,33 giây với DDoS và 12,3 giây với dò quét, bài traffic thường 180 giây với 352 bản ghi không có cảnh báo sai. Ngoài ra, nhánh mô hình còn được kiểm thử chức năng riêng trên dữ liệu thử với một index riêng, ghi được 279 cửa sổ và cho kết quả đạt. Hình 3.16 ở mục 3.10 là dashboard Kibana khi mô hình chạy trên luồng DDoS.

## 3.8 Đánh giá hiệu năng lưu trữ

Để có số đo cho lựa chọn Parquet và phân vùng, nhóm viết một job đo thời gian của cùng một câu truy vấn Spark SQL đếm request và lỗi theo giờ trên dữ liệu mô phỏng trong HDFS. Mỗi phép so sánh gồm hai biến thể. Job chạy một lần khởi động, sau đó đo 5 lần, thứ tự hai biến thể được luân phiên giữa các lần đo và không dùng bộ nhớ đệm của Spark. Cụm khi đo có một worker, mức song song mặc định 2 và 16 partition khi shuffle. Bảng 3.13 và Hình 3.14 trình bày thời gian trung vị.

TABLE Bảng 3.13. Thời gian trung vị của các phép so sánh lưu trữ
| Phép so sánh | Biến thể chậm hơn | Biến thể nhanh hơn | Tỷ số |
| Định dạng lưu trữ | JSONL ở bronze, 2,42 giây | Parquet ở silver, 0,47 giây | 5,10 lần |
| Cách viết truy vấn | Spark SQL, 0,42 giây | DataFrame API, 0,41 giây | 1,02 lần |
| Cách lọc một giờ | Lọc theo cột thời gian sự kiện, 0,33 giây | Lọc theo cột phân vùng, 0,24 giây | 1,37 lần |

![Hình 3.14. Thời gian truy vấn của các biến thể lưu trữ](../data/reports/figures/benchmark.png)

Parquet nhanh hơn JSONL 5,10 lần vì Spark chỉ đọc các cột cần dùng và không phải phân tích cú pháp văn bản. Dung lượng cũng giảm mạnh, thư mục bronze JSONL có 555.314.411 byte trong khi silver Parquet chỉ có 81.022.214 byte, nhỏ hơn 6,85 lần. Spark SQL và DataFrame API gần như bằng nhau vì cả hai cùng được Catalyst chuyển thành một kế hoạch thực thi. Phép lọc giờ 12 ngày 10/01/2026 theo cột phân vùng nhanh hơn lọc theo cột thời gian sự kiện 1,37 lần. Chênh lệch không lớn vì khi lọc theo cột thời gian, Parquet vẫn bỏ qua được các row group nhờ giá trị nhỏ nhất và lớn nhất của cột, nhưng Spark phải liệt kê mọi tệp của mọi phân vùng. Mọi cặp biến thể đều cho cùng kết quả truy vấn. Các số đo này chỉ mang tính minh họa vì chạy trên một máy với dữ liệu nhỏ, chưa phản ánh hiệu năng của cụm nhiều nút.

## 3.9 Đưa dữ liệu sang Elasticsearch

Job xuất dữ liệu đọc Parquet trên HDFS và ghi sang Elasticsearch bằng connector của Spark. Dữ liệu được ghi vào bốn index, gồm index log mô phỏng, index log NASA, index đặc trưng kèm điểm và index cảnh báo. Mapping được khai báo trước, các trường dùng để lọc và gom nhóm như địa chỉ IP, mã trạng thái, nguồn dữ liệu có kiểu keyword.

Mỗi document có mã định danh cố định để việc xuất lại không sinh bản trùng. Log mô phỏng dùng mã truy vết của request. Log NASA không có mã riêng nên dùng giá trị băm của nội dung dòng kèm số thứ tự trong nhóm dòng giống nhau, nhờ đó các dòng trùng thật vẫn được giữ đủ. Đặc trưng và cảnh báo dùng giá trị băm của nguồn, địa chỉ IP và thời điểm bắt đầu cửa sổ, cùng cách đặt mã với nhánh thời gian thực. Trong lúc ghi hàng loạt, job tắt chức năng làm mới index để giảm tải và bật lại khi xong. Khi thay dữ liệu của một nguồn, job chỉ xóa document cũ của đúng nguồn đó sau khi ghi mới thành công. Kiểm thử riêng cho phần xuất dữ liệu xác nhận xuất log NASA hai lần vẫn giữ nguyên số document, các dòng trùng thật được giữ lại và mọi điểm đều là số hữu hạn. Bảng 3.14 trình bày số document và thời gian ghi của lần xuất ngày 05/12/2026.

TABLE Bảng 3.14. Số document và thời gian ghi sang Elasticsearch
| Dữ liệu | Nguồn | Số document | Thời gian ghi, giây |
| Log | Mô phỏng | 1.065.283 | 114,1 |
| Log | NASA | 1.891.709 | 198,5 |
| Đặc trưng kèm điểm | Mô phỏng | 238.295 | 53,7 |
| Cảnh báo | Mô phỏng | 2.069 | 18,5 |
| Đặc trưng kèm điểm | NASA | 358.687 | 59,4 |
| Cảnh báo | NASA | 2.423 | 18,9 |
| | Tổng | | 463,1 |

Số document ở mỗi index khớp với số dòng tương ứng trên HDFS ở Bảng 3.4.

## 3.10 Dashboard và luật cảnh báo

Dashboard và luật cảnh báo được tạo tự động bằng một script gọi API của Kibana, nên có thể dựng lại trên máy khác. Data view chính gộp hai index log, trường thời gian là thời điểm sự kiện. Dashboard Tổng quan log phục vụ thống kê lỗi, gồm số request, tỷ lệ lỗi HTTP, số IP, số cửa sổ bất thường, biểu đồ request theo thời gian tách theo nhóm mã trạng thái, phân bố mã trạng thái, các IP gặp lỗi 4xx nhiều nhất và các đường dẫn 404 nhiều nhất. Dashboard còn có hàng biểu đồ riêng cho dữ liệu mô phỏng gồm tỷ lệ cache MISS và độ trễ phân vị 95. Hình 3.15 là dashboard này trên khung thời gian của log NASA. Các số trên hình khớp với kết quả của Spark, gồm 1.891.709 request, tỷ lệ lỗi 0,58 % và 2.423 cửa sổ bất thường. Ảnh đã cắt bỏ hàng biểu đồ của dữ liệu mô phỏng vì hàng này không có dữ liệu trong khung thời gian của NASA.

![Hình 3.15. Dashboard Tổng quan log trên dữ liệu NASA](images/kibana_tong_quan_log_2026-12-05.png)

Dashboard Bất thường và cảnh báo phục vụ người trực, gồm số cửa sổ bất thường, số IP bị cảnh báo, số lần luật cảnh báo kích hoạt, bảng cửa sổ bất thường mới nhất, biểu đồ điểm so với ngưỡng, phân bố cụm KMeans, nhãn mô phỏng so với dự đoán và lý do cảnh báo. Bảng cửa sổ bất thường hiển thị địa chỉ IP, thời điểm bắt đầu cửa sổ, điểm, ngưỡng, cụm, mức nghiêm trọng và đặc trưng lệch nhiều nhất. Hình 3.16 là dashboard này khi mô hình chạy trên luồng DDoS ngày 29/10/2026.

![Hình 3.16. Dashboard Bất thường và cảnh báo khi mô hình chạy trên luồng DDoS](images/kibana_bat_thuong_model.png)

Luật cảnh báo là một luật truy vấn Elasticsearch, chạy mỗi 30 giây trên index cảnh báo với khung thời gian 1 phút và kích hoạt khi số document lớn hơn 0. Khi kích hoạt, luật thực hiện hai hành động là ghi thông báo vào log máy chủ Kibana và ghi một bản ghi vào index lịch sử cảnh báo. Index lịch sử được dashboard Bất thường và cảnh báo dùng để đếm số lần kích hoạt. Để kiểm tra khả năng triển khai lại, nhóm nhập hai dashboard sang một space mới của Kibana, cả 18 panel đều tham chiếu đúng data view.

## 3.11 Trang giám sát

Trang giám sát là giao diện tiếng Việt dành cho người không quen Kibana. Máy chủ của trang viết bằng thư viện chuẩn Python, chỉ lắng nghe trên địa chỉ cục bộ và từ chối request có Host hoặc Origin lạ. Trang đọc trạng thái và dữ liệu từ Elasticsearch, Spark và HDFS. Bộ phát log thời gian thực và script kiểm thử được chạy như tiến trình riêng, có khóa bảo đảm mỗi lúc chỉ một việc chạy.

Trang có các kịch bản mô phỏng traffic bình thường, dò quét, chèn SQL, dò mật khẩu và DDoS phá cache. Mỗi kịch bản chạy 90 giây, tấn công bắt đầu sau 20 giây, kịch bản bình thường cho phép tối đa 2 cảnh báo sai. Hình 3.17 là trang tổng quan với trạng thái các thành phần của cụm.

![Hình 3.17. Trang tổng quan của trang giám sát](images/console_tong_quan_2026-12-05.png)

Hình 3.18 là trang cảnh báo. Mỗi cảnh báo hiển thị địa chỉ IP, thời điểm, mức nghiêm trọng, các đặc trưng lệch nhiều nhất so với mức bình thường được diễn giải bằng câu tiếng Việt, điểm so với ngưỡng và nhãn của dữ liệu mô phỏng nếu có. Cảnh báo được chia theo ba nguồn là thời gian thực, lô mô phỏng và NASA, có thể lọc theo nhãn.

![Hình 3.18. Trang cảnh báo của trang giám sát](images/console_canh_bao_2026-12-05.png)

# CHƯƠNG 4. KẾT LUẬN VÀ ĐỊNH HƯỚNG PHÁT TRIỂN

## 4.1 Kết quả đạt được

Nhóm đã xây dựng một hệ thống phân tích access log để phát hiện bất thường đáp ứng đủ năm yêu cầu của đề tài.

- Về dữ liệu, hệ thống xử lý access log thật của máy chủ NASA và log mô phỏng có nhãn. Sau làm sạch, tầng silver có 1.891.709 dòng log NASA và 1.065.283 dòng log mô phỏng. Bước làm sạch được kiểm chứng bằng tập dữ liệu bẩn có đáp án, khớp cả 13 phép so khớp.
- Về lưu trữ, toàn bộ pipeline theo lô đọc và ghi trực tiếp trên HDFS theo các tầng raw, bronze, silver, gold. Số dòng của mọi tầng khớp với bộ số liệu chính thức. Log, đặc trưng và cảnh báo được đưa sang Elasticsearch, số document khớp với số dòng trên HDFS.
- Về xử lý bằng Spark, hệ thống trích 238.295 cửa sổ đặc trưng từ dữ liệu mô phỏng và 358.687 cửa sổ từ log NASA bằng một hàm dùng chung cho cả lô và luồng. Phần thống kê lỗi viết bằng Spark SQL, được đối chứng với DataFrame API và RDD, đều cho kết quả trùng khớp.
- Về phát hiện bất thường, mô hình KMeans kết hợp CBLOF đạt recall 0,998, precision 0,720 và F1 0,836 trên tập kiểm tra của dữ liệu mô phỏng, vượt luật ngưỡng viết tay ở khả năng bắt DDoS. Phép tính z score bằng Spark SQL tìm được 9 giờ lỗi tăng đột biến trên log NASA.
- Về dashboard và cảnh báo, hai dashboard Kibana trình bày thống kê lỗi và cửa sổ bất thường, luật cảnh báo kích hoạt khi có cảnh báo mới. Trong thời gian thực, mô hình phát hiện DDoS sau 14,4 giây và dò quét sau 16,4 giây. Trang giám sát tiếng Việt giúp chạy kịch bản tấn công và đọc giải thích cảnh báo mà không cần thao tác trên Kibana.

## 4.2 Hạn chế

Bên cạnh kết quả đạt được, hệ thống còn một số hạn chế.

- Precision của mô hình trên dữ liệu mô phỏng là 0,720, trong khoảng bốn cảnh báo có hơn một cảnh báo sai. Nguyên nhân là ngưỡng được chọn bằng phân vị 99 mà không dùng nhãn, chấp nhận báo nhầm để gần như không bỏ sót tấn công.
- Trong thời gian thực, mô hình phát hiện đúng DDoS và dò quét nhưng bài kiểm thử traffic thường không đạt. Có 5 cửa sổ báo nhầm so với giới hạn 2, đều từ một IP có ít request và nửa số request lỗi 5xx. Ngưỡng được tính trên cửa sổ cố định 5 phút của dữ liệu lô nhưng áp dụng cho cửa sổ trượt mỗi phút, nên một nhóm request lỗi bị cảnh báo lặp lại trong nhiều cửa sổ chồng nhau, và cửa sổ chỉ có 3 đến 4 request vẫn được chấm điểm.
- Dữ liệu mô phỏng do nhóm tự sinh. Các kiểu tấn công trong bộ sinh có dấu hiệu rõ ràng hơn tấn công thực tế, nên kết quả đánh giá có thể cao hơn khi áp dụng vào hệ thống thật.
- Log NASA không có nhãn nên kết quả trên NASA chỉ được đánh giá định tính.
- Hệ thống chạy trên một máy với một Spark worker 2 lõi, một DataNode và hệ số nhân bản 1. Cấu hình này chưa thể hiện khả năng chịu lỗi và mở rộng của HDFS và Spark.
- Các số đo hiệu năng lưu trữ chỉ mang tính minh họa vì chạy trên một máy với dữ liệu nhỏ.

## 4.3 Hướng phát triển

Từ các hạn chế trên, nhóm đề xuất các hướng phát triển sau.

- Hiệu chỉnh riêng cho nhánh thời gian thực, gồm chọn ngưỡng trên chính cửa sổ trượt, tăng số request tối thiểu để chấm điểm và gộp các cửa sổ chồng nhau của cùng một IP thành một cảnh báo.
- Thêm Spark worker và DataNode, tăng hệ số nhân bản để kiểm chứng khả năng chịu lỗi và đo hiệu năng trên cụm nhiều nút.
- Dùng Kafka làm nguồn luồng thay cho thư mục tệp, giúp nhận log từ nhiều máy chủ.
- So sánh thêm các phương pháp phát hiện bất thường khác như Isolation Forest [@liu2008] và thử trên bộ dữ liệu tấn công có nhãn công khai.
- Bổ sung kênh cảnh báo ra ngoài như thư điện tử hoặc ứng dụng nhắn tin, và notebook phân tích để người quản trị tự khai thác dữ liệu.

#* TÀI LIỆU THAM KHẢO

::refs

#* PHỤ LỤC. HƯỚNG DẪN CÀI ĐẶT VÀ CHẠY

Phụ lục mô tả các bước dựng lại hệ thống trên một máy mới. Câu lệnh cụ thể của từng bước được ghi trong tệp README.md ở thư mục gốc của mã nguồn.

- Bước 1. Cài Docker Desktop và Python 3. Máy cần đủ bộ nhớ để chạy đồng thời Spark, HDFS, Elasticsearch và Kibana.
- Bước 2. Tạo tệp cấu hình môi trường bằng cách sao chép tệp mẫu đi kèm mã nguồn, sau đó đặt khóa mã hóa cho Kibana. Số lõi và bộ nhớ của Spark worker cũng được khai báo trong tệp này.
- Bước 3. Khởi động cụm bằng Docker Compose. Lần đầu, Docker dựng ảnh Spark có sẵn các thư viện Python và connector Elasticsearch.
- Bước 4. Tải log NASA tháng 7 năm 1995 từ Internet Traffic Archive vào thư mục dữ liệu thô.
- Bước 5. Chạy script điều phối với lựa chọn hồ dữ liệu HDFS. Script sinh log mô phỏng, đưa dữ liệu lên HDFS, chạy lần lượt các job làm sạch, trích đặc trưng, chấm điểm, so số dòng với bộ số liệu chính thức rồi xuất sang Elasticsearch.
- Bước 6. Chạy job thống kê lỗi bằng Spark SQL để tạo bảng thống kê và hình.
- Bước 7. Chạy script thiết lập Kibana để tạo data view, hai dashboard và luật cảnh báo.
- Bước 8. Chạy máy chủ của trang giám sát bằng Python, mở trang trên trình duyệt để chạy các kịch bản tấn công và xem cảnh báo.
