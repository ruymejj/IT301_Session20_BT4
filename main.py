"""Chương trình menu "Viettel Post Manifest CLI"."""
from bang_ke import make_offices, add_parcel, merge_all, in_window

MENU = """
===== VIETTEL POST - BẢNG KÊ BƯU PHẨM =====
1. Xem các bưu cục
2. Nhận bưu phẩm
3. Xem bảng kê chung
4. Xem bưu phẩm trong khung giờ
5. Thoát"""


def show_offices(offices):
    """Chức năng 1: tên và số bưu phẩm của từng bưu cục."""
    for number, (office_name, parcels) in enumerate(offices, 1):
        print(f"{number}. {office_name}: {len(parcels)} bưu phẩm")


def receive_parcel(offices):
    """Chức năng 2: nhập đủ ba mục rồi mới kiểm tra."""
    office_text = input("Bưu cục số: ")
    code = input("Mã bưu phẩm: ")
    time_text = input("Giờ nhận (HH:MM): ")
    new_code, office_name = add_parcel(offices, office_text, code, time_text)
    print(f"Đã nhận {new_code} tại bưu cục {office_name}")


def print_rows(rows):
    """In các dòng bảng kê, đánh số từ 1."""
    for number, (time, code) in enumerate(rows, 1):
        print(f"{number}. {time} | {code}")


def show_manifest(offices):
    """Chức năng 3: bảng kê chung và dòng tổng."""
    rows, comparisons = merge_all(offices)
    print_rows(rows)
    print(f"Tổng {len(rows)} bưu phẩm, {comparisons} phép so sánh")


def show_window(offices):
    """Chức năng 4: bưu phẩm trong khung giờ."""
    start_text = input("Từ giờ (HH:MM): ")
    end_text = input("Đến giờ (HH:MM): ")
    rows = in_window(offices, start_text, end_text)
    if rows:
        print_rows(rows)
    else:
        print("Không có bưu phẩm trong khung giờ này")


def main():
    """Vòng lặp menu."""
    offices = make_offices()
    actions = {"1": show_offices, "2": receive_parcel, "3": show_manifest, "4": show_window}
    try:
        while True:
            print(MENU)
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                break
            if choice not in actions:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
                continue
            try:
                actions[choice](offices)
            except ValueError as error:
                print(f"Lỗi: {error}")
    except (EOFError, KeyboardInterrupt):
        # Người dùng bấm Ctrl+D / Ctrl+C: thoát êm, không in traceback
        print()
    print("Tạm biệt!")


if __name__ == "__main__":
    main()
