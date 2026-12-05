---
phase: 2
title: "Chạy toàn bộ pipeline batch trực tiếp trên HDFS"
status: completed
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

- [x] Log từng job cho thấy input và output đều là `hdfs://namenode:9000/lake/...`. Kiểm tra bằng `grep` trong `data/logs/`.
- [x] `hdfs_pipeline.json` khớp số liệu chính thức:
  - NASA 1.891.715 / 1.891.709 / 6 loại.
  - Mô phỏng 1.065.283.
  - Cửa sổ 358.687 / 238.295.
- [x] `dq_sim.json` của dữ liệu chính: 0 dòng loại, 0 trùng, `post_check` toàn 0.
- [x] Số cảnh báo mô phỏng (`log-alerts`, source `sim`) bằng số cũ, vì chấm bằng model đã chốt nên phải
  ra y hệt. Ghi số cảnh báo NASA mới làm số chính thức.
- [x] ES `_count` của `logs-sim`, `logs-nasa`, `log-features`, `log-alerts` bằng số dòng nguồn trên HDFS.
- [x] Kibana dashboard "Tổng quan log" vẫn hiện số. Trang demo (`python -m console.server`) tab NASA và
  Lô mô phỏng vẫn có cảnh báo.
- [x] `git status` không có thay đổi ở `data/gold/models/`, `data/reports/model_meta.json`, `metrics_*.json`.
- [x] Commit cục bộ.

## Nếu lỗi

| Lỗi | Xử lý |
|---|---|
| HDFS `SafeModeException` | Chờ 30s rồi chạy lại |
| Job hết bộ nhớ hoặc treo WAITING | Kiểm tra Spark UI 8080: không được có app khác giữ lõi. Tắt trang demo nếu đang bật bộ phát hiện |
| Số dòng lệch số chính thức | DỪNG, không export. Ghi lại số lệch vào "Kết quả bàn giao" và báo Như |

## Kết quả bàn giao (điền khi xong)

Lệnh đã chạy (05/12): `python -B scripts/run_all.py --batch --lake hdfs`, kiểm tra số dòng, rồi
`python -B scripts/run_all.py --serve --lake hdfs`. Hai lệnh tách nhau để chỉ export khi số dòng đã khớp.
`run_all.py` tự so với `EXPECTED_ROWS` và `raise` (không export) nếu lệch. Lần này khớp hết: `matches_official: true`.

- Bảng số dòng từng tầng trên HDFS (`jobs/verify_lake.py` đọc lại từ `hdfs://namenode:9000/lake/...`)
  và thời gian từng bước. Nguồn: `data/reports/hdfs_pipeline.json`.

  | Tầng | Đường dẫn `/lake/...` | Số dòng | Partition | Dung lượng tầng |
  |---|---|---|---|---|
  | raw | `raw/nasa` (.gz) | 1.891.715 | – | 19,7 MB |
  | bronze | `bronze/demo_sim` (JSONL) | 1.065.283 | – | 529,6 MB (`demo_sim`); cả tầng 560 MB |
  | silver | `silver/nasa_access` | 1.891.709 (+6 loại: 5 `malformed_request`, 1 `malformed_line`) | 662 dt/hour | 27,3 MB |
  | silver | `silver/demo_sim` | 1.065.283 (0 loại, 0 trùng) | 25 dt/hour | 77,3 MB |
  | gold | `gold/features_nasa` / `scores_nasa` / `alerts_nasa` | 358.687 / 358.687 / 2.423 | 28 dt | |
  | gold | `gold/features_sim` / `scores_sim` / `alerts_sim` | 238.295 / 238.295 / 2.069 | 2 dt | cả tầng gold 39,4 MB |

  | Bước | Input → output | Giây |
  |---|---|---|
  | `hdfs dfs -put` raw NASA | local → `/lake/raw/nasa` | 12,8 |
  | `hdfs dfs -put` bronze mô phỏng | local → `/lake/bronze/demo_sim` | 64,9 |
  | `ingest_nasa.py` | `raw/nasa` → `silver/nasa_access` | 168,0 |
  | `ingest_http_access.py` | `bronze/demo_sim` → `silver/demo_sim` | 56,6 |
  | `build_features.py --source nasa` | `silver/nasa_access` → `gold/features_nasa` | 33,0 |
  | `score_demo_batch.py --source nasa` | `gold/features_nasa` → `gold/scores_nasa`, `alerts_nasa` | 39,5 |
  | `build_features.py --source sim` | `silver/demo_sim` → `gold/features_sim` | 27,4 |
  | `score_demo_batch.py --source sim` | `gold/features_sim` → `gold/scores_sim`, `alerts_sim` | 26,4 |
  | `hdfs dfs -put` model đã chốt | local → `/lake/gold/models/kmeans_core` | 11,4 |
  | `verify_lake.py` (đếm lại) | đọc 12 đường dẫn HDFS | 20,5 |
  | 6 lượt `export_to_es.py` | HDFS → ES (logs-sim 114,1; logs-nasa 198,5; features sim 53,7 / nasa 59,4; alerts 18,5 / 18,9) | 463,1 |

  Batch tổng cộng 440 s, export 463 s (khoảng 15 phút, nhanh hơn ước tính 1 h).
  `hdfs fsck /lake`: HEALTHY, 1.762 file, 1.732 block, 0 thiếu, 0 hỏng, replication 1 (1 DataNode).
