---
phase: 4
title: "Viết mới báo cáo nhóm từ nguồn sự thật, đúng cấu trúc và văn phong"
status: completed
priority: P1
effort: 3.5h, chia 3 lượt
dependencies: [1, 2, 3]
---

# Phiên 04: Viết mới báo cáo Word

## Vì sao viết mới

Như quyết định viết mới toàn bộ báo cáo thay vì sửa bản cũ, vì bốn lý do:
- **Sai cấu trúc.** Bản cũ có 5 chương, không đúng cấu trúc giảng viên quy định.
- **Vi phạm quy tắc văn phong ở hầu hết các câu.** Bản cũ có 132 dấu ngoặc đơn, 151 dấu gạch và văn nói.
- **Có điểm đã lỗi thời hoặc mô tả chưa đúng code.**
  - Mô tả luồng HDFS chưa khớp code: bản cũ nói batch đọc từ HDFS, trong khi lúc đó job xử lý trên thư mục local.
  - Số lõi worker ghi 4, thực tế máy demo dùng 2.
  - Số cảnh báo NASA ghi 2.469, số chính thức nay là 2.423.
  - Hình dashboard cũ hiện số cũ.
- **Chưa có kết quả của phiên 01 đến 03.**

**Nguyên tắc:** báo cáo mới viết từ **nguồn sự thật** gồm code, file kết quả trong `data/reports/` và mục
"Kết quả bàn giao" của phase 01 đến 03. **Không đọc, không chép câu văn và không lấy số liệu từ bản cũ.**
Bản cũ vẫn nằm trong lịch sử git nếu cần tra lại.

## Ba lượt, mỗi lượt một cuộc trò chuyện

| Lượt | Làm gì | Đọc gì |
|---|---|---|
| A. Chuẩn bị | Chụp ảnh, sửa script dựng Word, viết script quét dấu, lập **bảng số liệu nguồn** và **dàn ý chi tiết** | Code, file JSON, kết quả bàn giao |
| B. Viết | Viết mới toàn văn `doc/bao-cao-nhom.md` theo dàn ý và bảng số liệu | Dàn ý, bảng số liệu, quy tắc văn phong. Không đọc lại code |
| C. Kiểm tra và xuất | Đối chiếu từng con số, quét dấu tới khi sạch, xuất Word và PDF, xem PDF, commit | Báo cáo mới, bảng số liệu |

Lượt C kiểm tra bằng con mắt mới, tức là cuộc trò chuyện khác với lượt viết. Cách này bắt lỗi tốt hơn
để chính lượt viết tự kiểm.

## Thông tin Như cung cấp (điền sẵn trong prompt, không hỏi lại)

- Giảng viên Ngô Dương Hà là Thầy. Bìa chỉ ghi Giảng viên hướng dẫn và họ tên, lời cam đoan và lời cảm ơn gọi Thầy Ngô Dương Hà.
- Mức độ hoàn thành và tỷ lệ đóng góp của hai thành viên.
- Lịch làm việc hằng tuần dựng từ ngày commit git.

## Cấu trúc báo cáo mới (theo đúng quy định của môn)

1. **Trang bìa.** Sửa `COVER` trong script dựng:
   - Ngày thành "tháng 12 năm 2026".
   - Mã lớp hiện là `14DHTH04 - 010110197108`, có dấu gạch. Viết lại không dùng gạch, ví dụ hai dòng riêng
     "Lớp 14DHTH04" và "Mã lớp học phần 010110197108".
2. **Lịch làm việc nhóm hằng tuần.** Bảng gồm tuần, thời gian, nội dung, người thực hiện, kết quả.
   - Dựng từ các mốc commit thật, lấy bằng `git log --format='%ad %an %s' --date=short`.
   - Tuần không có commit ghi theo kế hoạch 10 tuần của môn và ghi rõ là tìm hiểu lý thuyết.
3. **Công việc của từng thành viên.** Bảng phân công có mức độ hoàn thành.
   - **Định:** bộ sinh log, làm sạch, đặc trưng, mô hình.
   - **Như:** HDFS, Elasticsearch, streaming, Kibana, trang giám sát, cùng phần hoàn thiện tháng 12: pipeline
     trên HDFS, kiểm chứng làm sạch, thống kê lỗi Spark SQL, đo hiệu năng.
4. Lời cam đoan, lời cảm ơn.
5. Mục lục, danh mục từ viết tắt, danh mục bảng, danh mục hình.
6. **Chương 1. Giới thiệu đề tài:**
   - Bối cảnh, bài toán, mục tiêu, phạm vi, đầu vào, đầu ra, giá trị của sản phẩm.
   - Hai nguồn dữ liệu.
   - Đặc điểm dữ liệu lớn theo 5V.
   - Bảng đối chiếu 5 yêu cầu của đề tài với thành phần đáp ứng.
7. **Chương 2. Cơ sở lý thuyết:**
   - Access log và mã trạng thái HTTP.
   - HDFS và mô hình bronze, silver, gold.
   - Định dạng Parquet và phân vùng.
   - Spark: RDD, DataFrame, Spark SQL, Catalyst, Structured Streaming, watermark, checkpoint.
   - Chất lượng dữ liệu.
   - Đặc trưng theo cửa sổ thời gian.
   - Chuẩn hóa và KMeans, hệ số silhouette.
   - CBLOF, ngưỡng phân vị và độ đo đánh giá.
   - Phát hiện giờ lỗi đột biến bằng z-score.
   - Elasticsearch và Kibana.
   - Công thức toán giữ ký hiệu gốc, đây là ngoại lệ 1.
