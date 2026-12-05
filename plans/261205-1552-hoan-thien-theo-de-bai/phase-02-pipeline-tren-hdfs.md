---
phase: 2
title: "Chạy toàn bộ pipeline batch trực tiếp trên HDFS"
status: pending
priority: P1
effort: 1.5h (gồm khoảng 1h chờ job)
dependencies: [1]
---

# Phiên 02: Pipeline batch đọc và ghi trực tiếp trên HDFS

## Vì sao

Đề yêu cầu "lưu trữ dữ liệu trên HDFS hoặc Elasticsearch". Hiện tại mọi job batch (ingest, đặc trưng,
chấm điểm) đọc và ghi thư mục local `/opt/spark/data`, là bind mount. HDFS chỉ nhận bản sao qua
`hdfs dfs -put`, và Spark chỉ thật sự đọc HDFS ở bước export `logs-sim`.

Nếu giảng viên hỏi "Spark xử lý dữ liệu trên HDFS ở đâu" thì hiện chưa có câu trả lời mạnh. Phiên này
cho **mọi bước batch đọc từ `hdfs://` và ghi về `hdfs://`**, rồi export ES từ HDFS. Kết quả phải ra
đúng các số liệu chính thức trong `plan.md`.

## Đọc trước (chỉ những file này)

- `plan.md`: mục Bất biến và Số liệu chính thức.
- Mục "Kết quả bàn giao" của phase 01.
- `scripts/run_all.py`, `jobs/score_demo_batch.py`.
- Chỉ đọc hàm `parse_args` của `jobs/ingest_nasa.py`, `jobs/build_features.py`, `jobs/ingest_http_access.py`;
  phần `argparse` của `jobs/export_to_es.py`.

## Việc cần làm

### 1. `jobs/score_demo_batch.py`

Thêm tham số, mặc định giữ đúng đường dẫn local hiện tại để lệnh cũ vẫn chạy:
- `--features-path`: mặc định `/opt/spark/data/gold/features_{source}`.
- `--gold-root`: mặc định `/opt/spark/data/gold`, dùng cho `scores_*` và `alerts_*`.

Model mô phỏng vẫn load từ `MODEL_DIR` local, chỉ đọc, không ghi. Phần NASA vẫn ghi model phụ vào
`raw/setup` như cũ.

### 2. `scripts/run_all.py`: thêm `--lake {local,hdfs}`, mặc định `local`

**Khi `--batch --lake hdfs`:**

1. Tạo `/lake/{raw,bronze,silver,gold}` trên HDFS.
2. `upload_hdfs("raw/nasa", "raw")` và `upload_hdfs("bronze/demo_sim", "bronze")`. Đây là bước duy nhất
   dùng `-put`: đưa dữ liệu thô vào hồ.
3. Submit job, mọi đường dẫn đều là `hdfs://namenode:9000/lake/...`:
   - `ingest_nasa.py`: `--raw-path …/raw/nasa`, `--silver-path …/silver/nasa_access`,
     `--rejected-path …/silver/_rejected/nasa_access`, `--dq-report /opt/spark/data/reports/dq_nasa.json`.
   - `ingest_http_access.py`: `--bronze-path …/bronze/demo_sim`, `--silver-path …/silver/demo_sim`,
     `--rejected-path …/silver/_rejected/demo_sim`, `--dq-report /opt/spark/data/reports/dq_sim.json`.
   - `build_features.py --source nasa|sim`: `--silver-path` HDFS, `--gold-path …/gold/features_{source}`.
   - `score_demo_batch.py --source nasa|sim`: `--features-path` HDFS, `--gold-root …/gold`.
4. Chép model đã chốt lên `/lake/gold/models/kmeans_core` bằng `upload_hdfs("gold/models/kmeans_core", "gold/models")`.
   Bước này chỉ để lưu trữ, streaming vẫn load bản local.

**Khi `--serve --lake hdfs`:**
- **Không** upload `silver/demo_sim` local lên HDFS. Nhánh hiện tại làm việc này khi có `_DEMO_READY`,
  và nó sẽ đè lên silver vừa sinh trên HDFS.
