# Bảng số liệu nguồn cho báo cáo nhóm

Lập ở phiên 04 lượt A, ngày 05/12/2026, cập nhật lượt A2 cùng ngày với mục I mới. Mọi con số báo cáo dùng phải nằm trong bảng này, đúng giá trị
ở cột "Giá trị". Cột "Khóa" là đường dẫn trong file JSON (dấu chấm phân cấp) hoặc cột/dòng của CSV.
Số ghi theo kiểu Việt Nam: dấu chấm phân cách hàng nghìn, dấu phẩy thập phân. Số có ghi "tính từ" là
phép tính đơn giản trên các khóa nêu cùng dòng, lượt C kiểm lại bằng máy tính.

Viết tắt đường dẫn: `R/` = `data/reports/`.

## A. Dữ liệu NASA và làm sạch

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| A1 | Dòng log thô đọc từ HDFS | 1.891.715 | R/dq_nasa.json | total_lines |
| A2 | Dòng vào silver | 1.891.709 | R/dq_nasa.json | silver_rows |
| A3 | Dòng bị loại | 6 | R/dq_nasa.json | rejected (tổng) |
| A4 | Loại vì request sai dạng | 5 | R/dq_nasa.json | rejected.malformed_request |
| A5 | Loại vì dòng không khớp CLF | 1 | R/dq_nasa.json | rejected.malformed_line |
| A6 | Dòng trùng tuyệt đối, giữ lại | 835 | R/dq_nasa.json | exact_duplicate_lines_kept |
| A7 | Dòng thiếu bytes, gán 0 | 19.721 | R/dq_nasa.json | bytes_missing |
| A8 | Request HTTP/0.9 thiếu protocol, giữ | 3.732 | R/dq_nasa.json | http09_no_protocol |
| A9 | Request có path chứa dấu cách, giữ | 974 | R/dq_nasa.json | request_inconsistent |
| A10 | Response trên 10 MB | 0 | R/dq_nasa.json | large_responses_over_10MB |
| A11 | Response lớn nhất | 6.823.936 byte | R/dq_nasa.json | max_bytes |
| A12 | Số host khác nhau, xấp xỉ | 79.433 | R/dq_nasa.json | distinct_hosts_approx |
| A13 | Sự kiện đầu tiên, UTC | 01/07/1995 04:00:01 | R/dq_nasa.json | first_event_utc |
| A14 | Sự kiện cuối cùng, UTC | 28/07/1995 17:32:25 | R/dq_nasa.json | last_event_utc |
| A15 | Phương thức GET / HEAD / POST | 1.887.646 / 3.952 / 111 | R/dq_nasa.json | method_distribution |
| A16 | Mã 200 / 302 / 304 | 1.701.534 / 46.573 / 132.627 | R/dq_nasa.json | status_distribution |
| A17 | Mã 403 / 404 / 500 / 501 | 54 / 10.845 / 62 / 14 | R/dq_nasa.json | status_distribution |
| A18 | Số giờ có dữ liệu | 662 | R/error_stats.json | hours.nasa |
| A19 | Số partition dt/hour ở silver NASA | 662 | R/hdfs_pipeline.json | rows.silver_nasa.partitions |
| A20 | Dòng quarantine NASA trên HDFS | 6 | R/hdfs_pipeline.json | rows.rejected_nasa.rows |

