"""Menu chính để chọn và chạy một trong ba bài."""

import sys

import bai1
import bai2
import bai3


def print_menu():
    print("\n" + "=" * 40)
    print("A06 - MENU BÀI THỰC HÀNH")
    print("=" * 40)
    print("1. Bài 1 - Đối soát đơn hàng")
    print("2. Bài 2 - Tính thanh toán v1")
    print("3. Bài 3 - Tính thanh toán v2")
    print("0. Thoát")


def run_selected_bai(choice):
    """Hỏi đường dẫn đầu vào rồi gọi script tương ứng."""
    if choice == "1":
        csv_path = input(
            "Đường dẫn orders.csv (Enter để dùng file mẫu): "
        ).strip()
        if csv_path == "":
            return bai1.main([])
        return bai1.main([csv_path])

    if choice == "2":
        json_path = input(
            "Đường dẫn JSON (Enter để dùng sample_v1.json): "
        ).strip()
        if json_path == "":
            return bai2.main(["--sample"])
        return bai2.main([json_path])

    if choice == "3":
        json_path = input(
            "Đường dẫn JSON (Enter để dùng sample_v2.json): "
        ).strip()
        if json_path == "":
            return bai3.main(["--sample"])
        return bai3.main([json_path])

    return 0


def show_interactive_menu():
    """Lặp lại menu cho đến khi người dùng chọn thoát."""
    while True:
        print_menu()
        choice = input("Chọn bài cần chạy: ").strip()

        if choice == "0":
            print("Đã thoát.")
            return 0

        if choice not in ["1", "2", "3"]:
            print("Lựa chọn không hợp lệ. Hãy nhập 1, 2, 3 hoặc 0.")
            continue

        exit_code = run_selected_bai(choice)
        if exit_code != 0:
            print("Bài chạy xong với mã lỗi " + str(exit_code) + ".")

        input("\nNhấn Enter để quay lại menu...")


def main(arguments=None):
    """Mở menu hoặc chạy trực tiếp bài được ghi trong tham số."""
    if arguments is None:
        arguments = sys.argv[1:]

    if len(arguments) == 0:
        return show_interactive_menu()

    choice = arguments[0]
    other_arguments = arguments[1:]

    if choice in ["-h", "--help"]:
        print("Chạy menu: python src/main.py")
        print("Chạy trực tiếp: python src/main.py [1|2|3] [đường_dẫn_đầu_vào]")
        return 0

    if choice == "1":
        return bai1.main(other_arguments)
    if choice == "2":
        return bai2.main(other_arguments)
    if choice == "3":
        return bai3.main(other_arguments)

    print("Không nhận ra lựa chọn: " + choice, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
