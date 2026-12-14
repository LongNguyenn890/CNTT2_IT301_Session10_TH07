"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                tickets = station.queue.items()
                if tickets:
                    print(", ".join(tickets))
                suffix = " (đầy)" if station.queue.is_full() else ""
                print(f"Đang chờ {station.queue.size()}/{station.queue.capacity} khách{suffix}")

            case "2":
                n_text = input("Số khách: ")
                try:
                    tickets = join(station, n_text)
                    if len(tickets) == 1:
                        print(f"Đã cấp vé {tickets[0]}.")
                    else:
                        print(f"Đã cấp vé {tickets[0]} đến {tickets[-1]}.")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "3":
                try:
                    boarded = board(station)
                    print(f"Cabin chở: {', '.join(boarded)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "4":
                print("1. Giải pháp 1  2. Giải pháp 2")
                sub_choice = input("Chọn giải pháp: ").strip()
                match sub_choice:
                    case "1":
                        switch(station, QueueV1)
                        print(f"Đang dùng giải pháp 1, giữ {station.queue.size()} khách.")
                    case "2":
                        switch(station, QueueV2)
                        print(f"Đang dùng giải pháp 2, giữ {station.queue.size()} khách.")
                    case _:
                        print("Lựa chọn không hợp lệ.")

            case "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, v1_ms, v2_ms in benchmark(SIZES):
                    print(f"{n} | {v1_ms:.1f} | {v2_ms:.1f}")

            case "6":
                print("Cáp treo dừng hoạt động. Tạm biệt!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