## B. Dữ liệu mô phỏng và kiểm chứng làm sạch

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| B1 | Dòng bronze mô phỏng đọc từ HDFS | 1.065.283 | R/dq_sim.json | rows_read |
| B2 | Dòng silver mô phỏng | 1.065.283 | R/dq_sim.json | silver_rows |
| B3 | Dòng loại, trùng, chuẩn hóa ở tập chính | 0 / 0 / 0 | R/dq_sim.json | rejected_total, duplicates_removed, normalized_rows |
| B4 | Kiểm tra lại tập sạch ở tập chính | 0 vi phạm, 0 event_time rỗng, 0 trace_id trùng | R/dq_sim.json | post_check |
| B5 | Số partition dt/hour silver mô phỏng | 25 | R/hdfs_pipeline.json | rows.silver_sim.partitions |
| B6 | Request bình thường | 1.036.301 | R/error_stats/by_label.csv | label=normal, requests |
| B7 | Request ddos / brute_force / scan / sqli | 25.461 / 1.484 / 1.230 / 807 | R/error_stats/by_label.csv | requests |
| B8 | Tổng request tấn công | 28.982, bằng 2,72 % | tính từ B7 và B2 | 28.982 / 1.065.283 |
| B9 | Số IP bình thường / ddos / brute_force / scan / sqli | 107.783 / 1.162 / 30 / 30 / 30 | R/error_stats/by_label.csv | ips |
| B10 | Tập bẩn có đáp án, dòng đọc | 8.121 | R/dq_sim_dirty_demo.json | rows_read |
| B11 | Tập bẩn, loại JSON hỏng | 30 | R/dq_sim_dirty_demo.json | rejected_by_reason.malformed_json |
| B12 | Tập bẩn, loại thiếu trường bắt buộc | 30 | R/dq_sim_dirty_demo.json | rejected_by_reason.missing_required |
| B13 | Tập bẩn, loại ts sai định dạng | 30 | R/dq_sim_dirty_demo.json | rejected_by_reason.bad_timestamp |
| B14 | Tập bẩn, loại giá trị ngoài danh mục | 30 | R/dq_sim_dirty_demo.json | rejected_by_reason.invalid_enum |
| B15 | Tập bẩn, loại giá trị ngoài miền | 30 | R/dq_sim_dirty_demo.json | rejected_by_reason.out_of_range |
| B16 | Tập bẩn, loại vi phạm ràng buộc nhãn | 29 | R/dq_sim_dirty_demo.json | rejected_by_reason.invariant_violation |
| B17 | Tập bẩn, tổng dòng loại | 179 | R/dq_sim_dirty_demo.json | rejected_total |
| B18 | Tập bẩn, bản trùng bị bỏ | 29 | R/dq_sim_dirty_demo.json | duplicates_removed |
| B19 | Tập bẩn, dòng chuẩn hóa và giữ lại | 29 | R/dq_sim_dirty_demo.json | normalized_rows |
| B20 | Tập bẩn, dòng vào silver | 7.913 | R/dq_sim_dirty_demo.json | silver_rows |
| B21 | Số dòng sau từng bước | 8.121, 8.091, 8.091, 8.061, 8.031, 8.001, 7.971, 7.942, 7.913, 7.913, 7.913 | R/dq_sim_dirty_demo.json | steps[].rows_after |
| B22 | Đối chiếu đáp án | 13/13 phép so khớp, kết quả PASS | R/dq_sim_dirty_demo_check.json | checks, result |
| B23 | Đáp án chèn lỗi theo loại | 30, 30, 30, 30, 30, 29, trùng 29, chuẩn hóa 29 | R/dq_sim_dirty_demo_check.json | injected |

## C. Lưu trữ và xử lý trên HDFS

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| C1 | Thời gian đưa raw NASA lên HDFS | 12,8 giây | R/hdfs_pipeline.json | steps[0].seconds |
| C2 | Thời gian đưa bronze mô phỏng lên HDFS | 64,9 giây | R/hdfs_pipeline.json | steps[1].seconds |
| C3 | Ingest NASA | 168,0 giây | R/hdfs_pipeline.json | steps[2].seconds |
| C4 | Ingest mô phỏng | 56,6 giây | R/hdfs_pipeline.json | steps[3].seconds |
| C5 | Đặc trưng NASA / chấm điểm NASA | 33,0 / 39,5 giây | R/hdfs_pipeline.json | steps[4], steps[5] |
| C6 | Đặc trưng mô phỏng / chấm điểm mô phỏng | 27,4 / 26,4 giây | R/hdfs_pipeline.json | steps[6], steps[7] |
| C7 | Đưa model đã chốt lên HDFS | 11,4 giây | R/hdfs_pipeline.json | steps[8].seconds |
| C8 | Tổng 9 bước batch | 440,0 giây | tính từ R/hdfs_pipeline.json | tổng steps[].seconds |
| C9 | Dung lượng tầng raw | 20.676.672 byte, khoảng 19,7 MB | R/hdfs_pipeline.json | hdfs_du.raw.bytes |
| C10 | Dung lượng tầng bronze | 587.304.364 byte, khoảng 560 MB | R/hdfs_pipeline.json | hdfs_du.bronze.bytes |
| C11 | Dung lượng tầng silver | 114.352.930 byte, khoảng 109 MB | R/hdfs_pipeline.json | hdfs_du.silver.bytes |
| C12 | Dung lượng tầng gold | 41.272.088 byte, khoảng 39,4 MB | R/hdfs_pipeline.json | hdfs_du.gold.bytes |
| C13 | Thư mục bronze mô phỏng / silver mô phỏng / silver NASA | 529,6 MB / 77,3 MB / 27,3 MB | R/hdfs_usage.txt | dòng demo_sim, nasa_access |
| C14 | Trạng thái HDFS | HEALTHY | R/hdfs_fsck.txt | Status |
| C15 | Số file / số block trong /lake | 1.762 / 1.732 | R/hdfs_fsck.txt | Total files, Total blocks |
| C16 | Block thiếu / hỏng / thiếu bản sao | 0 / 0 / 0 | R/hdfs_fsck.txt | Missing, Corrupt, Under-replicated |
| C17 | Số DataNode / hệ số nhân bản | 1 / 1 | R/hdfs_fsck.txt | Number of data-nodes, Default replication factor |
| C18 | Số dòng khớp số liệu chính thức | có, không có dòng lệch | R/hdfs_pipeline.json | matches_official, mismatches |
| C19 | Thời gian export 6 lượt sang ES | 114,1; 198,5; 53,7; 18,5; 59,4; 18,9 giây, tổng 463,1 giây | R/hdfs_pipeline.json | serve_steps[].seconds |

Ghi chú C13: dung lượng tầng ở C10 và C11 gồm cả thư mục cũ không dùng còn trên HDFS, nên khi nói dung
lượng của bộ dữ liệu đang dùng thì lấy C13 hoặc F7.

## D. Đặc trưng theo cửa sổ

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| D1 | Cửa sổ đặc trưng mô phỏng | 238.295 | R/hdfs_pipeline.json | rows.features_sim.rows |
| D2 | Cửa sổ đặc trưng NASA | 358.687 | R/hdfs_pipeline.json | rows.features_nasa.rows |
| D3 | Số đặc trưng CORE | 11 | R/model_meta.json | features |
| D4 | Độ dài cửa sổ batch | 5 phút | R/model_meta.json | window |
| D5 | Ngưỡng tối thiểu request để chấm điểm | 3 | R/model_meta.json | min_req_for_scoring |
| D6 | Số partition dt của gold mô phỏng / NASA | 2 / 28 | R/hdfs_pipeline.json | rows.features_sim.partitions, rows.features_nasa.partitions |

Số đặc trưng EXTENDED là 16, gồm 11 CORE và 5 chỉ có ở mô phỏng. Đây là hằng số trong
`jobs/features_common.py`, không phải số đo.

## E. Mô hình phát hiện bất thường, dữ liệu mô phỏng