- Số cảnh báo NASA chính thức (lần chạy 05/12): **2.423** (k = 3, θ = 7,9931), bằng số cũ.
  Mô phỏng: **2.069** (k = 2, θ = 7,4929), bằng số cũ.
- Số document ES (sau export từ HDFS): `logs-sim` 1.065.283; `logs-nasa` 1.891.709;
  `log-features` sim 238.295, nasa 358.687; `log-alerts` sim 2.069, nasa 2.423. Bản ghi `stream`
  (1.745 features, 517 alerts) không bị động tới vì `--replace-source` chỉ xóa đúng source đang export.
- Kiểm tra khác: 13/13 log `data/logs/hdfs-*.log` có `hdfs://namenode:9000/lake`. `dq_sim.json`:
  0 loại theo mọi lý do, 0 trùng, `post_check` toàn 0. Trang demo `/api/alerts` trả nasa 2.423, sim 2.069.
  Kibana còn 2 dashboard ("Tổng quan log", "Bất thường & cảnh báo"), data view `logs-*` trỏ vào index đủ
  dữ liệu. Chỉ kiểm qua API, chưa mở giao diện Kibana để xem bằng mắt. Luật Kibana giữ nguyên ID
  `071e5aa4-…` (`kibana/rule-id.json` không đổi). `git status` không có thay đổi ở `data/gold/models/`,
  `model_meta.json`, `metrics_*.json`.
- Ghi chú cho phiên 03:
  - Dữ liệu chính trên HDFS: `hdfs://namenode:9000/lake/silver/{nasa_access,demo_sim}` và
    `…/gold/{features,scores,alerts}_{nasa,sim}`. Job Spark SQL nên nhận đường dẫn này qua tham số.
  - Bản local `data/silver/`, `data/gold/` **không** được chạy lại ở phiên này: vẫn là bản cũ, cùng số dòng.
  - Output HDFS cũ (bản `-put` trước đây) đã chuyển vào `/lake/_history/<uuid>/` chứ không xóa.
    `/lake` vẫn còn thư mục cũ không dùng: `bronze/http_access`, `silver/http_access`, `gold/demo`,
    `gold/_verification`, `_smoke`. Chúng có trong `hdfs_usage.txt`; có thể dọn nếu muốn số gọn.
  - `run_all.py --lake hdfs` đặt tiền tố `hdfs-` cho tên log trong `data/logs/`. Lệnh cũ `--lake local`
    (mặc định) giữ nguyên hành vi.
  - Bước ghi `kibana/dashboards.ndjson` trong `kibana_setup.py` chỉ làm đổi timestamp; đã hoàn nguyên, không commit.
  - Trước khi chạy job lớn: `docker stop news-mongo news-redis news-redisinsight` (RAM trống chỉ ~650 MB
    khi chúng chạy), xong thì `docker start` lại.
