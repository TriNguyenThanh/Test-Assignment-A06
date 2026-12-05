import json
import os
import sys


PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(PROJECT_FOLDER, "docs", "sample_v2.json")
DEFAULT_OUTPUT = os.path.join(PROJECT_FOLDER, "outputs")

MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 520_000
DISCOUNT_PERCENT = 9
DISCOUNT_LIMIT = 95_000
FREE_SHIPPING_THRESHOLD = 1_080_000


def is_valid_integer(value, maximum):
    return type(value) is int and 0 <= value <= maximum


def invalid_result(order):
    if isinstance(order, dict):
        order_id = order.get("id")
    else:
        order_id = None
    return {"id": order_id, "error": "INVALID_INPUT"}


def calculate_order(order):
    subtotal = order["subtotal"]
    eligible = order["eligible"]
    shipping = order["shipping"]

    automatic_discount = 0

    # Tính giảm giá dựa trên eligible
    if eligible > DISCOUNT_THRESHOLD:
        automatic_discount = (eligible * DISCOUNT_PERCENT) // 100
        if automatic_discount > DISCOUNT_LIMIT:
            automatic_discount = DISCOUNT_LIMIT

    # Tính phí ship dựa trên subtotal
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = 0

    total = subtotal - automatic_discount + shipping

    return {
        "id": order["id"],
        "automatic_discount": automatic_discount,
        "voucher_discount": 0,
        "shipping": shipping,
        "total": total,
    }


def calculate_one_order(order):
    if not isinstance(order, dict):
        return invalid_result(order)

    if not isinstance(order.get("id"), str):
        return invalid_result(order)
    if not is_valid_integer(order.get("subtotal"), MAX_AMOUNT):
        return invalid_result(order)
    if not is_valid_integer(order.get("shipping"), MAX_AMOUNT):
        return invalid_result(order)
    if not is_valid_integer(order.get("eligible"), order["subtotal"]):
        return invalid_result(order)

    return calculate_order(order)


def calculate_all_orders(orders):
    results = []
    seen_ids = []

    for order in orders:
        if isinstance(order, dict):
            order_id = order.get("id")
        else:
            order_id = None

        if isinstance(order_id, str):
            if order_id in seen_ids:
                results.append(invalid_result(order))
                continue
            seen_ids.append(order_id)

        results.append(calculate_one_order(order))

    return results


def read_orders(input_file=None):
    if input_file is None:
        orders = json.load(sys.stdin)
    else:
        with open(input_file, "r", encoding="utf-8") as json_file:
            orders = json.load(json_file)

    if not isinstance(orders, list):
        raise ValueError("Đầu vào phải là một mảng JSON.")

    return orders


def run(input_file=None, output_folder=DEFAULT_OUTPUT):
    orders = read_orders(input_file)
    results = calculate_all_orders(orders)

    os.makedirs(output_folder, exist_ok=True)
    output_file = os.path.join(output_folder, "bai3_output.json")
    with open(output_file, "w", encoding="utf-8") as json_file:
        json.dump(results, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")

    print(json.dumps(results, ensure_ascii=False, indent=2))


def main(arguments=None):
    if arguments is None:
        arguments = sys.argv[1:]

    input_file = None

    if len(arguments) > 1:
        print(
            "Cách chạy: python src/bai3.py [file.json | --sample | -]",
            file=sys.stderr,
        )
        return 2

    if len(arguments) == 1 and arguments[0] in ["-h", "--help"]:
        print("Cách chạy: python src/bai3.py [file.json | --sample | -]")
        return 0

    if len(arguments) == 1:
        if arguments[0] == "--sample":
            input_file = DEFAULT_INPUT
        elif arguments[0] != "-":
            input_file = arguments[0]

    try:
        run(input_file, DEFAULT_OUTPUT)
    except (OSError, ValueError) as error:
        print("Lỗi bài 3: " + str(error), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