Nguồn chung: `R/metrics_sim.json`, mục `results` có `method = kmeans`, `features = core` trừ khi ghi khác.
Không được sửa các số này.

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| E1 | Mốc chia train và test | 10/01/2026 16:48:00, 70 % thời gian đầu để train | R/metrics_sim.json | train_test_cutoff |
| E2 | k được chọn | 2 | R/metrics_sim.json | results[1].k |
| E3 | Silhouette theo k, k từ 2 đến 10 | 0,3656; 0,2796; 0,3277; 0,2701; 0,3372; 0,2622; 0,3450; 0,3056; 0,3546 | R/metrics_sim.json | results[1].silhouette_by_k |
| E4 | Ngưỡng θ | 7,4929 | R/metrics_sim.json | results[1].threshold |
| E5 | Phân vị dùng làm ngưỡng | 99 | R/metrics_sim.json | results[1].threshold_pct |
| E6 | Kích thước cụm 0 / cụm 1 trên train | 121.608 / 796 | R/metrics_sim.json | results[1].cluster_sizes |
| E7 | Cụm lớn | cụm 0 | R/model_meta.json | large_clusters |
| E8 | TP / FP / FN / TN | 567 / 221 / 1 / 70.291 | R/metrics_sim.json | results[1] |
| E9 | Số cửa sổ test, trong đó bất thường | 71.080, trong đó 568 | tính từ E8 | TP+FP+FN+TN, TP+FN |
| E10 | Precision / Recall / F1 | 0,720 / 0,998 / 0,836 | R/metrics_sim.json | results[1].precision, recall, f1 |
| E11 | FPR | 0,003, tức 0,313 % | R/metrics_sim.json | results[1].fpr = 0,00313 |
| E12 | PR AUC / ROC AUC | 0,998 / 0,9985 | R/metrics_sim.json | results[1].pr_auc = 0,9979, roc_auc |
| E13 | Recall theo loại: brute_force / ddos / scan / sqli | 1,0 / 1,0 / 1,0 / 0,9 | R/metrics_sim.json | results[1].recall_by_label |
| E14 | F1 tốt nhất nếu chọn ngưỡng trên test, chỉ để tham khảo | 0,9991 tại ngưỡng 12,9892 | R/metrics_sim.json | results[1].best_f1_on_test |
| E15 | Luật ngưỡng: P / R / F1 / FPR | 1,000 / 0,368 / 0,538 / 0,000 | R/metrics_sim.json | results[0] |
| E16 | Luật ngưỡng, recall theo loại bf / ddos / scan / sqli | 0,9 / 0,337 / 1,0 / 1,0 | R/metrics_sim.json | results[0].recall_by_label |
| E17 | KMeans chấm theo tâm cụm riêng: P / R / F1 / PR AUC | 0,221 / 0,211 / 0,216 / 0,157 | R/metrics_sim.json | results[2] |
| E18 | KMeans tâm cụm riêng, recall ddos | 0,172 | R/metrics_sim.json | results[2].recall_by_label.ddos |
| E19 | BisectingKMeans CBLOF CORE: P / R / F1 | 0,752 / 0,998 / 0,858 | R/metrics_sim.json | results[3] |
| E20 | KMeans CBLOF EXTENDED: P / R / F1 | 0,751 / 0,998 / 0,857 | R/metrics_sim.json | results[4] |
| E21 | BisectingKMeans CBLOF EXTENDED: P / R / F1 | 0,736 / 0,998 / 0,848 | R/metrics_sim.json | results[5] |
| E22 | Hồ sơ cụm 0: số cửa sổ, n_req TB, tỷ lệ bất thường | 173.049; 5,436; 0,0 | R/metrics_sim.json | cluster_profile_kmeans_core[0] |
| E23 | Hồ sơ cụm 1: số cửa sổ, n_req TB, burst_rate TB, ratio_5xx TB, tỷ lệ bất thường | 1.363; 21,227; 2,310; 0,237; 1,0 | R/metrics_sim.json | cluster_profile_kmeans_core[1] |
| E24 | Số cảnh báo trên toàn bộ mô phỏng | 2.069 | R/hdfs_pipeline.json | rows.alerts_sim.rows |
| E25 | Ngày huấn luyện model đã chốt | 13/10/2026 | R/model_meta.json | trained_at |
| E26 | Bảng so sánh 6 phương pháp | như E10, E15, E17, E19, E20, E21 | R/model_comparison.md | toàn bảng |

## F. Mô hình trên NASA

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| F1 | k chọn cho NASA | 3 | R/metrics_nasa.json | results[0].k |
| F2 | Silhouette NASA tại k = 3 | 0,9559 | R/metrics_nasa.json | results[0].silhouette_by_k.3 |
| F3 | Số cảnh báo NASA, lần chạy chính thức 05/12 | 2.423 | R/hdfs_pipeline.json | rows.alerts_nasa.rows |
| F4 | Hồ sơ cụm NASA: cụm nhỏ có ratio_404 TB | cụm 1, 1.215 cửa sổ, ratio_404 TB 0,532 | R/metrics_nasa.json | cluster_profile_kmeans_core[1] |

Lưu ý F: ngưỡng và kích thước cụm NASA trong `metrics_nasa.json` là của lần fit ngày 13/10, số cảnh
báo 2.487 ở khóa `alerts` của file đó đã cũ. Báo cáo chỉ dùng F1, F2, F3, F4. Không nêu ngưỡng NASA.