- Export cả 4 loại từ HDFS: `logs-sim` từ `…/silver/demo_sim`, `logs-nasa` từ `…/silver/nasa_access`,
  `features`/`alerts` từ `…/gold/scores_*` và `…/gold/alerts_*`.
- Kiểm tra tồn tại bằng `hdfs dfs -test -e` thay vì `Path.rglob` local.

**Ghi bằng chứng.** Bấm giờ từng bước rồi ghi `data/reports/hdfs_pipeline.json`, gồm:
- Từng bước: `job`, `input`, `output`, `seconds`.
- Số dòng từng tầng: lấy bằng job nhỏ `jobs/verify_lake.py` (tạo mới), đọc từng đường dẫn HDFS rồi
  đếm `count()` và số partition `dt/hour`.
- Dung lượng từng tầng: `hdfs dfs -du -s` cho `raw`, `bronze`, `silver`, `gold`.

Đồng thời ghi lại `data/reports/hdfs_usage.txt` (`hdfs dfs -du -h /lake/*`) và `data/reports/hdfs_fsck.txt`
(`hdfs fsck /lake` phần tóm tắt).

## Chạy

```bash
docker compose up -d          # cho HDFS ra khoi safe mode (~30s) va ES healthy
ls data/bronze/demo_sim/_SUCCESS data/raw/nasa/NASA_access_log_Jul95.gz   # thieu file nao thi DUNG LAI, hoi Nhu
curl -s localhost:9200/log-alerts/_count -H 'Content-Type: application/json' -d '{"query":{"term":{"source":"sim"}}}'   # ghi so cu de doi chieu
python -B scripts/run_all.py --batch --serve --lake hdfs     # chay nen, log o data/logs/
```

Trong lúc chờ, chỉ xem dòng `OK:` hoặc lỗi của từng bước. Không in toàn bộ log.

## Tiêu chí đạt

- [ ] Log từng job cho thấy input và output đều là `hdfs://namenode:9000/lake/...`. Kiểm tra bằng `grep` trong `data/logs/`.
- [ ] `hdfs_pipeline.json` khớp số liệu chính thức:
  - NASA 1.891.715 / 1.891.709 / 6 loại.
  - Mô phỏng 1.065.283.
  - Cửa sổ 358.687 / 238.295.
- [ ] `dq_sim.json` của dữ liệu chính: 0 dòng loại, 0 trùng, `post_check` toàn 0.
- [ ] Số cảnh báo mô phỏng (`log-alerts`, source `sim`) bằng số cũ, vì chấm bằng model đã chốt nên phải
  ra y hệt. Ghi số cảnh báo NASA mới làm số chính thức.
- [ ] ES `_count` của `logs-sim`, `logs-nasa`, `log-features`, `log-alerts` bằng số dòng nguồn trên HDFS.
- [ ] Kibana dashboard "Tổng quan log" vẫn hiện số. Trang demo (`python -m console.server`) tab NASA và
  Lô mô phỏng vẫn có cảnh báo.
- [ ] `git status` không có thay đổi ở `data/gold/models/`, `data/reports/model_meta.json`, `metrics_*.json`.
- [ ] Commit cục bộ.

## Nếu lỗi

| Lỗi | Xử lý |
|---|---|
| HDFS `SafeModeException` | Chờ 30s rồi chạy lại |
| Job hết bộ nhớ hoặc treo WAITING | Kiểm tra Spark UI 8080: không được có app khác giữ lõi. Tắt trang demo nếu đang bật bộ phát hiện |
| Số dòng lệch số chính thức | DỪNG, không export. Ghi lại số lệch vào "Kết quả bàn giao" và báo Như |

## Kết quả bàn giao (điền khi xong)

- Bảng số dòng từng tầng trên HDFS và thời gian từng bước:
- Số cảnh báo NASA chính thức (lần chạy 05/12):
- Số document ES:
- Ghi chú cho phiên 03:
