# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

Dữ liệu: `offices` là list các cặp `(tên bưu cục, parcels)`; `parcels` là list `(giờ, mã)` đã xếp theo giờ.
Giờ là chuỗi `HH:MM` đủ 5 ký tự nên so sánh chuỗi cho đúng thứ tự thời gian.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Không | `<số>. <tên>: <n> bưu phẩm` cho từng bưu cục | Bưu cục rỗng: `0 bưu phẩm` |
| 2. Nhận bưu phẩm | Số bưu cục, mã, giờ (đều là chuỗi) | `Đã nhận <mã> tại bưu cục <tên>`; bưu phẩm được thêm vào cuối bưu cục | Sau `Lỗi:`, theo thứ tự: `Bưu cục phải từ 1 đến <k>` → `Mã bưu phẩm phải có dạng VP và 4 chữ số` → `Mã bưu phẩm đã có: <mã>` → `Giờ phải có dạng HH:MM từ 06:00 đến 21:00` → `Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`. Bưu cục sai thì báo lỗi bưu cục, kể cả khi mã và giờ cũng sai (bẫy 4) |
| 3. Xem bảng kê chung | Không | `<i>. <giờ> \| <mã>`, rồi `Tổng <n> bưu phẩm, <c> phép so sánh` | Cùng giờ: bưu cục đứng trước đi trước (bẫy 1). Mọi bưu cục rỗng: `Tổng 0 bưu phẩm, 0 phép so sánh` (bẫy 2). Dữ liệu bưu cục giữ nguyên (bẫy 3) |
| 4. Xem trong khung giờ | Giờ bắt đầu, giờ kết thúc (chuỗi) | Các dòng `<i>. <giờ> \| <mã>`, tính cả hai đầu | Sai dạng: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`. Khung ngược: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`. Không có: `Không có bưu phẩm trong khung giờ này` |
| 5. Thoát | Không | `Tạm biệt!` | |
| Chọn menu | Chuỗi | Chạy chức năng 1 đến 5 | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Trường hợp riêng của bẫy 2: chỉ có một bưu cục thì `merge_all` trả về list mới, không phải chính list của bưu cục.

Bẫy 5 (20 bưu cục, 40.000 bưu phẩm trong 3 giây): dùng phép trộn tự viết, mỗi lần trộn chạy tuyến tính, không dùng `sort()`, `sorted()`.

## 2. Luồng chương trình

```text
offices = make_offices()
lặp:
    in menu, đọc lựa chọn
    nếu lựa chọn = 5: thoát vòng lặp
    nếu lựa chọn không thuộc 1..4: báo không hợp lệ, lặp tiếp
    thử:
        1: in số bưu phẩm của từng bưu cục
        2: đọc số bưu cục, mã, giờ -> add_parcel -> in xác nhận
        3: merge_all -> in bảng kê và dòng tổng
        4: đọc hai giờ -> in_window -> in kết quả hoặc thông báo không có
    nếu gặp ValueError: in "Lỗi: <thông báo>"
in "Tạm biệt!"
```

Hàm nghiệp vụ trong `bang_ke.py` chỉ nhận tham số, trả kết quả hoặc `raise ValueError`; mọi `input()`, `print()` nằm trong `main.py`.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_all`

1. Đặt `result = []`, `total = 0`.
2. Với từng bưu cục theo thứ tự trong danh sách:
   1. Gọi `merge_two(result, parcels)`: `result` bên trái, bưu cục mới bên phải.
   2. Đặt `i = 0`, `j = 0`, list mới `merged`.
   3. Khi cả hai bên còn phần tử: tăng số phép so sánh; nếu `giờ left[i] <= giờ right[j]` thì lấy `left[i]`, tăng `i`; ngược lại lấy `right[j]`, tăng `j`.
   4. Chép phần còn lại của bên chưa hết (không tốn phép so sánh).
   5. Gán `result = merged`, cộng số phép so sánh vào `total`.
3. Trả `(result, total)`.

### Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["result = [], total = 0"]
    B --> C{Còn bưu cục?}
    C -- Không --> Z([Trả result, total])
    C -- Có --> D["left = result, right = parcels<br/>i = 0, j = 0, merged = []"]
    D --> E{"i < len(left) và j < len(right)?"}
    E -- Có --> F["total = total + 1"]
    F --> G{"giờ left[i] <= giờ right[j]?"}
    G -- Có --> H["thêm left[i], i = i + 1"]
    G -- Không --> I["thêm right[j], j = j + 1"]
    H --> E
    I --> E
    E -- Không --> K["chép phần còn lại vào merged<br/>result = merged"]
    K --> C
```