## G. Thống kê lỗi bằng Spark SQL

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| G1 | NASA: request / 2xx / 3xx / 4xx / 5xx | 1.891.709 / 1.701.534 / 179.200 / 10.899 / 76 | R/error_stats.json | status_summary.nasa |
| G2 | NASA: tỷ lệ lỗi 4xx và 5xx | 0,58 % | R/error_stats.json | status_summary.nasa.error_rate = 0,0058016 |
| G3 | Mô phỏng: request / 2xx / 3xx / 4xx / 5xx | 1.065.283 / 932.824 / 30.725 / 74.689 / 27.045 | R/error_stats.json | status_summary.sim |
| G4 | Mô phỏng: tỷ lệ lỗi | 9,55 % | R/error_stats.json | status_summary.sim.error_rate = 0,0954995 |
| G5 | Luật giờ đột biến | z từ 3 trở lên và ít nhất 50 request | R/error_stats.json | spike_rule |
| G6 | Số giờ đột biến NASA / mô phỏng | 9 trên 662 / 0 trên 25 | R/error_stats.json | spike_count, hours |
| G7 | Giờ đột biến thứ nhất | 24/07/1995 7 giờ UTC, 947 request, 29 lỗi 4xx, tỷ lệ 3,06 %, z = 6,65 | R/error_stats.json | spike_hours.nasa[0] |
| G8 | Giờ đột biến thứ hai | 23/07/1995 7 giờ UTC, 915 request, 27 lỗi 4xx, tỷ lệ 2,95 %, z = 6,35 | R/error_stats.json | spike_hours.nasa[1] |
| G9 | Giờ đột biến thứ ba | 11/07/1995 5 giờ UTC, 1.536 request, 36 lỗi 4xx, tỷ lệ 2,34 %, z = 4,72 | R/error_stats.json | spike_hours.nasa[2] |
| G10 | Giờ đột biến có nhiều request nhất | 18/07/1995 19 giờ UTC, 5.431 request, 102 lỗi 4xx, 5 lỗi 5xx, tỷ lệ 1,97 %, z = 3,71 | R/error_stats.json | spike_hours.nasa[5] |
| G11 | Giờ đột biến thấp nhất trong 9 giờ | 08/07/1995 6 giờ UTC, z = 3,04, tỷ lệ 1,72 % | R/error_stats.json | spike_hours.nasa[8] |
| G12 | Số câu SQL trích nguyên văn | 7 | R/error_stats.json | sql |
| G13 | Đối chứng SQL và DataFrame | 687 dòng mỗi bên, 0 dòng khác nhau, bằng nhau | R/error_stats.json | sql_vs_dataframe |
| G14 | Đối chứng RDD và SQL | 7 mã trạng thái, tổng 1.891.709 mỗi bên, 0 mã lệch | R/error_stats.json | rdd_vs_sql |
| G15 | Path 404 nhiều nhất NASA | /pub/winvn/readme.txt, 667 lần | R/error_stats/top_404_paths.csv | nasa, rank 1 |
| G16 | Path 404 thứ hai NASA | /pub/winvn/release.txt, 547 lần | R/error_stats/top_404_paths.csv | nasa, rank 2 |
| G17 | Host gặp lỗi nhiều nhất NASA | hoohoo.ncsa.uiuc.edu, 367 request, 251 lỗi, 68,4 % | R/error_stats/top_error_ips.csv | nasa, rank 1 |
| G18 | Mô phỏng theo nhãn, brute_force tỷ lệ 401 | 99,7 % | R/error_stats/by_label.csv | brute_force, rate_401 |
| G19 | scan tỷ lệ 4xx | 91,5 % | R/error_stats/by_label.csv | scan, rate_4xx |
| G20 | ddos tỷ lệ 4xx / 5xx / độ trễ TB | 25,0 % / 25,0 % / 1.674 ms | R/error_stats/by_label.csv | ddos |
| G21 | sqli tỷ lệ 5xx | 18,2 % | R/error_stats/by_label.csv | sqli, rate_5xx |
| G22 | Traffic bình thường: 4xx / 5xx / cache MISS / độ trễ TB | 6,3 % / 2,0 % / 28,5 % / 181 ms | R/error_stats/by_label.csv | normal |
| G23 | Tỷ lệ cache MISS của mọi kiểu tấn công | 100 % | R/error_stats/by_label.csv | cache_miss_rate = 1,0 |

