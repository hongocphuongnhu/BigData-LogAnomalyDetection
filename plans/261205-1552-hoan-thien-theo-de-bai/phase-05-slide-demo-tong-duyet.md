---
phase: 5
title: "Slide, kịch bản demo, tài liệu chạy; tổng duyệt và đẩy code"
status: pending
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
   - Thêm 2–3 câu hỏi phản biện mới với câu trả lời ngắn: "Spark xử lý trên HDFS ở đâu?", "Làm sạch được
     kiểm chứng thế nào?", "Vì sao dùng Parquet?".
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

- [ ] Slide mới dựng thành công, không tràn chữ, số trên slide khớp báo cáo.
- [ ] Demo DDoS chạy được sau mọi thay đổi; các tab cảnh báo và dashboard đều có dữ liệu.
- [ ] README chạy lại được từ đầu theo đúng lệnh ghi trong đó. Không còn tham chiếu tới file không tồn tại.
- [ ] Không thay đổi model, metadata, metrics. Code đã push và có PR (nếu Như đồng ý).
- [ ] Cập nhật `status: completed` trong `plan.md` và bảng phiên.

## Kết quả bàn giao (điền khi xong)

- Danh sách file nộp Classroom: source code (link repo hoặc zip), `doc/BaoCao_Nhom.docx`, slide:
- Link PR:
- Điều cần nhớ khi bảo vệ:
