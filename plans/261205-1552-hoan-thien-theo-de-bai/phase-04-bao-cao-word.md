---
phase: 4
title: "Cập nhật báo cáo nhóm theo cấu trúc bắt buộc"
status: pending
priority: P1
effort: 2h
dependencies: [1, 2, 3]
---

# Phiên 04: Báo cáo Word

## Vì sao

Tiêu chí "Trình bày báo cáo" (1,0) và "Phân công nhóm" (1,0) chấm theo đúng cấu trúc giảng viên quy định.
Báo cáo hiện thiếu mục **lịch làm việc hằng tuần** và còn placeholder `[[....]]`. Ba phiên trước có
thêm kết quả mới (làm sạch, HDFS, Spark SQL, hiệu năng) cần đưa vào báo cáo kèm số liệu thật.

## Hỏi Như ngay đầu phiên (AskUserQuestion, một lần)

1. Giảng viên Ngô Dương Hà là Thầy hay Cô?
2. Mức độ hoàn thành và tỷ lệ đóng góp ghi trong bảng phân công (hai thành viên Định và Như). Như tự
   quyết, gợi ý 50/50.
3. Xác nhận lịch làm việc hằng tuần dựng từ ngày commit git (xem mục 1). Như sửa nếu khác thực tế.

## Đọc trước

- `plan.md` mục Bất biến; mục "Kết quả bàn giao" của phase 01, 02, 03.
- `doc/de-bai-va-rubric.md`: cấu trúc bắt buộc.
- `doc/bao-cao-nhom.md`: đọc toàn bộ, vì đây là file sẽ sửa. Cú pháp riêng ghi ở đầu file.
- Các file số liệu mới: `data/reports/{dq_sim.json, dq_sim_dirty_demo_check.json, hdfs_pipeline.json, error_stats.json, benchmark_summary.json}`.
- Lấy ngày làm việc: `git log --format='%ad %an %s' --date=short` (chỉ đọc kết quả).

## Việc cần làm trong `doc/bao-cao-nhom.md`

1. **Thứ tự phần đầu** theo quy định: Bìa → **Lịch làm việc nhóm hằng tuần** (mục mới) → Bảng phân công
   (điền mức độ hoàn thành) → Mục lục. Lời cam đoan và lời cảm ơn đặt sau bảng phân công, trước mục lục.
   - Lịch làm việc: bảng gồm tuần, thời gian, nội dung, người làm, kết quả.
   - Dựng từ các mốc commit thật: 14/09, 13/10, 14/10, 28–29/10, 17–18/11, 05–06/12. Gom tuần không có
     commit vào việc tìm hiểu lý thuyết theo kế hoạch 10 tuần của môn, và ghi rõ đó là kế hoạch.
2. **Thay `[[Thầy/Cô]]`** và mọi `[[....]]` còn lại. Kiểm tra bằng grep, không được còn `[[`.
3. **Chương 1:** thêm mục "Đặc điểm dữ liệu lớn của bài toán" dạng bảng 5V. Số liệu lấy từ bảng 1.1 và
   `hdfs_pipeline.json`:

| V | Nội dung |
|---|---|
| Volume | Gần 3 triệu dòng log, dung lượng các tầng trên HDFS |
| Velocity | Log thời gian thực ghi mỗi 5 giây, cảnh báo sau khoảng 13–18 giây |
| Variety | CLF văn bản và JSONL có cấu trúc |
| Veracity | Dòng lỗi, dòng trùng, thiếu bytes |
| Value | Cảnh báo tấn công |

4. **Chương 2:** thêm mục ngắn về Spark SQL và Catalyst, cùng quan hệ RDD/DataFrame/SQL. Thêm một đoạn về
   các chiều chất lượng dữ liệu: đầy đủ, hợp lệ, nhất quán, duy nhất. Trích nguồn theo kiểu `[@key]`.
   Nếu cần key mới thì thêm vào danh mục trong `scripts/build_bao_cao_nhom.cjs`, chỉ dùng tài liệu chính
   thức (spark.apache.org, bài báo).
5. **Chương 3:**
   - **3.2 (làm sạch):** thêm bảng trước/sau từng bước cho dữ liệu chính (`dq_sim.json`) và bảng đối chiếu
     dữ liệu bẩn có đáp án (manifest so với phát hiện). Nói rõ dữ liệu bẩn là bài kiểm thử có chủ đích.
   - **3.3 (HDFS):** viết lại để khớp thực tế mới. Mọi bước batch đọc và ghi `hdfs://`. Thêm bảng tầng,
     số dòng, dung lượng, thời gian từ `hdfs_pipeline.json`. Bỏ câu "chỉ là so kích thước, không phải
     benchmark" nếu phase 03 có số đo.
   - **Mục mới "Phân tích thống kê lỗi bằng Spark SQL":**
     - Trích 1–2 câu SQL tiêu biểu (bảng B có z-score).
     - Bảng A, top 404, giờ đột biến, `by_label`.
     - 3 hình mới, kết quả đối chứng SQL/DataFrame/RDD.
   - **Bảng 3.1:** số lõi worker đúng cấu hình máy demo. Xem `SPARK_WORKER_CORES` trong `.env`.
   - **Bảng 3.2 (index ES):** cập nhật số document mới.
6. **Chương 4:**
   - Thêm mục kết quả đo hiệu năng (nếu phase 03 có): bảng trung vị, tỷ số, giải thích ngắn, nêu giới hạn
     đo trên 1 máy.
   - Cập nhật số cảnh báo NASA theo lần chạy 05/12.
   - **Không** sửa bảng 4.3 và số liệu mô hình.
7. **Chương 5:** thêm vào kết quả đạt được (HDFS là nơi xử lý chính, làm sạch có kiểm chứng, thống kê lỗi
   bằng Spark SQL). Giữ nguyên các hạn chế đã nêu.
8. **Phụ lục:** thêm lệnh `run_all.py --batch --serve --lake hdfs`, `error_analytics.py`,
   `benchmark_storage.py`, `verify_dirty_demo.py`.
9. **Ảnh minh họa mới (nếu cần):** trang HDFS `/lake` có các tầng mới. Chụp
   `http://localhost:9870/explorer.html#/lake/silver` khi stack đang chạy, lưu vào `doc/images/`. Không chụp
   được thì dùng lại `hdfs_lake_crop.png` và ghi ngày chụp đúng.

## Xuất file

```bash
node scripts/build_bao_cao_nhom.cjs                               # -> doc/BaoCao_Nhom.docx
powershell -File scripts/update_docx_fields.ps1 doc/BaoCao_Nhom.docx   # cap nhat muc luc + xuat PDF (can Word)
```

## Tiêu chí đạt

- [ ] Thứ tự phần đầu đúng quy định; có mục lịch làm việc hằng tuần; không còn `[[`.
- [ ] Mọi số mới trong báo cáo khớp file JSON tương ứng. Lấy ngẫu nhiên 5 số để kiểm tra lại.
- [ ] Số liệu mô hình (bảng 4.3, mục 4.2) giữ nguyên.
- [ ] `BaoCao_Nhom.docx` và `.pdf` mới được tạo. Mở PDF xem trang mục lục, bảng mới và hình mới hiển thị đúng.
- [ ] Commit cục bộ.

## Kết quả bàn giao (điền khi xong)

- Các mục đã thêm hoặc sửa (số mục):
- Số liệu mới cần dùng lại trên slide:
- Việc còn dở:
