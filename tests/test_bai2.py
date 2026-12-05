"""Kiểm thử Bài 2 bằng pytest và dữ liệu giả lập."""

import io
import json
import os
import pytest

from src import bai2


PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_FILE = os.path.join(PROJECT_FOLDER, "docs", "test_sample_v1.json")

# Mỗi bộ gồm: giảm tự động, phí giao hàng còn lại, tổng thanh toán.
# Các kết quả được tính trước, không gọi công thức của chương trình.
VALID_EXPECTED = {
    "zero_amounts": (0, 0, 0),
    "zero_subtotal": (0, 30000, 30000),
    "one_vnd": (0, 30000, 30001),
    "zero_shipping": (54000, 0, 546000),
    "below_discount_threshold": (0, 30000, 549999),
    "at_discount_threshold": (0, 30000, 550000),
    "above_discount_threshold": (46800, 30000, 503201),
    "round_down_fraction_99": (46800, 30000, 503211),
    "round_down_fraction_08": (46801, 30000, 503211),
    "below_discount_cap": (94999, 30000, 990556),
    "first_reaches_discount_cap": (95000, 30000, 990556),
    "discount_exceeds_cap": (95000, 30000, 990567),
    "below_free_shipping": (95000, 30000, 1014999),
    "at_free_shipping": (95000, 0, 985000),
    "above_free_shipping": (95000, 0, 985001),
    "large_subtotal": (95000, 0, 1905000),
    "maximum_subtotal": (95000, 0, 999905000),
    "maximum_shipping": (0, 1000000000, 1000000000),
    "both_amounts_at_maximum": (95000, 0, 999905000),
    "total_may_exceed_input_limit": (46800, 1000000000, 1000473201),
    "shipping_does_not_trigger_discount": (0, 100000, 600000),
    "shipping_not_discounted_or_used_for_waiver": (90000, 100000, 1010000),
    "extra_fields_and_voucher_ignored": (54000, 30000, 576000),
    "valid_order_after_invalid_orders": (63000, 30000, 667000),
}

INVALID_IDS = [
    "subtotal_negative", "subtotal_over_maximum", "subtotal_true", "subtotal_false",
    "subtotal_numeric_string", "subtotal_empty_string", "subtotal_null",
    "subtotal_integer_valued_float", "subtotal_zero_float", "subtotal_fraction",
    "subtotal_scientific_notation", "subtotal_array", "subtotal_object", "subtotal_missing",
    "shipping_negative", "shipping_over_maximum", "shipping_true", "shipping_false",
    "shipping_numeric_string", "shipping_empty_string", "shipping_null",
    "shipping_integer_valued_float", "shipping_zero_float", "shipping_fraction",
    "shipping_scientific_notation", "shipping_array", "shipping_object", "shipping_missing",
    "invalid_shipping_even_when_waived", "both_amounts_missing",
]


# Gắn kết quả cố định với từng ID; ID mới phải có kỳ vọng rõ ràng.
EXPECTED_RESULTS = {}
for order_id, amounts in VALID_EXPECTED.items():
    discount, shipping, total = amounts
    EXPECTED_RESULTS[order_id] = {
        "id": order_id,
        "automatic_discount": discount,
        "voucher_discount": 0,
        "shipping": shipping,
        "total": total,
    }
for order_id in INVALID_IDS:
    EXPECTED_RESULTS[order_id] = {"id": order_id, "error": "INVALID_INPUT"}

with open(TEST_FILE, encoding="utf-8") as json_file:
    TEST_ORDERS = json.load(json_file)


@pytest.mark.parametrize("order", TEST_ORDERS, ids=[order["id"] for order in TEST_ORDERS])
def test_each_case_from_json(order):
    assert bai2.calculate_one_order(order) == EXPECTED_RESULTS[order["id"]]


