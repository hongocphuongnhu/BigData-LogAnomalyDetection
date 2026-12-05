# Dàn ý chi tiết báo cáo nhóm

Lập ở phiên 04 lượt A, ngày 05/12/2026, từ code và file kết quả. Lượt B viết theo dàn ý này và chỉ lấy số
trong `so-lieu-bao-cao.md`, ghi theo mã dòng ví dụ [A1], [E10]. Khóa tài liệu tham khảo ghi dạng `@key`,
trong md viết `[@key]`. Mô tả kỹ thuật ở đây đã đối chiếu code, đường dẫn code ghi kèm để lượt C kiểm lại.

Quy ước trình bày cho lượt B, nhắc lại từ phase 04: chỉ dấu phẩy và dấu chấm, không ngoặc, không nháy,
không gạch, không hai chấm trong câu văn. Tên kỹ thuật có gạch hoặc gạch dưới thì gọi theo chức năng,
ví dụ index lưu cảnh báo thay cho tên index. Tên cột như `ratio_404` có gạch dưới, được phép vì gạch
dưới không nằm trong danh sách cấm, nhưng nên dùng ít và giải thích bằng lời.

## 0. Trang bìa

- Dòng `::cover`. Nội dung đã sửa trong `COVER` của script: Đề tài số 13, giảng viên hướng dẫn, lớp
  14DHTH04, mã lớp học phần 010110197108, hai thành viên với MSSV, tháng 12 năm 2026.
- Bìa không có dấu hai chấm hay gạch, đã dựng thử và xem PDF.

## 0.1 Lịch làm việc nhóm hằng tuần

Dùng `#* LỊCH LÀM VIỆC NHÓM HẰNG TUẦN` và một bảng `TABLE Bảng 0.1. Lịch làm việc nhóm hằng tuần` hoặc
bảng không đánh số tùy cách đánh số phần đầu. Cột: Tuần, Thời gian, Nội dung, Người thực hiện, Kết quả.
Mốc tuần tính từ thứ hai 14/09/2026. Dòng có commit lấy từ `git log --all --date=short`, dòng không có
commit ghi rõ là tìm hiểu lý thuyết.

| Tuần | Thời gian | Commit có thật | Nội dung đề xuất | Người |
|---|---|---|---|---|
| 1 | 14/09 đến 20/09/2026 | 14/09, 6 commit | Như: dựng hạ tầng Spark, HDFS, Elasticsearch, Kibana bằng Docker. Định: hợp đồng log 16 trường, bộ sinh log mô phỏng có nhãn, job ingest bronze sang silver | Như, Định |
| 2 | 21/09 đến 27/09/2026 | không | Tìm hiểu lý thuyết access log, mã trạng thái HTTP, mô hình bronze silver gold | Cả nhóm |
| 3 | 28/09 đến 04/10/2026 | không | Tìm hiểu Spark DataFrame, Spark SQL, Parquet và phân vùng | Cả nhóm |
| 4 | 05/10 đến 11/10/2026 | không | Tìm hiểu KMeans, silhouette, CBLOF, Structured Streaming | Cả nhóm |
| 5 | 12/10 đến 18/10/2026 | 13/10 và 14/10 | Định: nền tảng dùng chung batch và streaming, ingest NASA, làm cứng ingest mô phỏng, đặc trưng cửa sổ, KMeans và CBLOF, ngưỡng phân vị 99, model bàn giao. Như: streaming, export Elasticsearch, Kibana, kiểm thử thời gian thực. Gộp PR số 1, 2, 3 | Định, Như |
| 6 | 19/10 đến 25/10/2026 | không | Tìm hiểu thiết kế trang giám sát, luật cảnh báo Kibana | Như |
| 7 | 26/10 đến 01/11/2026 | 29/10, 3 commit | Trang giám sát tiếng Việt, cảnh báo trực tiếp có giải thích, mô phỏng tấn công và kiểm tra tự động | Như |
| 8 | 02/11 đến 08/11/2026 | không | Tìm hiểu cách đánh giá mô hình không giám sát, viết tài liệu | Cả nhóm |
| 9 | 09/11 đến 15/11/2026 | không | Chuẩn bị báo cáo và slide | Cả nhóm |
| 10 | 16/11 đến 22/11/2026 | 17/11 và 18/11 | Mỗi người viết báo cáo phần riêng. Như: trang kết quả tĩnh, giao diện trang giám sát mới. Định duyệt và gộp PR số 4 | Như, Định |
| 11 | 23/11 đến 29/11/2026 | không | Rà soát theo đề bài và rubric, lập kế hoạch hoàn thiện | Cả nhóm |
| 12 | 30/11 đến 06/12/2026 | 05/12, 3 commit | Kiểm chứng làm sạch bằng dữ liệu bẩn có đáp án, chạy toàn bộ pipeline trên HDFS, thống kê lỗi bằng Spark SQL, đo hiệu năng, viết lại báo cáo | Như |

Lưu ý cho lượt B. Cột Người ghi theo phân công của nhóm ở mục 0.2, không theo tài khoản đẩy commit, vì
commit tuần 1 do tài khoản của Như đẩy chung cho cả hạ tầng và bộ sinh log. Tuần 1 và tuần 5 tách rõ phần
của từng người trong cột Nội dung. Không ghi chi tiết tên nhánh hay số commit có gạch.

## 0.2 Công việc của từng thành viên

`#* CÔNG VIỆC CỦA TỪNG THÀNH VIÊN`, bảng không chú thích `TABLE -`. Cột: Thành viên, MSSV, Công việc,
Mức độ hoàn thành, Tỷ lệ đóng góp.

- Nguyễn Xuân Định, 2001230178. Bộ sinh log, làm sạch, đặc trưng, mô hình. Hoàn thành 100 %, đóng góp 50 %.
- Hồ Ngọc Phương Như, 2001230629. HDFS, Elasticsearch, streaming, Kibana, trang giám sát, cùng phần hoàn
  thiện tháng 12 gồm pipeline trên HDFS, kiểm chứng làm sạch, thống kê lỗi Spark SQL, đo hiệu năng.
  Hoàn thành 100 %, đóng góp 50 %.
- Trong ô bảng dùng `<br>- ` để có ý chấm tròn.

## 0.3 Lời cam đoan, lời cảm ơn

- `#* LỜI CAM ĐOAN` và `::sign` cuối trang. `#* LỜI CẢM ƠN`.
- Giảng viên ghi là giảng viên Ngô Dương Hà. Tin nhắn mở phiên chưa điền Thầy hay Cô, nên giữ cách gọi
  trung tính, Như sửa tay nếu muốn.

## 0.4 Mục lục và danh mục

`::toc`, `::abbr`, `::lot`, `::lof`. Danh mục chữ viết tắt trong `ABBR` của script, lượt B bổ sung RDD,
SQL, HTTP, JSON, ES nếu dùng và bỏ mục không dùng như PCA nếu không dùng hình PCA.

## CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI

### 1.1 Bối cảnh và bài toán
- Máy chủ web ghi access log cho mỗi request. Tấn công dò mật khẩu, chèn SQL, dò quét, DDoS để lại dấu
  vết trong log. Người quản trị cần thống kê lỗi và được cảnh báo khi có hành vi lệch thường.
- Bài toán: từ log HTTP, xác định cặp IP và khung 5 phút có hành vi bất thường, thống kê lỗi theo thời
  gian, đưa kết quả lên dashboard và cảnh báo.
- Trích `@he2021`, `@chandola2009`, các trang OWASP `@owasp_brute`, `@owasp_sqli`, `@owasp_forced`, `@owasp_dos`.

### 1.2 Mục tiêu, phạm vi, đầu vào, đầu ra, giá trị
- Mục tiêu theo 5 yêu cầu đề tài.
- Phạm vi: HTTP access log, một máy, cụm Docker một worker. Không xử lý log hệ điều hành hay log mạng.
- Đầu vào: log NASA dạng CLF nén gzip, log mô phỏng JSONL có nhãn.
- Đầu ra: silver Parquet, bảng đặc trưng, điểm bất thường, danh sách cảnh báo, bảng thống kê lỗi, dashboard,
  luật cảnh báo, trang giám sát.
- Giá trị: phát hiện không cần nhãn, giải thích được đặc trưng lệch nhiều nhất, chạy cả lô và thời gian thực.

### 1.3 Hai nguồn dữ liệu
- NASA Kennedy Space Center tháng 7 năm 1995 `@nasa`, log thật, không có nhãn. Số dòng [A1], khoảng thời
  gian [A13], [A14], số host [A12].
- Log mô phỏng trang đọc bài viết có tầng cache, do nhóm tự sinh, có nhãn. Cấu hình sinh [K5]. Số dòng [B1],
  thành phần theo nhãn [B6], [B7], [B8], số IP [B9].
- Bảng 1.1 so sánh hai nguồn: nguồn, định dạng, số dòng, thời gian, có nhãn hay không, trường riêng.

### 1.4 Đặc điểm dữ liệu lớn theo 5V
- Volume: tổng gần 3 triệu dòng, [A1] cộng [B1]. Dung lượng bronze trên HDFS [C13], cả hồ dữ liệu [C9] đến [C12].
- Velocity: luồng mô phỏng thời gian thực, trigger 10 giây [K6], độ trễ cảnh báo [I2], [I6].
- Variety: CLF dạng văn bản và JSONL có cấu trúc, trường riêng như độ trễ, cache.
- Veracity: dòng hỏng, dòng trùng, thiếu bytes [A3] đến [A9], kiểm chứng bằng tập bẩn [B10] đến [B22].
- Value: thống kê lỗi [G2], [G4], cảnh báo [F3], [E24].
- Nói trung thực rằng quy mô vừa phải so với hệ thống thật, chọn công cụ phân tán để mở rộng được.

### 1.5 Bảng đối chiếu 5 yêu cầu đề tài
Bảng 1.2. Cột: Yêu cầu, Thành phần đáp ứng, Mục trong báo cáo.
1. Dữ liệu log: NASA và mô phỏng, mục 1.3, 3.2.
2. Lưu trữ HDFS hoặc Elasticsearch: cả hai, mục 3.3, 3.9.
3. Spark xử lý và trích đặc trưng: ingest, đặc trưng, Spark SQL, mục 3.2 đến 3.5.
4. Phân cụm hoặc phát hiện bất thường: KMeans và CBLOF, z score giờ lỗi, mục 3.5, 3.6.
5. Dashboard thống kê lỗi và cảnh báo: Kibana, luật cảnh báo, trang giám sát, mục 3.10, 3.11.

## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

### 2.1 Access log và mã trạng thái HTTP
- CLF gồm host, thời điểm, dòng request, mã trạng thái, số byte `@httpd_logs`.
- Nhóm mã 2xx, 3xx, 4xx, 5xx `@rfc9110`. Lỗi trong báo cáo là mã từ 400 trở lên.

### 2.2 HDFS và mô hình bronze, silver, gold
- NameNode, DataNode, block, nhân bản `@hdfs_arch`, `@shvachko2010`.
- Ba tầng dữ liệu `@medallion`. Raw và bronze giữ nguyên bản, silver đã làm sạch, gold là đặc trưng, điểm,
  cảnh báo, thống kê.

### 2.3 Parquet và phân vùng
- Lưu theo cột, nén, thống kê min max theo row group `@parquet`.
- Phân vùng kiểu Hive theo ngày và giờ giúp bỏ qua thư mục không cần đọc.

### 2.4 Spark
- Kiến trúc driver, executor, cụm standalone `@zaharia2016`.
- RDD, DataFrame, Spark SQL, bộ tối ưu Catalyst `@zaharia2016`. Ghi chú: REFS chưa có tài liệu riêng cho
  Spark SQL. Nếu muốn, lượt B có thể thêm tài liệu chính thức Spark SQL Guide của bản 3.5.8, đây là trang
  chính thức có thật, nhưng không bắt buộc.
- Structured Streaming, watermark, checkpoint, chế độ update, foreachBatch `@spark_ss`, `@armbrust2018`.

### 2.5 Chất lượng dữ liệu
- Các vấn đề: thiếu trường, sai kiểu, ngoài danh mục, ngoài miền, trùng lặp, vi phạm ràng buộc nhãn.
- Nguyên tắc cách ly dòng lỗi vào khu riêng thay vì xóa, để truy vết được.

### 2.6 Đặc trưng theo cửa sổ thời gian
- Gom theo khóa IP và cửa sổ. Cửa sổ cố định cho lô, cửa sổ trượt cho thời gian thực.
- 11 đặc trưng CORE [D3], mô tả bằng lời, liệt kê bằng chấm tròn.
- Công thức burst_rate:
  `$$ burst_rate = n_req / (t_last − t_first + 1) || (2.1)` với thời gian tính bằng giây.
- Biến đổi log `$$ x' = ln(1 + x) || (2.2)` cho các đặc trưng đếm và byte, tỷ lệ giữ nguyên.

### 2.7 Chuẩn hóa và KMeans, hệ số silhouette
- Chuẩn hóa `$$ z = (x − μ) / σ || (2.3)` `@spark_features`.
- KMeans cực tiểu tổng bình phương khoảng cách `@lloyd1982`, khởi tạo song song của Spark `@bahmani2012`,
  `@spark_clustering`.
- Silhouette `$$ s(i) = (b(i) − a(i)) / max(a(i), b(i)) || (2.4)` `@rousseeuw1987`.

### 2.8 CBLOF, ngưỡng phân vị và độ đo đánh giá
- CBLOF `@he2003`: cụm lớn là cụm chiếm từ 5 % số điểm [K9]. Điểm thuộc cụm lớn lấy khoảng cách tới tâm cụm
  của nó, điểm thuộc cụm nhỏ lấy khoảng cách tới tâm cụm lớn gần nhất. Lý do: tấn công tự gom thành cụm nhỏ
  nên khoảng cách tới tâm cụm của chính nó lại nhỏ.
- Ngưỡng là phân vị 99 của điểm trên tập train, không cần nhãn.
- Precision, recall, F1, FPR, PR AUC `@davis2006`. Công thức (2.5) đến (2.8).
- Có thể nhắc Isolation Forest `@liu2008` như một hướng so sánh, dùng ở mục hướng phát triển.

### 2.9 Phát hiện giờ lỗi đột biến bằng z score
- `$$ z_h = (r_h − mean(r)) / std(r) || (2.9)`, r là tỷ lệ lỗi của giờ h, trung bình và độ lệch chuẩn mẫu
  tính trong cùng nguồn. Giờ đột biến khi z từ 3 trở lên và có ít nhất 50 request [G5].

### 2.10 Elasticsearch và Kibana
- Index, mapping, kiểu keyword `@es_index`, `@es_mapping`, `@es_keyword`. Connector Spark `@es_hadoop`.
- Data view, Lens, luật truy vấn Elasticsearch, cơ chế alerting `@kb_dataview`, `@kb_lens`, `@kb_esquery`,
  `@kb_alerting`.

