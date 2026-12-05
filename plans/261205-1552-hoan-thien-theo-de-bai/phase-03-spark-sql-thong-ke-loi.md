---
phase: 3
title: "Spark SQL thống kê lỗi, đối chứng DataFrame/RDD, đo JSON so với Parquet"
status: completed
priority: P1 (phần đo hiệu năng là P2)
effort: 1.5h
dependencies: [2]
---

# Phiên 03: Thống kê lỗi bằng Spark SQL và bằng chứng hiệu năng

## Vì sao

Đề yêu cầu "dashboard **thống kê lỗi**". Hiện chỉ Kibana đếm lỗi, Spark chưa có bước phân tích lỗi nào,
và cả repo không có Spark SQL. Phiên này thêm một job phân tích lỗi bằng Spark SQL trên silver HDFS. Kết
quả gồm bảng và hình để đưa vào báo cáo, kèm một phát hiện bất thường đơn giản ở cấp hệ thống: **giờ có
tỷ lệ lỗi tăng đột biến**. Phát hiện này bổ sung cho mô hình KMeans vốn làm ở cấp IP.

Ngoài ra, đối chứng cùng một bảng bằng DataFrame API và RDD (map/reduceByKey) để chứng minh kết quả nhất
quán. Đo thời gian JSON so với Parquet để có số liệu cho lý do chọn định dạng lưu trữ.

## Đọc trước (chỉ những file này)

- `plan.md` mục Bất biến; "Kết quả bàn giao" của phase 02 (đường dẫn HDFS, số dòng).
- `jobs/features_common.py`: chỉ phần hằng số đường dẫn (`DATA_ROOT`, `HDFS_ROOT`, `REPORTS_DIR`).
- `analysis/vizstyle.py`: để vẽ hình cùng phong cách với các hình hiện có.

Schema silver đã biết, không cần đọc lại job ingest:
- **NASA:** `event_time, ip, method, path, protocol, status_code, bytes_out, bytes_missing, request_inconsistent, dt, hour`.
- **Mô phỏng:** 16 trường contract, cộng `event_time, ingested_at, source_file, dt, hour`.

## Việc cần làm

### 1. `jobs/error_analytics.py` (tạo mới)

Tham số đường dẫn:
- `--nasa-silver`, `--sim-silver`: mặc định `hdfs://namenode:9000/lake/silver/{nasa_access,demo_sim}`.
- `--gold-out`: mặc định `hdfs://namenode:9000/lake/gold/error_stats`.
- `--report-dir`: mặc định `/opt/spark/data/reports/error_stats`.

Các bước:
1. Đọc hai silver, chiếu về cột chung `source, event_time, ip, method, path, status_code, bytes_out`.
   Bản mô phỏng giữ thêm `anomaly_label, cache_status, latency_ms`.
2. `createOrReplaceTempView`: `logs_nasa`, `logs_sim`, `logs_all` (union theo cột chung).
   In `printSchema()` của `logs_all` vào log để làm bằng chứng.
3. Các bảng bằng **`spark.sql(...)`**. Mỗi câu SQL để thành hằng chuỗi có tên, để báo cáo trích được nguyên văn.

| Bảng | Nội dung |
|---|---|
| A `status_summary` | Theo source: tổng request, số 2xx/3xx/4xx/5xx, tỷ lệ lỗi = (4xx + 5xx) / tổng |
| B `hourly_errors` | Theo source × `date_trunc('hour', event_time)`: requests, errors_4xx, errors_5xx, error_rate. Thêm `z_score` của error_rate trong cùng source bằng `AVG/STDDEV OVER (PARTITION BY source)`. Thêm `is_spike` = z ≥ 3 và requests ≥ 50 |
| C `top_404_paths` | Top 10 path trả 404 theo source |
| D `top_error_ips` | Top 10 IP có nhiều 4xx + 5xx nhất theo source, kèm tỷ lệ lỗi của IP đó |
| E `top_5xx_paths` | Top 10 path trả 5xx theo source |
| F `by_label` (chỉ mô phỏng) | Theo `coalesce(anomaly_label, 'normal')`: requests, số IP (`COUNT(DISTINCT ip)`), tỷ lệ 4xx, 401, 5xx, cache MISS, latency trung bình |

4. **Đối chứng:**
   - **DataFrame API.** Viết lại bảng B bằng `groupBy`/`agg` + `Window`. Làm tròn cột số 9 chữ số ở cả
     hai bản rồi so bằng `exceptAll` hai chiều. Kết quả phải ra 0 dòng khác nhau và cùng số dòng.
   - **RDD.** Đếm request theo `status_code` của NASA bằng `rdd.map(lambda r: (r.status_code, 1)).reduceByKey(add)`.
     So với `SELECT status_code, COUNT(*) … GROUP BY` và kết quả phải bằng nhau từng mã.
   - Hai phép đối chứng sai thì job `raise`.
5. **Ghi kết quả:**
   - Bảng Parquet lên `--gold-out/<bảng>` trên HDFS.
   - Bảng nhỏ đã `collect()` thì ghi CSV bằng module `csv` vào `--report-dir`. Không dùng Spark CSV vì nó
     tạo thư mục part-file.
   - `data/reports/error_stats.json` gồm: các câu SQL, kết quả đối chứng (`sql_vs_dataframe_equal`,
     `rdd_vs_sql_equal`, số dòng so sánh), danh sách giờ `is_spike` của từng source, tỷ lệ lỗi tổng.

### 2. `analysis/error_stats_figures.py` (tạo mới, chạy trên host)

- Dùng pandas, chỉ đọc các CSV nhỏ ở trên, không đọc silver. Phong cách theo `vizstyle.py`.
- Ghi vào `data/reports/figures/`:
  - `errors_hourly_nasa.png`: tỷ lệ lỗi theo giờ của NASA, đánh dấu giờ đột biến.
  - `errors_status_by_source.png`: phân bố nhóm mã trạng thái theo nguồn.
  - `errors_by_label_sim.png`: tỷ lệ lỗi theo kiểu tấn công của log mô phỏng.

### 3. (P2, bỏ được nếu thiếu thời gian) `jobs/benchmark_storage.py` (tạo mới)

- **Truy vấn chuẩn:** đếm request và lỗi theo giờ và nhóm mã trạng thái trên dữ liệu mô phỏng
  1.065.283 dòng. Kết thúc bằng `collect()` bảng nhỏ.
- **Ba phép so sánh**, cùng dữ liệu, cùng cấu hình, đọc trên HDFS:

| Phép so sánh | Biến thể |
|---|---|
| Định dạng | bronze JSONL (schema cố định) / silver Parquet |
| API | Spark SQL / DataFrame API, trên Parquet |
| Lọc partition | Parquet lọc `hour = '12'` (partition pruning) / Parquet lọc theo `event_time` cùng khung giờ (phải quét hết) |

- **Quy trình đo:** `spark.catalog.clearCache()`, không cache. Mỗi biến thể chạy khởi động 1 lần,
  không tính. Sau đó đo 5 lần, luân phiên thứ tự hai biến thể giữa các lượt. Đo bằng
  `time.perf_counter()` từ lúc tạo truy vấn tới khi `collect()` xong.
- **Kết quả:**
  - `data/reports/benchmark.csv` (`comparison, variant, run, seconds`).
  - `data/reports/benchmark_summary.json`: trung vị từng biến thể, tỷ số chậm/nhanh, và dung lượng
    bronze/silver từ `hdfs_pipeline.json`.
  - Hình `data/reports/figures/benchmark.png`.
- Ghi rõ trong summary: đo trên 1 máy, 1 worker 2 lõi, chỉ mang tính minh họa.

## Chạy

```bash
./scripts/submit.sh error_analytics.py
python analysis/error_stats_figures.py
./scripts/submit.sh benchmark_storage.py      # P2
```

`submit.sh` chưa truyền `spark.hadoop.dfs.replication=1`. Nếu job ghi lên HDFS báo thiếu replica,
thêm `--conf spark.hadoop.dfs.replication=1` vào `scripts/submit.sh` và `scripts/submit.ps1`.

## Tiêu chí đạt

- [x] `error_stats.json`: `sql_vs_dataframe_equal` = true, `rdd_vs_sql_equal` = true.
- [x] Tổng request bảng A bằng số dòng silver: NASA 1.891.709, mô phỏng 1.065.283.
- [x] Có ít nhất 3 hình mới trong `data/reports/figures/`. Hình có tiêu đề, nhãn trục, đơn vị.
- [x] Bảng Parquet tồn tại trên HDFS (`hdfs dfs -ls /lake/gold/error_stats`).
- [x] (P2) `benchmark.csv` có đủ 3 phép so sánh × 2 biến thể × 5 lần = 30 dòng.
- [x] `git status` không đổi model, metadata, metrics. Commit cục bộ.

## Kết quả bàn giao (điền khi xong)

Lệnh đã chạy (05/12): `MSYS_NO_PATHCONV=1 ./scripts/submit.sh error_analytics.py`,
`python analysis/error_stats_figures.py`, rồi (đã `docker stop` 3 container news-*, đo xong `docker start` lại)
`./scripts/submit.sh benchmark_storage.py` và `python analysis/benchmark_figure.py`. Log: `data/logs/error_analytics.log`,
`data/logs/benchmark_storage.log`. Cả hai job đọc silver/bronze trực tiếp từ `hdfs://namenode:9000/lake/...`.
`submit.sh` không cần thêm `dfs.replication`: ghi HDFS chạy bình thường.

