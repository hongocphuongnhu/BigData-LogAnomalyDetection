---
title: "Hoàn thiện đồ án bám sát đề tài 13 trước hạn nộp"
description: "Gia cố 4 điểm yếu có thể bị trừ điểm (HDFS, làm sạch, Spark SQL thống kê lỗi, bằng chứng hiệu năng) rồi cập nhật báo cáo, slide trong 5 phiên làm việc."
status: completed
priority: P1
effort: "khoảng 8h, chia 5 phiên (3 phiên code ngày 05/12, 2 phiên tài liệu ngày 06/12)"
branch: nhu/hoan-thien-de-bai
tags: [infra, spark, hdfs, docs]
blockedBy: []
blocks: []
created: 2026-12-05
---

# Hoàn thiện đồ án bám sát đề tài 13

## Mục tiêu

Hệ thống đã đủ 5 thành phần của đề tài 13. Plan này **không thêm tính năng ngoài đề**. Nó chỉ sửa
những chỗ giảng viên có thể hỏi vặn và trừ điểm, rồi đưa bằng chứng vào báo cáo:

| # | Điểm yếu hiện tại | Tiêu chí rubric bị ảnh hưởng | Phiên sửa |
|---|---|---|---|
| 1 | Làm sạch log mô phỏng chưa có bằng chứng: dữ liệu sinh ra không có dòng lỗi nào, chưa có bảng trước/sau, chưa có file số liệu | Lưu trữ và xử lý dữ liệu (2,0) | 01 |
| 2 | Spark job chủ yếu đọc/ghi thư mục local; HDFS chỉ nhận bản sao bằng `hdfs dfs -put` | Lưu trữ và xử lý dữ liệu (2,0) | 02 |
| 3 | "Thống kê lỗi" chỉ có trên Kibana; Spark chưa có phần phân tích lỗi; không có Spark SQL | Lưu trữ, xử lý/phân tích (2,0), Mô hình/công nghệ (2,5) | 03 |
| 4 | Chưa có số đo cho lý do chọn Parquet + phân vùng (báo cáo tự ghi "không phải benchmark") | Lưu trữ và xử lý dữ liệu (2,0) | 03 |
| 5 | Báo cáo thiếu mục "lịch làm việc hằng tuần", còn placeholder `[[....]]`, thiếu phần đặc điểm Big Data | Trình bày báo cáo (1,0), Phân công nhóm (1,0) | 04 |
| 6 | Slide, kịch bản demo, README chưa có các phần mới; vài chỗ tài liệu lệch cấu hình thật | Trình bày (1,0), Trực quan hóa (2,5) | 05 |

## Những gì cố ý KHÔNG làm

| Đề xuất | Lý do không làm |
|---|---|
| Thêm worker/DataNode thứ 2, Kafka, Jupyter | Đề tài không yêu cầu. Máy có 15,7 GB RAM, stack đã dùng 6–7 GB. Còn 1 ngày, thêm container dễ làm hỏng demo đang chạy được |
| Đổi hoặc huấn luyện lại mô hình | Model và số liệu đánh giá đã chốt, đã nằm trong báo cáo và slide. Đổi lúc này buộc phải viết lại chương 4 và rủi ro lệch số |
| Gửi cảnh báo qua Telegram/Discord | Đề chỉ yêu cầu "cảnh báo sự kiện bất thường". Luật Kibana + trang demo đã đáp ứng. Telegram cần tự tạo bot, cần mạng ở phòng bảo vệ, thêm một điểm có thể hỏng khi demo |

## Các phiên

| Phiên | File | Ngày | Nội dung | Thời lượng | Trạng thái |
|---|---|---|---|---|---|
| 01 | [phase-01-lam-sach-co-bang-chung.md](phase-01-lam-sach-co-bang-chung.md) | 05/12 | Bộ sinh chèn lỗi có kiểm soát; ingest chuẩn hóa, phân loại lỗi, bảng trước/sau, kiểm tra lại tập sạch | 1,5h | completed |
| 02 | [phase-02-pipeline-tren-hdfs.md](phase-02-pipeline-tren-hdfs.md) | 05/12 | Chạy toàn bộ batch đọc/ghi trực tiếp `hdfs://`, export ES từ HDFS, ghi bằng chứng | 1,5h (gồm ~1h chờ job) | completed |
| 03 | [phase-03-spark-sql-thong-ke-loi.md](phase-03-spark-sql-thong-ke-loi.md) | 05/12 | Spark SQL thống kê lỗi + giờ lỗi tăng đột biến; đối chứng DataFrame và RDD; đo JSON so với Parquet | 1,5h | completed |
| 04 | [phase-04-bao-cao-word.md](phase-04-bao-cao-word.md) | 05–06/12 | Viết mới báo cáo, 3 lượt, mỗi lượt một cuộc trò chuyện. A: chuẩn bị (ảnh, script dựng, script quét dấu, bảng số liệu nguồn, dàn ý). B: viết mới toàn văn. C: đối chiếu số liệu, quét dấu, xuất Word và PDF | 3,5h | completed (lượt A, A2, B xong 05/12; lượt C xong 06/12) |
| 05 | [phase-05-slide-demo-tong-duyet.md](phase-05-slide-demo-tong-duyet.md) | 06/12 | Slide, kịch bản demo, README; chạy thử demo; commit và đẩy lên GitHub | 1,5h | completed (06/12, một file slide chung) |

Thứ tự bắt buộc: 01 → 02 → 03 → 04 → 05. Phiên 02 chạy ingest bằng code đã sửa ở phiên 01, nên chỉ
phải chạy pipeline lớn **một lần**.

## Cách chạy mỗi phiên để tiết kiệm token

Mỗi phiên mở **cuộc trò chuyện mới** (gõ `/clear`), dán nguyên tin nhắn của phiên đó (xem mục
"Tin nhắn mở đầu từng phiên" ngay dưới), chờ xong rồi mới sang phiên sau. Không làm hai phiên trong
một cuộc trò chuyện.

Quy tắc chung mà mọi tin nhắn đã nhắc lại:
- AI chỉ đọc file trong mục "Đọc trước" của phase. Không đọc `doc/` (trừ những file phiên 04, 05 liệt kê),
  `doc/THBigData/`, `plans/` cũ, file `.docx/.pdf/.pptx`.
- Job Spark dài chạy nền, ghi log ra `data/logs/`. Chỉ xem dòng tóm tắt, không in cả log.
- Cuối phiên điền mục "Kết quả bàn giao". Phiên sau chỉ đọc mục này, không đọc lại code hay log.

## Tin nhắn mở đầu từng phiên

**Phiên 01** (hôm nay)

```text
Thực hiện phiên 01 của plan trong plans/261205-1552-hoan-thien-theo-de-bai/. Đọc plan.md và phase-01-lam-sach-co-bang-chung.md, chỉ đọc thêm các file trong mục "Đọc trước" của phase; không đọc doc/, doc/THBigData/, plans cũ. Mình làm một mình, không cần liên hệ ai. Đầu tiên kiểm tra Docker bằng `docker compose ps`, chưa chạy thì `docker compose up -d`. Làm đúng các bước và kiểm tra đủ "Tiêu chí đạt"; job Spark chạy nền, chỉ xem dòng tóm tắt. Xong thì điền "Kết quả bàn giao", cập nhật bảng trạng thái trong plan.md, tạo nhánh nhu/hoan-thien-de-bai nếu chưa có và commit cục bộ (không push). Cuối cùng báo ngắn gọn bằng tiếng Việt: đã làm gì, tiêu chí nào đạt, tiêu chí nào chưa.
```

**Phiên 02** (hôm nay)

```text
Thực hiện phiên 02 của plan trong plans/261205-1552-hoan-thien-theo-de-bai/. Đọc plan.md, mục "Kết quả bàn giao" của phase-01 và toàn bộ phase-02-pipeline-tren-hdfs.md, chỉ đọc thêm các file trong mục "Đọc trước" của phase; không đọc doc/, plans cũ. Mình làm một mình, không cần liên hệ ai. Kiểm tra Docker đang chạy. Pipeline chạy khoảng 1 tiếng: chạy nền và theo dõi bằng dòng tóm tắt. Nếu số dòng lệch "Số liệu chính thức" trong plan.md thì dừng, không export, báo mình. Tuyệt đối không chạy detect_anomalies.py --source sim. Xong thì điền "Kết quả bàn giao", cập nhật bảng trạng thái trong plan.md, commit cục bộ trên nhánh nhu/hoan-thien-de-bai (không push). Cuối cùng báo ngắn gọn bằng tiếng Việt: đã làm gì, tiêu chí nào đạt, tiêu chí nào chưa.
```

**Phiên 03** (hôm nay)

```text
Thực hiện phiên 03 của plan trong plans/261205-1552-hoan-thien-theo-de-bai/. Đọc plan.md, mục "Kết quả bàn giao" của phase-02 và toàn bộ phase-03-spark-sql-thong-ke-loi.md, chỉ đọc thêm các file trong mục "Đọc trước" của phase; không đọc doc/, plans cũ. Mình làm một mình, không cần liên hệ ai. Kiểm tra Docker đang chạy. Làm job error_analytics.py và hình trước; phần benchmark_storage.py (P2) làm sau cùng. Job Spark chạy nền, chỉ xem dòng tóm tắt. Xong thì điền "Kết quả bàn giao", cập nhật bảng trạng thái trong plan.md, commit cục bộ trên nhánh nhu/hoan-thien-de-bai (không push). Cuối cùng báo ngắn gọn bằng tiếng Việt: đã làm gì, tiêu chí nào đạt, tiêu chí nào chưa.
```

**Phiên 04** (ngày mai)

```text
Thực hiện phiên 04 của plan trong plans/261205-1552-hoan-thien-theo-de-bai/. Đọc plan.md, mục "Kết quả bàn giao" của phase-01, 02, 03 và toàn bộ phase-04-bao-cao-word.md, chỉ đọc thêm các file trong mục "Đọc trước" của phase (được đọc doc/bao-cao-nhom.md và doc/de-bai-va-rubric.md); không đọc file .docx/.pdf/.pptx, doc/THBigData/, plans cũ. Mình làm một mình, không cần liên hệ ai. Hỏi mình các câu ở mục "Hỏi Như ngay đầu phiên" trong MỘT lần hỏi duy nhất, rồi làm tiếp không dừng. Không sửa số liệu mô hình ở chương 4. Xong thì xuất Word/PDF, điền "Kết quả bàn giao", cập nhật bảng trạng thái trong plan.md, commit cục bộ trên nhánh nhu/hoan-thien-de-bai (không push). Cuối cùng báo ngắn gọn bằng tiếng Việt: đã sửa những mục nào, file Word/PDF ở đâu.
```

**Phiên 05** (ngày mai)

```text
Thực hiện phiên 05 của plan trong plans/261205-1552-hoan-thien-theo-de-bai/. Đọc plan.md, mục "Kết quả bàn giao" của phase-01 đến 04 và toàn bộ phase-05-slide-demo-tong-duyet.md, chỉ đọc thêm các file trong mục "Đọc trước" của phase; không đọc file .docx/.pdf/.pptx, doc/THBigData/, plans cũ. Mình làm một mình, không cần liên hệ ai. Hỏi mình câu về slide ở đầu phiên trong MỘT lần hỏi, rồi làm tiếp. Kiểm tra Docker đang chạy trước bước tổng duyệt demo. Xong thì điền "Kết quả bàn giao", đặt status completed trong plan.md, commit cục bộ. Hỏi mình trước khi push và tạo PR. Cuối cùng báo ngắn gọn bằng tiếng Việt: danh sách file cần nộp Classroom và điều cần nhớ khi bảo vệ.
```

## Bất biến cho mọi phiên

- **Không chạy `detect_anomalies.py --source sim`.** Lệnh này ghi đè model đã chốt
  (`data/gold/models/kmeans_core`, `data/reports/model_meta.json`) và số liệu `metrics_sim.json`.
  Cuối mỗi phiên, `git status` không được có thay đổi ở hai đường dẫn đó.
- Không sửa contract (`contracts/`, `FIELD_ORDER`, `HTTP_ACCESS_LOG_SCHEMA`). Không đổi tên luật Kibana
  `Nhu - New anomaly detected`. Không sửa `stream_detect.py`, `console/`, trừ khi phase ghi rõ.
- Theo CLAUDE.md: Spark job submit lên `spark://spark-master:7077`, đường dẫn trong container; comment code
  tiếng Việt không dấu; generator chỉ dùng stdlib, mọi ngẫu nhiên qua `random.Random` truyền vào.
- Job mới phải chạy được cả trên local lẫn HDFS (đường dẫn nhận qua tham số).
- Không bịa số liệu. Mọi con số đưa vào báo cáo phải có file kết quả trong `data/reports/`.
- Commit cục bộ cuối mỗi phiên trên nhánh `nhu/hoan-thien-de-bai`, không cần hỏi. Chỉ push ở phiên 05,
  và phải hỏi Như trước khi push.

## Số liệu chính thức phải giữ nguyên (dùng để phát hiện hồi quy)

| Đại lượng | Giá trị |
|---|---|
| NASA: dòng đọc / silver / loại | 1.891.715 / 1.891.709 / 6 (5 `malformed_request`, 1 `malformed_line`) |
| Mô phỏng: silver | 1.065.283 dòng, 0 trùng, 0 lỗi |
| Cửa sổ đặc trưng | simulator 238.295; NASA 358.687 |
| Model triển khai | KMeans CORE, k = 2, θ = 7,4929; P 0,720, R 0,998, F1 0,836, PR-AUC 0,998 |

Số cảnh báo NASA phụ thuộc lần fit lại, nên được phép đổi. Ghi số của lần chạy cuối ở phiên 02.

## Người thực hiện

Như làm toàn bộ plan một mình, không cần liên hệ hay chờ ai. Được sửa mọi file, kể cả file trước đây
thuộc phần batch; chỉ cần tuân thủ mục Bất biến ở trên.

## Rủi ro

| Rủi ro | Cách xử lý |
|---|---|
| Chạy pipeline HDFS lâu hoặc thiếu RAM (worker 2 lõi, 2 GB) | Chạy nền, tắt project Docker khác; nếu job NASA lỗi OOM thì tăng `--partitions` của `ingest_nasa.py` trước khi tăng RAM |
| Sửa ingest làm đổi số dòng silver của dữ liệu chính | Phiên 01 có bước hồi quy trên dữ liệu sạch; phiên 02 so với bảng số liệu chính thức ở trên |
| Demo bị hỏng do sửa code | Phiên 05 chạy lại kịch bản DDoS trên trang demo trước khi commit |
| Hết thời gian | Phần đo hiệu năng ở phiên 03 là P2: bỏ được, báo cáo vẫn đủ ý |
