import csv
import json
import os
import sys


# Tìm thư mục dự án dựa trên vị trí của file này.
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(PROJECT_FOLDER, "docs", "orders.csv")
DEFAULT_OUTPUT = os.path.join(PROJECT_FOLDER, "outputs")

VND_PER_USD = 24_600
REQUIRED_COLUMNS = ["order_id", "customer_id", "status", "amount", "currency"]


def amount_is_integer(text):
    """Trả về True nếu text có thể biểu diễn một số nguyên."""
    number_text = text
    if number_text.startswith("-") or number_text.startswith("+"):
        number_text = number_text[1:]
    return number_text != "" and number_text.isdigit()


def clean_orders(input_file):
    """Tách các đơn hợp lệ khỏi các dòng bị loại."""
    clean_rows = []
    excluded_rows = []
    seen_order_ids = []
    revenue_by_customer = {}

    with open(input_file, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        # Kiểm tra xem file có đủ cột cần thiết hay không.
        if reader.fieldnames is None:
            raise ValueError("CSV không có hàng tiêu đề.")

        for column in REQUIRED_COLUMNS:
            if column not in reader.fieldnames:
                raise ValueError("CSV thiếu cột bắt buộc: " + column)

        for order in reader:
            # DictReader tính cả dòng tiêu đề là dòng 1.
            row_number = reader.line_num
            order_id = order["order_id"]
            reason = ""
            amount = 0

            if not order_id:
                raise ValueError(
                    "Dòng " + str(row_number) + ": thiếu order_id. "
                    "Đề chưa quy định lý do loại cho trường hợp này."
                )

            # Bản sao luôn bị loại trước khi kiểm tra các điều kiện khác.
            if order_id in seen_order_ids:
                reason = "DUPLICATE"
            else:
                # Ghi nhận ID ngay cả khi dòng đầu tiên không hợp lệ.
                seen_order_ids.append(order_id)

                if order["status"] != "COMPLETED":
                    reason = "STATUS"
                elif order["amount"] is None or order["amount"].strip() == "":
                    reason = "MISSING_AMOUNT"
                else:
                    amount_text = order["amount"].strip()
                    if not amount_is_integer(amount_text):
                        raise ValueError(
                            "Dòng " + str(row_number) + ": amount phải là số nguyên. "
                        )

                    amount = int(amount_text)
                    if amount < 0:
                        reason = "NEGATIVE_AMOUNT"
                    elif order["currency"] not in ["VND", "USD"]:
                        reason = "CURRENCY"

            if reason != "":
                excluded_rows.append(
                    {"row": row_number, "order_id": order_id, "reason": reason}
                )
                continue

            customer_id = order["customer_id"]
            if not customer_id:
                raise ValueError(
                    "Dòng " + str(row_number) + ": thiếu customer_id. "
                )

            if order["currency"] == "USD":
                revenue_vnd = amount * VND_PER_USD
            else:
                revenue_vnd = amount

            clean_rows.append(
                {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "revenue_vnd": revenue_vnd,
                }
            )

            if customer_id not in revenue_by_customer:
                revenue_by_customer[customer_id] = 0
            revenue_by_customer[customer_id] += revenue_vnd

    total_revenue = 0
    for order in clean_rows:
        total_revenue += order["revenue_vnd"]

    # Sắp xếp tên khách hàng để summary.json luôn có thứ tự dễ đọc.
    sorted_revenue_by_customer = {}
    for customer_id in sorted(revenue_by_customer):
        sorted_revenue_by_customer[customer_id] = revenue_by_customer[customer_id]

    summary = {
        "valid_orders": len(clean_rows),
        "revenue_vnd": total_revenue,
        "revenue_by_customer": sorted_revenue_by_customer,
    }
    return clean_rows, excluded_rows, summary


def write_csv(output_file, column_names, rows):
    with open(output_file, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=column_names)
        writer.writeheader()
        writer.writerows(rows)

def make_report(clean_rows, excluded_rows, summary):
    highest_customers = []
    highest_revenue = -1
    for customer_id in summary["revenue_by_customer"]:
        customer_revenue = summary["revenue_by_customer"][customer_id]
        if customer_revenue > highest_revenue:
            highest_revenue = customer_revenue
            highest_customers = [customer_id]
        elif customer_revenue == highest_revenue:
            highest_customers.append(customer_id)

    if len(highest_customers) == 0:
        highest_customer = "không có đơn hợp lệ"
        highest_revenue = 0
    else:
        highest_customer = ", ".join(highest_customers)

    report_text = f"""BÁO CÁO

1. Kết quả
Số dòng dữ liệu: {len(clean_rows) + len(excluded_rows)}
Số đơn hợp lệ: {summary['valid_orders']}
Số dòng bị loại: {len(excluded_rows)}
Doanh thu hợp lệ: {summary['revenue_vnd']:,} VND
Khách có doanh thu cao nhất: {highest_customer}
Doanh thu cao nhất theo khách: {highest_revenue:,} VND
Chi tiết các dòng bị loại nằm trong excluded.csv.

2. Sai sót trong báo cáo nháp
Cộng trực tiếp cột amount chưa xử lý đơn trùng, trạng thái không hoàn tất,
số tiền thiếu hoặc âm và tiền tệ không hỗ trợ. USD phải được đổi sang VND
theo tỷ giá 1 USD = 24.600 VND. Số dòng dữ liệu khác với số đơn hợp lệ.

3. Lợi nhuận và ngân sách ưu đãi
Chưa thể xác định khách có lợi nhuận cao nhất từ doanh thu. Cần thêm giá vốn,
chi phí giao hàng, chi phí phục vụ, chi phí ưu đãi và số tiền hoàn trả.
Chưa đủ căn cứ để cấp toàn bộ ngân sách ưu đãi cho khách có doanh thu cao nhất.
Cần thêm mục tiêu, giới hạn ngân sách và hiệu quả tăng thêm của ưu đãi theo khách.

4. Cách đối chiếu
Số dòng dữ liệu phải bằng số dòng clean.csv cộng số dòng excluded.csv.
Số đơn hợp lệ phải bằng số dòng dữ liệu trong clean.csv.
Tổng revenue_vnd trong clean.csv phải bằng tổng doanh thu theo khách và
revenue_vnd trong summary.json. Kiểm tra riêng đơn trùng, đơn có số tiền 0
và đơn USD được nhân với 24.600.
"""
    return report_text


def run(input_file=DEFAULT_INPUT, output_folder=DEFAULT_OUTPUT):
    """Đọc CSV, tạo các tệp kết quả và in báo cáo."""
    clean_rows, excluded_rows, summary = clean_orders(input_file)
    os.makedirs(output_folder, exist_ok=True)

    write_csv(
        os.path.join(output_folder, "clean.csv"),
        ["order_id", "customer_id", "revenue_vnd"],
        clean_rows,
    )
    write_csv(
        os.path.join(output_folder, "excluded.csv"),
        ["row", "order_id", "reason"],
        excluded_rows,
    )

    summary_file = os.path.join(output_folder, "summary.json")
    with open(summary_file, "w", encoding="utf-8") as json_file:
        json.dump(summary, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")

    report_text = make_report(clean_rows, excluded_rows, summary)
    report_file = os.path.join(output_folder, "report_analysis.txt")
    with open(report_file, "w", encoding="utf-8") as text_file:
        text_file.write(report_text)

    print(report_text, end="")
    print("Đã ghi các tệp kết quả vào: " + os.path.abspath(output_folder))


def main(arguments=None):
    """Nhận đường dẫn CSV tùy chọn từ dòng lệnh."""
    if arguments is None:
        arguments = sys.argv[1:]

    input_file = DEFAULT_INPUT
    output_folder = DEFAULT_OUTPUT

    if len(arguments) > 0:
        input_file = arguments[0]

    if len(arguments) == 3 and arguments[1] == "--output-dir":
        output_folder = arguments[2]
    elif len(arguments) > 1:
        print(
            "Cách chạy: python src/bai1.py [orders.csv] "
            "[--output-dir thư_mục]",
            file=sys.stderr,
        )
        return 2

    try:
        run(input_file, output_folder)
    except (OSError, ValueError, csv.Error) as error:
        print("Lỗi bài 1: " + str(error), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