## H. Đo hiệu năng lưu trữ, chỉ mang tính minh họa

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| H1 | Quy trình đo | 1 lần khởi động, 5 lần đo, luân phiên thứ tự, không cache | R/benchmark_summary.json | protocol |
| H2 | Cụm khi đo | 1 worker, song song mặc định 2, 16 partition shuffle | R/benchmark_summary.json | cluster |
| H3 | JSONL bronze / Parquet silver, trung vị | 2,42 giây / 0,47 giây | R/benchmark_summary.json | comparisons.format.median_seconds |
| H4 | Tỷ số JSONL trên Parquet | 5,10 lần | R/benchmark_summary.json | comparisons.format.ratio_slow_over_fast |
| H5 | Spark SQL / DataFrame API, trung vị | 0,42 giây / 0,41 giây, tỷ số 1,02 | R/benchmark_summary.json | comparisons.api |
| H6 | Lọc theo partition / lọc theo event_time, trung vị | 0,24 giây / 0,33 giây, tỷ số 1,37 | R/benchmark_summary.json | comparisons.partition_filter |
| H7 | Dung lượng bronze JSONL / silver Parquet | 555.314.411 byte / 81.022.214 byte, gấp 6,85 lần | R/benchmark_summary.json | dataset_bytes |
| H8 | Mọi cặp biến thể cho cùng kết quả | có, 99 dòng và 4 dòng | R/benchmark_summary.json | comparisons.*.results_equal, result_rows |
| H9 | Giờ dùng để thử lọc partition | 10/01/2026, giờ 12 | R/benchmark_summary.json | partition_filter |
| H10 | Bảng 30 lần đo chi tiết | 30 dòng | R/benchmark.csv | toàn file |

Ghi chú H7: 555.314.411 byte là dung lượng thư mục `bronze/demo_sim`, còn 529,6 MB ở C13 là cùng số đó tính
theo MiB. Khi viết dùng một cách thống nhất, đề xuất dùng MB theo C13 cho bảng HDFS và tỷ số 6,85 lần cho
mục hiệu năng.

## I. Phát hiện thời gian thực bằng mô hình KMeans và CBLOF