## CHƯƠNG 3. XÂY DỰNG ỨNG DỤNG, TRỰC QUAN HÓA DỮ LIỆU

### 3.1 Kiến trúc tổng thể và môi trường
- Hình kiến trúc. Xem mục Danh sách hình, hình kiến trúc hiện tại cần vẽ lại.
- Sáu container: spark master, spark worker, namenode, datanode, elasticsearch, kibana `docker-compose.yml`.
- Phiên bản [K2], worker [K1], một DataNode, hệ số nhân bản 1 [C17]. Mọi job submit lên cụm standalone,
  không chạy local mode.
- Bảng 3.1 môi trường: thành phần, phiên bản, cấu hình.
- Hình chụp Spark master `spark_apps_2026-12-05.png`, cho thấy một worker, 2 lõi, 2 GiB, các ứng dụng đã
  chạy ngày 05/12.

### 3.2 Thu thập và làm sạch dữ liệu
#### NASA, `jobs/ingest_nasa.py`
- Đọc file gzip từ HDFS, gzip không chia nhỏ được nên chia lại 16 partition [K4].
- Tách trường bằng biểu thức chính quy CLF. Thứ tự gán lý do loại: dòng không khớp CLF, request không bắt
  đầu bằng phương thức hợp lệ hoặc thiếu phần, thời điểm không đọc được. Kết quả [A3], [A4], [A5].
- Giữ lại có đánh dấu: HTTP/0.9 thiếu protocol [A8], path có dấu cách [A9], bytes thiếu gán 0 [A7].
- Dòng trùng tuyệt đối được giữ vì là traffic thật, chỉ đếm [A6].
- Thời gian chuyển về UTC, phân vùng ngày và giờ [A19].
- Bảng 3.2 chất lượng dữ liệu NASA.
#### Mô phỏng, `jobs/ingest_http_access.py`
- Đọc JSONL với schema cố định 16 trường, không để Spark tự suy schema.
- Thứ tự xử lý, mỗi dòng chỉ nhận một lý do:
  1. JSON hỏng, nhận ra qua cột bản ghi lỗi.
  2. Chuẩn hóa cách viết: cắt khoảng trắng ts và ip, viết hoa method và cache_status, viết thường event_type
     và anomaly_label. Không sửa path và user agent vì đó là bằng chứng tấn công.
  3. Thiếu trường bắt buộc.
  4. ts sai định dạng mili giây có hậu tố Z.
  5. Giá trị ngoài danh mục.
  6. Ngoài miền: mã trạng thái ngoài 100 đến 599, độ trễ hoặc byte âm.
  7. Vi phạm ràng buộc: is_anomaly đúng khi và chỉ khi có nhãn tấn công.
  8. Khử trùng theo trace_id.
  9. Kiểm tra lại tập sạch, lỗi thì dừng, không ghi silver.
- Dòng lỗi ghi vào khu cách ly kèm lý do và bản gốc trước chuẩn hóa.
- Kết quả tập chính [B2], [B3], [B4].
#### Kiểm chứng bằng dữ liệu bẩn có đáp án, `generator/dirty.py`, `scripts/verify_dirty_demo.py`
- Bộ sinh chèn lỗi có kiểm soát, mỗi dòng một lỗi, xuất bản đáp án.
- Bảng 3.3 trước và sau: bước, số dòng bị loại, số dòng còn lại, theo [B21], [B11] đến [B19].
- Đối chiếu đáp án 13 phép so khớp, PASS [B22], [B23].

### 3.3 Lưu trữ và xử lý trên HDFS
- Cấu trúc thư mục hồ dữ liệu: raw, bronze, silver, gold. Ảnh `hdfs_lake_2026-12-05.png` và
  `hdfs_gold_2026-12-05.png`. Thư mục bắt đầu bằng gạch dưới là bản lưu trước và vùng tạm, nêu bằng lời.
- Toàn bộ job batch đọc và ghi trực tiếp đường dẫn HDFS, `scripts/run_all.py` với lựa chọn hồ dữ liệu HDFS.
  Thay thư mục an toàn: đưa vào vùng tạm, chuyển bản cũ vào lịch sử rồi mới đổi tên.
- Bảng 3.4 số dòng từng tầng: [A1], [B1], [A2], [B2], [A20], [D1], [D2], [F3], [E24], số partition [A19], [B5], [D6].
- Bảng 3.5 thời gian từng bước [C1] đến [C8].
- Dung lượng [C13], tình trạng HDFS [C14] đến [C17]. Pipeline tự so số dòng với số chính thức và dừng trước
  khi export nếu lệch [C18].
- Ghi chú kỹ thuật đáng nêu: tắt suy kiểu cột phân vùng để giờ 00 không thành 0, ghi đè động chỉ partition
  được chọn, chia lại theo ngày và giờ trước khi ghi để tránh nhiều file nhỏ.

### 3.4 Trích xuất đặc trưng
- `jobs/build_features.py` gọi hàm dùng chung `build_window_features` trong `jobs/features_common.py`, cùng hàm
  với streaming nên đặc trưng hai nhánh giống nhau.
- Cửa sổ 5 phút cố định cho lô [D4]. Số cửa sổ [D1], [D2].
- Bảng 3.6 mười một đặc trưng CORE: tên, ý nghĩa, loại tấn công nhắm tới. Năm đặc trưng chỉ có ở mô phỏng,
  dùng cho so sánh.
- Dùng approx_count_distinct vì Structured Streaming không hỗ trợ đếm phân biệt chính xác.
- Cửa sổ dưới 3 request không chấm điểm [D5].

### 3.5 Thống kê lỗi bằng Spark SQL
- `jobs/error_analytics.py` đọc silver hai nguồn trên HDFS, tạo view chung, chạy 7 câu SQL [G12], ghi Parquet
  vào gold trên HDFS và CSV vào thư mục báo cáo.
- Khối SQL, ngoại lệ 2, trích nguyên văn hai câu: tỷ lệ lỗi theo nguồn và giờ lỗi đột biến, lấy từ khóa
  `sql.status_summary`, `sql.hourly_errors` trong `error_stats.json`. Lưu ý câu thứ hai có hằng 3.0 và 50 đã
  điền sẵn trong file JSON.
- Bảng 3.7 tỷ lệ lỗi theo nguồn [G1] đến [G4]. Hình `errors_status_by_source.png`.
- Giờ đột biến NASA [G6] đến [G11]. Hình `errors_hourly_nasa.png`. Mô phỏng không có giờ đột biến, giải thích
  vì chỉ 25 giờ và traffic thường đã có [G22] lỗi, tấn công được phát hiện ở mức IP bởi KMeans.
- Top path 404 và host lỗi NASA [G15] đến [G17].
- Theo nhãn mô phỏng [G18] đến [G23]. Hình `errors_by_label_sim.png`.
- Đối chứng: cùng phép tính viết bằng DataFrame API cho kết quả trùng khớp [G13]. Đếm theo mã trạng thái bằng
  RDD với map và reduceByKey trùng với SQL [G14].

### 3.6 Mô hình phát hiện bất thường và kết quả đánh giá
- `jobs/detect_anomalies.py`. Pipeline Spark ML: SQLTransformer biến đổi log, VectorAssembler, StandardScaler
  có trừ trung bình và chia độ lệch chuẩn, KMeans, seed 42. Biến đổi nằm trong pipeline nên streaming chỉ
  cần nạp model.
- Chia theo thời gian, 70 % đầu train, 30 % cuối test [E1]. Không dùng nhãn khi học, nhãn chỉ để đánh giá.
- Chọn k theo silhouette trên mẫu tối đa 50.000 cửa sổ của tập train, k từ 2 đến 10 [E3], chọn [E2].
  Hình `model_silhouette_by_k.png`.
- Kích thước cụm [E6], hồ sơ cụm [E22], [E23]. Hình `model_pca_clusters.png`, `model_pca_attacks.png` nếu dùng
  thì thêm PCA vào danh mục viết tắt.
- Ngưỡng [E4], [E5]. Hình `model_score_distribution.png`.
- Bảng 3.8 so sánh 6 phương pháp [E26]: luật viết tay [E15], KMeans CBLOF [E10], KMeans tâm cụm riêng [E17],
  BisectingKMeans [E19], biến thể EXTENDED [E20], [E21]. Hình `model_comparison.png`, `model_pr_curve.png`.
- Ma trận nhầm lẫn [E8], [E9], FPR [E11], PR AUC [E12]. Recall theo loại [E13], hình
  `model_recall_by_attack.png`. So với luật [E16].
- Lý do chọn KMeans CBLOF CORE dù BisectingKMeans có F1 cao hơn một chút: CORE dùng được cho NASA vì chỉ cần
  trường chung, KMeans có tâm cụm rõ ràng để chấm điểm streaming, chênh lệch F1 nhỏ. Không viết lại số.
- Nêu [E14] chỉ như tham khảo rằng xếp hạng điểm rất tốt, còn ngưỡng phân vị 99 chọn không dùng nhãn nên
  precision thấp hơn. Không đổi model.
- NASA: fit riêng trên đặc trưng CORE của NASA bằng `jobs/score_demo_batch.py`, giữ k đã chọn ở lần phân tích
  trước [F1], [F2], cảnh báo [F3]. Không có nhãn nên chỉ phân tích định tính, ví dụ cụm nhỏ nhiều 404 [F4].
  Hình `nasa_top_anomalies.png` là của lần fit 13/10, nếu dùng thì chú thích rõ, nếu không thì bỏ.
- Trường giải thích cảnh báo: đặc trưng lệch tâm tham chiếu nhiều nhất, mức nghiêm trọng [K8].

### 3.7 Phát hiện thời gian thực và kết quả kiểm thử
- `jobs/stream_detect.py`. Nguồn là thư mục file JSONL, tối đa 100 file mỗi lượt, schema cố định.
  Watermark, cửa sổ, bước trượt, trigger [K6]. Chế độ update, một phép gom có trạng thái.
- Mỗi lô vi mô qua foreachBatch: chấm điểm bằng model đã chốt, ghi đặc trưng và cảnh báo sang Elasticsearch
  với mã document cố định theo nguồn, IP và đầu cửa sổ, nên chạy lại không nhân đôi. Checkpoint ghi lại file
  đã đọc.
- Khi không có model, dùng luật dự phòng có thêm tín hiệu DDoS phá cache theo IP.
- Bảng 3.9 kết quả kiểm thử bằng mô hình KMeans và CBLOF ngày 05/12 [I1]. Cột: bài kiểm thử, bản ghi,
  độ trễ, cửa sổ bị cảnh báo, IP tấn công bị cảnh báo, báo nhầm, kết quả. DDoS [I2] đến [I5], đạt.
  Scan [I6] đến [I8], đạt. Traffic thường [I9], không đạt vì 5 cửa sổ báo nhầm so với giới hạn 2.
- Đoạn phân tích bài không đạt [I10]: cả 5 cửa sổ báo nhầm đến từ một IP bình thường, mỗi cửa sổ chỉ 3 đến 4
  request với một nửa là lỗi 5xx. Cửa sổ trượt 1 phút làm cùng một nhóm request xuất hiện trong nhiều cửa sổ,
  điểm chỉ vượt ngưỡng một chút nên mức nghiêm trọng thấp. Ghi rõ đã giữ nguyên kết quả, không chạy lại.
- Khởi động lại stream không nhân đôi cảnh báo [I5], [I8]. Luật Kibana ghi thêm lịch sử sau mỗi bài đạt [I12].
- Một câu so sánh phụ: trước khi có model, luật dự phòng cho độ trễ [IR2], [IR4] và 0 báo nhầm [IR5], ghi rõ là
  luật dự phòng ngày 13/10. Kiểm thử chức năng nhánh model [I13].
- Hình `kibana_bat_thuong_model.png`, ảnh dashboard khi chạy model trên luồng DDoS ngày 29/10. Chú thích không
  ghi số trên ảnh vì không có file kết quả.

### 3.8 Đánh giá hiệu năng lưu trữ
- `jobs/benchmark_storage.py`, một câu SQL đếm request và lỗi theo giờ, đọc trên HDFS.
- Quy trình [H1], cụm [H2]. Ba phép so sánh [H3] đến [H6], dung lượng [H7], cùng kết quả [H8].
- Hình `benchmark.png`. Bảng 3.10.
- Giải thích lọc theo event_time vẫn được Parquet bỏ row group nhờ min max nhưng phải liệt kê mọi file, nên
  chênh lệch nhỏ. SQL và DataFrame cùng qua Catalyst nên gần bằng nhau.
- Ghi rõ chỉ mang tính minh họa.

### 3.9 Đưa dữ liệu sang Elasticsearch
- `jobs/export_to_es.py` đọc Parquet trên HDFS, ghi qua connector Spark. Bốn index: log mô phỏng, log NASA,
  đặc trưng, cảnh báo. Gọi theo chức năng, không chép tên index có gạch.
- Mã document: log mô phỏng dùng trace_id, log NASA dùng băm nội dung kèm số thứ tự để giữ dòng trùng thật,
  đặc trưng và cảnh báo dùng băm nguồn, IP, đầu cửa sổ. Tắt làm mới index trong lúc ghi hàng loạt, xong bật lại.
  Khi thay dữ liệu một nguồn, xóa document cũ của đúng nguồn đó sau khi ghi thành công.
- Bảng 3.11 số document [J1] đến [J3], thời gian [C19].
- Kiểm thử hợp đồng serving [J5].

### 3.10 Dashboard và luật cảnh báo
- `scripts/kibana_setup.py`. Data view gộp hai index log, trường thời gian event_time.
- Dashboard Tổng quan log, 10 panel: số request, tỷ lệ lỗi HTTP, số IP, cửa sổ bất thường, request theo thời
  gian tách theo mã, phân bố mã, IP gặp 4xx nhiều nhất, đường dẫn 404 nhiều nhất, tỷ lệ cache MISS và độ trễ
  p95 của mô phỏng. Ảnh `kibana_tong_quan_log_2026-12-05.png`, đã cắt bỏ hàng panel mô phỏng vì khung thời
  gian mặc định là NASA. Số trên ảnh khớp [A2], [G2], [F3].
- Dashboard Bất thường và cảnh báo, 8 panel, trong đó có bảng cửa sổ bất thường mới nhất, điểm so với ngưỡng,
  phân bố cụm, nhãn so với dự đoán, lý do cảnh báo. Ảnh `kibana_bat_thuong_model.png`.
- Luật cảnh báo kiểu truy vấn Elasticsearch [K7], hai hành động: ghi log máy chủ và ghi vào index lịch sử cảnh
  báo. Không nêu tên luật có gạch, gọi là luật phát hiện bất thường mới.
- Nhập dashboard sang space mới để kiểm tra [J4].

### 3.11 Trang giám sát
- `console/server.py`: máy chủ thư viện chuẩn Python, chỉ lắng nghe trên máy cục bộ cổng 8765, chặn Host
  và Origin lạ. Đọc Elasticsearch, Spark, HDFS. Chạy bộ sinh luồng và kịch bản kiểm tra như tiến trình riêng,
  khóa một việc một lúc.
- Năm kịch bản: bình thường, dò quét, chèn SQL, dò mật khẩu, DDoS phá cache [K10].
- Ảnh `console_tong_quan_2026-12-05.png` và `console_canh_bao_2026-12-05.png`. Số trên ảnh cảnh báo theo nhãn
  không có file kết quả, chú thích không ghi số.

## CHƯƠNG 4. KẾT LUẬN VÀ ĐỊNH HƯỚNG PHÁT TRIỂN

### 4.1 Kết quả đạt được
- Đối chiếu lại 5 yêu cầu, mỗi yêu cầu một câu kèm số chính: [A2], [B2], [C18], [D1], [E10], [G6], [J1], [I2].

### 4.2 Hạn chế, nêu trung thực
- Precision 0,720 [E10], tức cứ khoảng 4 cảnh báo có hơn 1 cảnh báo sai trên tập test, do ngưỡng chọn không dùng nhãn.
- Streaming bằng mô hình bắt được DDoS và scan [I4], [I8] nhưng bài traffic thường không đạt [I9]: 5 cửa sổ
  báo nhầm từ một IP có ít request và nửa số request lỗi 5xx [I10]. Giới hạn của bài kiểm thử là 2, giống giới
  hạn của trang giám sát [K10].
- Dữ liệu mô phỏng do nhóm tự sinh, phân bố tấn công có thể dễ hơn thực tế.
- NASA không có nhãn, chỉ đánh giá định tính.
- Một máy, một worker 2 lõi, một DataNode, hệ số nhân bản 1.
- Đo hiệu năng chỉ mang tính minh họa.
- Ngưỡng tính trên cửa sổ cố định 5 phút nhưng streaming dùng cửa sổ trượt 1 phút, chưa hiệu chỉnh riêng.
  Đây là nguyên nhân trực tiếp của báo nhầm ở [I10]: một nhóm request lỗi lặp lại trong nhiều cửa sổ chồng nhau,
  và cửa sổ có 3 đến 4 request vẫn được chấm điểm.

### 4.3 Hướng phát triển
- Thêm worker và DataNode, tăng hệ số nhân bản. Kafka làm nguồn luồng. Notebook phân tích. Kênh cảnh báo ngoài
  như email hay chat. So sánh thêm mô hình như Isolation Forest `@liu2008`. Ngưỡng riêng cho cửa sổ trượt,
  tăng số request tối thiểu mỗi cửa sổ hoặc gộp các cửa sổ chồng nhau của cùng một IP thành một cảnh báo.

## TÀI LIỆU THAM KHẢO

`#* TÀI LIỆU THAM KHẢO` rồi `::refs`. Danh sách khóa dự kiến dùng, 32 khóa, tất cả khóa hiện có trong REFS:

| Khóa | Dùng ở |
|---|---|
| armbrust2018, spark_ss | 2.4, 3.7 |
| bahmani2012, lloyd1982, spark_clustering | 2.7 |
| chandola2009, he2021 | 1.1 |
| davis2006 | 2.8 |
| es_index, es_mapping, es_keyword, es_hadoop | 2.10, 3.9 |
| hdfs_arch, shvachko2010 | 2.2 |
| he2003 | 2.8 |
| httpd_logs, rfc9110 | 2.1 |
| kb_dataview, kb_lens, kb_esquery, kb_alerting | 2.10, 3.10 |
| liu2008 | 2.8 hoặc 4.3 |
| medallion | 2.2 |
| nasa | 1.3 |
| owasp_brute, owasp_sqli, owasp_forced, owasp_dos | 1.1 |
| parquet | 2.3 |
| rousseeuw1987 | 2.7 |
| spark_features | 2.7 |
| zaharia2016 | 2.4 |

Khóa nào lượt B không trích thì xóa khỏi `REFS`, nếu không script dựng báo lỗi.

## PHỤ LỤC. Hướng dẫn cài đặt và chạy

Viết bằng lời, không chép lệnh có gạch. Các bước: cài Docker, tạo file cấu hình môi trường từ file mẫu và đặt
khóa mã hóa Kibana, khởi động cụm, tải log NASA, chạy pipeline trên HDFS bằng script điều phối, thiết lập
Elasticsearch và Kibana, chạy trang giám sát. Dẫn tới README để xem lệnh cụ thể.

## Danh sách hình

| Hình | File | Trạng thái |
|---|---|---|
| Kiến trúc tổng thể | `doc/images/kien_truc_2026-12-05.png` | Mới, lượt A2, vẽ bằng `scripts/draw_architecture.cjs`, thay `kien_truc_tong_the.png` |
| Spark master và các ứng dụng | `doc/images/spark_apps_2026-12-05.png` | Mới, đúng 1 worker, 2 lõi, 2 GiB |
| Thư mục hồ dữ liệu trên HDFS | `doc/images/hdfs_lake_2026-12-05.png` | Mới |
| Tầng gold trên HDFS | `doc/images/hdfs_gold_2026-12-05.png` | Mới, có error_stats, models |
| Tỷ lệ lỗi theo nguồn | `data/reports/figures/errors_status_by_source.png` | Vẽ lại lượt A2, chữ sạch |
| Tỷ lệ lỗi theo giờ NASA | `data/reports/figures/errors_hourly_nasa.png` | Vẽ lại lượt A2, chữ sạch |
| Lỗi theo nhãn mô phỏng | `data/reports/figures/errors_by_label_sim.png` | Vẽ lại lượt A2, chữ sạch |
| Đo hiệu năng | `data/reports/figures/benchmark.png` | Vẽ lại lượt A2, chữ sạch |
| Silhouette theo k | `data/reports/figures/model_silhouette_by_k.png` | Vẽ lại lượt A2, chữ sạch, model không đổi |
| Phân bố điểm và ngưỡng | `data/reports/figures/model_score_distribution.png` | Vẽ lại lượt A2, chữ sạch |
| So sánh phương pháp | `data/reports/figures/model_comparison.png` | Vẽ lại lượt A2, chữ sạch |
| Đường precision recall | `data/reports/figures/model_pr_curve.png` | Vẽ lại lượt A2, chữ sạch. Precision trên hình là của mẫu, không phải [E10] |
| Recall theo loại tấn công | `data/reports/figures/model_recall_by_attack.png` | Vẽ lại lượt A2, chữ sạch |
| PCA cụm và PCA tấn công | `data/reports/figures/model_pca_clusters.png`, `model_pca_attacks.png` | Vẽ lại lượt A2, bỏ số trên trục, tùy chọn |
| EDA NASA | `data/reports/figures/nasa_requests_per_hour.png`, `nasa_status_distribution.png`, `nasa_top_404_paths.png`, `nasa_top_hosts.png`, `nasa_bytes_histogram.png`, `nasa_requests_per_host.png` | Vẽ lại lượt A2, chữ sạch, silver NASA không đổi số dòng. Chọn 2 đến 3 hình. Tên host, path trên trục là dữ liệu, giữ nguyên gạch nối |
| Top cửa sổ bất thường NASA | `data/reports/figures/nasa_top_anomalies.png` | Vẽ lại chữ ở lượt A2 nhưng vẫn là số của lần fit 13/10 trong metrics_nasa.json, không phải lần chạy 05/12. Nên bỏ |
| Dashboard Tổng quan log | `doc/images/kibana_tong_quan_log_2026-12-05.png` | Mới, đã cắt bỏ hàng panel mô phỏng hiện N/A |
| Dashboard Bất thường và cảnh báo | `doc/images/kibana_bat_thuong_model.png` | Ảnh 29/10, model chạy trên luồng DDoS, còn dùng được |
| Trang giám sát tổng quan | `doc/images/console_tong_quan_2026-12-05.png` | Mới, thay ảnh cũ hiện 4 lõi |
| Trang giám sát cảnh báo | `doc/images/console_canh_bao_2026-12-05.png` | Mới, thay ảnh cũ hiện NASA 2.469 |
| Không dùng | `console_tong_quan.png`, `console_canh_bao.png`, `hdfs_lake.png`, `hdfs_lake_crop.png`, `hdfs_overview.png`, `hdfs_blocks.png`, `kibana_overview.png`, `kibana_alerts.png`, `kibana_tong_quan_log.png`, `kibana_live_initial.png`, `demo-live-final.png` | Ảnh cũ tháng 10 và 11, số hoặc cấu hình đã lỗi thời |

Đường dẫn hình trong md tính từ thư mục `doc/`, ví dụ `![Hình 3.5. ...](images/x.png)` và
`![...](../data/reports/figures/x.png)`.

### Hình kiến trúc `kien_truc_2026-12-05.png`

Vẽ lại ở lượt A2 bằng SVG trong `scripts/draw_architecture.cjs`, chụp bằng Playwright, ảnh rộng 2.040 điểm ảnh.
Bốn nhóm: nguồn log, HDFS với bronze, silver, gold, Spark với làm sạch, trích đặc trưng, thống kê lỗi Spark
SQL, KMeans và CBLOF, xuất dữ liệu, Structured Streaming, và nhóm phục vụ gồm Elasticsearch, Kibana, trang giám
sát. Mũi tên vẽ bằng đường SVG, chữ trong hình chỉ có dấu phẩy. Ảnh cũ `kien_truc_tong_the.png` không dùng nữa.

### Chữ trong hình biểu đồ

Lượt A2 sửa chữ trong 4 script `analysis/` và thêm `vizstyle.finalize`: số kiểu Việt Nam, trục ngày dd/mm,
trục log dùng số thường, và in cảnh báo nếu chữ còn ký tự cấm. Dữ liệu vẽ giữ nguyên, `model_comparison.md`
không đổi. Ngoại lệ còn lại là tên host và path trên trục của hình NASA, vì đó là giá trị dữ liệu.
