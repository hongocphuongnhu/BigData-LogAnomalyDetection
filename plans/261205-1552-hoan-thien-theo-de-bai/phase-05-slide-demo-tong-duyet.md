---
phase: 5
title: "Slide, kịch bản demo, tài liệu chạy; tổng duyệt và đẩy code"
status: completed
priority: P1
effort: 1.5h
dependencies: [4]
---

# Phiên 05: Slide, demo, tổng duyệt

## Vì sao

Môn nộp **source code, Word, PPT** và bảo vệ bằng thuyết trình + demo. Phần mới phải có mặt trên slide và
trong lời nói khi demo. Tài liệu chạy phải khớp code để giảng viên chạy lại được. Cuối cùng cần chắc demo
vẫn chạy sau mọi thay đổi.

## Hỏi Như ngay đầu phiên (một lần)

- Nộp một file PPT chung của nhóm, hay giữ hai bộ slide riêng (`Slide_PhanDinh`, `Slide_PhanNhu`)?
  Gợi ý: giữ hai bộ hiện có, mỗi bộ thêm 1–2 slide, ít rủi ro nhất trong thời gian còn lại.
- Chữ trên slide mới có cần theo quy tắc dấu câu của báo cáo (chỉ phẩy và chấm) không? Gợi ý: có, cho slide
  mới, không sửa lại slide cũ.

## Đọc trước

- `plan.md`; "Kết quả bàn giao" của phase 01–04.
- `doc/slide-phan-nhu.json`, `doc/slide-phan-dinh.json`: nguồn slide. Đọc để biết cấu trúc khối, chỉ sửa
  phần cần thêm.
- `doc/kich-ban-demo-bao-ve-do-an.md`, `doc/hieu-de-tai-trong-10-phut.md`: chỉ sửa đoạn liên quan.
- `README.md`, `CLAUDE.md` (đã tự nạp).

## Việc cần làm

1. **Slide:**
   - Phần Như thêm slide "Pipeline chạy trên HDFS" (sơ đồ tầng + số dòng/dung lượng) và slide
     "Thống kê lỗi bằng Spark SQL" (1 hình + giờ đột biến).
   - Bộ slide `slide-phan-dinh.json` (phần dữ liệu và mô hình) thêm slide "Làm sạch có kiểm chứng"
     (bảng manifest so với phát hiện). Như tự sửa.
   - Thêm slide hiệu năng nếu phase 03 có số đo.
   - Dựng lại bằng `node scripts/build_nhu_documents.cjs` và `node scripts/build_dinh_documents.cjs`.
     Mở PPTX hoặc PDF kiểm tra slide mới không tràn chữ.
2. **Kịch bản demo (`kich-ban-demo-bao-ve-do-an.md`):**
   - Thêm 20–30 giây ở phần Như: mở `http://localhost:9870` → `/lake` để chỉ các tầng trên HDFS.
   - Cập nhật bảng "Số liệu dùng khi nói": số cảnh báo NASA mới, tỷ lệ lỗi, số giờ đột biến, kết quả làm sạch.
   - Thêm 3–4 câu hỏi phản biện mới với câu trả lời ngắn: "Spark xử lý trên HDFS ở đâu?", "Làm sạch được
     kiểm chứng thế nào?", "Vì sao dùng Parquet?", "Vì sao bài traffic thường báo nhầm 5 cửa sổ?" (lấy đúng
     phân tích I10 trong `so-lieu-bao-cao.md`, không chạy lại để lấy số đẹp).
   - Số trên slide và kịch bản lấy từ `so-lieu-bao-cao.md`, khớp báo cáo Word đã xuất ở lượt C.
   - Cập nhật số tương ứng trong `hieu-de-tai-trong-10-phut.md`.
3. **README.md:**
   - Thêm lệnh chuẩn `python -B scripts/run_all.py --batch --serve --lake hdfs`, `error_analytics.py`,
     `benchmark_storage.py`, `--dirty-rate`.
   - Sửa chỗ nhắc `scripts/run_batch.ps1` (không tồn tại).
   - Bỏ dòng "README đang hoàn thiện dần".
   - Ghi đúng số lõi worker của máy demo.
4. **CLAUDE.md:** thêm các job và script mới vào mục Cấu trúc, mỗi file một dòng. Đồng bộ
   `.env.example` (`SPARK_WORKER_CORES`) với máy demo, hoặc ghi chú vì sao khác.
5. **Tổng duyệt demo** theo mục 1 và 2 của kịch bản, rút gọn:
   - `docker compose up -d`, rồi `python -m console.server`. Năm thẻ hạ tầng đều xanh.
   - Bật bộ phát hiện, chạy kịch bản DDoS. Phải có cảnh báo mới ở tab Thời gian thực; Kibana tab
     "Bất thường" có số. Bấm Dừng.
   - Tab NASA và Lô mô phỏng có cảnh báo; dashboard "Tổng quan log" có số.
6. **Git:**
   - `git status` kiểm tra không có file rác: `data/` ngoài `data/reports/`, log, `.env`.
   - Commit phần tài liệu, gồm cả `doc/de-bai-va-rubric.md` và thay đổi `CLAUDE.md` của Như.
   - **Hỏi Như trước khi push** nhánh `nhu/hoan-thien-de-bai` và tạo PR vào `main`.

## Tiêu chí đạt

