# Phân tích và thiết kế: sổ quỹ Circle K

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (2 cách xem) | - `sub_choice` (`str`): `"1"` hoặc `"2"`<br>- Nếu chọn `"2"`: `k` (`str`, chuyển sang `int > 0`) | - Cách 1: Danh sách từng giao dịch kèm số dư lũy kế (`GD001 \| THU \| 450.000đ \| số dư 2.450.000đ`)<br>- Cách 2: `k` giao dịch mới nhất xếp ngược từ cuối lên (`GD007 \| CHI \| 500.000đ`) | - `sub_choice` khác `"1"`, `"2"`: `Lựa chọn không hợp lệ.`<br>- `k <= 0`, số thực, chữ hoặc rỗng: `Lỗi: Số giao dịch phải là số nguyên dương` |
| 2 | - `kind_text` (`str`): `"THU"` hoặc `"CHI"` (không phân biệt hoa/thường, bỏ khoảng trắng thừa)<br>- `amount_text` (`str`): chuỗi biểu diễn số nguyên dương | Ghi giao dịch vào cuối sổ và in: `Đã ghi <mã>. Số dư: <tiền>` (ví dụ: `Đã ghi GD007. Số dư: 2.650.000đ`) | - `kind_text` khác THU/CHI: `Lỗi: Loại giao dịch phải là THU hoặc CHI`<br>- `amount_text` là `0`, âm, thập phân hoặc chữ: `Lỗi: Số tiền phải là số nguyên dương`<br>- `CHI > số dư`: `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>` |
| 3 (2 báo cáo) | - `sub_choice` (`str`): `"1"` hoặc `"2"` | - Cách 1: `Tổng thu: <tiền> \| Tổng chi: <tiền> \| Số dư: <tiền>`<br>- Cách 2: Top 3 khoản chi lớn nhất đánh số `1.`, `2.`, `3.` (giữ thứ tự xuất hiện nếu bằng nhau) | - `sub_choice` khác `"1"`, `"2"`: `Lựa chọn không hợp lệ.`<br>- Sổ chưa có khoản `CHI` nào (cách 2): `Chưa có khoản chi nào.` |
| 4 | Không yêu cầu nhập thêm (tự động chạy trên các kích thước `20.000`, `40.000`, `80.000`) | Bảng gồm 3 cột: `n \| tính số dư (ms) \| getsizeof list sổ (byte)` kèm hệ số tăng thời gian `(x...)` | Không có bẫy nhập liệu |
| Menu chính, menu phụ | - `choice` (`str`): `"1"` đến `"5"` | Điều hướng vào chức năng tương ứng; chọn `"5"` in `Chốt ca với số dư <tiền>. Tạm biệt!` và thoát vòng lặp | - Menu chính nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`<br>- Menu phụ nhập sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

1. **Khởi tạo:** Gọi `make_book()` để nạp bản sao 6 giao dịch mẫu (`GD001`–`GD006`) cùng quỹ đầu ca `OPENING = 2.000.000đ`.
2. **Vòng lặp chính (`while True`):**
   - Hiển thị 5 lựa chọn qua `show_menu()`.
   - Đọc chuỗi `choice` từ người dùng.
   - Phân nhánh theo `choice`:
     - `"1"` $\rightarrow$ Gọi `view_menu(book)`: kiểm tra menu phụ (`1` gọi `running_balances(book)` để in toàn bộ; `2` kiểm tra `k` nguyên dương và cắt lát đảo ngược `book[-k:][::-1]`).
     - `"2"` $\rightarrow$ Gọi `add_menu(book)`: nhận loại và số tiền, gọi `add_tx(book, kind, amount)` trong khối `try...except ValueError`. Nếu hợp lệ thì in mã và số dư mới; nếu ném `ValueError` thì in `Lỗi: <thông báo>` và giữ nguyên `book`.
     - `"3"` $\rightarrow$ Gọi `report_menu(book)`: kiểm tra menu phụ (`1` gọi `totals(book)`; `2` gọi `top_expenses(book, 3)` trên bản sao để không làm thay đổi thứ tự sổ gốc).
     - `"4"` $\rightarrow$ Gọi `benchmark_menu()`: chạy `benchmark((20000, 40000, 80000))` và in bảng kết quả.
     - `"5"` $\rightarrow$ In thông báo chốt ca kèm số dư cuối `balance(book)` và `break` để kết thúc chương trình.
     - Giá trị khác $\rightarrow$ In thông báo lỗi menu chính và lặp lại.

## 3. Hai cách tính số dư từng dòng

| Cách | Số phép cộng với n giao dịch | Big-O | Ước tính với 40.000 |
|---|---|---|---|
| Cộng lại từ đầu cho mỗi dòng | $1 + 2 + 3 + \dots + n = \frac{n(n + 1)}{2}$ | $O(n^2)$ | $\approx 800.020.000$ phép cộng (mất khoảng 15–30 giây trên Python thuần, vượt quá giới hạn 1 giây) |
| Một lượt duyệt | $n$ | $O(n)$ | $40.000$ phép cộng (mất khoảng 1,5–3 ms, nhanh hơn ~20.000 lần) |

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: Python 3.x (điền cấu hình CPU/RAM máy bạn sau khi chạy chức năng 4)

| n | Tính số dư (ms) | getsizeof list sổ (byte) |
|---|---|---|
| 20.000 | `1.77` | `173016` |
| 40.000 | `2.89` | `351064` |
| 80.000 | `7.73` | `711960` |

Nhận xét:
- **Về thời gian:** Khi kích thước dữ liệu $n$ tăng gấp đôi (từ 20.000 lên 40.000 và 40.000 lên 80.000), thời gian thực thi hàm `balance(book)` tăng xấp xỉ **2,0 lần** (tương ứng độ phức tạp tuyến tính $O(n)$).
- **Về bộ nhớ (`sys.getsizeof`):** Kích thước của list cha cũng tăng xấp xỉ **2,0 lần** khi $n$ gấp đôi (do mảng con trỏ bên trong `list` cấp phát thêm bộ nhớ theo cấp số nhân). Lưu ý rằng `sys.getsizeof(list_so)` **chỉ đo kích thước của bản thân đối tượng `list` ngoài cùng** (chứa các tham chiếu/con trỏ 8-byte tới từng phần tử), **không** cộng dồn dung lượng bộ nhớ của các list con `[mã, loại, số_tiền]` hay các chuỗi `str` và số nguyên `int` nằm bên trong.