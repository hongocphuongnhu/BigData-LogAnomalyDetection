# BigData-LogAnomalyDetection

Đồ án môn Nhập môn Big Data, đề tài 13: **Phân tích dữ liệu nhật ký hệ thống để phát hiện bất thường**.

Pipeline: log HTTP (NASA thật + simulator có nhãn) → **HDFS** (data lake bronze/silver/gold)
→ **Spark** (làm sạch, trích xuất đặc trưng, Spark SQL thống kê lỗi, KMeans + CBLOF) → **Elasticsearch** → **Kibana**
(dashboard thống kê lỗi + luật cảnh báo). Có thêm **Spark Structured Streaming** để cảnh báo thời gian thực
và trang demo tiếng Việt **Trung tâm giám sát**.

## Yêu cầu

- Docker Desktop (WSL2), cấp ≥ 8GB RAM cho Docker.
- Python 3.10+ trên máy host (simulator, script điều phối, trang demo; chỉ thư viện chuẩn).
  Vẽ hình trong `analysis/` cần thêm pandas, matplotlib.
- Máy demo chạy **1 worker Spark 2 lõi, 2 GB** (`SPARK_WORKER_CORES=2`, `SPARK_WORKER_MEMORY=2g` trong `.env`).
  Mọi số đo trong báo cáo dùng cấu hình này.

## Chạy nhanh (setup lần đầu)

```powershell
# 1. Cấu hình: copy rồi đặt KIBANA_ENCRYPTION_KEY thành chuỗi ngẫu nhiên >= 32 ký tự
Copy-Item .env.example .env

# 2. Build image Spark (có numpy/pandas + connector ES) và dựng stack
docker compose up -d --build

# 3. Sinh log mẫu + ingest bronze -> silver trên cluster Spark
python -m generator.simulate --minutes 30 --rate 2 --seed 7
.\scripts\submit.ps1 ingest_http_access.py

# 4. Kiểm tra toàn bộ: feature, rule, KMeans, HDFS, Elasticsearch -> in "SMOKE OK"
.\scripts\submit.ps1 smoke_test.py
```

Trên Git Bash / Linux / macOS, dùng `./scripts/submit.sh` thay cho `.\scripts\submit.ps1`.
Trong Git Bash phải đặt `MSYS_NO_PATHCONV=1` trước lệnh, nếu không đường dẫn `/opt/spark/...` bị đổi
thành đường dẫn Windows (lỗi `No FileSystem for scheme "C"`).

## Chạy toàn bộ đồ án trên HDFS (lệnh chuẩn)

```powershell
python -B scripts/run_all.py --batch --serve --lake hdfs
```

Lệnh này làm lần lượt:

1. Tải log NASA tháng 7/1995 nếu chưa có; sinh bộ log mô phỏng chính (1.440 phút, 12 request/giây,
   30 chiến dịch mỗi kiểu tấn công, seed 42) vào `data/bronze/demo_sim` nếu chưa có.
2. Đưa log thô lên `/lake/raw` và `/lake/bronze` bằng `hdfs dfs -put`. Đây là bước duy nhất dùng `-put`.
3. Chạy các job Spark, mọi đường dẫn là `hdfs://namenode:9000/lake/...`: `ingest_nasa.py`,
   `ingest_http_access.py` (silver + `_rejected`), `build_features.py` và `score_demo_batch.py` cho cả hai nguồn
   (gold: features, scores, alerts). Model mô phỏng đã chốt (`data/gold/models/kmeans_core`) chỉ được nạp,
   không huấn luyện lại.
4. Đếm lại số dòng từng tầng bằng `verify_lake.py`, so với số liệu chính thức, lệch thì dừng không export.
   Kết quả ghi `data/reports/hdfs_pipeline.json`, `hdfs_usage.txt`, `hdfs_fsck.txt`.
5. Export từ HDFS sang Elasticsearch (`logs-sim`, `logs-nasa`, `log-features`, `log-alerts`) rồi tạo
   dashboard và luật cảnh báo Kibana.

Trên máy demo mất khoảng 15 phút (batch 440 giây, export 463 giây). Log từng bước ở `data/logs/hdfs-*.log`.
Có thể tách hai phần: `--batch --lake hdfs` rồi `--serve --lake hdfs`.

Chạy từng job lẻ: `.\scripts\submit.ps1 <job.py> [tham số]`. Job nhận đường dẫn qua tham số nên chạy được
cả trên thư mục local (`/opt/spark/data/...`) lẫn HDFS.

### Thống kê lỗi bằng Spark SQL

```powershell
.\scripts\submit.ps1 error_analytics.py          # đọc silver trên HDFS, 7 câu spark.sql, đối chứng DataFrame và RDD
python analysis/error_stats_figures.py           # vẽ hình từ CSV vào data/reports/figures/
```

Kết quả: bảng Parquet ở `/lake/gold/error_stats/`, CSV ở `data/reports/error_stats/`,
tổng hợp ở `data/reports/error_stats.json` (câu SQL, tỷ lệ lỗi, giờ lỗi đột biến, kết quả đối chứng).
Job dừng với lỗi nếu bản SQL và bản DataFrame/RDD cho kết quả khác nhau.

### Đo hiệu năng lưu trữ

```powershell
.\scripts\submit.ps1 benchmark_storage.py        # JSONL vs Parquet, Spark SQL vs DataFrame, lọc partition vs event_time
python analysis/benchmark_figure.py
```

Chạy khi không có app Spark nào khác (tắt bộ phát hiện trên trang demo). Kết quả ở `data/reports/benchmark.csv`
(30 lần đo), `benchmark_summary.json`, hình `data/reports/figures/benchmark.png`. Đo trên một máy, chỉ minh họa.

### Kiểm chứng làm sạch bằng log bẩn có đáp án

```powershell
python -m generator.simulate --minutes 60 --rate 2 --seed 7 --dirty-rate 0.03 --out-dir data/bronze/dirty_demo
.\scripts\submit.ps1 ingest_http_access.py --bronze-path /opt/spark/data/bronze/dirty_demo `
  --silver-path /opt/spark/data/silver/dirty_demo --rejected-path /opt/spark/data/silver/_rejected/dirty_demo `
  --dq-report /opt/spark/data/reports/dq_sim_dirty_demo.json
python scripts/verify_dirty_demo.py data/bronze/dirty_demo/_dirty_manifest.json data/reports/dq_sim_dirty_demo.json
```

`--dirty-rate` chèn dòng lỗi có kiểm soát và ghi đáp án `_dirty_manifest.json`. Dòng cuối in
`DIRTY DEMO PASS` khi ingest phát hiện đúng từng loại lỗi; kết quả ghi `data/reports/dq_sim_dirty_demo_check.json`.

### Không chạy lại mô hình

`detect_anomalies.py --source sim` và `scripts/run_batch.sh` (nhánh batch đầy đủ, có bước huấn luyện, chỉ có
bản `.sh`) **huấn luyện lại và ghi đè** model đã chốt (`data/gold/models/kmeans_core`), `data/reports/model_meta.json`
và `metrics_sim.json`. Số liệu trong báo cáo dựa trên model này, nên không chạy hai lệnh trên.

## Giao diện

| Dịch vụ | URL |
|---|---|
| Spark Master UI | http://localhost:8080 |
| Spark Worker UI | http://localhost:8081 |
| Spark job đang chạy | http://localhost:4040 |
| HDFS NameNode UI (xem `/lake`) | http://localhost:9870/explorer.html#/lake |
| Elasticsearch | http://localhost:9200 |
| Kibana | http://localhost:5601 |

Nếu cổng bị project khác chiếm, đổi `SPARK_*_PORT` trong `.env`.

## Trung tâm giám sát (trang demo tiếng Việt)

Một trang web tiếng Việt gom cả hệ thống, kể theo chủ đề "trang báo điện tử bị tấn công".
Chỉ cần Python 3 (thư viện chuẩn), chạy từ gốc repo khi stack Docker đã lên và đã nạp dữ liệu (lệnh chuẩn ở trên):

```powershell
python -m console.server        # mở http://127.0.0.1:8765  (Ctrl+C để dừng)
```

| Vùng | Làm gì |
|---|---|
| 1. Hạ tầng | Trạng thái Spark, HDFS, Elasticsearch, Kibana đọc từ API thật, mỗi thẻ có nút mở giao diện gốc |
| 2. Mô phỏng tấn công | Bật bộ phát hiện (Spark Streaming, 2 lõi CPU), chọn kịch bản Bình thường / Dò quét / Chèn SQL / Dò mật khẩu / DDoS rồi bấm Chạy. Trang hiện số IP bị cảnh báo và độ trễ phát hiện |
| 3. Cảnh báo | Từng cảnh báo được giải thích bằng câu tiếng Việt, so với mức bình thường; lọc theo nguồn (thời gian thực / lô mô phỏng / NASA) và nhãn mô phỏng |
| 4. Kiểm tra tự động | Chạy `scripts/verify_realtime.py` và báo **Đạt / Không đạt** kèm độ trễ, số cảnh báo trước/sau khởi động lại, lịch sử luật Kibana (mỗi lượt 4–5 phút) |
| 5. Dashboard | Nhúng hai dashboard Kibana, tự làm mới mỗi 10 giây |

Thứ tự bấm khi demo: 1 (tất cả xanh) → 2 (Bật, chờ "Sẵn sàng" khoảng 30 giây, chạy DDoS) → 3 (cảnh báo mới
hiện ở tab Thời gian thực) → 5 → **Dừng** ở mục 2. Mục 4 nên chạy trước giờ trình bày và chỉ mở bảng lịch sử.
Kịch bản đầy đủ: [doc/kich-ban-demo-bao-ve-do-an.md](doc/kich-ban-demo-bao-ve-do-an.md).

Xử lý sự cố:

- **Bộ phát hiện "Đang khởi động" mãi / báo cụm bận**: worker chỉ có 2 lõi và bộ phát hiện cần cả 2. Một job
  Spark khác đang giữ lõi (xem thẻ Tác vụ Spark). Chờ job đó xong hoặc tắt nó.
- **Đóng cửa sổ server khi stream đang chạy**: driver Spark trong container vẫn sống. Mở lại server, nó tự dọn
  (`pkill -f stream/console/checkpoint` trong `spark-master`). Driver cũng tự tắt sau 10 phút.
- **Không bấm được Kiểm tra tự động**: hãy Dừng mô phỏng trước; bài kiểm tra tự chạy bộ phát hiện riêng và cần
  toàn bộ lõi của worker.
- Nhật ký tiến trình nằm ở `data/stream/console/` (`stream.log`, `run-*.log`, `check-*.log`, `checks.jsonl`).

## Thời gian thực chạy bằng lệnh

```powershell
# Terminal 1: giữ job chạy cho đến khi kết thúc demo (mặc định dùng model đã chốt nếu đủ artifact)
.\scripts\submit.ps1 stream_detect.py

# Terminal 2: traffic thường trước, DDoS bắt đầu sau 20 giây
python -m generator.stream_simulate --attack ddos --attack-after 20 --duration 120
```

Mở [Tổng quan log](http://localhost:5601/app/dashboards#/view/nhu-log-overview) và
[Bất thường & cảnh báo](http://localhost:5601/app/dashboards#/view/nhu-anomaly-alerts).
Dashboard batch lưu time range theo dữ liệu lịch sử; dashboard live refresh 10 giây.
Luật Kibana chạy mỗi 30 giây và ghi action vào `alert-history`.
`--detector model` buộc báo lỗi nếu thiếu hoặc sai artifact; `detector=rule_fallback` trong cảnh báo nghĩa là
đang dùng luật dự phòng thay cho model.

Kiểm thử tự động (mỗi bài tự bật stream riêng, cần worker rảnh):

```powershell
python -B scripts/run_realtime_model_check.py --attack ddos    # ghi data/reports/realtime_model_ddos.json
python -B scripts/run_realtime_model_check.py --attack scan
python -B scripts/run_realtime_model_check.py --attack none
python -B scripts/verify_dashboard_import.py
.\scripts\submit.ps1 verify_serving_contract.py
```

Kết quả bằng mô hình ngày 05/12/2026: DDoS cảnh báo đầu sau 14,4 giây, 21/21 IP tấn công bị cảnh báo,
105 cảnh báo trước và sau khởi động lại; dò quét 16,4 giây. Bài traffic thường 180 giây **không đạt**:
5 cửa sổ báo nhầm của một IP (giới hạn 2), do ngưỡng chưa hiệu chỉnh cho cửa sổ trượt.

## Tài liệu

| File | Nội dung |
|---|---|
| `doc/BaoCao_Nhom.docx`, `doc/BaoCao_Nhom.pdf` | Báo cáo nhóm, dựng từ `doc/bao-cao-nhom.md` bằng `node scripts/build_bao_cao_nhom.cjs` |
| `doc/Slide_Nhom.pptx`, `doc/Slide_Nhom.pdf` | Slide thuyết trình chung, dựng từ `doc/slide-nhom.json`, `slide-phan-nhu.json`, `slide-phan-dinh.json` bằng `node scripts/build_slide_nhom.cjs` |
| `doc/kich-ban-demo-bao-ve-do-an.md` | Kịch bản demo 8 phút, số liệu dùng khi nói, câu hỏi phản biện |
| `doc/hieu-de-tai-trong-10-phut.md` | Tóm tắt đề tài để ôn |
| `doc/demo-live.webm` | Video demo dự phòng (ghi 13/10/2026, khi streaming còn dùng luật dự phòng) |
| `data/reports/` | Mọi file số liệu và hình dùng trong báo cáo |

Script dựng Word và slide dùng thư viện Node trong `data/raw/tools/node_modules` (không commit).

## Xử lý sự cố

- **`port is already allocated`**: đổi cổng trong `.env` hoặc tắt project Docker khác đang chạy.
- **Container bị kill / ES chết**: thiếu RAM. Giảm `SPARK_WORKER_MEMORY`, hoặc tăng `memory=` trong `%UserProfile%\.wslconfig`.
- **HDFS báo safe mode**: chờ khoảng 30s sau khi `namenode` khởi động.
- **Job treo WAITING**: một app Spark khác đang giữ lõi. Xem http://localhost:8080, tắt app đó
  (`docker compose exec -T spark-master pkill -f <đường dẫn checkpoint>` với stream).
- HDFS chỉ có một DataNode nên replication là 1. Không cần reset volume hoặc xóa checkpoint để demo;
  dùng cặp input/checkpoint mới nếu muốn một phiên dữ liệu riêng.