- [x] Slide mới dựng thành công, không tràn chữ, số trên slide khớp báo cáo.
- [x] Demo DDoS chạy được sau mọi thay đổi; các tab cảnh báo và dashboard đều có dữ liệu.
- [x] README chạy lại được từ đầu theo đúng lệnh ghi trong đó. Không còn tham chiếu tới file không tồn tại.
- [x] Không thay đổi model, metadata, metrics. Code đã push và có PR (nếu Như đồng ý).
- [x] Cập nhật `status: completed` trong `plan.md` và bảng phiên.

## Kết quả bàn giao (điền khi xong)

Làm ngày 06/12/2026. Như chọn **gộp một file slide chung** và áp quy tắc dấu câu (chỉ phẩy, chấm) cho slide mới.

- **Slide:** `doc/Slide_Nhom.pptx` và `doc/Slide_Nhom.pdf`, 21 slide, dựng bằng script mới
  `node scripts/build_slide_nhom.cjs` (không dựng lại Word). Nội dung: `doc/slide-nhom.json` (bìa, slide tổng kết
  5 yêu cầu, thứ tự trình bày), `doc/slide-phan-nhu.json`, `doc/slide-phan-dinh.json` (mỗi slide có `id`).
  - Slide mới: bìa; Như "Pipeline batch chạy trên HDFS" (bảng tầng, số dòng, dung lượng), "Thống kê lỗi bằng
    Spark SQL" (hình giờ đột biến), "Parquet và phân vùng có số đo" (hình benchmark); Định "Làm sạch có kiểm chứng
    bằng đáp án" (bảng đáp án so với phát hiện); nhóm "Đáp ứng đủ 5 yêu cầu của đề tài". Quét máy: 0 ký tự cấm.
  - Slide cũ chỉ sửa số và câu đã lỗi thời, giữ văn phong cũ: bỏ slide HDFS 61.643 dòng (thay bằng slide HDFS mới),
    export ES theo số 05/12, độ trễ streaming theo kết quả mô hình 05/12 (thay số luật dự phòng), NASA 2.423 thay
    2.487, số mô hình đủ 3 chữ số, slide hạn chế của hai phần viết lại, hình kiến trúc mới, ảnh Kibana mô hình.
  - Đã xuất 21 slide ra ảnh bằng PowerPoint và xem từng slide: không tràn chữ, bảng không vỡ dòng số.
  - `Slide_PhanNhu.pptx`, `Slide_PhanDinh.pptx` cũ không dựng lại (script cũ dựng lại cả Word phần riêng), không nộp.
- **Tài liệu:** `doc/kich-ban-demo-bao-ve-do-an.md` (bảng số theo mã `so-lieu-bao-cao.md`, thêm 30 giây mở
  HDFS `/lake`, 5 câu phản biện mới gồm báo nhầm traffic thường theo I10, bỏ số 18/11, 2.469, 81.919),
  `doc/hieu-de-tai-trong-10-phut.md`, `README.md` (lệnh chuẩn `run_all.py --batch --serve --lake hdfs`,
  `error_analytics.py`, `benchmark_storage.py`, `--dirty-rate`, cảnh báo không chạy `detect_anomalies.py --source sim`
  và `run_batch.sh`, bỏ `run_batch.ps1` không tồn tại, worker 2 lõi), `CLAUDE.md` (mỗi job, script mới một dòng,
  bẫy worker 2 lõi), `.env.example` `SPARK_WORKER_CORES=2` như máy demo.
- **Tổng duyệt demo DDoS** (Playwright điều khiển trang giám sát, vì tiện ích Chrome không kết nối): 5 thẻ hạ tầng
  xanh, worker 0/2 lõi trước khi bắt đầu. Bộ phát hiện sẵn sàng sau 27 giây. Kịch bản DDoS: 41/41 IP tấn công bị
  cảnh báo, độ trễ 15,8 giây, 205 cửa sổ. Tab Thời gian thực có cảnh báo mới (mức cao, nhãn DDoS phá cache), Lô mô
  phỏng 2.069, NASA 2.423. Kibana "Bất thường & cảnh báo": 205 cửa sổ, 41 IP, luật kích hoạt 1 lần. "Tổng quan log":
  1.891.709 request, tỷ lệ lỗi 0,58 %, 2.423 cửa sổ bất thường. Bấm Dừng, sau đó Spark UI 0 app, 0 lõi dùng,
  không còn SparkSubmit trong `spark-master`; đã tắt `console.server`.
- **Bất biến:** không chạy `detect_anomalies.py`, `git status` không đổi `data/gold/models/`, `model_meta.json`,
  `metrics_*.json`.
- Danh sách file nộp Classroom: source code (link repo GitHub hoặc zip nhánh `main` sau khi merge),
  `doc/BaoCao_Nhom.docx` (kèm `doc/BaoCao_Nhom.pdf`), slide `doc/Slide_Nhom.pptx` (kèm `doc/Slide_Nhom.pdf`).
- Link PR: (điền sau khi Như đồng ý push)
- Điều cần nhớ khi bảo vệ: chỉ nói số trong mục 0 của kịch bản demo; số đo trên lớp đọc đúng số đang hiện;
  độ trễ nói khoảng 15 giây; bài traffic thường nói thẳng là Không đạt, 5 cửa sổ của 1 IP do cửa sổ trượt; NASA
  2.423 cảnh báo là đầu mối chứ không phải tấn công; không bấm Chạy kiểm tra và không chạy job Spark khác khi đang
  bật bộ phát hiện; video dự phòng là bản luật dự phòng ngày 13/10.