- **Tỷ lệ lỗi tổng** (bảng A, `status_summary`; tổng request khớp số silver chính thức):

  | Nguồn | Request | 2xx | 3xx | 4xx | 5xx | Tỷ lệ lỗi (4xx + 5xx) |
  |---|---|---|---|---|---|---|
  | NASA | 1.891.709 | 1.701.534 | 179.200 | 10.899 | 76 | 0,58 % |
  | Mô phỏng | 1.065.283 | 932.824 | 30.725 | 74.689 | 27.045 | 9,55 % |

  **Giờ lỗi tăng đột biến** (bảng B, z ≥ 3 và ≥ 50 request; z tính trong cùng nguồn): NASA **9/662 giờ**,
  mô phỏng 0/25 giờ (chỉ 25 giờ, và traffic thường đã có 6,3 % 4xx + 2,0 % 5xx nên các đợt tấn công không
  đẩy tỷ lệ lỗi cả giờ lên tới z ≥ 3; phát hiện tấn công ở log mô phỏng là việc của KMeans cấp IP).
  3 giờ nổi bật của NASA (giờ UTC; tỷ lệ trung bình 0,59 %):
  1. 24/07/1995 07:00: 947 request, 29 lỗi 4xx, tỷ lệ 3,06 %, z = 6,65.
  2. 23/07/1995 07:00: 915 request, 27 lỗi 4xx, tỷ lệ 2,95 %, z = 6,35.
  3. 11/07/1995 05:00: 1.536 request, 36 lỗi 4xx, tỷ lệ 2,34 %, z = 4,72.

  Bảng F (mô phỏng, theo nhãn): brute_force 99,7 % là 401; scan 91,5 % 4xx; ddos 25 % 4xx + 25 % 5xx,
  latency trung bình 1.674 ms; sqli 18,2 % 5xx; mọi kiểu tấn công 100 % cache MISS (normal 28,5 %).
- **Đối chứng:** `sql_vs_dataframe_equal` = true (bảng B: 687 dòng cả hai bản, 0 dòng khác nhau theo
  `exceptAll` hai chiều sau khi làm tròn 9 chữ số). `rdd_vs_sql_equal` = true (NASA 7 mã trạng thái, tổng
  1.891.709, khớp từng mã: 200 1.701.534; 302 46.573; 304 132.627; 403 54; 404 10.845; 500 62; 501 14).
- **(P2) Benchmark** (1.065.283 dòng mô phỏng trên HDFS, 1 worker 2 lõi 2 GB, 1 lần khởi động + 5 lần đo,
  luân phiên thứ tự, không cache; hai biến thể của mỗi phép cho cùng kết quả):

  | Phép so sánh | Biến thể (trung vị) | Tỷ số chậm/nhanh |
  |---|---|---|
  | Định dạng | JSONL bronze 2,42 s / Parquet silver 0,47 s | ×5,10 |
  | API | Spark SQL 0,42 s / DataFrame API 0,41 s | ×1,02 (coi như bằng nhau: cùng Catalyst) |
  | Lọc 1 giờ | partition `dt/hour` 0,24 s / lọc theo `event_time` 0,33 s | ×1,37 |

  Dung lượng trên HDFS: bronze JSONL 555,3 MB (555.314.411 byte) / silver Parquet 81,0 MB (81.022.214 byte),
  gấp 6,85 lần. Lọc theo `event_time` vẫn được Parquet bỏ row group nhờ min/max, nhưng phải liệt kê và đọc
  footer mọi file, nên chênh lệch nhỏ. Số đo chỉ mang tính minh họa (đã ghi trong `benchmark_summary.json`).
- **File kết quả và hình** (cho phiên 04):
  - `data/reports/error_stats.json`: nguyên văn 7 câu SQL (khóa `sql`), kết quả đối chứng, giờ đột biến, tỷ lệ lỗi.
  - `data/reports/error_stats/{status_summary,hourly_errors,top_404_paths,top_error_ips,top_5xx_paths,by_label}.csv`.
  - Parquet trên HDFS: `/lake/gold/error_stats/<6 bảng trên>`.
  - `data/reports/benchmark.csv` (30 dòng), `data/reports/benchmark_summary.json`.
  - Hình: `data/reports/figures/errors_hourly_nasa.png`, `errors_status_by_source.png`,
    `errors_by_label_sim.png`, `benchmark.png`.
  - Code: `jobs/error_analytics.py`, `jobs/benchmark_storage.py`, `analysis/error_stats_figures.py`,
    `analysis/benchmark_figure.py`.
