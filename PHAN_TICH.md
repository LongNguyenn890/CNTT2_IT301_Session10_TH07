# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem hàng đợi| | Dòng vé CT0001, CT0002, ... (nếu có khách) và Đang chờ <k>/<capacity> khách (thêm  (đầy) khi is_full())| Hàng trống → chỉ in Đang chờ 0/<capacity> khách; đầy → Đang chờ 12/12 khách (đầy)|
| Khách xếp hàng| n_text: str| Cấp vé CTxxxx, in Đã cấp vé <đầu> đến <cuối>| - Ngoài 1..10, chữ, rỗng → Lỗi: Số khách phải từ 1 đến 10 <br> - Không đủ chỗ cho cả nhóm → Lỗi: Hàng chờ chỉ còn <r> chỗ| 
| Cabin rời ga| | Lấy tối đa 6 khách đầu hàng, in Cabin chở: <vé1>, <vé2>, ...| Hàng trống → Lỗi: Không có khách đang chờ|
| Chọn giải pháp bằng hàng chờ| sub: str| Chuyển sang QueueV1/QueueV2 giữ nguyên khách & thứ tự, in Đang dùng giải pháp <1\|2>, giữ <k> khách| Chọn khác 1/2 → Lựa chọn không hợp lệ|
| ĐO so sánh hai giải pháp| | Bảng n \| giải pháp 1 (ms) \| giải pháp 2 (ms) với n = 20000, 40000, 80000| Dữ liệu đo bằng workload(cls, n)|
| Thoát và Menu sai| choice: str| Chọn 6 → Cáp treo dừng hoạt động. Tạm biệt! và dừng| Menu khác 1..6 → Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6|

## 2. Luồng chương trình

```
Khởi tạo station = make_station() (sức chứa 12, có sẵn 8 khách, mặc định QueueV1).
Lặp while True: gọi show_menu() → đọc choice:
    "1": in danh sách station.queue.items() (nếu không rỗng) và dòng trạng thái Đang chờ k/capacity khách (+  (đầy) nếu đầy).
    "2": đọc số khách → gọi join(station, n_text) → in thông báo vé đã cấp; gặp ValueError in Lỗi: <thông báo>.
    "3": gọi board(station) → in Cabin chở: ...; gặp ValueError in Lỗi: <thông báo>.
    "4": in menu phụ 1. Giải pháp 1  2. Giải pháp 2 → gọi switch(station, QueueV1/QueueV2) → in xác nhận; sai chọn in Lựa chọn không hợp lệ..
    "5": gọi benchmark(SIZES) và in bảng thời gian.
    "6": in Cáp treo dừng hoạt động. Tạm biệt! và break.
    Khác: in thông báo menu sai và lặp tiếp.
```

## 3. Hai giải pháp

### Giải pháp 1 - QueueV1 (dùng list Python với append và pop(0))
- Ý tưởng: Lưu các phần tử trong _data = []. Khi enqueue, kiểm tra len(_data) == capacity rồi append; khi dequeue, kiểm tra rỗng rồi pop(0).
- Sơ đồ vùng lưu trữ trên Bẫy 1 (capacity = 3: thêm a, b, c, lấy a, thêm d):
    - Khởi tạo: []
    - Thêm a, b, c: ['a', 'b', 'c'] (đầy)
    - Lấy a (pop(0)): ['b', 'c'] (dời b, c sang trái 1 ô)
    - Thêm d (append): ['b', 'c', 'd']

- Mã giả:
```
enqueue(v): nếu len(_data) == capacity báo đầy; ngược lại _data.append(v)
dequeue():  nếu _data rỗng báo rỗng; ngược lại trả _data.pop(0)
```

### Giải pháp 2 - QueueV2 (Hàng đợi vòng — Circular Buffer trên mảng cố định)

- Ý tưởng: Cấp phát đúng 1 lần _buf = [None] * capacity trong __init__, duy trì 3 biến _head (vị trí đầu), _tail (vị trí ghi tiếp), _count (số phần tử). Khi thêm/lấy chỉ tăng chỉ số quay vòng bằng phép chia lấy dư (idx + 1) % capacity, không bao giờ dời phần tử.
- Sơ đồ vùng lưu trữ trên Bẫy 1 (capacity = 3: thêm a, b, c, lấy a, thêm d):
    - Khởi tạo: [None, None, None], head=0, tail=0, count=0
    - Thêm a: ['a', None, None], head=0, tail=1, count=1
    - Thêm b: ['a', 'b', None], head=0, tail=2, count=2
    - Thêm c: ['a', 'b', 'c'], head=0, tail=0, count=3 (tail quay vòng về 0)
    - Lấy a: [None, 'b', 'c'], head=1, tail=0, count=2 (chỉ tăng head lên 1, không dời b, c)
    - Thêm d: ['d', 'b', 'c'], head=1, tail=1, count=3 (ghi d vào ô 0 vừa trống; duyệt từ head ra ['b', 'c', 'd'])

- Mã giả:
```
enqueue(v):
    nếu _count == capacity: báo đầy
    _buf[_tail] = v; _tail = (_tail + 1) % capacity; _count += 1
dequeue():
    nếu _count == 0: báo rỗng
    v = _buf[_head]; _buf[_head] = None; _head = (_head + 1) % capacity; _count -= 1
    trả về v
items():
    trả về [_buf[(_head + i) % capacity] với i từ 0 đến _count - 1]
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | dequeue: O(n), workload: O(n²)| Mọi thao tác trừ items() đều O(1), workload: O(n)|
| Bộ nhớ | Động O(k)| Cố định O(capacity) cấp một lần duy nhất, không phát sinh cấp phát lại/phân mảnh|
| Độ dễ đọc | Rất ngắn, dễ hiểu ngay| Rõ ràng nếu nắm phép quay vòng % capacity|
| Dễ bảo trì | Rất dễ| Cần chú ý cập nhật đồng bộ _head, _tail, _count (và gán None khi dequeue để giải phóng tham chiếu)|
| Phù hợp ngày lễ | Không phù hợp (khu chờ lớn vài chục nghìn chỗ sẽ chậm rõ rệt)| Rất phù hợp (xử lý 100.000 chỗ trong ~0.05 giây, tốc độ ổn định)|

Phiên bản Python, máy đo:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20000 | 49.2 | 6.1|
| 40000 | 184.8 | 12.7|
| 80000 | 777.8 | 28.0|

Lựa chọn và lý do: Chọn Giải pháp 2 (QueueV2 — hàng đợi vòng). Vì khu chờ có capacity cố định biết trước, việc cấp phát một mảng cố định và dùng con trỏ quay vòng giúp loại bỏ hoàn toàn chi phí dời phần tử, đạt O(1) cho cả enqueue và dequeue, nhanh hơn giải pháp 1 khoảng 24 lần ở n = 80.000 và đáp ứng nhẹ nhàng ngưỡng 100.000 chỗ trong 1 giây.