### Chạy tay trên dữ liệu mẫu

**Bưu cục 1 (Cầu Giấy).** `result` rỗng nên chép thẳng cả 3 bưu phẩm, 0 phép so sánh.
`result`: 1001 (07:10), 1004 (08:40), 1007 (10:05). **Tổng: 0.**

**Bưu cục 2 (Hà Đông):** 1002 (07:10), 1005 (09:00).

| Phép so sánh | left | right | Lấy |
|---|---|---|---|
| 1 | 07:10 (1001) | 07:10 (1002) | 1001 (cùng giờ, lấy trái) |
| 2 | 08:40 (1004) | 07:10 (1002) | 1002 |
| 3 | 08:40 (1004) | 09:00 (1005) | 1004 |
| 4 | 10:05 (1007) | 09:00 (1005) | 1005 |

Bên phải hết, chép 1007. `result`: 1001, 1002, 1004, 1005, 1007. 4 phép so sánh. **Tổng: 4.**

**Bưu cục 3 (Long Biên):** 1003 (06:55), 1006 (08:40), 1008 (11:30).

| Phép so sánh | left | right | Lấy |
|---|---|---|---|
| 1 | 07:10 (1001) | 06:55 (1003) | 1003 |
| 2 | 07:10 (1001) | 08:40 (1006) | 1001 |
| 3 | 07:10 (1002) | 08:40 (1006) | 1002 |
| 4 | 08:40 (1004) | 08:40 (1006) | 1004 (cùng giờ, lấy trái) |
| 5 | 09:00 (1005) | 08:40 (1006) | 1006 |
| 6 | 09:00 (1005) | 11:30 (1008) | 1005 |
| 7 | 10:05 (1007) | 11:30 (1008) | 1007 |

Bên trái hết, chép 1008. 7 phép so sánh. **Tổng: 11.**

**Kết quả:** VP1003, VP1001, VP1002, VP1004, VP1006, VP1005, VP1007, VP1008.

## 4. Quy định cùng giờ

- `merge_two` dùng `<=`: khi hai giờ bằng nhau, phần tử bên trái được lấy trước. Nếu dùng `<` thì bên phải sẽ chen lên trước, sai quy định.
- `merge_all` trộn theo đúng thứ tự danh sách và luôn đặt `result` (gồm các bưu cục đứng trước) ở bên trái, bưu cục mới ở bên phải. Vì vậy sau mỗi lượt, các bưu phẩm cùng giờ vẫn xếp theo thứ tự bưu cục.
- Trong cùng một bưu cục, `i` và `j` chỉ tăng nên thứ tự ban đầu được giữ.
- Kết quả chỉ phụ thuộc vào dữ liệu và thứ tự bưu cục, nên in bao nhiêu lần cũng giống nhau và đối soát không bị lệch.

## 5. Chi phí khi có k bưu cục

Giả sử mỗi bưu cục có m bưu phẩm. Lượt trộn thứ i tạo list mới dài `i·m`, nên tổng số phần tử được chép là:

`m + 2m + ... + km = m·k·(k+1)/2 ≈ k²·m/2`

Với k = 20, m = 2000: `2000·20·21/2 = 420.000` phần tử được chép.

**Cách tốn ít hơn (chỉ mô tả): trộn theo từng cặp.** Mỗi vòng trộn các danh sách đứng cạnh nhau (1 với 2, 3 với 4, ...), danh sách lẻ cuối giữ nguyên vị trí cho vòng sau; lặp đến khi còn một danh sách. Số vòng là `⌈log₂k⌉`, mỗi vòng chép tối đa `k·m` phần tử, tổng cỡ `k·m·log₂k`. Với ví dụ trên là 5 vòng, tối đa 200.000 phần tử. Vẫn giữ được quy định cùng giờ vì chỉ trộn hai nhóm liền kề và nhóm đứng trước luôn ở bên trái.