def test_batch_continues_after_errors_and_preserves_order():
    assert len(TEST_ORDERS) == 54
    assert len(VALID_EXPECTED) == 24
    assert len(INVALID_IDS) == 30
    assert len({order["id"] for order in TEST_ORDERS}) == 54
    assert {order["id"] for order in TEST_ORDERS} == set(EXPECTED_RESULTS)

    results = bai2.calculate_all_orders(TEST_ORDERS)
    expected = [EXPECTED_RESULTS[order["id"]] for order in TEST_ORDERS]
    assert len(results) == 54
    assert results == expected


def test_empty_array():
    assert bai2.calculate_all_orders([]) == []


def test_duplicate_id_only_invalidates_later_entry():
    orders = [
        {"id": "A", "subtotal": 100, "shipping": 0},
        {"id": "A", "subtotal": 200, "shipping": 0},
        {"id": "B", "subtotal": 300, "shipping": 0},
    ]
    results = bai2.calculate_all_orders(orders)
    assert results[0]["total"] == 100
    assert results[1] == {"id": "A", "error": "INVALID_INPUT"}
    assert results[2]["id"] == "B"
    assert results[2]["total"] == 300


@pytest.mark.parametrize(
    "order, order_id",
    [
        (None, None),
        ([], None),
        ("order", None),
        ({"subtotal": 0, "shipping": 0}, None),
        ({"id": 123, "subtotal": 0, "shipping": 0}, 123),
    ],
    ids=["null_entry", "array_entry", "string_entry", "missing_id", "numeric_id"],
)
def test_extra_invalid_entry_shapes(order, order_id):
    # Đây là xử lý bổ sung ngoài giả định ID chuỗi duy nhất của đề.
    assert bai2.calculate_one_order(order) == {"id": order_id, "error": "INVALID_INPUT"}


def test_read_orders_from_file(tmp_path):
    input_file = tmp_path / "input.json"
    input_file.write_text('[{"id": "A", "subtotal": 0, "shipping": 0}]', encoding="utf-8")
    assert bai2.read_orders(input_file) == [{"id": "A", "subtotal": 0, "shipping": 0}]


def test_read_orders_from_stdin(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO('[{"id": "A", "subtotal": 0, "shipping": 0}]'))
    assert bai2.read_orders() == [{"id": "A", "subtotal": 0, "shipping": 0}]


def test_malformed_json_is_rejected(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO('[{"id":'))
    with pytest.raises(json.JSONDecodeError):
        bai2.read_orders()


@pytest.mark.parametrize("input_text", ['{}', 'null', '123', '"text"'],
                         ids=["object", "null", "number", "string"])
def test_top_level_must_be_array(input_text, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(input_text))
    with pytest.raises(ValueError, match="Đầu vào phải là một mảng JSON"):
        bai2.read_orders()


def test_missing_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        bai2.read_orders(tmp_path / "missing.json")


def test_run_saves_same_json_as_stdout(tmp_path, monkeypatch, capsys):
    input_text = '[{"id": "A", "subtotal": 1080000, "shipping": 30000}]'
    expected = [{
        "id": "A", "automatic_discount": 95000, "voucher_discount": 0,
        "shipping": 0, "total": 985000,
    }]
    output_folder = tmp_path / "new_outputs"
    monkeypatch.setattr("sys.stdin", io.StringIO(input_text))
    bai2.run(output_folder=output_folder)

    captured = capsys.readouterr()
    assert json.loads(captured.out) == expected
    assert captured.err == ""
    output_file = output_folder / "bai2_output.json"
    assert json.loads(output_file.read_text(encoding="utf-8")) == expected


def test_run_replaces_previous_output(tmp_path, monkeypatch, capsys):
    output_file = tmp_path / "bai2_output.json"
    output_file.write_text("previous content", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", io.StringIO('[]'))
    bai2.run(output_folder=tmp_path)
    assert json.loads(output_file.read_text(encoding="utf-8")) == []
    assert json.loads(capsys.readouterr().out) == []
