---
phase: 1
title: "Làm sạch dữ liệu có bằng chứng"
status: completed
priority: P1
effort: 1.5h
dependencies: []
---

# Phiên 01: Làm sạch dữ liệu có bằng chứng

## Vì sao

Đề yêu cầu "xử lý dữ liệu thiếu, trùng lặp, ngoại lệ hoặc không nhất quán". Log NASA đã có số liệu
(`dq_nasa.json`). Log mô phỏng thì sạch 100% nên nhánh cách ly `_rejected` chưa từng bắt được gì.
Ingest còn ba lỗ hổng:
- Gộp mọi lỗi vào một nhãn `contract_violation`.
- Không kiểm tra `ts` sai định dạng: `event_time` thành null mà không báo.
- Chuỗi viết lệch (ví dụ `" get"`, `"hit"`) bị loại thay vì được chuẩn hóa.

Cách sửa: chèn lỗi **có kiểm soát** (biết trước số dòng mỗi loại) rồi chứng minh ingest bắt đúng từng
dòng. Đây là bài kiểm thử có đáp án, mạnh hơn việc chỉ đếm lỗi trên dữ liệu không biết đáp án.

## Đọc trước (chỉ những file này)

- `generator/simulate.py`, `generator/log_contract.py` (`make_record`, `validate`, `new_id`)
- `jobs/ingest_http_access.py`
- `jobs/features_common.py`: chỉ đoạn `HTTP_ACCESS_LOG_SCHEMA` và `TS_PATTERN` (khoảng dòng 30–60)

## Việc cần làm

### 1. `generator/dirty.py` (tạo mới)

Viết `inject_dirty(records: list[dict], rate: float, rng: random.Random) -> tuple[list[tuple[str, str]], dict]`:
- Chọn ngẫu nhiên khoảng `rate × len(records)` bản ghi gốc. Mỗi bản ghi tạo ra **một dòng bẩn thêm vào**,
  bản gốc vẫn giữ.
- Trả về danh sách `(hour_key, line)` để ghi vào đúng file theo giờ, cùng một manifest.
- Mỗi dòng bẩn chỉ có **đúng một** lỗi, chia đều theo các loại:

| Loại | Cách tạo | Ingest phải xử lý |
|---|---|---|
| `malformed_json` | Cắt cụt chuỗi JSON giữa chừng | Loại, lý do `malformed_json` |
| `missing_required` | Xóa khóa `ip` hoặc đặt `status_code` = null | Loại, `missing_required` |
| `bad_timestamp` | `ts` dạng `2026/01/10 00:00:01` | Loại, `bad_timestamp` |
| `invalid_enum` | `method` = `FETCH` hoặc `cache_status` = `UNKNOWN` | Loại, `invalid_enum` |
| `out_of_range` | `status_code` 999, hoặc `latency_ms` −5, hoặc `bytes_out` −1 | Loại, `out_of_range` |
| `invariant_violation` | `is_anomaly` = true và `anomaly_label` = null (hoặc ngược lại) | Loại, `invariant_violation` |
| `duplicate` | Chép y nguyên một bản ghi hợp lệ (cùng `trace_id`) | Bỏ bản trùng |
| `fixable_format` | `method` = `" get "`, `cache_status` = `"hit"`, `event_type` = `"View_Article"` | **Chuẩn hóa và giữ lại** |

- Mọi dòng bẩn trừ `duplicate` phải có `trace_id` mới, sinh từ rng:
  `str(uuid.UUID(int=rng.getrandbits(128)))`. Nếu dùng chung `trace_id` với bản gốc, bước khử trùng sẽ
  ăn mất dòng bẩn và làm sai đáp án.
- Manifest gồm:
  - `injected`: số dòng của từng loại.
  - `expected`: số dòng bị loại theo từng lý do, `duplicates_removed`, `normalized_rows`,
    `silver_rows` (= số bản ghi hợp lệ gốc + số dòng `fixable_format`).
- Không gán kiểu sai cho field (ví dụ `status_code: "abc"`). Spark sẽ coi cả dòng là JSON hỏng, gây nhập
  nhằng giữa hai loại lỗi.

### 2. `generator/simulate.py`

- Thêm `--dirty-rate` (float, mặc định `0.0`).
- Chỉ gọi `inject_dirty` khi rate > 0, dùng RNG riêng `random.Random(args.seed + 1_000_003)` tạo **sau**
  khi sinh xong traffic. Như vậy `--dirty-rate 0` cho ra dữ liệu giống hệt trước đây.
- Ghi dòng bẩn xen vào file theo giờ của bản ghi gốc. `validate()` chỉ chạy trên bản ghi sạch như cũ.
- Khi rate > 0, ghi manifest ra `<out-dir>/_dirty_manifest.json`. Tên bắt đầu bằng `_` thì Spark tự
  bỏ qua khi đọc thư mục. In tóm tắt số dòng từng loại.

### 3. `jobs/ingest_http_access.py`

- **Chuẩn hóa trước khi kiểm tra:**
  - `trim` **chỉ** các cột dạng mã: `ts`, `method`, `cache_status`, `event_type`, `anomaly_label`, `ip`.
    Không đụng `path` và `user_agent`, vì đó là bằng chứng tấn công (payload SQLi có thể chứa khoảng
    trắng có nghĩa).
  - `upper` cho `method` và `cache_status`.
  - `lower` cho `event_type` và `anomaly_label`.
  - Đếm `normalized_rows` là số dòng có ít nhất một giá trị thay đổi sau chuẩn hóa. Phải so sánh an
    toàn với null, dùng `eqNullSafe`.
- **Một lý do loại cho mỗi dòng.** Dùng chuỗi `F.when` theo thứ tự ưu tiên:
  `missing_required` → `bad_timestamp` (`to_timestamp(ts, TS_PATTERN)` null) → `invalid_enum` →
  `out_of_range` → `invariant_violation`.
  - Bỏ nhãn chung `contract_violation`.
  - Dòng JSON hỏng vẫn là `malformed_json`.
  - Nếu Spark ném `SparkUpgradeException` khi parse ngày thì đặt
    `spark.sql.legacy.timeParserPolicy=CORRECTED` và ghi comment giải thích.
- **Khử trùng** theo `trace_id` như cũ, đếm `duplicates_removed`.
- **Kiểm tra lại tập sạch** trước khi ghi. Chạy lại đúng điều kiện hợp lệ trên `good_df`; thêm
  `event_time` không null và `count == countDistinct(trace_id)`. Vi phạm > 0 thì `raise`.
- **Báo cáo** qua tham số `--dq-report`, mặc định `/opt/spark/data/reports/dq_sim.json`. Không ghi nếu
  đường dẫn bắt đầu bằng `hdfs://`, giống `ingest_nasa.py`. Nội dung:
  - `input_path`, `generated_at`.
  - `steps`: danh sách các bước theo thứ tự, mỗi bước có `{step, removed, rows_after}`, từ "Đọc bronze"
    đến "Ghi silver". Một dòng bị loại chỉ tính ở một bước.
  - `rejected_by_reason`, `normalized_rows`, `duplicates_removed`, `silver_rows`.
  - `post_check: {violations: 0, null_event_time: 0, duplicate_trace_id: 0}`.
- Giữ nguyên định dạng partition, cách ghi `_rejected` (thêm `reject_reason` chi tiết) và các dòng in
  tóm tắt hiện có.

### 4. Script đối chiếu `scripts/verify_dirty_demo.py` (tạo mới, chạy trên host, chỉ dùng stdlib)

- Đọc `_dirty_manifest.json` và báo cáo dq. So sánh từng lý do, `duplicates_removed`, `normalized_rows`
  và `silver_rows`.
- In bảng so sánh và `DIRTY DEMO PASS` hoặc `FAIL`.
- Ghi kết quả ra `data/reports/dq_sim_dirty_demo_check.json`.

## Kiểm thử

Cần chạy Docker stack trước: `docker compose up -d`.

```bash
# a) Hoi quy: du lieu sach phai cho 0 loi, 0 chuan hoa, silver = so dong sinh ra
python -m generator.simulate --minutes 30 --rate 2 --seed 7 --out-dir data/bronze/_test_clean
./scripts/submit.sh ingest_http_access.py --bronze-path /opt/spark/data/bronze/_test_clean \
  --silver-path /opt/spark/data/silver/_test_clean --rejected-path /opt/spark/data/silver/_rejected/_test_clean \
  --dq-report /opt/spark/data/reports/_test_dq.json

# b) Du lieu ban co dap an
python -m generator.simulate --minutes 60 --rate 2 --seed 7 --dirty-rate 0.03 --out-dir data/bronze/dirty_demo
./scripts/submit.sh ingest_http_access.py --bronze-path /opt/spark/data/bronze/dirty_demo \
  --silver-path /opt/spark/data/silver/dirty_demo --rejected-path /opt/spark/data/silver/_rejected/dirty_demo \
  --dq-report /opt/spark/data/reports/dq_sim_dirty_demo.json
python scripts/verify_dirty_demo.py data/bronze/dirty_demo/_dirty_manifest.json data/reports/dq_sim_dirty_demo.json
```

Sau khi đạt, xóa các thư mục `_test_clean` (bronze, silver, rejected) và `data/reports/_test_dq.json`.
Giữ lại `dirty_demo` làm bằng chứng. **Không** chạy ingest trên `demo_sim` ở phiên này; phiên 02 làm việc đó trên HDFS.

## Tiêu chí đạt

- [x] Hồi quy a): 0 dòng loại, `normalized_rows` = 0, silver bằng số dòng sinh ra (4.247 = 4.247).
- [x] b): `verify_dirty_demo.py` in `DIRTY DEMO PASS`, mọi loại khớp chính xác với manifest.
- [x] `dq_sim_dirty_demo.json` có đủ `steps` (11 bước), `post_check` toàn 0.
- [x] `git status` không có thay đổi ở `data/gold/models/`, `data/reports/model_meta.json`, `contracts/`.
- [x] Commit cục bộ trên nhánh `nhu/hoan-thien-de-bai` (tạo nhánh từ HEAD hiện tại nếu chưa có).

## Kết quả bàn giao (điền khi xong)

- Số dòng từng loại (manifest so với phát hiện), `--minutes 60 --rate 2 --seed 7 --dirty-rate 0.03`:

  | Loại | Đáp án | Ingest phát hiện |
  |---|---|---|
  | `malformed_json` | 30 | 30 |
  | `missing_required` | 30 | 30 |
  | `bad_timestamp` | 30 | 30 |
  | `invalid_enum` | 30 | 30 |
  | `out_of_range` | 30 | 30 |
  | `invariant_violation` | 29 | 29 |
  | `duplicate` (bỏ bản trùng) | 29 | 29 |
  | `fixable_format` (chuẩn hóa, giữ lại) | 29 | 29 |
  | Dòng đọc bronze | 8.121 | 8.121 |
  | Silver (7.884 gốc + 29 chuẩn hóa) | 7.913 | 7.913 |

  Bảng trước/sau trong `steps`: 8.121 → 8.091 (JSON hỏng) → 8.061 → 8.031 → 8.001 → 7.971 → 7.942
  (5 bước loại theo lý do, mỗi bước 29–30 dòng) → 7.913 (khử trùng) → ghi silver 7.913.
  Hồi quy trên dữ liệu sạch (`--minutes 30 --seed 7`): 4.247 dòng đọc = 4.247 silver, mọi lý do loại = 0.
- Đường dẫn file kết quả:
  - `data/reports/dq_sim_dirty_demo.json`: báo cáo dq (steps, rejected_by_reason, post_check).
  - `data/reports/dq_sim_dirty_demo_check.json`: kết quả đối chiếu, `result: PASS`.
  - `data/bronze/dirty_demo/_dirty_manifest.json`: đáp án (không commit, nằm trong `data/bronze`).
  - Silver/quarantine của bộ demo: `data/silver/dirty_demo`, `data/silver/_rejected/dirty_demo`
    (cột `reject_reason` chi tiết, cột `_corrupt_record` giữ bản gốc trước chuẩn hóa).
  - Log Spark: `data/logs/p01_test_clean.log`, `data/logs/p01_dirty_demo.log`.
- Ghi chú cho phiên 02:
  - `ingest_http_access.py` có thêm `--dq-report` (mặc định `/opt/spark/data/reports/dq_sim.json`).
    Khi bronze/silver là `hdfs://` vẫn ghi được báo cáo, vì đường dẫn báo cáo là local; chỉ bỏ qua khi
    chính `--dq-report` bắt đầu bằng `hdfs://`. Chạy ingest `demo_sim` ở phiên 02 sẽ tạo `dq_sim.json`.
  - Nhãn `contract_violation` đã bỏ; dòng in tóm tắt giờ in từng lý do và dòng "kiem tra lai tap sach".
    Thứ tự cột silver giữ nguyên như cũ. Nếu post-check > 0, job `raise` và không ghi silver.
  - Tập sạch sau khử trùng được `cache()` để post-check và lần ghi dùng cùng một kết quả; với ~1,07 triệu
    dòng thì để ý RAM worker (Spark tự tràn xuống đĩa nếu thiếu).
  - Chạy `scripts/submit.sh` từ **Git Bash** phải đặt `MSYS_NO_PATHCONV=1`, nếu không đường dẫn
    `/opt/spark/...` bị đổi thành `C:/Program Files/Git/...` (lỗi `No FileSystem for scheme "C"`).
    Dùng `submit.ps1` thì không gặp.
  - Khi `docker compose up -d`, tên `spark-master` bị container của project khác
    (`C:\Users\ADMIN\spark-cluster`, đã dừng) chiếm. Đã đổi tên container đó thành
    `spark-cluster-spark-master` (không xóa). Các container `news-*` (project NoSQL) đang chạy và dùng
    RAM: nên tắt trước khi chạy pipeline lớn.
