# Kịch bản demo bảo vệ đồ án (8 phút)

Demo toàn bộ trên trang **Trung tâm giám sát** (http://127.0.0.1:8765), một máy nối máy chiếu.
Không gõ lệnh Spark trong lúc trình bày. Như dẫn mở đầu và phần thời gian thực, Định trình bày dữ liệu và mô hình.
Slide thuyết trình: `doc/Slide_Nhom.pptx` (21 slide, dựng bằng `node scripts/build_slide_nhom.cjs`).

## 0. Số liệu dùng khi nói

Chỉ nói những số dưới đây. Số đo trực tiếp trên lớp thì **đọc đúng số đang hiện**, không đọc số cũ.
Mọi số khớp báo cáo `BaoCao_Nhom.docx`; cột Nguồn là mã dòng trong
`plans/261205-1552-hoan-thien-theo-de-bai/so-lieu-bao-cao.md`.

| Nội dung | Số | Nguồn |
|---|---|---|
| Log NASA (7/1995) | 1.891.715 dòng đọc, 1.891.709 dòng vào silver, 6 dòng bị loại vào `_rejected` | A1, A2, A3 |
| Log mô phỏng | 1.065.283 dòng có nhãn, 2,72% là request tấn công; 0 dòng loại, 0 trùng | B2, B8, B3 |
| Kiểm chứng làm sạch (tập bẩn có đáp án) | 8.121 dòng đọc, 179 dòng loại, 29 bản trùng bỏ, 29 dòng chuẩn hóa, 7.913 vào silver; khớp 13/13, PASS | B10, B17–B20, B22 |
| Pipeline trên HDFS | 9 bước batch hết 440,0 giây; fsck HEALTHY, 1 DataNode, replication 1 | C8, C14, C17 |
| Cửa sổ đặc trưng | mô phỏng 238.295, NASA 358.687 | D1, D2 |
| Thống kê lỗi Spark SQL | tỷ lệ lỗi NASA 0,58%, mô phỏng 9,55%; NASA 9/662 giờ lỗi đột biến, cao nhất 24/07/1995 7 giờ UTC, 3,06%, z = 6,65 | G2, G4, G6, G7 |
| Đối chứng Spark SQL | DataFrame 687 dòng, 0 khác; RDD 7 mã trạng thái khớp | G13, G14 |
| Hiệu năng (minh họa) | Parquet nhanh hơn JSONL 5,10 lần, nhỏ hơn 6,85 lần; lọc partition nhanh hơn 1,37 lần | H4, H6, H7 |
| Mô hình | KMeans k = 2, ngưỡng θ = 7,4929 (p99 tập train) | E2, E4 |
| Chất lượng (tập test mô phỏng) | Precision 0,720 · Recall 0,998 · F1 0,836 · PR-AUC 0,998 | E10, E12 |
| Ma trận nhầm lẫn | 567 TP, 221 FP, 1 FN → bắt 567/568, báo nhầm 221/788 | E8 |
| So với luật cố định | F1 0,538, chỉ bắt 33,7% cửa sổ DDoS | E15, E16 |
| CBLOF so với tâm cụm riêng | F1 0,216 → 0,836 | E17, E10 |
| Cảnh báo theo lô | mô phỏng 2.069, NASA 2.423 (lần chạy 05/12/2026) | E24, F3 |
| Streaming DDoS (model, 05/12) | cảnh báo đầu sau 14,4 giây; 21/21 IP tấn công bị cảnh báo; 105 cửa sổ, sau restart vẫn 105; 0 báo nhầm | I2, I4, I5 |
| Streaming dò quét (model, 05/12) | 16,4 giây; 1/1 IP; 5 cửa sổ | I6, I8 |
| Streaming traffic bình thường (model, 05/12) | **5 cửa sổ báo nhầm / 180 giây**, mức cho phép 2 → **Không đạt** | I9, I10 |

Khi nói độ trễ, dùng **"khoảng 15 giây"** (14,4 giây với DDoS, 16,4 giây với dò quét).

Không nói các số đã bỏ: 2.469 hoặc 2.487 cảnh báo NASA, 61.643 document,
lần chạy thử 18/11, worker 4 lõi.

## 1. Chuẩn bị trước giờ bảo vệ (làm trước ~15 phút)

| # | Việc | Kiểm tra đạt khi |
|---|---|---|
| 1 | Mở Docker Desktop, bấm Start project. Chờ ~1 phút | Các container đều chạy |
| 2 | VS Code, mở **một** terminal (Ctrl + \`), gõ `python -m console.server` | Terminal không báo lỗi. **Không** mở terminal thứ hai chạy lệnh này |
| 3 | Mở http://127.0.0.1:8765, bấm thử từng mục trên thanh điều hướng | Phần **Hạ tầng**: 5 thẻ (Cụm Spark, Tác vụ Spark, HDFS, Elasticsearch, Kibana) đều xanh |
| 4 | Phần **Kibana**, bấm tab "Log & lỗi" | Dashboard hiện số, không có popup |
| 5 | Phần **Cảnh báo**, bấm lần lượt tab Thời gian thực / Lô mô phỏng / NASA | Tab Lô mô phỏng và NASA có danh sách cảnh báo |
| 6 | Thẻ **Tác vụ Spark** không có job nào đang chạy | Worker có 2 lõi; bộ phát hiện cần cả 2 lõi |
| 7 | Mở sẵn tab http://localhost:9870/explorer.html#/lake | Thấy các thư mục `raw`, `bronze`, `silver`, `gold` |
| 8 | Mở sẵn `doc/Slide_Nhom.pptx` và file `doc/demo-live.webm` (trình phát video, tạm dừng ở đầu) | Phát được |
| 9 | Phóng to trình duyệt (Ctrl + +) cho lớp đọc rõ, để trang ở phần đầu | |

**Không** bấm "Chạy kiểm tra" ở phần Kiểm tra khi đang trình bày: mỗi lượt mất 4–5 phút và chiếm hết lõi CPU.
Kết quả ba bài kiểm thử bằng mô hình đã có trong `data/reports/realtime_model_{ddos,scan,none}.json`.

Nên tập trước ít nhất 1 lượt đầy đủ với kịch bản DDoS (mục 2 dưới đây), bấm giờ.

Mốc đối chiếu khi tập (tổng duyệt 06/12/2026, chỉ để biết kết quả bình thường trông thế nào, **không** đọc số này
trên lớp): bộ phát hiện "Sẵn sàng" sau 27 giây; kịch bản DDoS 41/41 IP tấn công bị cảnh báo, độ trễ 15,8 giây,
205 cửa sổ; Kibana "Bất thường · 30 phút" hiện 205 cửa sổ, 41 IP, luật kích hoạt 1 lần.

## 2. Kịch bản từng bước

Tổng 8:00. Cột "Bấm" ghi đúng chữ trên trang.

### Phần Như: mở đầu và hạ tầng (0:00–1:30)

| Giờ | Bấm | Màn hình hiện | Nói |
|---|---|---|---|
| 0:00 | (không bấm) | Phần đầu trang, dải PIPELINE: HTTP log → HDFS → Spark · KMeans → Elasticsearch → Kibana | "Em chào thầy. Nhóm em làm hệ thống phát hiện tấn công từ log truy cập web. Dải này là đường đi của log: lưu trên HDFS, Spark làm sạch và tính đặc trưng, KMeans chấm điểm bất thường, rồi đẩy sang Elasticsearch và Kibana để xem và cảnh báo." |
| 0:30 | **Hạ tầng** | 5 thẻ xanh: Cụm Spark, Tác vụ Spark, HDFS, Elasticsearch, Kibana | "Các dịch vụ này chạy thật trong Docker trên máy em." |
| 0:40 | **Mô phỏng** → **Bật bộ phát hiện** | Ô Spark Streaming hiện "Đang khởi động … / ~35s" | "Em bật trước bộ phát hiện thời gian thực, Spark cần khoảng nửa phút để khởi động." |
| 0:50 | Chuyển sang tab HDFS đã mở sẵn (`localhost:9870` → `/lake`) | Thư mục `raw`, `bronze`, `silver`, `gold`; bấm vào `silver` thấy `nasa_access`, `demo_sim` | "Đây là HDFS. Toàn bộ pipeline batch đọc và ghi thẳng trên đây: raw là log NASA gốc, bronze là log mô phỏng gốc, silver là log đã làm sạch dạng Parquet chia theo ngày và giờ, gold là đặc trưng, điểm và cảnh báo. Chín bước batch chạy hết khoảng 440 giây, số dòng từng tầng khớp số liệu chính thức." |
| 1:20 | Quay lại trang giám sát | | "Trong lúc chờ bộ phát hiện, bạn Định trình bày dữ liệu và mô hình." |

Bật ở 0:40 để đến phút 4:30 đã "Sẵn sàng". Bộ phát hiện tự tắt sau 10 phút, đủ cho 8 phút demo.
Từ lúc này **không chạy thêm job Spark nào**.

### Phần Định: dữ liệu và mô hình (1:30–4:30)

| Giờ | Bấm | Màn hình hiện | Nói |
|---|---|---|---|
| 1:30 | **Kibana** → tab **Log & lỗi** | Dashboard tổng quan log NASA: số request, tỷ lệ lỗi, mã trạng thái, đường dẫn 404 | "Đây là log thật của máy chủ web NASA tháng 7/1995, gần 1,9 triệu dòng. Spark làm sạch, 6 dòng lỗi được tách riêng chứ không xóa. Tỷ lệ lỗi khoảng 0,58%. Ngoài dashboard, job Spark SQL tính tỷ lệ lỗi theo giờ và tìm ra 9 giờ lỗi tăng đột biến." |
| 2:15 | **Cảnh báo** → tab **NASA** | Danh sách cảnh báo trên log NASA, mỗi cái có IP, câu giải thích tiếng Việt, thanh điểm so với ngưỡng | "Spark gom log theo từng IP trong khung 5 phút, tính 11 đặc trưng như số request, tỷ lệ 404. Có 2.423 cửa sổ vượt ngưỡng. NASA không có nhãn, nên đây chỉ là đầu mối để điều tra, chưa phải xác nhận tấn công." |
| 3:00 | Tab **Lô mô phỏng** → bấm một nhãn (vd DDoS) | Cảnh báo lọc theo nhãn mô phỏng | "Để đo được độ chính xác, nhóm tự sinh hơn 1 triệu dòng log có nhãn với 4 kiểu tấn công. Mô hình không nhìn nhãn; nhãn chỉ dùng để chấm điểm. Bước làm sạch cũng được kiểm chứng bằng một bộ log bẩn có đáp án: ingest bắt đúng cả 179 dòng lỗi, khớp 13 trên 13 phép so." |
| 3:30 | (chiếu slide 13 "So sánh có đối chứng" trong `Slide_Nhom.pptx`, hoặc chỉ nói) | Bảng so sánh phương pháp | "KMeans chia hành vi thành cụm lớn là bình thường và cụm nhỏ. Điểm bất thường là khoảng cách tới cụm lớn; vượt ngưỡng thì cảnh báo. Trên tập test, mô hình bắt 567/568 cửa sổ tấn công, F1 0,836, còn luật cố định chỉ được 0,538. Điểm yếu là precision 0,72: cứ 100 cảnh báo có khoảng 28 cái báo nhầm." |
| 4:15 | (trả máy cho Như) | | "Tiếp theo bạn Như cho chạy thử tấn công thời gian thực." |

### Phần Như: thời gian thực (4:30–7:00)

| Giờ | Bấm | Màn hình hiện | Nói |
|---|---|---|---|
| 4:30 | **Mô phỏng** | Ô Spark Streaming hiện **"Sẵn sàng"** · 2 CPU · còn mm:ss | "Bộ phát hiện đã sẵn sàng, đang dùng mô hình KMeans của Định, cùng ngưỡng với bản lô." |
| 4:35 | Chọn **DDoS phá cache** → **Chạy kịch bản** | Ô kết quả "Kịch bản: …", thanh tiến độ 90 giây, số "dòng log đã phát" tăng | "Kịch bản dài 90 giây: 20 giây đầu chỉ có người đọc báo bình thường, sau đó vài chục IP cùng mở bài viết hiếm để né cache, làm quá tải database. Đây là log giả lập, không tấn công trang thật." |
| 5:00 | (đợi, chỉ vào thanh tiến độ) | Từ giây 20 có "IP tấn công", "request tấn công" | "Tấn công bắt đầu. Spark đọc log mới theo từng đợt 10 giây, tính đặc trưng và chấm điểm ngay." |
| 5:15 | **Cảnh báo** → tab **Thời gian thực** | Cảnh báo mới hiện lên đầu danh sách, có câu giải thích và thanh điểm vượt ngưỡng | "Cảnh báo đã xuất hiện, khoảng 15 giây sau khi tấn công bắt đầu. Mỗi cảnh báo ghi IP, khung 5 phút, điểm so với ngưỡng và lý do bằng tiếng Việt, ví dụ tốc độ request cao bất thường." |
| 5:50 | **Mô phỏng** (cuộn xuống ô kết quả) | "IP tấn công bị cảnh báo x/y", "độ trễ phát hiện … giây", "cửa sổ 5 phút bị cảnh báo" | Đọc **đúng số đang hiện**: "Hệ thống cảnh báo x trên y IP tấn công, độ trễ … giây. Số cửa sổ lớn hơn số IP vì cửa sổ trượt mỗi phút, một IP nằm ở nhiều cửa sổ." |
| 6:20 | **Kibana** → tab **Bất thường · 30 phút** | Số cửa sổ bất thường, số IP bị cảnh báo, số lần luật cảnh báo kích hoạt; tự làm mới 10 giây | "Cùng kết quả trên Kibana. Luật cảnh báo chạy 30 giây một lần, thấy cảnh báo mới thì kích hoạt và ghi lịch sử. Đây là phần dashboard và cảnh báo của đề bài." |

Nếu số "Luật kích hoạt" còn 0: chờ thêm 30 giây (luật chạy theo chu kỳ), nói "luật chạy mỗi 30 giây, đang chờ lượt tiếp theo".

### Kết luận (7:00–8:00)

| Giờ | Ai | Bấm | Nói |
|---|---|---|---|
| 7:00 | Như | **Mô phỏng** → **Dừng**, rồi chiếu slide 19 "Đáp ứng đủ 5 yêu cầu" | "Em dừng bộ phát hiện để trả CPU cho cụm. Hệ thống đủ năm phần đề bài: log máy chủ web, lưu trên HDFS và Elasticsearch, Spark làm sạch, trích đặc trưng và thống kê lỗi bằng Spark SQL, KMeans phát hiện bất thường, dashboard và luật cảnh báo trên Kibana." |
| 7:30 | Định | (không bấm) | "Hạn chế: log mô phỏng do nhóm tự viết nên dễ tách, precision mới 0,72, và chạy thử traffic bình thường trên streaming còn báo nhầm 5 cửa sổ trong 3 phút. Hướng tiếp theo là thử trên log thật có nhãn và chỉnh ngưỡng cho cửa sổ trượt. Nhóm em xin cảm ơn thầy." |

## 3. Dự phòng khi lỗi

| Tình huống | Làm gì | Nói |
|---|---|---|
| Thẻ ở **Hạ tầng** đỏ | Docker Desktop → Restart project, chờ 1 phút, tải lại trang. Trong lúc đó Định trình bày trước bằng slide | "Dịch vụ đang khởi động lại, nhóm trình bày phần mô hình trước." |
| "Bật bộ phát hiện" báo lỗi ngay | Kiểm tra có **hai** terminal đang chạy `console.server` không; tắt bớt (Ctrl + C), chỉ giữ một, tải lại trang | |
| "Đang khởi động" quá 1 phút | Xem thẻ **Tác vụ Spark**: có job khác giữ lõi CPU thì chờ hoặc tắt. Quá 2 phút → chuyển video | |
| Đã "Chạy kịch bản" 40 giây mà chưa có cảnh báo | Chờ đến hết 90 giây. Vẫn không có → chuyển video | |
| Máy chậm, trang treo | Mở `doc/demo-live.webm` | "Đây là bản ghi màn hình từ cùng hệ thống, nhóm chiếu để tiết kiệm thời gian." |
| Kibana nhúng không hiện | Bấm "Mở trong Kibana" (mở tab riêng) | |
| Tab HDFS không mở được | Bỏ qua, chiếu slide 4 "Pipeline batch chạy trên HDFS" | |

Lưu ý video: file `demo-live.webm` ghi ngày 13/10/2026, khi streaming còn dùng **bộ phát hiện luật** (`rule_fallback`),
trước khi có mô hình KMeans ở streaming. Nếu phải chiếu, nói "bản ghi lúc hệ thống còn dùng luật cố định, pipeline giống hệt".

Không trình diễn kịch bản **Bình thường** trên lớp: đã biết có báo nhầm (mục 0). Chỉ nói nếu bị hỏi.

## 4. Câu hỏi hay gặp

| Câu hỏi | Trả lời ngắn |
|---|---|
| Vì sao dùng cả HDFS lẫn Elasticsearch? | HDFS là kho lớn, rẻ, để Spark xử lý theo lô. Elasticsearch đánh chỉ mục để tìm kiếm và vẽ dashboard nhanh. |
| **Spark xử lý trên HDFS ở đâu?** | Mọi job batch nhận đường dẫn `hdfs://namenode:9000/lake/...`: ingest đọc raw/bronze và ghi silver, build_features ghi gold, chấm điểm ghi scores và alerts, export đọc từ HDFS sang Elasticsearch. Chỉ log thô được đưa vào bằng `hdfs dfs -put`. Bằng chứng: `data/reports/hdfs_pipeline.json` (9 bước, 440 giây) và log từng job. |
| Vì sao chia bronze/silver/gold? | Giữ log gốc để chạy lại khi code sai; mỗi tầng sạch hơn; dòng lỗi tách ra `_rejected` chứ không mất. |
| **Làm sạch được kiểm chứng thế nào?** | Bộ sinh log chèn dòng bẩn có kiểm soát (`--dirty-rate`) và ghi đáp án theo từng loại lỗi. Ingest phân loại 6 lý do loại, bỏ bản trùng, chuẩn hóa dòng sửa được, rồi kiểm tra lại tập sạch. So với đáp án: 179 dòng loại, 29 trùng, 29 chuẩn hóa, khớp 13/13 phép so. Tập chính 1.065.283 dòng có 0 dòng lỗi. |
| **Vì sao dùng Parquet?** | Parquet lưu theo cột, có nén và thống kê min/max, Spark chỉ đọc cột cần. Đo trên cùng truy vấn: nhanh hơn JSONL 5,10 lần, nhỏ hơn 6,85 lần. Chia partition theo ngày/giờ thì lọc một giờ nhanh hơn 1,37 lần. Đo trên một máy nên chỉ minh họa. |
| Spark SQL có thật sự dùng không? | Có. `jobs/error_analytics.py` tạo view `logs_all` và chạy 7 câu `spark.sql`. Kết quả đối chứng với DataFrame API (687 dòng, 0 khác) và RDD (7 mã trạng thái khớp). |
| Vì sao gom theo khung 5 phút? | Một request riêng lẻ không nói lên gì; phải nhìn chuỗi hành vi của một IP, ví dụ 40 request trong 5 phút mà phần lớn là 404. |
| Mô hình có biết đó là DDoS hay SQL injection? | Không. Học không giám sát, chỉ biết cửa sổ lệch ở đặc trưng nào. Trang demo dịch đặc trưng đó thành câu tiếng Việt. |
| Vì sao không dùng accuracy? | Tập test chỉ có 568/71.080 cửa sổ là tấn công (~0,8%); đoán "bình thường" hết cũng được ~99,2%. |
| **Precision 0,72 có thấp không?** | Có, khoảng 28% cảnh báo là báo nhầm (221/788 cửa sổ). Bù lại recall 0,998, gần như không bỏ sót. Nâng ngưỡng thì ít báo nhầm hơn nhưng dễ bỏ sót. Đây là hạn chế đã ghi trong báo cáo. |
| **Vì sao bài traffic thường báo nhầm 5 cửa sổ?** | Bài thử 05/12 chạy 180 giây traffic thường, có 5 cửa sổ báo nhầm, vượt mức 2, nhóm ghi Không đạt và giữ nguyên kết quả. Cả 5 cửa sổ là của **một IP**, chồng lên nhau vì cửa sổ 5 phút trượt mỗi 1 phút; mỗi cửa sổ chỉ 3–4 request với nửa là lỗi 5xx, điểm 7,53 và 10,76 so với ngưỡng 7,49, mức nghiêm trọng thấp. Nguyên nhân: ngưỡng chọn trên cửa sổ cố định của dữ liệu lô, chưa hiệu chỉnh cho cửa sổ trượt ít request. Hướng sửa: ngưỡng riêng cho streaming hoặc gộp cửa sổ liền nhau của cùng IP. |
| F1 cao vậy có đúng thực tế? | Chưa chắc. Log mô phỏng do nhóm viết nên tấn công rõ; NASA thật không có nhãn nên chưa đo được. |
| Vì sao chọn KMeans dù BisectingKMeans F1 cao hơn 0,02? | Recall bằng nhau, chênh nhỏ trên một bộ dữ liệu chưa đủ để đổi mô hình đã tích hợp với streaming; KMeans phẳng nên dễ giải thích. |
| Vì sao cần CBLOF? | Tấn công tự gom thành cụm nhỏ, so với tâm của chính cụm đó lại trông bình thường. Đo tới cụm lớn thì F1 tăng từ 0,216 lên 0,836. |
| Watermark 2 phút có phải trễ 2 phút? | Không. Đó là thời gian chờ log đến muộn trước khi chốt cửa sổ; độ trễ phát hiện khoảng 15 giây (14,4 và 16,4 giây). |
| Khởi động lại job có ghi trùng cảnh báo? | Không. Spark lưu checkpoint biết đã đọc tới đâu; mỗi cảnh báo có ID cố định (IP + thời gian) nên ghi lại thì đè lên. Lần thử 05/12: 105 cảnh báo trước và sau restart. |
| Vì sao 105 cửa sổ mà chỉ 21 IP tấn công? | Cửa sổ 5 phút trượt mỗi phút, một IP nằm ở nhiều cửa sổ. Số cửa sổ không phải số cuộc tấn công. |
| Hệ thống mở rộng được không? | Đang chạy 1 worker Spark (2 lõi, 2 GB), 1 DataNode, 1 node Elasticsearch để demo trên laptop, chưa chứng minh mở rộng. Kiến trúc cho thêm worker/DataNode; hướng tiếp là Kafka làm nguồn log. |
| Dashboard ghi 81.919 IP, báo cáo ghi 79.433 host, sao lệch? | Cả hai đều là số **xấp xỉ**. Đếm chính xác số giá trị khác nhau trên dữ liệu lớn rất tốn bộ nhớ, nên Spark dùng `approx_count_distinct` và Elasticsearch dùng phép đếm cardinality, cả hai dựa trên thuật toán HyperLogLog++. Hai thuật toán có sai số riêng nên lệch nhau khoảng 3%. Số đếm chính xác như số dòng và số cảnh báo thì khớp nhau giữa HDFS và Elasticsearch. |
| Em làm phần nào? (Như) | HDFS và pipeline batch trên HDFS, đưa dữ liệu sang Elasticsearch, Spark Streaming phát hiện thời gian thực, dashboard Kibana và luật cảnh báo, trang demo; phần hoàn thiện tháng 12: kiểm chứng làm sạch, thống kê lỗi Spark SQL, đo hiệu năng. |
| Em làm phần nào? (Định) | Bộ sinh log có nhãn, làm sạch dữ liệu, trích đặc trưng, huấn luyện và đánh giá KMeans/CBLOF. |
