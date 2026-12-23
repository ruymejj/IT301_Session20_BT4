"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    # 1. Số bưu cục: chỉ nhận chữ số, trong khoảng 1..k
    number = office_text.strip()
    if not (number.isascii() and number.isdigit() and 1 <= int(number) <= len(offices)):
        raise ValueError(f"Bưu cục phải từ 1 đến {len(offices)}")
    office_name, parcels = offices[int(number) - 1]

    # 2. Mã bưu phẩm: đúng dạng, rồi mới kiểm tra trùng ở mọi bưu cục
    new_code = code.strip().upper()
    digits = new_code[2:]
    if not (len(new_code) == 6 and new_code.startswith("VP") and digits.isascii() and digits.isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    for _, other_parcels in offices:
        for _, other_code in other_parcels:
            if other_code.upper() == new_code:
                raise ValueError(f"Mã bưu phẩm đã có: {new_code}")

    # 3. Giờ đúng dạng và không sớm hơn bưu phẩm cuối (để danh sách vẫn đã xếp)
    new_time = check_time(time_text)
    if parcels and new_time < parcels[-1][0]:
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({parcels[-1][0]})")

    parcels.append((new_time, new_code))
    return new_code, office_name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    left_index = right_index = comparisons = 0
    while left_index < len(left) and right_index < len(right):
        comparisons += 1
        # "<=" : cùng giờ thì lấy bên trái trước
        if left[left_index][0] <= right[right_index][0]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1
    # Một bên đã hết: chép phần còn lại, không cần so sánh
    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    result = []
    total = 0
    for _, parcels in offices:
        # Kết quả cũ (các bưu cục đứng trước) luôn ở bên trái
        result, comparisons = merge_two(result, parcels)
        total += comparisons
    return result, total


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start = check_time(start_text)
    end = check_time(end_text)
    if start > end:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    return [(time, code) for time, code in rows if start <= time <= end]
