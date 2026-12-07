# Hướng dẫn review nhánh `nhu/hoan-thien-de-bai` (07/12/2026)

Tài liệu cho người review và AI hỗ trợ review. Đọc file này trước, rồi mới xem diff.

## Phạm vi

- So với `origin/main` (`d8afdfa`): `git log --oneline origin/main..nhu/hoan-thien-de-bai`.
- Commit đầu `f097bba Sửa giao diện dashboard` đã có trên `origin/nhu/demo`: giao diện console, `docker-compose.yml`,
  `kibana/dashboards.ndjson`.
- Các commit sau là đợt hoàn thiện theo đề bài, theo plan `plans/261205-1552-hoan-thien-theo-de-bai/`.
  Mỗi phase có mục "Kết quả bàn giao" ghi lại đã làm gì và số đo được.
- Mục tiêu: bám sát 5 yêu cầu của đề bài (`doc/de-bai-va-rubric.md`). Cố ý không làm: thêm worker, Kafka,
  đổi mô hình, cảnh báo qua Telegram.

## Thay đổi theo nhóm

| Nhóm | File chính | Nội dung |
|---|---|---|
| Làm sạch có kiểm chứng | `generator/dirty.py`, `generator/simulate.py` (`--dirty-rate`), `jobs/ingest_http_access.py`, `scripts/verify_dirty_demo.py` | Bộ sinh log chèn dòng bẩn có đáp án (manifest). Ingest chuẩn hóa một số cột, phân loại lý do loại dòng, bỏ trùng, kiểm tra lại sau khi làm sạch, `--dq-report`. Kết quả so với đáp án trong `data/reports/dq_sim_dirty_demo*.json` |
| Pipeline chạy trên HDFS | `scripts/run_all.py` (`--lake hdfs`), `jobs/verify_lake.py`, `jobs/score_demo_batch.py` (`--features-path`, `--gold-root`) | Toàn bộ batch đọc và ghi `hdfs://namenode:9000/lake`, export Elasticsearch đọc từ HDFS. Có kiểm tra số dòng chính thức trước khi export. Bằng chứng `data/reports/hdfs_pipeline.json`, `hdfs_fsck.txt` |
| Spark SQL thống kê lỗi | `jobs/error_analytics.py`, `analysis/error_stats_figures.py` | 7 câu `spark.sql` trên view `logs_all`: tỷ lệ lỗi, giờ lỗi đột biến theo z-score, top path và IP lỗi. Đối chứng với DataFrame API và RDD. Kết quả `data/reports/error_stats*` |
| Đo hiệu năng lưu trữ | `jobs/benchmark_storage.py`, `analysis/benchmark_figure.py` | Parquet so với JSONL, SQL so với DataFrame, lọc theo partition. `data/reports/benchmark*` |
| Kiểm thử streaming bằng mô hình | `scripts/run_realtime_model_check.py` | Gọi `verify_realtime.py --detector model` cho DDoS, dò quét, traffic thường. `data/reports/realtime_model_*.json`. Bài traffic thường **không đạt** (5 cửa sổ báo nhầm, giới hạn 2), được giữ nguyên |
| Hình và nhãn biểu đồ | `analysis/vizstyle.py`, `analysis/model_report.py`, `analysis/eda_nasa.py` | Chỉ đổi chữ trên hình (bỏ ngoặc, gạch, số kiểu Việt Nam), dữ liệu giữ nguyên |
| Báo cáo, slide, tài liệu | `doc/bao-cao-nhom.md`, `doc/BaoCao_Nhom.docx/.pdf`, `doc/Slide_Nhom.pptx/.pdf`, `doc/kich-ban-demo-*.md`, `doc/hieu-de-tai-trong-10-phut.md`, `README.md`, `CLAUDE.md`, `.env.example` | Báo cáo viết mới, số liệu lấy từ `plans/261205-1552-hoan-thien-theo-de-bai/so-lieu-bao-cao.md`. README có lệnh chạy mới. `.env.example` đặt worker 2 lõi |
| Công cụ dựng tài liệu | `scripts/build_bao_cao_nhom.cjs`, `check_report_style.py`, `build_slide_huit.py`, `check_slide_orphans.ps1`, `draw_architecture.cjs`, `capture_report_images.cjs`, `build_slide_nhom.cjs` | Không ảnh hưởng hệ thống. `doc/Slide_Nhom.pptx` hiện là bản dựng bằng `build_slide_huit.py` trên mẫu HUIT (file mẫu không nằm trong repo). `build_slide_nhom.cjs` và `doc/slide-nhom.json` là bản 21 slide trước đó |

## Điểm cần review kỹ

1. `jobs/ingest_http_access.py`: thứ tự kiểm tra lỗi, chỉ trim các cột `ts, method, cache_status, event_type,
   anomaly_label, ip` (giữ nguyên `path`, `user_agent` vì là dấu vết tấn công), số dòng NASA phải ra 1.891.709
   trên 1.891.715, 6 dòng bị loại.
2. `scripts/run_all.py --lake hdfs`: đường dẫn HDFS, bước kiểm tra số dòng trước khi export, không có bước nào
   huấn luyện lại mô hình.
3. `jobs/error_analytics.py`: SQL có khớp số trong `data/reports/error_stats.json` không.
4. Quy ước trong `CLAUDE.md` vẫn giữ: tắt `partitionColumnTypeInference`, `partitionOverwriteMode=dynamic`,
   đọc với schema cố định, mọi ngẫu nhiên trong generator đi qua `random.Random` theo `--seed`.

## Không được chạy khi review

- `jobs/detect_anomalies.py --source sim`: ghi đè `data/gold/models/kmeans_core` và `data/reports/model_meta.json`,
  làm lệch mọi số trong báo cáo. Mô hình chính thức: k = 2, θ = 7,4929, F1 0,836.
- Không đổi tên luật Kibana `Nhu - New anomaly detected`, `verify_realtime.py` tìm luật theo tên này.

## Cách kiểm tra nhanh

```bash
docker compose up -d --build
python -m py_compile jobs/*.py generator/*.py scripts/*.py analysis/*.py
python -m console.server                          # http://127.0.0.1:8765, 5 the ha tang xanh
```

Chạy lại kiểm chứng làm sạch: làm theo mục "Kiểm chứng làm sạch bằng log bẩn có đáp án" trong `README.md`
(sinh log bẩn, ingest có `--dq-report`, rồi `scripts/verify_dirty_demo.py manifest dq_report`).
`verify_lake.py` được `run_all.py --lake hdfs` gọi ở bước 4, không cần chạy riêng.

Số liệu chính thức để đối chiếu nằm trong `plans/261205-1552-hoan-thien-theo-de-bai/so-lieu-bao-cao.md`,
mỗi số có file nguồn trong `data/reports/`.

## Việc còn mở

- `scripts/verify_dashboard_import.py` tạo space Kibana thử nghiệm và không xóa. Nên xóa space sau khi kiểm tra.
- Precision 0,720 và báo nhầm trên streaming với traffic thường là hạn chế đã ghi trong báo cáo, chưa xử lý.
