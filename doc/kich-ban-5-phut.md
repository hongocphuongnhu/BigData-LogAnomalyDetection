# Kịch bản demo 5 phút

Chỉ demo, không chiếu slide. *Chữ nghiêng là lời nói, đọc to.* Chữ thẳng là ghi chú, không đọc.
Số chạy trực tiếp (trong ngoặc vuông) thì **đọc đúng số đang hiện trên màn hình**.
Câu ghi "(nếu còn giờ)" là câu thêm: thấy mình đang nhanh thì nói, trễ thì bỏ.

---

## Chuẩn bị trước giờ (không tính vào 5 phút)

1. Mở Docker Desktop. Terminal trong VS Code:
   ```powershell
   docker compose up -d
   docker compose ps
   ```
   Đạt khi 6 container `Up`.
2. Cùng terminal (chỉ một terminal chạy lệnh này):
   ```powershell
   python -m console.server
   ```
3. Terminal thứ hai:
   ```powershell
   start http://127.0.0.1:8765
   start "http://localhost:9870/explorer.html#/lake"
   start http://localhost:8080
   ```
   Xếp tab: **Ctrl+1** trang giám sát, **Ctrl+2** HDFS, **Ctrl+3** Spark.
4. Trên trang giám sát: **Tổng quan** có 5 thẻ xanh; **Kibana** → **Log & lỗi** hiện số; **Cảnh báo** có danh sách.
   Bấm **Ctrl + +** cho chữ to.
5. Mở sẵn video dự phòng `doc/demo-live.webm`, tạm dừng ở đầu.
6. **Bật bộ phát hiện ngay trước lượt của mình** (lúc nhóm trước sắp xong hoặc lúc thầy gọi tên):
   **Mô phỏng** → **Bật bộ phát hiện**, chờ hiện **"Sẵn sàng"** (khoảng 30 giây), rồi quay về **Tổng quan**.
   Nó tự tắt sau 10 phút, nên đừng bật sớm hơn. Lỡ tắt rồi thì bật lại.

> **Không bấm "Chạy kiểm tra"** ở bất cứ lúc nào.

---

## Lịch trình

| Giờ | Bước | Yêu cầu đề bài |
|---|---|---|
| 0:00 | 1. Mở đầu | 1. Dữ liệu log |
| 0:40 | 2. HDFS | 2. Lưu trữ |
| 1:20 | 3. Spark | 3. Spark xử lý |
| 1:45 | 4. Dashboard lỗi | 5. Dashboard |
| 2:20 | 5. Chạy tấn công DDoS | |
| 2:40 | 6. Cách phát hiện, cảnh báo theo lô | 4. Phát hiện bất thường |
| 3:25 | 7. Cảnh báo thời gian thực | 4. Phát hiện bất thường |
| 3:50 | 8. Đọc kết quả | |
| 4:10 | 9. Kibana, luật cảnh báo | 5. Cảnh báo |
| 4:35 | 10. Kết luận | |

---

## Kịch bản

**Bước 1. Mở đầu (0:00)**
- Màn hình: trang giám sát, **Tổng quan**.
- Nói:
  > *"Em chào thầy. Đề tài của nhóm em là phân tích log truy cập web để phát hiện bất thường.*
  > *Nói đơn giản là mỗi lần có người vào trang web, máy chủ sẽ ghi lại một dòng log.*
  > *Nhóm em đọc những dòng log đó để tìm ra IP nào có hành vi lạ, ví dụ dò mật khẩu hay tấn công DDoS."*
  >
  > *"Dữ liệu thì nhóm em dùng hai nguồn. Một là log thật của máy chủ web NASA năm 1995.*
  > *Hai là log mô phỏng nhóm em tự sinh, có cài sẵn tấn công và đánh dấu dòng nào là tấn công.*
  > *Toàn bộ hệ thống chạy trên Docker, thầy thấy năm thẻ xanh ở đây là Spark, HDFS, Elasticsearch với Kibana đang chạy."*

**Bước 2. HDFS (0:40)**
- Bấm: **Ctrl+2** → `silver` → `nasa_access` → một thư mục `dt=…`.
- Nói:
  > *"Đây là chỗ nhóm em lưu dữ liệu, trên HDFS. Thầy thấy có bốn thư mục, tức là bốn tầng.*
  > *Raw với bronze là log gốc, để nếu code sai thì còn chạy lại được. Silver là log đã làm sạch,*
  > *còn gold là kết quả: đặc trưng, điểm bất thường và cảnh báo."*
  >
  > *"Em mở silver ra thì dữ liệu được chia theo ngày, theo giờ, lưu dạng Parquet.*
  > *Dòng nào bị lỗi thì không xóa đi mà để riêng trong thư mục `_rejected`."*

**Bước 3. Spark (1:20)**
- Bấm: **Ctrl+3**.
- Nói:
  > *"Còn đây là cụm Spark. Cái đang chạy ở trên là bộ phát hiện thời gian thực.*
  > *Phía dưới là các job nhóm em đã chạy theo lô: làm sạch, tính đặc trưng, chấm điểm với thống kê lỗi."*