8. **Chương 3. Xây dựng ứng dụng, trực quan hóa dữ liệu:**
   - Kiến trúc tổng thể và môi trường.
   - Thu thập và làm sạch: NASA, mô phỏng, kiểm chứng dữ liệu bẩn có đáp án.
   - Lưu trữ và xử lý trên HDFS.
   - Trích xuất đặc trưng.
   - Thống kê lỗi bằng Spark SQL: có khối SQL (ngoại lệ 2), đối chứng DataFrame và RDD.
   - Mô hình phát hiện bất thường và kết quả đánh giá.
   - Phát hiện thời gian thực và kết quả kiểm thử.
   - Đánh giá hiệu năng lưu trữ.
   - Đưa dữ liệu sang Elasticsearch.
   - Dashboard và luật cảnh báo.
   - Trang giám sát.
9. **Chương 4. Kết luận và định hướng phát triển:**
   - Kết quả đạt được.
   - Hạn chế, nêu trung thực:
     - Precision 0,720.
     - Bài thử traffic bình thường trên streaming có báo nhầm. Lấy số từ file kết quả.
     - Dữ liệu mô phỏng do nhóm tự sinh.
     - NASA không có nhãn.
     - Chạy trên một máy, một worker.
     - Benchmark chỉ mang tính minh họa.
   - Hướng phát triển: thêm worker và DataNode, Kafka, notebook, kênh cảnh báo ngoài, so sánh thêm mô hình,
     ngưỡng riêng cho cửa sổ trượt.
10. **Tài liệu tham khảo.** Link giữ nguyên, đây là ngoại lệ 3.
11. **Phụ lục hướng dẫn cài đặt và chạy**, viết bằng lời và dẫn tới README.

## Quy tắc văn phong (bắt buộc cho mọi chữ xuất hiện trong file Word)

Báo cáo phải đọc như người viết, giọng văn viết trang trọng của báo cáo khoa học, không mang dấu hiệu văn AI.

**Dấu câu**
- Văn xuôi, bảng, chú thích hình, tiêu đề, bìa và lịch làm việc **chỉ dùng dấu phẩy và dấu chấm**.
- **Cấm tuyệt đối:**
  - Dấu ngoặc đơn.
  - Nháy kép, kể cả nháy cong.
  - Nháy đơn.
  - Dấu chấm phẩy.
  - Mọi loại gạch: gạch nối, gạch ngang, gạch dài, gạch đầu dòng hiển thị bằng ký tự `-`.
  - Mũi tên.
  - Dấu hai chấm, chấm hỏi, chấm than trong câu văn.
- Được phép: ngày tháng dạng 05/12/2026, số thập phân 0,720, dấu phần trăm, dấu bằng trong `k = 2`.

**Chỉ có 3 ngoại lệ, đã được Như duyệt.** Ngoài ba chỗ này, không có ngoại lệ nào khác.
1. Dòng công thức toán và số thứ tự công thức, ví dụ `ln(1 + x)` và `(2.1)`.
2. Khối câu lệnh Spark SQL trích nguyên văn.
3. Đường link trong mục Tài liệu tham khảo.

**Cách viết thay cho dấu bị cấm**
- Ý trong ngoặc: viết thành mệnh đề hoặc câu riêng, hoặc bỏ nếu thừa.
- Khoảng giá trị: dùng "từ 13 đến 18 giây" thay cho "13–18".
- Tên riêng, tên dashboard: viết thẳng, không đặt trong nháy. Có thể in nghiêng nếu script hỗ trợ.
- Tên kỹ thuật có dấu gạch nối, như tên index Elasticsearch hay tham số dòng lệnh: gọi theo chức năng,
  ví dụ index lưu cảnh báo. Không chép nguyên tên có gạch.
- Liệt kê: dùng câu văn có dấu phẩy, hoặc danh sách có ký hiệu đầu dòng chấm tròn do Word vẽ.

**Giọng văn**
- Trang trọng, khách quan, xưng "nhóm".
- Bỏ văn nói như "thì", "là" đệm, "cho dễ", "nói chung", "kiểu như".
- Không giải thích khi không cần. Không chú thích song ngữ: không viết tiếng Việt rồi giải thích bằng tiếng
  Anh hay ngược lại. Tên công nghệ giữ nguyên tiếng Anh. Từ viết tắt giải nghĩa một lần trong Danh mục
  từ viết tắt.
- Tránh các dấu hiệu văn AI:
  - Câu dẫn sáo rỗng: "Nói cách khác", "Điều này cho thấy", "Đáng chú ý là", "Tóm lại", "Có thể thấy rằng".
  - Cấu trúc "không chỉ ... mà còn".
  - Câu hỏi tu từ.
  - Liệt kê đúng ba ý cho đủ nhịp.
  - In đậm nhấn mạnh giữa câu.
  - Lặp ý ở cuối đoạn.
- Mỗi đoạn nêu sự việc, số liệu và nhận xét có căn cứ. Câu dài vừa phải, chủ ngữ rõ ràng.

## Lượt A: Chuẩn bị

### Đọc trước

- `plan.md` mục Bất biến; "Kết quả bàn giao" của phase 01, 02, 03; `doc/de-bai-va-rubric.md`.
- File kết quả: `data/reports/*.json`, gồm `dq_*`, `hdfs_pipeline`, `error_stats`, `benchmark_summary`,
  `metrics_sim`, `metrics_nasa`, `model_meta`, `realtime_*`, `model_streaming_verification`,
  `export_metrics`; cùng `data/reports/model_comparison.md`.
- Đọc lướt code để mô tả đúng cách làm: `docker-compose.yml`, `.env` (chỉ dòng `SPARK_WORKER_*`),
  `jobs/features_common.py`, các job trong `jobs/`, `generator/`, `scripts/run_all.py`,
  `scripts/kibana_setup.py`, `console/server.py` phần docstring.
- `scripts/build_bao_cao_nhom.cjs`: cú pháp md mà script hiểu, danh mục `REFS`, `COVER`.
- **Không đọc `doc/bao-cao-nhom.md` cũ** và các file `.docx/.pdf/.pptx`.

### Việc cần làm

1. **Bảng số liệu nguồn `plans/261205-1552-hoan-thien-theo-de-bai/so-lieu-bao-cao.md`.**
   - Liệt kê mọi con số báo cáo sẽ dùng, mỗi dòng gồm đại lượng, giá trị viết theo kiểu Việt Nam
     (1.891.709, 0,720), file nguồn và khóa trong file.
   - Số nào không có file nguồn thì không đưa vào báo cáo. Ví dụ lần chạy thử 18/11 không có file.
2. **Dàn ý chi tiết `plans/261205-1552-hoan-thien-theo-de-bai/dan-y-bao-cao.md`.**
   - Theo đúng Cấu trúc báo cáo mới. Mỗi mục ghi các ý chính, bảng và hình dùng, số liệu (tham chiếu bảng
     số liệu nguồn), khóa tài liệu tham khảo dùng.
   - Mô tả kỹ thuật phải khớp code đã đọc, ví dụ tham số cửa sổ, ngưỡng, thứ tự kiểm tra lỗi ở ingest.
   - Danh sách hình: các hình trong `data/reports/figures/`, các ảnh trong `doc/images/` còn đúng, và 4 ảnh
     mới ở bước 3.
3. **Chụp ảnh mới** (cần Docker đang chạy).
   - Dùng Playwright trong `data/raw/tools/node_modules`, có thể tham khảo `scripts/capture_demo.cjs`. Lưu
     vào `doc/images/`.
   - Chụp xong mở từng ảnh xem. Ảnh trắng, đang tải hoặc có popup thì chờ vài giây rồi chụp lại.

| Ảnh | Địa chỉ |
|---|---|
| `hdfs_lake_2026-12-05.png` | `http://localhost:9870/explorer.html#/lake` |
| `hdfs_gold_2026-12-05.png` | `http://localhost:9870/explorer.html#/lake/gold` |
| `spark_apps_2026-12-05.png` | `http://localhost:8080` |
| `kibana_tong_quan_log_2026-12-05.png` | `http://localhost:5601/app/dashboards#/view/nhu-log-overview` |

   Ngoài ra kiểm tra `doc/images/kien_truc_tong_the.png` còn đúng kiến trúc hiện tại không. Ghi nhận xét vào dàn ý.
4. **Sửa `scripts/build_bao_cao_nhom.cjs`:**
   - Ký hiệu danh sách đang là `-` (khoảng dòng 353). Đổi sang `•`.
   - Dòng bìa ghép tên thành viên bằng `–` (khoảng dòng 234). Đổi sang dấu phẩy hoặc tab. Sửa `COVER` như
     mục Cấu trúc.
   - Thêm cú pháp khối SQL: các dòng nằm giữa ```` ```sql ```` và ```` ``` ````. Dựng thành đoạn font
     Consolas với style riêng.
   - Gán style riêng cho dòng công thức `$$` và cho các mục tài liệu tham khảo, để script quét nhận ra
     vùng ngoại lệ.
   - Tài liệu tham khảo: bỏ nháy quanh tên bài, chuyển sang in nghiêng. Link giữ nguyên.
   - Kiểm tra khối ký tên `::sign` và trích dẫn nhiều nguồn không sinh ngoặc đơn, chấm phẩy hay gạch.
   - Script báo lỗi nếu một mục trong `REFS` không được trích. Ghi vào dàn ý danh sách khóa sẽ dùng. Khóa
     không dùng sẽ bị xóa khỏi `REFS` ở lượt B.
5. **Viết `scripts/check_report_style.py`** (stdlib + python-docx):
   - Quét `doc/BaoCao_Nhom.docx` (đoạn văn, ô bảng, header, footer) và `doc/bao-cao-nhom.md`.
   - Báo từng vị trí có ký tự `( ) " “ ” ' ‘ ’ ; : ? ! - ‐ ‑ – — − → ←`.
   - Bỏ qua đúng 3 vùng ngoại lệ, nhận diện qua style ở bước 4; trong md nhận diện qua cú pháp. Bỏ qua mục
     lục do Word sinh và các khối chú thích `<!-- -->` của md.
   - Thoát mã khác 0 nếu còn vi phạm.

### Tiêu chí đạt lượt A

- [ ] Có `so-lieu-bao-cao.md`, mọi dòng có file nguồn. Kiểm tra ngẫu nhiên 5 số đọc lại từ JSON.
- [ ] Có `dan-y-bao-cao.md` đủ các mục của Cấu trúc báo cáo mới.
- [ ] Bốn ảnh mới xem được.
- [ ] Script dựng Word chạy được với một file md thử nhỏ có khối SQL, công thức và danh sách. Danh sách hiện
  chấm tròn. Xóa file thử sau khi xong.
- [ ] `check_report_style.py` bắt được vi phạm trong file thử và bỏ qua đúng vùng ngoại lệ.
- [ ] Commit cục bộ.

## Lượt A2: Bổ sung bằng chứng và hình (thêm sau lượt A)

Lượt A phát hiện ba thiếu sót cần xử lý trước khi viết:
- **Thiếu kết quả streaming của mô hình.** Cả ba file `realtime_*.json` đều chạy bằng luật dự phòng. Kết
  quả chạy bằng KMeans ngày 29/10 chỉ nằm rải rác trong log `data/raw/setup/qa-*.log`, không có file kết
  quả để trích. Thiếu phần này, báo cáo không chứng minh được mô hình chạy trong thời gian thực.
- **Hình kiến trúc đã cũ.** Thiếu tầng silver và gold trên HDFS, thiếu khối Spark SQL. Chữ trong hình có
  ngoặc và mũi tên.
- **Chữ trong các hình biểu đồ có dấu bị cấm**, ví dụ nhãn trục `(%)`. Hình nằm trong file Word nên phải
  sạch như văn bản.

### Đọc trước

`plan.md` mục Bất biến, file phase này (Quy tắc văn phong, Kết quả bàn giao lượt A), `so-lieu-bao-cao.md`,
`dan-y-bao-cao.md`, `scripts/verify_realtime.py`, các script trong `analysis/`.

### Việc cần làm

1. **Kiểm thử streaming bằng mô hình.**
   - Tắt trang giám sát nếu đang bật bộ phát hiện. Spark UI ở cổng 8080 không được có app nào đang chạy.
   - Chạy lần lượt, mỗi lần chờ xong mới chạy lần sau:
     - `python -B scripts/verify_realtime.py --attack ddos --detector model`
     - `python -B scripts/verify_realtime.py --attack scan --detector model`
     - `python -B scripts/verify_realtime.py --attack none --detector model`
   - Ghi toàn bộ stdout ra `data/logs/`. Tách khối JSON kết quả cuối, lưu thành
     `data/reports/realtime_model_{ddos,scan,none}.json`, thêm trường `run_date` và `detector`.
   - Kết quả Đạt hay Không đạt đều giữ nguyên, không chạy lại để chọn kết quả đẹp. Nếu một lần chạy lỗi hạ
     tầng, ví dụ treo WAITING, thì sửa nguyên nhân rồi chạy lại và ghi chú điều đó.
   - Thêm các số mới vào `so-lieu-bao-cao.md`: độ trễ tới cảnh báo đầu, số cửa sổ cảnh báo, số IP tấn công
     bị cảnh báo, số trước và sau khởi động lại, số báo nhầm khi chạy traffic thường. Sửa dàn ý phần thời
     gian thực và phần hạn chế cho khớp.
2. **Vẽ lại hình kiến trúc** thành `doc/images/kien_truc_2026-12-05.png`.
   - Dựng bằng HTML/SVG rồi chụp bằng Playwright trong `data/raw/tools/node_modules`.
   - Nội dung theo hệ thống hiện tại:
     - Nguồn log gồm log NASA, bộ sinh log có nhãn, bộ phát log thời gian thực.
     - HDFS ba tầng bronze, silver, gold.
     - Spark gồm làm sạch, trích đặc trưng, KMeans và CBLOF, thống kê lỗi Spark SQL, Structured Streaming.
     - Elasticsearch, Kibana với dashboard và luật cảnh báo, trang giám sát.
   - Mũi tên vẽ bằng đường nối, không dùng ký tự mũi tên. Chữ trong hình theo Quy tắc văn phong.
   - Mở ảnh xem lại, chữ phải đọc rõ khi in khổ A4.
3. **Làm sạch chữ trong hình biểu đồ.**
   - Rà nhãn, tiêu đề, chú giải trong các script `analysis/*.py` tạo ra những hình có trong dàn ý.
   - Chỉ sửa chữ: `(%)` thành `, %` hoặc `tính bằng %`, bỏ ngoặc và gạch. Dữ liệu vẽ giữ nguyên.
   - Chạy lại script để vẽ lại hình.
   - Nếu một script cần dữ liệu không còn giống lúc vẽ hình cũ, khiến hình mới có thể khác số liệu, thì
     **không vẽ lại** hình đó. Ghi tên hình vào bàn giao để lượt B cân nhắc thay hoặc bỏ.
   - Mở từng hình mới xem lại.
4. **Lịch làm việc:** cột người thực hiện ghi theo phân công của nhóm, giống bảng phân công, không theo tài
   khoản đã commit. Sửa dàn ý cho khớp.
5. Commit cục bộ.

### Tiêu chí đạt lượt A2

- [x] Có 3 file `realtime_model_*.json` từ lần chạy thật, số liệu đã vào `so-lieu-bao-cao.md`.
- [x] Có hình kiến trúc mới, không còn chữ chứa ký tự cấm.
- [x] Các hình biểu đồ dùng trong báo cáo đã vẽ lại với nhãn sạch, hoặc được ghi rõ lý do giữ hình cũ.
- [x] Model, metadata, metrics không đổi trong `git status`. Commit cục bộ.

## Lượt B: Viết mới

### Đọc trước

`plan.md` mục Bất biến, file phase này (Cấu trúc, Quy tắc văn phong, Kết quả bàn giao lượt A và A2),
`so-lieu-bao-cao.md`, `dan-y-bao-cao.md`, phần cú pháp ở đầu `scripts/build_bao_cao_nhom.cjs` và danh mục
`REFS`. Không đọc lại code, không đọc bản báo cáo cũ.

### Việc cần làm

1. Viết đè toàn bộ `doc/bao-cao-nhom.md` theo dàn ý.
   - Giữ khối chú thích cú pháp ở đầu file. Đó là chú thích của md, không hiện trong Word.
   - Mọi con số lấy đúng từ `so-lieu-bao-cao.md`.
   - Viết từng chương một và dựng thử sau mỗi chương để bắt lỗi cú pháp sớm.
2. Xóa khỏi `REFS` các khóa không trích. Không thêm nguồn mới nếu không chắc nguồn đó có thật. Chỉ dùng tài
   liệu chính thức và bài báo đã có trong `REFS`.
3. Chạy `node scripts/build_bao_cao_nhom.cjs` cho tới khi không lỗi. Chạy `check_report_style.py` và sửa
   các vi phạm thấy được.

### Tiêu chí đạt lượt B

- [ ] Báo cáo mới đủ mọi mục của Cấu trúc báo cáo mới, không còn `[[`.
- [ ] Dựng Word không lỗi.
- [ ] Commit cục bộ.

## Lượt C: Kiểm tra và xuất

### Đọc trước

`plan.md` mục Bất biến, file phase này, `so-lieu-bao-cao.md`, toàn bộ `doc/bao-cao-nhom.md` mới. Chỉ mở file
code hoặc JSON khi cần đối chiếu một chỗ cụ thể.

### Việc cần làm

1. **Đối chiếu số liệu:** mọi con số trong báo cáo phải có trong `so-lieu-bao-cao.md` và đúng giá trị. Lập
   danh sách lệch và sửa.
2. **Đối chiếu mô tả kỹ thuật:** chọn ít nhất 8 câu mô tả cách hệ thống làm việc, mở code tương ứng để xác
   nhận. Ví dụ cửa sổ 5 phút trượt 1 phút, watermark 2 phút, ngưỡng phân vị 99, thứ tự kiểm tra lỗi khi
   ingest.
3. **Soát văn phong** toàn bài theo Quy tắc. Chạy `check_report_style.py` tới khi báo 0 vi phạm trên cả md
   và docx.
4. **Xuất file.** Cần đóng mọi file Word đang mở trước khi chạy.
   ```bash
   node scripts/build_bao_cao_nhom.cjs
   powershell -File scripts/update_docx_fields.ps1 doc/BaoCao_Nhom.docx
   ```
   Mở PDF xem trang bìa, lịch làm việc, mục lục, một bảng, một hình, khối SQL, tài liệu tham khảo. Có thể
   chuyển vài trang PDF thành ảnh để xem.
5. Commit cục bộ.

### Tiêu chí đạt lượt C

- [x] 0 số liệu lệch. 0 vi phạm dấu câu trên md và docx.
- [x] Ít nhất 8 câu mô tả kỹ thuật đã đối chiếu code và đều đúng.
- [x] Có `BaoCao_Nhom.docx` và `BaoCao_Nhom.pdf` mới. Mục lục có số trang.
- [x] Số liệu mô hình khớp `metrics_sim.json`. Model, metadata, metrics không đổi trong `git status`.
- [x] Commit cục bộ.

## Kết quả bàn giao (điền khi xong mỗi lượt)

**Lượt A** (xong 05/12/2026)
- File dàn ý và bảng số liệu: `dan-y-bao-cao.md` (đủ mọi mục của Cấu trúc báo cáo mới, có lịch 12 tuần dựng
  từ git, danh sách hình, danh sách khóa tài liệu) và `so-lieu-bao-cao.md` (mục A đến K có file nguồn, mục L là
  số không được dùng). Kiểm ngẫu nhiên 7 số đọc lại từ JSON, đều khớp: A7, E8, G10, H6, I2, C12, F2.
  `data/reports/export_metrics.json` được dựng lại từ 6 dòng kết quả trong `data/logs/hdfs-export_to_es-*.log`
  của lần export 05/12, vì bản cũ là số thử tháng 10 (61.643 dòng).
- Ảnh đã chụp (`scripts/capture_report_images.cjs`, Playwright, đã mở xem từng ảnh): `hdfs_lake`, `hdfs_gold`,
  `spark_apps`, `kibana_tong_quan_log` (đã cắt bỏ hàng panel mô phỏng hiện N/A vì khung thời gian là NASA),
  thêm `console_tong_quan` và `console_canh_bao` vì ảnh cũ hiện 4 lõi và NASA 2.469. Tất cả có hậu tố
  `_2026-12-05.png` trong `doc/images/`. Hình kiến trúc **cần vẽ lại**: ô HDFS chỉ ghi bronze, thiếu khối Spark
  SQL và luồng gold HDFS sang ES, chữ trong hình có ngoặc, mũi tên, chấm phẩy. Chi tiết cuối `dan-y-bao-cao.md`.
- Script: `build_bao_cao_nhom.cjs` nhận tham số `nguồn.md đích.docx`, có chú thích cú pháp ở đầu file, danh sách
  chấm tròn `•` (cả trong ô bảng), bìa mới không dấu hai chấm hay gạch, khối ```` ```sql ```` (style `SqlCode`,
  Consolas), style `CongThuc` cho dòng `$$`, `TaiLieu` cho mục tài liệu, tên bài trong REFS in nghiêng không nháy,
  sửa `PR-AUC` và `Cluster-Based` trong ABBR. `check_report_style.py` chỉ dùng stdlib (đọc XML trong docx bằng
  zipfile, bỏ `instrText`), quét body, bảng, header, footer; bỏ qua 3 style ngoại lệ và style `TOC*`.
  Thử với file md nhỏ: dựng Word được, PDF hiện chấm tròn, bìa đúng; script quét bắt đúng 3 vi phạm cố ý, bỏ qua
  SQL, công thức, tài liệu, bìa, khối `<!-- -->`, cả sau khi Word cập nhật mục lục. File thử đã xóa.
- Ghi chú cho lượt B:
  - Viết đè `doc/bao-cao-nhom.md` theo dàn ý; cú pháp md xem đầu `scripts/build_bao_cao_nhom.cjs`, có thể chép
    phần đó thành khối `<!-- -->` ở đầu file md.
  - Ba bài kiểm thử streaming có file kết quả đều chạy bằng **luật dự phòng** (13/10, trước khi có model), bài
    traffic thường cho 0 báo nhầm. Không có file nào đo số báo nhầm của model trên luồng. Mục hạn chế phải viết
    đúng như vậy, không bịa con số báo nhầm.
  - Ngưỡng NASA của lần chạy 05/12 chỉ có trong log, không đưa vào báo cáo. Số cảnh báo NASA dùng 2.423.
  - Tin nhắn mở phiên chưa chọn Thầy hay Cô, dàn ý dùng cách gọi trung tính "giảng viên Ngô Dương Hà".
  - Lịch tuần 1: commit hạ tầng, hợp đồng log, bộ sinh log do tài khoản Như đẩy, trong khi bảng phân công giao
    bộ sinh log và làm sạch cho Định. Lịch ghi theo tác giả commit, bảng phân công ghi theo phân công.
  - Dàn ý dự kiến trích cả 32 khóa REFS; khóa nào không trích thì xóa khỏi REFS.
  - Vẽ lại hình kiến trúc trước lượt C (lượt B hoặc đầu lượt C).

**Lượt A2** (xong 05/12/2026)
- Kết quả 3 bài kiểm thử streaming bằng mô hình. Docker chạy, Spark UI không có app nào chạy trước khi bắt đầu.
  Chạy lần lượt mỗi bài một lần bằng `scripts/run_realtime_model_check.py`, script gọi `verify_realtime.py
  --detector model`, ghi stdout ra `data/logs/realtime_model_<kiểu>.log`, đếm thêm cảnh báo trong Elasticsearch
  rồi lưu `data/reports/realtime_model_{ddos,scan,none}.json` có `run_date`, `detector = kmeans_cblof`.
  Không có lỗi hạ tầng, không chạy lại bài nào.
  - DDoS **đạt**: độ trễ 14,4 giây, 105 cửa sổ bị cảnh báo, 21 trên 21 IP tấn công bị cảnh báo, 0 báo nhầm,
    105 và 105 document trước và sau khởi động lại.
  - Scan **đạt**: độ trễ 16,4 giây, 5 cửa sổ, 1 trên 1 IP, 0 báo nhầm, 5 và 5.
  - Traffic thường **không đạt**: `verify_realtime.py` dừng với AssertionError vì 5 cửa sổ báo nhầm, giới hạn 2.
    Cả 5 từ một IP bình thường, cửa sổ 3 đến 4 request với nửa là 5xx, điểm 7,53 và 10,76 so với ngưỡng 7,49,
    mức thấp. Nguyên nhân là cửa sổ trượt 1 phút và ngưỡng chưa hiệu chỉnh cho cửa sổ trượt. Đã giữ nguyên.
  - Số vào `so-lieu-bao-cao.md` mục I mới, I1 đến I13. Số luật dự phòng cũ chuyển sang mục I', khóa IR1 đến IR5.
    Dàn ý mục 3.7, 4.2, 4.3 đã sửa theo kết quả này.
- Hình đã vẽ lại, hình giữ nguyên và lý do.
  - Kiến trúc mới `doc/images/kien_truc_2026-12-05.png` bằng `scripts/draw_architecture.cjs`, SVG chụp bằng
    Playwright, rộng 2.040 điểm ảnh, đã mở xem, chữ chỉ có dấu phẩy. Ảnh cũ `kien_truc_tong_the.png` bỏ.
  - Vẽ lại cả 19 hình trong `data/reports/figures/`: 3 hình thống kê lỗi, `benchmark`, 7 hình mô hình, 6 hình
    EDA NASA, `nasa_top_anomalies`. Đã kiểm nguồn dữ liệu trước khi vẽ: CSV và JSON trong `data/reports/` không
    đổi; `data/gold/scores_sim` cục bộ ngày 13/10 cho lại đúng ma trận nhầm lẫn chính thức 567, 221, 1, 70.291;
    silver NASA cục bộ đủ 1.891.709 dòng. `model_comparison.md` sau khi chạy giống hệt bản cũ.
  - Chỉ đổi chữ và cách ghi số: bỏ ngoặc, gạch, chấm phẩy, hai chấm, dấu nhân; số kiểu Việt Nam; trục ngày
    dd/mm; trục log dùng số thường; bỏ số trên trục PCA vì có dấu trừ. Thêm `vizstyle.finalize` in cảnh báo nếu
    chữ còn ký tự cấm. Sửa thêm hai lỗi hiển thị: tick `2K` thực ra là 2.500 nay ghi `2,5K`, chú giải silhouette
    đè lên đường nay đặt dưới trục. Đã mở xem từng hình.
  - Không giữ hình nào. Ngoại lệ chữ còn gạch nối là tên host, path trên trục các hình NASA, vì là giá trị dữ liệu.
- Lịch làm việc: cột Người ghi theo phân công, tuần 1 là Như và Định, tuần 5 Định và Như, tuần 10 Như và Định,
  tuần 7, 12 là Như. Bỏ ghi chú ghi theo tác giả commit.
- Model, `model_meta.json`, `metrics_*.json` không đổi trong `git status`.
- Ghi chú cho lượt B:
  - Bảng 3.9 dùng kết quả mô hình mục I. Bài traffic thường phải ghi là không đạt, kèm phân tích I10. Luật dự
    phòng chỉ nhắc một câu so sánh phụ, ghi rõ ngày 13/10.
  - Thay ghi chú cũ ở lượt A: nay **đã có** file đo báo nhầm của model trên luồng, là 5 cửa sổ từ 1 IP.
  - Precision trên hình `model_pr_curve.png` là của mẫu cửa sổ bình thường, không dùng làm số trong văn bản.
  - Ảnh `kibana_bat_thuong_model.png` vẫn là ảnh 29/10; nếu muốn ảnh mới có thể chụp lại sau một bài kiểm thử.

**Lượt B** (xong 05/12/2026)
- Viết đè toàn bộ `doc/bao-cao-nhom.md`, 655 dòng, theo dàn ý: bìa, lịch 12 tuần, bảng phân công, cam đoan,
  cảm ơn, mục lục, danh mục viết tắt, bảng, hình, 4 chương, tài liệu tham khảo, phụ lục. Dựng thử sau mỗi chương.
  18 bảng đánh số (1.1 đến 1.3, 2.1, 3.1 đến 3.14) cộng 2 bảng không chú thích ở phần đầu, 18 hình (3.1 đến
  3.18), 12 công thức, 2 khối SQL nguyên văn, 32 tài liệu tham khảo, cả 32 khóa REFS đều được trích nên không
  xóa khóa nào. Không còn `[[`.
- Vi phạm dấu câu còn lại: 0 trên md, 0 trên docx (`check_report_style.py`, trước khi Word cập nhật mục lục).
- Thay đổi script: `COVER` ghi Giảng viên hướng dẫn là `Ngô Dương Hà`, không kèm danh xưng, lời cam đoan
  và lời cảm ơn gọi là `Thầy Ngô Dương Hà`. `ABBR` thêm CSV, HTTP, JSON,
  RDD, ROC AUC, SQL, bỏ SQLi vì văn bản viết chèn SQL. `check_report_style.py` bỏ qua dòng cú pháp `TABLE -`.
- Ghi chú cho lượt C:
  - Đã đối chiếu tự động: mọi số trong md, trừ số mục, số hình, MSSV, ngày của lịch, có mặt trong
    `so-lieu-bao-cao.md`. Số ngoài bảng còn lại là hằng số lý thuyết hoặc quy tắc code: 400 (ngưỡng lỗi), 100 đến
    599 (miền mã trạng thái), ISO 8601, phân vị 95 của độ trễ. Vẫn cần soát giá trị và ngữ cảnh từng số.
  - Câu mô tả cần mở code xác nhận: thứ tự lý do loại ở ingest NASA (mục 3.2.1); NASA fit lại với cùng pipeline
    và cùng cách chọn ngưỡng (3.6.3); mô hình NASA cũng chọn ngưỡng phân vị 99 không được nêu số; cửa sổ dưới 3
    request không chấm điểm cả ở streaming; luật dự phòng có tín hiệu DDoS phá cache theo IP; tắt refresh khi
    ghi ES; xóa document cũ theo nguồn sau khi ghi; bước 6 phụ lục giả định job thống kê lỗi chạy riêng, không
    nằm trong script điều phối.
  - Câu diễn giải chưa có file nguồn trực tiếp, cân nhắc giữ hay bỏ: lý do luật ngưỡng bỏ sót DDoS (3.6.2, phụ đề
    hình 3.13 nói cùng ý); hai giờ đột biến 23/07, 24/07 có lượng request thấp hơn trung bình (3.5).
  - Hình 3.3 có chú thích trong ảnh với số 12.361 và 53 lỗi 5xx không có trong bảng số liệu, văn bản không nhắc.
    Bỏ `model_pr_curve.png` vì precision trên hình là 0,84 của mẫu, lệch E10. Ảnh Kibana Hình 3.16 là ảnh 29/10,
    văn bản không trích số trên ảnh.
  - `BaoCao_Nhom.docx` đã dựng lại nhưng chưa chạy `update_docx_fields.ps1`, mục lục chưa có số trang.

**Lượt C** (xong 06/12/2026)
- Không còn `[Thầy/Cô]` trong md, lượt B đã ghi Thầy Ngô Dương Hà, không cần hỏi.
- Đối chiếu số liệu: mọi số trong md có trong `so-lieu-bao-cao.md`, ngoài số mục, năm tài liệu, MSSV và hằng số
  quy tắc. Đọc lại thẳng từ JSON và khớp: E8, E10 đến E13, E15 đến E21, G1 đến G11, H3 đến H8, C1 đến C8,
  C19 và thứ tự 6 lượt xuất ở Bảng 3.14, B21, B22, I2, I4, I11, A2, D1, D2, F3. **0 số sai giá trị.** Một câu diễn
  giải được làm rõ bằng số có nguồn: mục 3.5, hai giờ đột biến 23/07, 24/07 nay ghi 915 và 947 request, 27 và 29
  lỗi 4xx, tỷ lệ 2,95 % và 3,06 %, theo G7, G8.
- Đối chiếu 14 câu kỹ thuật với code, 12 đúng, 2 lệch đã sửa:
  - Đúng: thứ tự lý do loại ở ingest NASA, gzip một partition rồi chia lại 16 (`ingest_nasa.py`); 9 bước làm sạch
    mô phỏng, chuẩn hóa trim, viết hoa, viết thường, khử trùng theo trace_id, dừng nếu kiểm tra lại thất bại
    (`ingest_http_access.py`); NASA fit lại cùng pipeline, cùng phân vị 99, k lấy từ `metrics_nasa.json`
    (`score_demo_batch.py`); pipeline SQLTransformer, VectorAssembler, StandardScaler có trừ trung bình, KMeans
    seed 42, silhouette trên mẫu tập train, cảnh báo khi điểm lớn hơn θ, mức nghiêm trọng 2 và 1,5 lần
    (`detect_anomalies.py`); cửa sổ dưới 3 request có điểm 0 ở cả lô và luồng (`serving_common.score_model`);
    streaming cửa sổ 5 phút trượt 1 phút, watermark 2 phút, trigger 10 giây, chế độ update, luật dự phòng có tín
    hiệu cache_busting_flood, mã document băm từ nguồn, IP, thời điểm cửa sổ (`stream_detect.py`,
    `serving_common.py`); xuất ES tắt refresh rồi bật lại, xóa document cũ theo nguồn sau khi ghi
    (`export_to_es.py`); luật Kibana 30 giây, 1 phút, lớn hơn 0, hai hành động server log và index lịch sử
    (`kibana_setup.py`); trang giám sát chỉ nghe 127.0.0.1, chặn Host và Origin lạ, 90 giây, 20 giây, tối đa 2
    (`console/server.py`, `runner.py`); job thống kê lỗi gộp view `logs_all`, 7 câu SQL, Parquet gold và CSV, hai
    khối SQL trong báo cáo trùng nguyên văn hằng `SQL_STATUS_SUMMARY`, `SQL_HOURLY_ERRORS` (`error_analytics.py`);
    lý do luật ngưỡng bỏ sót DDoS có căn cứ trong `generator/attacks.py`, mỗi chiến dịch DDoS chia 400 đến 1.200
    request cho 20 đến 60 IP; bước 6 phụ lục đúng, `run_all.py` không gọi `error_analytics.py`.
  - Sửa mục 3.3: vùng tạm chỉ dùng khi đưa dữ liệu thô và mô hình lên HDFS. Kết quả Spark cũ được chuyển sang
    thư mục lịch sử trước khi job ghi (`run_all.py` `upload_hdfs`, `archive_hdfs`).
  - Sửa mục 2.6 và 3.6.1: biến đổi log áp dụng cả cho burst_rate (`features_common.LOG_FEATURES`).
- Script dựng: khối SQL đổi sang cỡ 8, căn trái, bỏ thụt dòng đầu. Cỡ 10 cũ làm Word ngắt giữa dòng.
- Quét cuối: `check_report_style.py` báo 0 vi phạm trên md và docx, chạy sau khi Word cập nhật mục lục.
- Word và PDF: `doc/BaoCao_Nhom.docx`, `doc/BaoCao_Nhom.pdf`, 60 trang, mục lục có số trang. Đã xem ảnh trang
  bìa, lịch làm việc, mục lục, Bảng 3.7, 3.10, 3.11, 3.12, Hình 3.6, 3.9, hai khối SQL, tài liệu tham khảo.
- Model, `model_meta.json`, `metrics_*.json` không đổi trong `git status`.
- Số liệu cần dùng lại trên slide ở phiên 05: NASA 1.891.715 dòng, 6 dòng loại, silver 1.891.709; mô phỏng
  1.065.283 dòng, 2,72 % tấn công; tập bẩn 8.121 dòng, 179 loại, 13/13 khớp; pipeline HDFS 9 bước 440,0 giây;
  238.295 và 358.687 cửa sổ; P 0,720, R 0,998, F1 0,836, PR AUC 0,998, θ 7,4929, k = 2; luật ngưỡng R 0,368;
  tỷ lệ lỗi 0,58 % và 9,55 %, 9 giờ đột biến NASA; Parquet nhanh hơn JSONL 5,10 lần, nhỏ hơn 6,85 lần; cảnh
  báo 2.069 và 2.423; streaming DDoS 14,4 giây, dò quét 16,4 giây, traffic thường không đạt với 5 cửa sổ báo nhầm.
- Ghi chú cho phiên 05: README chưa có lệnh chạy `error_analytics.py` mà phụ lục bước 6 dẫn tới.