Ba bài kiểm thử chạy lượt A2 ngày 05/12/2026 bằng `scripts/run_realtime_model_check.py`, script này gọi
`scripts/verify_realtime.py --detector model`, chạy lần lượt ddos, scan, none, mỗi bài chạy đúng một lần.
Stream dùng model `data/gold/models/kmeans_core` và ngưỡng θ 7,4929 như bản lô. Log đầy đủ ở
`data/logs/realtime_model_<kiểu>.log`, không commit. Bài traffic thường không đạt và được giữ nguyên kết quả.

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| I1 | Bộ phát hiện và ngày chạy của ba bài | KMeans và CBLOF, 05/12/2026 | R/realtime_model_ddos.json, R/realtime_model_scan.json, R/realtime_model_none.json | detector = kmeans_cblof, run_date, es_counts.detectors_seen |
| I2 | DDoS: độ trễ từ lúc tấn công tới khi có cảnh báo | 14,4 giây | R/realtime_model_ddos.json | verify_result.latency_seconds = 14,389 |
| I3 | DDoS: số IP tấn công / bản ghi tấn công / bản ghi thường | 21 / 893 / 159 | R/realtime_model_ddos.json | manifest.attack_ips, attack_records, normal_records |
| I4 | DDoS: cửa sổ bị cảnh báo / IP tấn công bị cảnh báo / cửa sổ báo nhầm | 105 / 21 trên 21 / 0 | R/realtime_model_ddos.json | es_counts.alert_windows_total, attack_ips_alerted, false_positive_windows |
| I5 | DDoS: document cảnh báo trước và sau khi khởi động lại stream | 105 và 105 | R/realtime_model_ddos.json | verify_result.alert_documents_before_restart, after |
| I6 | Scan: độ trễ | 16,4 giây | R/realtime_model_scan.json | verify_result.latency_seconds = 16,392 |
| I7 | Scan: số IP / bản ghi tấn công / bản ghi thường | 1 / 30 / 159 | R/realtime_model_scan.json | manifest |
| I8 | Scan: cửa sổ bị cảnh báo / IP bị cảnh báo / báo nhầm / document trước và sau khởi động lại | 5 / 1 trên 1 / 0 / 5 và 5 | R/realtime_model_scan.json | es_counts, verify_result |
| I9 | Traffic thường: thời lượng / bản ghi / kết quả | 180 giây / 346 / không đạt, 5 cửa sổ báo nhầm, giới hạn của bài là 2 | R/realtime_model_none.json | tính từ manifest.started_at, ended_at; manifest.normal_records; passed = false, error_tail, es_counts.false_positive_windows |
| I10 | Traffic thường: chi tiết báo nhầm | 1 IP, 5 cửa sổ trượt chồng lên nhau, mỗi cửa sổ 3 đến 4 request, tỷ lệ 5xx 0,5 đến 0,67, điểm 7,53 và 10,76 so với ngưỡng 7,49, mức nghiêm trọng thấp | R/realtime_model_none.json | es_counts.false_positive_ips, false_positive_details |
| I11 | Cửa sổ đặc trưng stream ghi vào Elasticsearch trong mỗi bài, ddos / scan / thường | 200 / 99 / 255 | R/realtime_model_*.json | es_counts.feature_windows |
| I12 | Luật Kibana: lịch sử tăng một mục mỗi bài đạt, lượt chạy thành công | ddos 13 lên 14, 404 ms; scan 14 lên 15, 497 ms | R/realtime_model_ddos.json, R/realtime_model_scan.json | verify_result.history_before, history_after, rule_execution_status |
| I13 | Kiểm thử chức năng nhánh model trên streaming | đạt, 279 cửa sổ, index riêng, dữ liệu thử | R/model_streaming_verification.json | toàn file |

Lý do báo nhầm I10: cửa sổ 5 phút trượt mỗi 1 phút nên một nhóm request lỗi nằm trong tối đa 5 cửa sổ, và
ngưỡng θ được chọn trên cửa sổ cố định của dữ liệu lô, chưa hiệu chỉnh cho cửa sổ trượt ít request. Đây là
hạn chế đưa vào mục 4.2, không phải lỗi hạ tầng nên không chạy lại.

## I'. Kiểm thử thời gian thực cũ bằng luật dự phòng, ngày 13/10/2026

Chạy trước khi model được bàn giao. Chỉ dùng làm số so sánh phụ, ghi rõ là luật dự phòng.

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| IR1 | Bộ phát hiện | luật dự phòng, không phải KMeans | R/realtime_ddos.json, R/realtime_scan.json, R/realtime_normal.json | detector = rule_fallback |
| IR2 | DDoS: độ trễ | 18,33 giây | R/realtime_ddos.json | latency_seconds |
| IR3 | DDoS: document cảnh báo trước và sau khởi động lại | 105 và 105 | R/realtime_ddos.json | alert_documents_before_restart, after |
| IR4 | Scan: độ trễ | 12,3 giây | R/realtime_scan.json | latency_seconds = 12,295 |
| IR5 | Traffic thường: thời lượng / bản ghi / cảnh báo sai | 180 giây / 352 / 0 | R/realtime_normal.json | duration_seconds, normal_records, false_positive_alerts |

## J. Elasticsearch và Kibana

| # | Đại lượng | Giá trị | File nguồn | Khóa |
|---|---|---|---|---|
| J1 | Document log mô phỏng / log NASA | 1.065.283 / 1.891.709 | R/export_metrics.json | logs-sim:sim, logs-nasa:nasa |
| J2 | Document đặc trưng mô phỏng / NASA | 238.295 / 358.687 | R/export_metrics.json | log-features:sim, log-features:nasa |
| J3 | Document cảnh báo mô phỏng / NASA | 2.069 / 2.423 | R/export_metrics.json | log-alerts:sim, log-alerts:nasa |
| J4 | Số dashboard / số panel tham chiếu khi nhập vào space mới | 2 / 18 | R/dashboard_import_verification.json | dashboards, panel_references |
| J5 | Kiểm thử hợp đồng serving | xuất NASA hai lần vẫn 3 document, giữ dòng trùng thật, điểm hữu hạn | R/serving_contract_verification.json | toàn file |

`export_metrics.json` được dựng lại ở lượt A từ 6 dòng kết quả JSON trong `data/logs/hdfs-export_to_es-*.log`
của lần export chính thức 05/12. Bản trước là số của lần export thử tháng 10 với 61.643 dòng, đã lỗi thời.

## K. Cấu hình và môi trường, lấy từ code, không phải số đo

| # | Đại lượng | Giá trị | File nguồn |
|---|---|---|---|
| K1 | Worker Spark | 1 worker, 2 lõi, 2 GB | `.env` SPARK_WORKER_CORES, SPARK_WORKER_MEMORY; R/benchmark_summary.json cluster |
| K2 | Phiên bản Spark / Elasticsearch, Kibana / Hadoop | Spark 3.5.8, Java 17, Python 3 / 8.19.14 / Hadoop 3.2.1 | `.env` SPARK_IMAGE_TAG, ELASTIC_STACK_VERSION, HADOOP_IMAGE_TAG |
| K3 | Shuffle partition khi chạy pipeline | 16 | `scripts/run_all.py` hàm submit |
| K4 | Partition sau khi đọc file gzip NASA | 16 | `jobs/ingest_nasa.py` --partitions |
| K5 | Bộ sinh dữ liệu chính | 1.440 phút, 12 request mỗi giây, 30 chiến dịch mỗi loại tấn công, bắt đầu 10/01/2026, seed 42 | `scripts/run_all.py` prepare_batch |
| K6 | Streaming: cửa sổ / bước trượt / watermark / trigger | 5 phút / 1 phút / 2 phút / 10 giây | `jobs/stream_detect.py` |
| K7 | Luật Kibana: chu kỳ / khung thời gian / điều kiện | 30 giây / 1 phút / số document lớn hơn 0 | `scripts/kibana_setup.py` setup_rule |
| K8 | Mức nghiêm trọng | cao khi điểm gấp 2 lần ngưỡng, trung bình khi gấp 1,5 lần, còn lại thấp | `jobs/serving_common.py` add_alert_fields |
| K9 | Cụm lớn theo CBLOF | cụm chiếm từ 5 % số điểm | `jobs/features_common.py` LARGE_CLUSTER_MIN_FRAC |
| K10 | Trang giám sát: kịch bản / thời lượng / tấn công bắt đầu sau | 90 giây / 20 giây, cho phép tối đa 2 cảnh báo sai ở kịch bản bình thường | `console/runner.py` |
| K11 | Ngưỡng luật viết tay | flood: burst_rate từ 2 và n_req từ 20; scan: ratio_404 từ 0,5 và từ 10 path; many_errors: ratio_4xx từ 0,6 và n_req từ 10; suspicious_path: ratio_sus_path từ 0,3 | `jobs/features_common.py` rules |

## L. Số KHÔNG được đưa vào báo cáo

| Số | Lý do |
|---|---|
| Lần chạy thử 18/11 | Không có file kết quả |
| 2.469 hoặc 2.487 cảnh báo NASA | Số cũ, thay bằng 2.423 ở F3 |
| Ngưỡng NASA 6,2966 trong metrics_nasa.json | Của lần fit 13/10, không còn dùng |
| Ngưỡng NASA 7,9931 của lần chạy 05/12 | Chỉ có trong log `data/logs/hdfs-score_demo_batch-nasa.log`, không có file trong `data/reports/` |
| 4 lõi worker | Cấu hình cũ, máy demo dùng 2 lõi theo K1 |
| 61.643 dòng trong hdfs_verification.json | Lần kiểm thử HDFS tháng 10 với bộ dữ liệu nhỏ, không phải bộ dữ liệu chính |
| Số IP khác nhau 81.919 trên dashboard Kibana | Chỉ có trong ảnh chụp, là số xấp xỉ của Elasticsearch, lệch với A12 |
| Số I1 đến I11 cũ của luật dự phòng khi trình bày như kết quả chính | Thay bằng kết quả mô hình ở mục I, số cũ chỉ dùng ở mục I' |
