# Kịch bản bảo vệ đồ án của Như (~23 phút: slide trước, demo sau)

Buổi trước nhóm đã báo cáo lý thuyết Apache Spark, nên buổi này không nói lại Spark. Trình tự:

1. **Slide** (~13 phút): bài toán, dữ liệu, kiến trúc, lý thuyết của các phần **ngoài Spark** (HDFS, Parquet, Elasticsearch, Kibana, KMeans, CBLOF, streaming) và kết quả.
2. **Demo** (~8 phút): chuyển hẳn sang trình duyệt, cho thầy thấy hệ thống chạy thật. Lời nói ngắn, nhắc lại slide.
3. **Kết luận** (~2 phút): quay lại slide cuối.

- **Cách đọc file:** *chữ nghiêng là lời nói với thầy, đọc to.* Chữ thẳng là ghi chú cho Như (trên slide có gì, bấm gì, nhìn đâu, lưu ý).
- Số liệu kết quả lấy từ mục 0 của `doc/kich-ban-demo-bao-ve-do-an.md`. Số chạy trực tiếp thì **đọc đúng số đang hiện**.
- Thông số cấu hình (5 phút, 10 giây, 30 giây, 2 lõi…) lấy từ README và báo cáo nhóm.
- Chữ **in đậm** trong phần "Bấm" là đúng chữ trên màn hình.
- Bộ slide có 16 trang: bìa, nội dung, 13 slide trình bày (tựa đề đánh số 1.1 đến 8 theo slide nội dung), cảm ơn.
- Người nói: Như slide 1–8 và 13–14, Định slide 9–12; demo do Như cầm chuột, Định nói phần cảnh báo theo lô.
  Định vắng thì Như nói luôn.

---

## Phần 0. Tự hiểu đề tài trước đã (đọc cho mình, không đọc trên lớp)

| Câu hỏi | Trả lời ngắn |
|---|---|
| Đề tài làm gì? | Đọc **log truy cập web**, tìm những IP có hành vi khác thường (có thể là tấn công), đưa lên **dashboard** và **bắn cảnh báo**. |
| Log truy cập web là gì? | Mỗi lần có người mở một trang, máy chủ web ghi **một dòng**: ai (IP), lúc nào, xin trang gì, kết quả ra sao (mã 200 thành công, 404 không tìm thấy, 500 máy chủ lỗi), trả về bao nhiêu byte. |
| Dữ liệu lấy ở đâu? | **Hai nguồn.** (1) Log thật của máy chủ web NASA (Trung tâm Vũ trụ Kennedy) tháng 7/1995, bộ dữ liệu công khai của Internet Traffic Archive, tải về dạng file nén. Log thật nhưng **không ai đánh dấu dòng nào là tấn công**. (2) Log **mô phỏng** do nhóm viết chương trình Python tự sinh, giả làm một trang báo điện tử, có chèn 4 kiểu tấn công và **ghi nhãn từng dòng**, dùng để chấm điểm mô hình. |
| Vì sao cần cả hai? | NASA chứng minh hệ thống chạy được trên log thật. Log mô phỏng có nhãn nên mới **đo được** mô hình đúng bao nhiêu phần trăm. |
| Có cập nhật thời gian thực không? | **NASA thì không**: là file cũ, xử lý theo lô (batch) một lần. **Phần thời gian thực** dùng một "bộ phát log" của nhóm ghi log giả lập liên tục vào một thư mục, giống một máy chủ web đang chạy. Spark Structured Streaming cứ **10 giây** đọc phần log mới một lần. Nhóm **chưa nối vào máy chủ web thật**; muốn nối thật thì thay thư mục bằng Kafka (hướng phát triển). |
| Có tự phát hiện không? | **Có, hoàn toàn tự động.** Spark tự tính đặc trưng, tự chấm điểm bằng mô hình, tự ghi cảnh báo vào Elasticsearch; Kibana tự chạy luật cảnh báo mỗi 30 giây. Lúc demo mình chỉ bấm "Chạy kịch bản" để **bắt đầu phát log tấn công giả**, còn phát hiện là máy tự làm. |
| Triển khai ở đâu? | Toàn bộ chạy trên **một laptop** bằng Docker: 6 container (Spark master, Spark worker, HDFS NameNode, HDFS DataNode, Elasticsearch, Kibana). Trang giám sát là một trang web nhỏ nhóm viết bằng Python để bấm demo cho dễ. |
| Mô hình học kiểu gì? | **Không giám sát**: KMeans tự chia hành vi thành các nhóm mà không cần biết trước đâu là tấn công. Nhóm đông là "bình thường", cửa sổ nào nằm xa nhóm đông thì bị cảnh báo. |

### Hai nhánh của hệ thống

```
NHÁNH LÔ (dữ liệu có sẵn, chạy một lần, 9 bước, khoảng 440 giây)
  Log NASA (.gz) + Log mô phỏng (JSONL)
    → HDFS: raw / bronze (log gốc)
    → Spark làm sạch → silver (Parquet)
    → Spark tính đặc trưng theo IP × 5 phút → gold
    → KMeans + CBLOF chấm điểm → cảnh báo (gold)
    → Elasticsearch → Kibana (dashboard + luật cảnh báo)

NHÁNH THỜI GIAN THỰC (chạy trực tiếp lúc demo)
  Bộ phát log giả lập → thư mục nhận log
    → Spark Structured Streaming (10 giây một lô)
    → cùng hàm tính đặc trưng + cùng mô hình KMeans
    → cảnh báo → Elasticsearch → Kibana (luật chạy 30 giây một lần)
```

### Bốn kiểu tấn công trong log mô phỏng

| Tên trên màn hình | Hiểu đơn giản | Dấu vết trong log |
|---|---|---|
| Dò quét | Một IP gõ cửa hàng loạt đường dẫn nhạy cảm như `/.env`, `/wp-admin` | Rất nhiều 404, nhiều đường dẫn khác nhau |
| Chèn SQL | Nhét câu lệnh SQL vào ô tìm kiếm để đọc trộm cơ sở dữ liệu | Đường dẫn chứa `' OR '1'='1`, `UNION SELECT` |
| Dò mật khẩu | Thử đăng nhập trang quản trị hàng chục lần | Nhiều POST vào trang đăng nhập, nhiều lỗi 401/403 |
| DDoS phá cache | Vài chục IP cùng mở bài viết hiếm để né bộ nhớ đệm, dồn tải vào cơ sở dữ liệu | Cache MISS cao, máy chủ trả 5xx, tốc độ request cao |

---

## Phần A. Khởi động hệ thống (làm trước giờ bảo vệ ~15 phút)

1. Mở **Docker Desktop**, chờ "Engine running".
2. VS Code mở thư mục `C:\BigData-LogAnomalyDetection`, mở terminal (Ctrl + \`), gõ:
   ```powershell
   docker compose up -d
   docker compose ps
   ```
   Đạt khi 6 container `Up` (namenode, datanode, elasticsearch có chữ `healthy`). Vừa bật thì chờ khoảng 1 phút.
3. Trong **cùng terminal**, gõ (chỉ một terminal chạy lệnh này, không mở cái thứ hai):
   ```powershell
   python -m console.server
   ```
   Đạt khi hiện `Trung tam giam sat: http://127.0.0.1:8765`. Để nguyên, không đóng.
4. Mở terminal thứ hai, gõ:
   ```powershell
   start http://127.0.0.1:8765
   start "http://localhost:9870/explorer.html#/lake"
   start http://localhost:8080
   ```
   Xếp tab theo thứ tự: **tab 1** trang giám sát, **tab 2** HDFS, **tab 3** Spark.
5. Bấm thử một vòng trên trang giám sát:

| Bấm | Đạt khi |
|---|---|
| **Tổng quan** | 5 thẻ Cụm Spark, Tác vụ Spark, HDFS, Elasticsearch, Kibana đều xanh |
| Thẻ **Tác vụ Spark** | Không có job nào đang chạy |
| **Kibana** → **Log & lỗi** | Dashboard hiện số, không có popup |
| **Cảnh báo** → **Lô mô phỏng**, **NASA** | Có danh sách cảnh báo |
| Tab 2 (HDFS) | Thấy `raw`, `bronze`, `silver`, `gold` |

6. Quay về **Tổng quan**, bấm **Ctrl + +** cho chữ to, cuộn lên đầu trang.
7. Mở file slide, để ở **chế độ trình chiếu từ slide 1** (F5). Mở sẵn video dự phòng `doc/demo-live.webm` (tạm dừng ở đầu).

> **Không bật bộ phát hiện lúc chuẩn bị.** Nó tự tắt sau đúng 10 phút; bật sớm thì tới lúc demo đã tắt.
> **Không bấm "Chạy kiểm tra"** ở mục Kiểm tra: mất 4 đến 5 phút và chiếm hết CPU.

---

## Phần B. Lịch trình tổng

| Giờ | Phần | Ai | Màn hình |
|---|---|---|---|
| 0:00 | Slide 1–8: bìa, nội dung, bài toán, dữ liệu, kiến trúc, lưu trữ | Như | Slide |
| 5:45 | Slide 9–12: làm sạch, đặc trưng, mô hình, kết quả | Định | Slide |
| 10:30 | Slide 13–14: thống kê lỗi, Kibana, thời gian thực | Như | Slide |
| **13:00** | **Demo bước 1–2: bật bộ phát hiện ngay** | Như | Trang giám sát |
| 13:30 | Demo bước 3–6: phần lô (Spark, HDFS, Kibana, cảnh báo) | Như, Định | Trình duyệt |
| 17:00 | Demo bước 7–11: thời gian thực | Như | Trang giám sát |
| 20:30 | Kết luận và cảm ơn, slide 15–16 | Như, Định | Slide |

Tổng khoảng 23 phút. Bộ phát hiện bật ở 13:00 thì tự tắt ở 23:00. Phần thời gian thực xong lúc 20:30, còn dư 2,5 phút.

---

## Phần C. Trình bày slide (0:00 đến 13:00)

Mỗi slide ghi: **Trên slide** (nội dung cần có, để làm slide) và **Nói** (đọc to).
Slide nên ít chữ, có hình; lời giải thích nằm ở phần Nói.

### Slide 1. Bìa (0:00, Như)
- Trên slide: tên đề tài "Phân tích nhật ký truy cập web để phát hiện bất thường", tên hai thành viên, tên thầy, ngày.
- Nói:
  > *"Em chào thầy. Nhóm em gồm Như và Định, đề tài là phân tích log truy cập web để phát hiện bất thường.*
  > *Ở buổi trước nhóm đã trình bày lý thuyết Apache Spark, nên hôm nay em không nói lại Spark.*
  > *Em sẽ trình bày bài toán, kiến trúc và lý thuyết của các công nghệ còn lại, sau đó demo hệ thống chạy thật."*

### Slide 2. Nội dung báo cáo (0:20, Như)
- Trên slide: 8 phần đánh số 01 đến 08, mỗi phần ghi người trình bày.
  01 Bài toán và dữ liệu, 02 Kiến trúc hệ thống, 03 Lưu trữ trên HDFS (Như); 04 Làm sạch và trích đặc trưng,
  05 Mô hình và kết quả đánh giá (Định); 06 Thống kê lỗi và dashboard, 07 Thời gian thực và demo (Như); 08 Kết luận (Như và Định).
- Nói:
  > *"Bài báo cáo của nhóm em gồm tám phần. Em, Như, trình bày bài toán, dữ liệu, kiến trúc và lưu trữ.*
  > *Bạn Định trình bày phần làm sạch, trích đặc trưng, mô hình và kết quả đánh giá.*
  > *Sau đó em trình bày thống kê lỗi, dashboard, phát hiện thời gian thực và demo. Cuối cùng cả nhóm tổng kết."*

### Slide 3. 1.1 Bài toán (0:40, Như)
- Trên slide: một dòng log NASA thật, mỗi trường có mũi tên chú thích (IP, thời điểm, đường dẫn, mã trạng thái, số byte).
  `199.72.81.55 - - [01/Jul/1995:00:00:01 -0400] "GET /history/apollo/ HTTP/1.0" 200 6245`
  Câu bài toán: "Từ hàng triệu dòng log, tìm IP có hành vi lệch khỏi số đông, đưa lên dashboard và bắn cảnh báo."
- Nói:
  > *"Mỗi lần có người mở một trang web, máy chủ ghi lại một dòng log như thế này. Đây là dòng đầu tiên trong log của NASA:*
  > *IP 199.72.81.55 xin trang lịch sử Apollo, mã 200 là thành công, nhận về 6.245 byte.*
  > *Mã 404 là không tìm thấy, mã 5xx là máy chủ lỗi."*
  >
  > *"Kẻ tấn công cũng chỉ là một người gửi request, nên tấn công nào cũng để lại dấu vết trong log.*
  > *Nhưng log có hàng triệu dòng, người quản trị không thể đọc bằng mắt.*
  > *Bài toán của nhóm là cho máy tự tìm những IP hành xử khác thường, đưa lên dashboard và báo động."*

### Slide 4. 1.2 Bốn kiểu tấn công (1:30, Như)
- Trên slide: bảng 4 dòng như bảng "Bốn kiểu tấn công" ở Phần 0 (tên, hiểu đơn giản, dấu vết trong log).
- Nói:
  > *"Nhóm tập trung vào 4 kiểu tấn công web phổ biến. Dò quét: một IP thử hàng loạt đường dẫn nhạy cảm,*
  > *nên ra rất nhiều lỗi 404. Chèn SQL: nhét câu lệnh SQL vào ô tìm kiếm. Dò mật khẩu: đăng nhập sai liên tục.*
  > *DDoS phá cache: vài chục IP cùng mở những bài viết hiếm. Bài hiếm không có trong bộ nhớ đệm nên mọi request*
  > *đều phải xuống cơ sở dữ liệu, làm máy chủ quá tải và trả lỗi 5xx."*

### Slide 5. 1.3 Hai nguồn dữ liệu (2:15, Như)
- Trên slide: bảng so sánh hai cột.

| | Log NASA | Log mô phỏng |
|---|---|---|
| Nguồn | Máy chủ web thật của NASA, 7/1995, bộ dữ liệu công khai | Bộ sinh log nhóm tự viết, giả làm trang báo điện tử |
| Số dòng | 1.891.715 | 1.065.283 (2,72% là tấn công) |
| Nhãn tấn công | Không có | Có cho từng dòng |
| Dùng để | Chứng minh chạy được trên log thật | Đo độ chính xác, demo thời gian thực |

- Nói:
  > *"Nhóm dùng hai nguồn dữ liệu. Nguồn thứ nhất là log thật của máy chủ web NASA tháng 7 năm 1995,*
  > *bộ dữ liệu công khai, gần 1,9 triệu dòng. Log thật nhưng không có nhãn, tức không ai đánh dấu dòng nào là tấn công,*
  > *nên không đo được mô hình đúng hay sai."*
  >
  > *"Vì vậy nhóm tự viết bộ sinh log mô phỏng một trang báo điện tử, có người đọc bình thường và chèn 4 kiểu tấn công.*
  > *Bộ này có 1.065.283 dòng, mỗi dòng có nhãn, nên nhóm tính được mô hình bắt đúng bao nhiêu.*
  > *Mô hình không được nhìn nhãn, nhãn chỉ dùng để chấm điểm."*

### Slide 6. 2.1 Theo lô và thời gian thực (3:00, Như)
- Trên slide: hai khung cạnh nhau.
  Trái "Theo lô": dữ liệu có sẵn → xử lý một lần → NASA và bộ mô phỏng chính.
  Phải "Thời gian thực": bộ phát log giả lập → Spark Streaming 10 giây một lô → cảnh báo tự động.
- Nói:
  > *"Hệ thống chạy theo hai cách. Cách thứ nhất là theo lô: dữ liệu có sẵn được xử lý một lần từ đầu đến cuối.*
  > *Log NASA là file cũ nên chỉ xử lý theo lô."*
  >
  > *"Cách thứ hai là thời gian thực. Nhóm không có máy chủ web thật đang bị tấn công, nên viết một bộ phát log*
  > *ghi log liên tục vào một thư mục, giống máy chủ đang hoạt động. Spark Streaming cứ 10 giây đọc phần log mới,*
  > *tự chấm điểm và tự bắn cảnh báo, không cần ai can thiệp. Muốn nối với máy chủ thật thì chỉ cần thay thư mục*
  > *bằng một hàng đợi như Kafka. Phần demo em sẽ cho chạy một cuộc tấn công giả để thầy xem."*

### Slide 7. 2.2 Kiến trúc tổng thể (3:45, Như)
- Trên slide: hình kiến trúc `doc/images/kien_truc_2026-12-05.png` (có sẵn trong báo cáo).
  Bên cạnh: "Chạy trên 1 laptop bằng Docker: 6 container, Spark 1 worker 2 lõi 2 GB."
- Nói:
  > *"Đây là kiến trúc tổng thể. Log được lưu trên HDFS. Spark đọc từ HDFS để làm sạch và tính đặc trưng hành vi*
  > *của từng IP. Thuật toán phân cụm KMeans chấm điểm mức bất thường. Kết quả được đẩy sang Elasticsearch*
  > *để tìm kiếm nhanh, Kibana vẽ dashboard và chạy luật cảnh báo. Nhánh thời gian thực dùng chung hàm đặc trưng*
  > *và chung mô hình với nhánh lô."*
  >
  > *"Năm khối này đúng với năm yêu cầu của đề bài. Toàn bộ chạy trên laptop của em bằng Docker, gồm 6 container:*
  > *Spark master và worker, NameNode và DataNode của HDFS, Elasticsearch và Kibana."*

### Slide 8. 3 Lưu trữ: HDFS, bốn tầng dữ liệu, Parquet (4:45, Như)
- Trên slide: sơ đồ NameNode và DataNode; bốn ô raw → bronze → silver → gold; một dòng số đo Parquet.
- Nói:
  > *"Về lưu trữ, nhóm dùng HDFS, hệ thống file phân tán của Hadoop, dành cho file lớn ghi một lần đọc nhiều lần.*
  > *NameNode giữ danh mục file, DataNode lưu dữ liệu thật. File được chia thành các block, mỗi block có thể*
  > *nhân bản sang nhiều máy để hỏng một máy không mất dữ liệu. Trên laptop nhóm chỉ có một DataNode,*
  > *hệ số nhân bản là 1, kiểm tra bằng fsck cho kết quả HEALTHY."*
  >
  > *"Dữ liệu chia bốn tầng, mỗi tầng sạch hơn tầng trước. Raw và bronze giữ log gốc để chạy lại được khi code sai.*
  > *Silver là log đã làm sạch. Gold là đặc trưng, điểm bất thường, cảnh báo và thống kê."*
  >
  > *"Silver lưu dạng Parquet, lưu theo cột và có nén, nên Spark chỉ đọc cột cần dùng. Dữ liệu còn chia thư mục*
  > *theo ngày và giờ. Đo trên cùng truy vấn: Parquet nhanh hơn JSONL 5,10 lần, nhỏ hơn 6,85 lần.*
  > *Cả pipeline theo lô đọc và ghi thẳng trên HDFS, 9 bước hết khoảng 440 giây.*
  > *Tiếp theo bạn Định trình bày phần làm sạch và mô hình."*

### Slide 9. 4.1 Làm sạch dữ liệu có kiểm chứng (5:45, Định)
- Trên slide: các bước kiểm tra (thiếu trường, sai định dạng thời gian, giá trị lạ, ngoài miền, nhãn mâu thuẫn, trùng);
  NASA: 1.891.715 → 1.891.709, 6 dòng vào `_rejected`; tập bẩn có đáp án: 8.121 dòng, 179 loại, 29 trùng, 29 chuẩn hóa, 7.913 vào silver, khớp 13/13.
- Nói:
  > *"Làm sạch nghĩa là kiểm tra từng dòng: thiếu trường, sai định dạng thời gian, giá trị lạ, mã trạng thái ngoài khoảng,*
  > *nhãn mâu thuẫn, dòng trùng. Dòng lỗi không bị xóa mà ghi vào khu cách ly `_rejected` kèm lý do, để còn truy vết.*
  > *Log NASA có 1.891.715 dòng, 6 dòng hỏng bị tách ra, 1.891.709 dòng vào silver."*
  >
  > *"Bộ mô phỏng chính sạch hoàn toàn nên chưa chứng minh được bước làm sạch chạy đúng. Em làm thêm một bộ log bẩn*
  > *có đáp án: cố ý chèn lỗi và ghi lại đã chèn bao nhiêu dòng mỗi loại. Spark loại đúng 179 dòng, bỏ 29 bản trùng,*
  > *chuẩn hóa 29 dòng, so với đáp án khớp 13 trên 13 phép so."*

### Slide 10. 4.2 Đặc trưng theo cửa sổ 5 phút (6:45, Định)
- Trên slide: hình minh họa log của một IP được gom vào khung 5 phút; danh sách 11 đặc trưng;
  238.295 cửa sổ mô phỏng, 358.687 cửa sổ NASA.
- Nói:
  > *"Một request riêng lẻ không nói lên điều gì, phải nhìn cả chuỗi hành vi của một IP. Nên Spark gom log theo từng IP*
  > *trong từng khung 5 phút, gọi là một cửa sổ, rồi tính 11 đặc trưng: số request, tốc độ request mỗi giây,*
  > *số đường dẫn khác nhau, tỷ lệ lỗi 4xx, 5xx, 404, tỷ lệ POST, tỷ lệ đường dẫn chứa mẫu tấn công,*
  > *tỷ lệ tài nguyên tĩnh và dung lượng trả về."*
  >
  > *"Ví dụ một IP gửi 40 request trong 5 phút mà phần lớn bị 404 là dấu hiệu dò quét.*
  > *Kết quả có 238.295 cửa sổ của log mô phỏng và 358.687 cửa sổ của NASA.*
  > *Hàm tính đặc trưng dùng chung cho cả nhánh lô và nhánh thời gian thực."*

### Slide 11. 5.1 KMeans và CBLOF (7:45, Định)
- Trên slide: hình các điểm chia thành một cụm lớn và một cụm nhỏ, mũi tên khoảng cách tới tâm cụm lớn, đường ngưỡng θ = 7,49.
- Nói:
  > *"Để tìm cửa sổ bất thường, nhóm dùng phân cụm KMeans. KMeans chia các điểm thành k nhóm, mỗi điểm thuộc nhóm*
  > *có tâm gần nó nhất. Số nhóm chọn bằng hệ số silhouette, kết quả k bằng 2: một cụm lớn là hành vi phổ biến,*
  > *một cụm nhỏ. Đây là học không giám sát, mô hình không cần biết trước đâu là tấn công."*
  >
  > *"Cách chấm điểm gọi là CBLOF: điểm bất thường là khoảng cách từ cửa sổ tới tâm cụm lớn, càng xa càng đáng ngờ.*
  > *Ngưỡng là phân vị 99 của điểm trên tập huấn luyện, bằng 7,49, vượt ngưỡng thì cảnh báo.*
  > *Cách đặt ngưỡng này không cần nhãn, nên áp được cho log thật."*
  >
  > *"Vì sao đo tới cụm lớn? Vì các cửa sổ tấn công giống nhau tự gom thành cụm nhỏ. Đo tới tâm của chính cụm nhỏ đó*
  > *thì chúng trông lại bình thường. Đổi sang đo tới cụm lớn, F1 tăng từ 0,216 lên 0,836."*

### Slide 12. 5.2 Kết quả đánh giá (9:15, Định)
- Trên slide: Precision 0,720 · Recall 0,998 · F1 0,836 · PR-AUC 0,998; ma trận nhầm lẫn 567 TP, 221 FP, 1 FN;
  so sánh với luật cố định F1 0,538; cảnh báo theo lô: mô phỏng 2.069, NASA 2.423.
- Nói:
  > *"Trên tập test, mô hình bắt 567 trên 568 cửa sổ tấn công, recall 0,998. Precision 0,72, tức cứ 100 cảnh báo*
  > *thì khoảng 28 cái báo nhầm. F1 là 0,836. Luật cố định viết tay chỉ được F1 0,538 và chỉ bắt 33,7% cửa sổ DDoS,*
  > *vì DDoS dàn request ra nhiều IP nên từng IP không vượt ngưỡng cố định."*
  >
  > *"Chạy trên toàn bộ dữ liệu, mô hình cho 2.069 cảnh báo trên log mô phỏng và 2.423 cảnh báo trên NASA.*
  > *NASA không có nhãn nên cảnh báo NASA chỉ là đầu mối để điều tra. Em xin chuyển lại cho bạn Như."*

### Slide 13. 6 Thống kê lỗi, Elasticsearch và Kibana (10:30, Như)
- Trên slide: tỷ lệ lỗi NASA 0,58%, mô phỏng 9,55%; 9/662 giờ lỗi đột biến, cao nhất 24/07/1995 7 giờ UTC, 3,06%, z = 6,65;
  sơ đồ HDFS → Elasticsearch → Kibana; "luật cảnh báo chạy mỗi 30 giây".
- Nói:
  > *"Song song với mô hình, nhóm viết một job Spark SQL gồm 7 câu lệnh để thống kê lỗi. Tỷ lệ lỗi của NASA là 0,58%,*
  > *log mô phỏng là 9,55% vì có tấn công. Job tính tỷ lệ lỗi từng giờ rồi dùng z-score, tức đo một giờ lệch*
  > *bao nhiêu lần độ lệch chuẩn so với trung bình. Kết quả tìm ra 9 trên 662 giờ lỗi tăng đột biến,*
  > *cao nhất là 7 giờ UTC ngày 24/07/1995, z bằng 6,65. Kết quả được đối chiếu lại bằng DataFrame và RDD, khớp hoàn toàn."*
  >
  > *"HDFS hợp để Spark xử lý khối lớn nhưng không hợp để tìm kiếm nhanh hay vẽ biểu đồ. Nên Spark ghi kết quả*
  > *sang Elasticsearch. Elasticsearch lưu mỗi dòng thành một document và đánh chỉ mục từng trường, nên lọc và đếm*
  > *rất nhanh. Kibana vẽ dashboard trên Elasticsearch, và có một luật cảnh báo chạy mỗi 30 giây:*
  > *thấy cảnh báo mới thì kích hoạt và ghi lịch sử."*

### Slide 14. 7 Phát hiện thời gian thực (11:45, Như)
- Trên slide: sơ đồ bộ phát log → thư mục → Spark Structured Streaming (lô 10 giây, cửa sổ 5 phút trượt 1 phút,
  watermark 2 phút, checkpoint) → cùng mô hình → Elasticsearch → Kibana.
- Nói:
  > *"Nhánh thời gian thực dùng Spark Structured Streaming: xem luồng log như một bảng liên tục được thêm dòng.*
  > *Cứ 10 giây Spark lấy phần log mới thành một lô nhỏ, tính đặc trưng bằng đúng hàm của nhánh lô, chấm điểm bằng*
  > *đúng mô hình KMeans và ngưỡng ở trên, rồi ghi cảnh báo sang Elasticsearch."*
  >
  > *"Khác nhánh lô một chút: khung 5 phút được trượt mỗi 1 phút để cảnh báo cập nhật liên tục. Spark chờ log đến muộn*
  > *tối đa 2 phút, gọi là watermark. Spark lưu checkpoint, tức ghi lại đã đọc tới đâu, nên tắt rồi bật lại vẫn chạy tiếp,*
  > *và mỗi cảnh báo có mã cố định nên không bị ghi trùng. Bây giờ em xin chuyển sang demo."*

---

## Phần D. Demo (13:00 đến 20:30)

Thoát trình chiếu (Esc), chuyển sang trình duyệt (Alt + Tab), **tab 1** trang giám sát, đang ở **Tổng quan**.

**Bước 1. Hệ thống đang chạy (13:00)**
- Bấm: không bấm. Chỉ dải **PIPELINE** rồi cuộn xuống 5 thẻ xanh.
- Nói:
  > *"Đây là trang giám sát nhóm làm để demo. Dải trên cùng là kiến trúc ở slide 7. Năm thẻ xanh là năm dịch vụ*
  > *đang chạy thật trong Docker trên máy em: Spark, HDFS, Elasticsearch và Kibana."*

**Bước 2. Bật bộ phát hiện trước (13:20)**
- Bấm: **Mô phỏng** → **Bật bộ phát hiện**.
- Nhìn: ô **Spark Streaming** hiện "Đang khởi động", đếm `…s / ~35s`.
- Nói:
  > *"Em bật trước bộ phát hiện thời gian thực vì Spark cần khoảng nửa phút để khởi động.*
  > *Trong lúc chờ, em cho thầy xem phần chạy theo lô."*

> Từ lúc này **không chạy thêm job Spark nào**: bộ phát hiện dùng cả 2 lõi của worker.

**Bước 3. Cụm Spark (13:40)**
- Bấm: **tab 3** (Spark, `localhost:8080`).
- Nhìn: Workers 1, Cores 2; ở **Running Applications** có ứng dụng streaming vừa bật; bên dưới là **Completed Applications**.
- Nói:
  > *"Đây là Spark master. Cụm có một worker 2 lõi. Ứng dụng đang chạy là bộ phát hiện vừa bật,*
  > *bên dưới là các job theo lô nhóm đã chạy: làm sạch, tính đặc trưng, chấm điểm."*

**Bước 4. HDFS (14:10)**
- Bấm: **tab 2** (HDFS, `/lake`) → `silver` → `nasa_access` → một thư mục `dt=…` → một thư mục `hour=…`.
- Nhìn: 4 tầng `raw`, `bronze`, `silver`, `gold`; dữ liệu chia theo ngày, giờ; trong cùng là file `.parquet`.
- Nói:
  > *"Đây là HDFS với bốn tầng như slide 8. Trong silver, log NASA chia thư mục theo ngày và giờ,*
  > *trong cùng là file Parquet. Còn thư mục `_rejected` chứa các dòng lỗi bị tách ra."*

**Bước 5. Dashboard thống kê lỗi (15:00)**
- Bấm: **tab 1** → **Kibana** → tab **Log & lỗi**.
- Nhìn: tổng request, tỷ lệ lỗi, biểu đồ mã trạng thái, các đường dẫn 404 nhiều nhất.
- Nói:
  > *"Đây là dashboard Kibana trên log NASA: 1.891.709 request đã làm sạch, tỷ lệ lỗi 0,58%,*
  > *phân bố mã trạng thái theo thời gian và các đường dẫn bị 404 nhiều nhất. Đây là phần dashboard thống kê lỗi của đề bài."*

**Bước 6. Cảnh báo theo lô (15:45, Định nói)**
- Bấm: **Cảnh báo** → tab **NASA**, rồi tab **Lô mô phỏng** → bấm nhãn DDoS.
- Nhìn: mỗi cảnh báo có IP, câu giải thích tiếng Việt, thanh điểm so với ngưỡng; tab Lô mô phỏng lọc được theo nhãn.
- Định nói:
  > *"Đây là các cảnh báo theo lô. Mỗi cảnh báo ghi IP, khung 5 phút, điểm so với ngưỡng 7,49,*
  > *và đặc trưng lệch nhiều nhất được dịch thành câu tiếng Việt. Ở log mô phỏng có thể lọc theo nhãn thật,*
  > *ví dụ DDoS, để đối chiếu. Mô hình không biết đây là DDoS, nó chỉ biết cửa sổ lệch ở đặc trưng nào."*

**Bước 7. Bộ phát hiện sẵn sàng, chạy tấn công (17:00)**
- Bấm: **Mô phỏng**. Ô **Spark Streaming** phải hiện **"Sẵn sàng"** · 2 CPU · còn mm:ss.
  Chọn **DDoS phá cache** → **Chạy kịch bản**.
- Nhìn: ô kết quả "Kịch bản: …", thanh tiến độ 90 giây, số **dòng log đã phát** tăng dần.
- Nói:
  > *"Bộ phát hiện đã sẵn sàng. Em chạy kịch bản DDoS phá cache dài 90 giây: 20 giây đầu chỉ có người đọc bình thường,*
  > *sau đó vài chục IP cùng mở bài viết hiếm. Nút này chỉ bật bộ phát log giả lập, còn phát hiện là Spark tự làm."*

**Bước 8. Chờ tấn công bắt đầu (17:30)**
- Bấm: không bấm, chỉ vào thanh tiến độ. Từ giây 20 thấy số **IP tấn công**, **request tấn công**.
- Nói:
  > *"Tấn công bắt đầu. Spark đang đọc log mới mỗi 10 giây, tính đặc trưng và chấm điểm."*

**Bước 9. Cảnh báo mới (17:50)**
- Bấm: **Cảnh báo** → tab **Thời gian thực**.
- Nhìn: cảnh báo mới ở đầu danh sách.
- Nói:
  > *"Cảnh báo đã xuất hiện, khoảng 15 giây sau khi tấn công bắt đầu, có IP, khung thời gian,*
  > *điểm vượt ngưỡng và lý do, ví dụ tốc độ request cao bất thường, tỷ lệ lỗi máy chủ cao."*

> Số trên tên tab "Thời gian thực" gồm cả cảnh báo của các lần chạy trước. **Không đọc số đó**, đọc số ở bước 10.

**Bước 10. Đọc kết quả (18:30)**
- Bấm: **Mô phỏng**, cuộn xuống ô kết quả.
- Nhìn: **IP tấn công bị cảnh báo x/y**, **độ trễ phát hiện … giây**, **cửa sổ 5 phút bị cảnh báo**.
- Nói (đọc **đúng số đang hiện**):
  > *"Hệ thống cảnh báo [x] trên [y] IP tấn công, độ trễ [số] giây. Số cửa sổ lớn hơn số IP*
  > *vì cửa sổ trượt mỗi phút, một IP nằm trong nhiều cửa sổ."*

**Bước 11. Kibana và luật cảnh báo, rồi dừng (19:15)**
- Bấm: **Kibana** → tab **Bất thường · 30 phút**.
- Nhìn: số cửa sổ bất thường, số IP bị cảnh báo, số lần **luật cảnh báo kích hoạt**.
- Nói:
  > *"Cùng kết quả trên Kibana, dashboard cho người trực, tự làm mới 10 giây. Ô này là số lần luật cảnh báo kích hoạt.*
  > *Đây là phần cảnh báo sự kiện bất thường của đề bài."*
- Nếu "luật kích hoạt" còn 0: chờ 30 giây, nói
  > *"Luật chạy mỗi 30 giây, đang chờ lượt tiếp theo."*
- Bấm: **Mô phỏng** → **Dừng**.
- Nói:
  > *"Em dừng bộ phát hiện để trả CPU cho cụm. Phần demo của nhóm đến đây là hết."*

---

## Phần E. Kết luận (20:30 đến 23:00)

Alt + Tab về PowerPoint, chiếu **slide 15**.

### Slide 15. 8 Kết luận (Như, rồi Định)
- Trên slide: bảng 5 yêu cầu đề bài ↔ thành phần đáp ứng; 3 hạn chế; 3 hướng phát triển.
- Như nói:
  > *"Tóm lại hệ thống đủ năm phần đề bài. Một, dữ liệu là log máy chủ web: log thật của NASA và log mô phỏng có nhãn.*
  > *Hai, lưu trên HDFS theo các tầng bronze, silver, gold, và trên Elasticsearch. Ba, Spark làm sạch,*
  > *trích đặc trưng và thống kê lỗi bằng Spark SQL. Bốn, KMeans kết hợp CBLOF phát hiện bất thường,*
  > *chạy được cả theo lô và thời gian thực. Năm, dashboard và luật cảnh báo trên Kibana."*
- Định nói:
  > *"Hệ thống còn hạn chế. Log mô phỏng do nhóm tự viết nên tấn công khá rõ, kết quả thực tế có thể thấp hơn.*
  > *Precision mới 0,72. Chạy thử traffic bình thường trên streaming còn báo nhầm 5 cửa sổ trong 3 phút,*
  > *vì ngưỡng chọn cho cửa sổ cố định chưa chỉnh cho cửa sổ trượt. Hệ thống mới chạy trên một máy.*
  > *Hướng tiếp theo là thử trên log thật có nhãn, chỉnh ngưỡng riêng cho streaming, và dùng Kafka để nhận log*
  > *từ máy chủ thật."*

### Slide 16. Cảm ơn (Như)
- Trên slide: "CẢM ƠN THẦY ĐÃ LẮNG NGHE", câu mời thầy đặt câu hỏi, tên hai thành viên. Để nguyên slide này trong lúc trả lời câu hỏi.
- Nói:
  > *"Nhóm em xin cảm ơn thầy đã lắng nghe. Nhóm em xin lắng nghe câu hỏi và góp ý của thầy."*

---

## Phần F. Dự phòng khi lỗi

| Tình huống | Làm gì | Nói |
|---|---|---|
| Thẻ ở **Tổng quan** đỏ | Docker Desktop → Restart project, chờ 1 phút, F5 | *"Dịch vụ đang khởi động lại, em xin một phút."* |
| **Bật bộ phát hiện** báo lỗi ngay | Có **hai** terminal chạy `console.server` không? Tắt bớt (Ctrl + C), giữ một, F5 | |
| "Đang khởi động" quá 1 phút | Xem thẻ **Tác vụ Spark**: có job khác giữ lõi thì chờ hoặc tắt. Quá 2 phút → chiếu video | |
| Thầy hỏi lâu ở phần lô, bộ phát hiện sắp hết 10 phút | Nhìn "còn mm:ss" ở **Mô phỏng**. Nếu đã tự tắt, bấm **Bật bộ phát hiện** lại, chờ 30 giây | *"Em bật lại bộ phát hiện, Spark cần nửa phút để khởi động."* |
| Chạy kịch bản 40 giây chưa có cảnh báo | Chờ hết 90 giây. Vẫn không có → chiếu video | |
| Máy chậm, trang treo | Mở `doc/demo-live.webm` | *"Đây là bản ghi màn hình từ cùng hệ thống, nhóm chiếu để tiết kiệm thời gian."* |
| Kibana nhúng không hiện | Bấm **Mở trong Kibana** | |
| Tab HDFS không mở được | Bỏ qua, quay về slide 8 | |

Video `demo-live.webm` ghi lúc streaming còn dùng luật cố định. Nếu phải chiếu, nói:
*"Bản ghi lúc hệ thống còn dùng luật cố định, pipeline giống hệt."*

Không chạy kịch bản **Bình thường** trên lớp (đã biết có báo nhầm). Chỉ nói khi thầy hỏi.

---

## Phần G. Sau buổi bảo vệ

1. Chắc chắn đã bấm **Dừng** ở **Mô phỏng**.
2. Tab Spark (8080): **Running Applications** phải là 0. Nếu còn app treo:
   ```powershell
   docker compose exec -T spark-master pkill -f stream/console/checkpoint
   ```
3. Tắt server giám sát: bấm vào terminal chạy `console.server`, nhấn **Ctrl + C**.
4. (Tùy chọn) `docker compose stop`.

---

## Phần H. Câu hỏi thầy có thể hỏi về toàn cảnh

Các câu về kỹ thuật (HDFS, Parquet, precision, watermark…) xem mục 4 của `doc/kich-ban-demo-bao-ve-do-an.md`.

| Câu hỏi | Trả lời ngắn |
|---|---|
| Dữ liệu này có phải thời gian thực thật không? | *Không phải máy chủ thật. Log NASA là file năm 1995, xử lý theo lô. Phần thời gian thực dùng bộ phát log giả lập ghi liên tục vào thư mục; Spark Streaming đọc 10 giây một lần. Muốn nối máy chủ thật thì thay thư mục bằng Kafka, phần xử lý giữ nguyên.* |
| Vì sao dùng log từ năm 1995? | *Đây là bộ log máy chủ web thật, công khai, đủ lớn (gần 1,9 triệu dòng), hay được dùng trong nghiên cứu. Log của hệ thống đang chạy thường là dữ liệu nội bộ, không công bố.* |
| Vì sao phải tự sinh log? | *Log thật không có nhãn tấn công nên không đo được mô hình đúng sai. Log tự sinh biết chính xác dòng nào là tấn công, nên tính được precision, recall.* |
| Hệ thống tự phát hiện hay người bấm? | *Tự động. Người demo chỉ bấm để phát log tấn công giả. Spark tự chấm điểm và ghi cảnh báo, Kibana tự chạy luật mỗi 30 giây.* |
| Mô hình huấn luyện lúc nào? | *Huấn luyện một lần trên dữ liệu lô bằng Spark MLlib, lưu lại. Nhánh lô và nhánh thời gian thực đều nạp đúng mô hình đã lưu đó, không học lại khi demo.* |
| Trang giám sát này là gì? | *Trang web nhỏ nhóm viết bằng Python để bấm demo cho dễ. Nó chỉ đọc dữ liệu từ Elasticsearch, Spark, HDFS và bật bộ phát log; phần xử lý thật nằm ở Spark.* |

---

## Phụ lục: số liệu được phép nói

| Nội dung | Số |
|---|---|
| Log NASA | 1.891.715 dòng đọc, 1.891.709 vào silver, 6 dòng loại |
| Log mô phỏng | 1.065.283 dòng có nhãn, 2,72% là request tấn công; 0 dòng loại |
| Làm sạch có đáp án | 8.121 dòng đọc, 179 loại, 29 trùng, 29 chuẩn hóa, 7.913 vào silver; khớp 13/13 |
| Pipeline HDFS | 9 bước, 440,0 giây; fsck HEALTHY, 1 DataNode, replication 1 |
| Cửa sổ đặc trưng | mô phỏng 238.295, NASA 358.687 |
| Thống kê lỗi | NASA 0,58%, mô phỏng 9,55%; 9/662 giờ đột biến, cao nhất 24/07/1995 7 giờ UTC, 3,06%, z = 6,65 |
| Đối chứng Spark SQL | DataFrame 687 dòng, 0 khác; RDD 7 mã trạng thái khớp |
| Hiệu năng | Parquet nhanh hơn 5,10 lần, nhỏ hơn 6,85 lần; lọc partition nhanh hơn 1,37 lần |
| Mô hình | KMeans k = 2, ngưỡng θ = 7,4929 |
| Chất lượng | Precision 0,720 · Recall 0,998 · F1 0,836 · PR-AUC 0,998; bắt 567/568, báo nhầm 221/788 |
| So với luật cố định | F1 0,538, bắt 33,7% cửa sổ DDoS |
| CBLOF so với tâm cụm riêng | F1 0,216 → 0,836 |
| Cảnh báo theo lô | mô phỏng 2.069, NASA 2.423 |
| Độ trễ thời gian thực | "khoảng 15 giây" |
| Streaming traffic thường | 5 cửa sổ báo nhầm / 180 giây, Không đạt |

Không nói: 2.469, 2.487, 61.643, lần chạy 18/11, worker 4 lõi.