**Bước 4. Dashboard thống kê lỗi (1:45)**
- Bấm: **Ctrl+1** → **Kibana** → **Log & lỗi**.
- Nói:
  > *"Sau khi Spark xử lý xong thì kết quả được đẩy sang Elasticsearch, rồi Kibana vẽ thành dashboard.*
  > *Đây là log NASA, sau khi làm sạch còn 1.891.709 request, tỷ lệ lỗi khoảng 0,58%.*
  > *Biểu đồ này là các mã trạng thái theo thời gian, còn đây là những đường dẫn bị lỗi 404 nhiều nhất."*

**Bước 5. Chạy tấn công (2:20)**
- Bấm: **Mô phỏng** → chọn **DDoS phá cache** → **Chạy kịch bản**.
- Nói:
  > *"Bây giờ em cho thầy xem phần thời gian thực. Em chạy thử một cuộc tấn công DDoS dài 90 giây.*
  > *20 giây đầu là người dùng bình thường, sau đó sẽ có vài chục IP cùng tấn công vào.*
  > *Nút này chỉ để phát log giả thôi ạ, còn việc phát hiện là Spark tự làm."*

**Bước 6. Cách phát hiện, trong lúc chờ (2:40)**
- Bấm: **Cảnh báo** → tab **NASA**.
- Nói:
  > *"Trong lúc chờ, em nói qua cách phát hiện. Một request riêng lẻ thì không nói lên được gì,*
  > *nên Spark gom log của từng IP trong mỗi 5 phút, rồi tính 11 đặc trưng, như gửi nhanh cỡ nào, bị lỗi bao nhiêu."*
  >
  > *"Sau đó nhóm em dùng KMeans để phân cụm. KMeans không cần biết trước đâu là tấn công.*
  > *Cửa sổ nào nằm càng xa nhóm đông thì càng đáng ngờ, xa quá ngưỡng 7,49 là bị cảnh báo.*
  > *Thử trên log mô phỏng thì F1 được 0,836, và gần như bắt hết tấn công, recall là 0,998."*
  >
  > (nếu còn giờ) *"Đây là cảnh báo trên log NASA. Mỗi cảnh báo có IP, điểm, với lý do ghi bằng tiếng Việt luôn."*

**Bước 7. Cảnh báo thời gian thực (3:25)**
- Bấm: tab **Thời gian thực**.
- Nói:
  > *"Thầy thấy cảnh báo của cuộc tấn công lúc nãy đã hiện lên rồi. Cứ 10 giây Spark đọc log mới một lần,*
  > *dùng đúng mô hình lúc nãy để chấm điểm, rồi ghi cảnh báo sang Elasticsearch."*
- Chưa thấy cảnh báo mới thì chờ vài giây. **Không đọc số trên tên tab** (gồm cả các lần chạy trước).

**Bước 8. Đọc kết quả (3:50)**
- Bấm: **Mô phỏng**, nhìn ô kết quả.
- Nói:
  > *"Kết quả là hệ thống bắt được [x] trên [y] IP tấn công, chỉ khoảng [số] giây sau khi tấn công bắt đầu."*

**Bước 9. Kibana và luật cảnh báo (4:10)**
- Bấm: **Kibana** → **Bất thường · 30 phút**.
- Nói:
  > *"Bên Kibana cũng có dashboard cho người trực, tự cập nhật liên tục. Nhóm em có đặt một luật cảnh báo,*
  > *cứ 30 giây kiểm tra một lần, có bất thường mới là kích hoạt. Ô này là số lần luật đã kích hoạt."*
- Luật còn 0 thì nói *"Luật 30 giây chạy một lần, đang chờ lượt tiếp theo ạ"* rồi sang bước 10.

**Bước 10. Kết luận (4:35)**
- Bấm: **Mô phỏng** → **Dừng**.
- Nói:
  > *"Như vậy là hệ thống của nhóm em có đủ năm phần thầy yêu cầu: có dữ liệu log máy chủ web,*
  > *lưu trên HDFS với Elasticsearch, dùng Spark để xử lý và trích đặc trưng, dùng KMeans để phát hiện bất thường,*
  > *và có dashboard với cảnh báo trên Kibana. Phần trình bày của nhóm em đến đây là hết, em cảm ơn thầy."*

---

## Nếu trễ giờ

- Bỏ **bước 3** (Spark) và câu "(nếu còn giờ)" ở bước 6 trước.
- Gộp bước 8 và 9: đọc x/y rồi chuyển Kibana, nói một câu.

## Dự phòng

| Tình huống | Làm gì |
|---|---|
| Thẻ ở **Tổng quan** đỏ | Docker Desktop → Restart, chờ 1 phút, F5 |
| Bộ phát hiện báo lỗi, hoặc "Đang khởi động" quá 1 phút | Chiếu video `doc/demo-live.webm`, nói theo bước 7–9 |
| Bộ phát hiện đã tự tắt (bật sớm quá 10 phút) | Bấm **Bật bộ phát hiện** lại, trong lúc chờ thì làm bước 2–4 |
| Tab Kibana trong trang giám sát bị trắng | Mở `localhost:5601`, vào dashboard tương ứng |

## Sau buổi bảo vệ

Ctrl+3 (Spark): **Running Applications** phải là 0. Còn app treo thì:
```powershell
docker compose exec -T spark-master pkill -f stream/console/checkpoint
```
