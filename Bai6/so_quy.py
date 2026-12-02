"""Nghiệp vụ sổ quỹ tiền mặt trong ca của cửa hàng tiện lợi Circle K Lê Lợi.

Mỗi giao dịch là một list: [mã giao dịch, loại "THU" hoặc "CHI", số tiền (đồng)]. Sổ xếp theo thời gian.
"""
import sys
import timeit

OPENING = 2000000          # tiền quỹ đầu ca
SAMPLE_BOOK = [
    ["GD001", "THU", 450000], ["GD002", "CHI", 120000], ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000], ["GD005", "THU", 215000], ["GD006", "CHI", 75000],
]


def make_book():
    """Có sẵn. Trả về bản sao sổ quỹ mẫu."""
    return [tx[:] for tx in SAMPLE_BOOK]


def make_big_book(n):
    """Có sẵn. Sổ quỹ giả lập n giao dịch dùng để đo hiệu năng."""
    return [[f"GD{k + 1:03d}", "THU" if k % 3 else "CHI", 1000 + k % 7 * 500] for k in range(n)]


def money(amount):
    """Có sẵn. 3150000 -> "3.150.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def balance(book):
    """Số dư cuối = OPENING + tổng THU - tổng CHI."""
    current_balance = OPENING
    for _, kind, amount in book:
        if kind == "THU":
            current_balance += amount
        else:
            current_balance -= amount
    return current_balance


def running_balances(book):
    """List số dư ngay sau từng giao dịch, theo thứ tự sổ. Phải làm trong một lượt duyệt (O(n)),
    không tính lại từ đầu cho mỗi dòng."""
    result = []
    current_balance = OPENING
    for _, kind, amount in book:
        if kind == "THU":
            current_balance += amount
        else:
            current_balance -= amount
        result.append(current_balance)
    return result


def next_code(book):
    """Mã giao dịch tiếp theo: "GD" + số thứ tự (ít nhất 3 chữ số), số thứ tự = số giao dịch hiện có + 1."""
    next_num = len(book) + 1
    return f"GD{next_num:03d}"


def _parse_positive_int(text):
    """Chuyển chuỗi thành số nguyên dương; trả về None nếu không hợp lệ (từ chối số thực, số âm, 0, chữ)."""
    cleaned = text.strip()
    if not cleaned:
        return None
    # Loại bỏ dấu + ở đầu nếu có, kiểm tra toàn bộ ký tự còn lại là chữ số
    digits = cleaned[1:] if cleaned.startswith("+") else cleaned
    if not digits.isdigit():
        return None
    val = int(digits)
    return val if val > 0 else None


def add_tx(book, kind_text, amount_text):
    """Ghi giao dịch vào cuối sổ, trả về giao dịch mới. Lỗi (sổ giữ nguyên):
    "Loại giao dịch phải là THU hoặc CHI", "Số tiền phải là số nguyên dương",
    "Không đủ tiền trong quỹ: số dư <tiền>" (khi CHI lớn hơn số dư)."""
    kind = kind_text.strip().upper()
    if kind not in ("THU", "CHI"):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")

    amount = _parse_positive_int(str(amount_text))
    if amount is None:
        raise ValueError("Số tiền phải là số nguyên dương")

    current_balance = balance(book)
    if kind == "CHI" and amount > current_balance:
        raise ValueError(f"Không đủ tiền trong quỹ: số dư {money(current_balance)}")

    tx = [next_code(book), kind, amount]
    book.append(tx)
    return tx


def totals(book):
    """(tổng THU, tổng CHI, số dư cuối)."""
    total_in = 0
    total_out = 0
    for _, kind, amount in book:
        if kind == "THU":
            total_in += amount
        else:
            total_out += amount
    return total_in, total_out, OPENING + total_in - total_out


def top_expenses(book, k):
    """k khoản CHI lớn nhất, lớn trước; bằng nhau giữ thứ tự trong sổ; không làm đổi book."""
    if k <= 0:
        return []
    expenses = [tx[:] for tx in book if tx[1] == "CHI"]
    # Python dùng Timsort (ổn định), sắp xếp giảm dần theo số tiền sẽ tự động giữ nguyên thứ tự gốc khi bằng nhau
    expenses.sort(key=lambda tx: tx[2], reverse=True)
    return expenses[:k]


def benchmark(sizes, number=10):
    """Với từng n trong sizes, trên make_big_book(n): đo bằng timeit thời gian một lần balance (ms)
    và lấy sys.getsizeof của list sổ (byte). Trả về list bộ (n, ms, byte)."""
    rows = []
    for n in sizes:
        big_book = make_big_book(n)
        total_sec = timeit.timeit(lambda: balance(big_book), number=number)
        avg_ms = (total_sec / number) * 1000
        mem_bytes = sys.getsizeof(big_book)
        rows.append((n, avg_ms, mem_bytes))
    return rows