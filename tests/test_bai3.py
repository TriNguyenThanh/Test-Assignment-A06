"""Kiểm tra eligible và tính tương thích của thanh toán v2."""

import io
import json
from pathlib import Path

import pytest

from src import bai2, bai3


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
with (PROJECT_FOLDER / "docs" / "test_sample_v1.json").open(encoding="utf-8") as json_file:
    V1_ORDERS = json.load(json_file)


# Kết quả được tính trước: giảm giá, phí giao hàng còn lại, tổng thanh toán.
@pytest.mark.parametrize(
    "subtotal, eligible, shipping, discount, remaining_shipping, total",
    [
        pytest.param(0, 0, 30000, 0, 30000, 30000, id="zero_subtotal"),
        pytest.param(1200000, 0, 30000, 0, 0, 1200000, id="zero_eligible"),
        pytest.param(1000000, 500000, 30000, 0, 30000, 1030000, id="subtotal_cannot_trigger_discount"),
        pytest.param(1200000, 519999, 30000, 0, 0, 1200000, id="below_eligible_threshold"),
        pytest.param(1200000, 520000, 30000, 0, 0, 1200000, id="at_eligible_threshold"),
        pytest.param(1200000, 520001, 30000, 46800, 0, 1153200, id="above_eligible_threshold"),
        pytest.param(1200000, 520011, 30000, 46800, 0, 1153200, id="round_down_fraction_99"),
        pytest.param(1200000, 520012, 30000, 46801, 0, 1153199, id="round_down_fraction_08"),
        pytest.param(1200000, 1055555, 30000, 94999, 0, 1105001, id="below_discount_cap"),
        pytest.param(1200000, 1055556, 30000, 95000, 0, 1105000, id="first_reaches_cap"),
        pytest.param(1200000, 1055567, 30000, 95000, 0, 1105000, id="above_discount_cap"),
        pytest.param(1079999, 600000, 30000, 54000, 30000, 1055999, id="below_free_shipping"),
        pytest.param(1080000, 600000, 30000, 54000, 0, 1026000, id="free_shipping_before_discount"),
        pytest.param(1080001, 600000, 30000, 54000, 0, 1026001, id="above_free_shipping"),
        pytest.param(1080000, 0, 30000, 0, 0, 1080000, id="free_shipping_without_discount"),
        pytest.param(500000, 500000, 100000, 0, 100000, 600000, id="shipping_cannot_trigger_discount"),
        pytest.param(1000000, 600000, 100000, 54000, 100000, 1046000, id="shipping_not_discounted_or_used_for_waiver"),
        pytest.param(1200000, 600000, 30000, 54000, 0, 1146000, id="total_uses_full_subtotal"),
        pytest.param(1000000000, 1000000000, 1000000000, 95000, 0, 999905000, id="maximum_amounts"),
        pytest.param(520001, 520001, 1000000000, 46800, 1000000000, 1000473201, id="total_above_input_limit"),
        pytest.param(0, 0, 1000000000, 0, 1000000000, 1000000000, id="maximum_shipping"),
        pytest.param(900000, 600000, 0, 54000, 0, 846000, id="zero_shipping"),
    ],
)
def test_payment_rules(subtotal, eligible, shipping, discount, remaining_shipping, total):
    order = {"id": "A", "subtotal": subtotal, "eligible": eligible, "shipping": shipping}
    assert bai3.calculate_one_order(order) == {
        "id": "A",
        "automatic_discount": discount,
        "voucher_discount": 0,
        "shipping": remaining_shipping,
        "total": total,
    }


@pytest.mark.parametrize(
    "eligible",
    [-1, 1000001, 1000000001, True, False, "600000", "", None,
     600000.0, 0.0, 600000.5, [], {}],
    ids=["negative", "above_subtotal", "above_maximum", "true", "false",
         "numeric_string", "empty_string", "null", "integer_float", "zero_float",
         "fraction", "array", "object"],
)
def test_invalid_eligible(eligible):
    order = {"id": "A", "subtotal": 1000000, "eligible": eligible, "shipping": 30000}
    assert bai3.calculate_one_order(order) == {"id": "A", "error": "INVALID_INPUT"}


def test_missing_eligible():
    order = {"id": "A", "subtotal": 600000, "shipping": 30000}
    assert bai3.calculate_one_order(order) == {"id": "A", "error": "INVALID_INPUT"}


@pytest.mark.parametrize("order", V1_ORDERS, ids=[order["id"] for order in V1_ORDERS])
def test_matches_v1_when_eligible_equals_subtotal(order):
    # Thêm eligible vào bản sao để không thay đổi dữ liệu Bài 2.
    v2_order = order.copy()
    v2_order["eligible"] = order.get("subtotal")
    assert bai3.calculate_one_order(v2_order) == bai2.calculate_one_order(order)


def test_extra_fields_and_voucher_are_ignored():
    order = {
        "id": "A", "subtotal": 1200000, "eligible": 600000, "shipping": 30000,
        "voucher": "SALE", "voucher_discount": 50000, "note": "test",
    }
    assert bai3.calculate_one_order(order) == {
        "id": "A", "automatic_discount": 54000, "voucher_discount": 0,
        "shipping": 0, "total": 1146000,
    }


def test_batch_continues_after_invalid_eligible_and_preserves_order():
    orders = [
        {"id": "A", "subtotal": 600000, "eligible": 600000, "shipping": 30000},
        {"id": "B", "subtotal": 600000, "eligible": 600001, "shipping": 30000},
        {"id": "C", "subtotal": 1200000, "eligible": 600000, "shipping": 30000},
    ]
    assert bai3.calculate_all_orders(orders) == [
        {"id": "A", "automatic_discount": 54000, "voucher_discount": 0,
         "shipping": 30000, "total": 576000},
        {"id": "B", "error": "INVALID_INPUT"},
        {"id": "C", "automatic_discount": 54000, "voucher_discount": 0,
         "shipping": 0, "total": 1146000},
    ]


def test_batch_matches_v1_when_eligible_equals_subtotal():
    v2_orders = []
    for order in V1_ORDERS:
        v2_order = order.copy()
        v2_order["eligible"] = order.get("subtotal")
        v2_orders.append(v2_order)
    assert bai3.calculate_all_orders(v2_orders) == bai2.calculate_all_orders(V1_ORDERS)


def test_empty_array():
    assert bai3.calculate_all_orders([]) == []


def test_duplicate_id_only_invalidates_later_entry():
    orders = [
        {"id": "A", "subtotal": 100, "eligible": 100, "shipping": 0},
        {"id": "A", "subtotal": 100, "eligible": 100, "shipping": 0},
        {"id": "B", "subtotal": 0, "eligible": 0, "shipping": 0},
    ]
    assert bai3.calculate_all_orders(orders) == [
        {"id": "A", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 0, "total": 100},
        {"id": "A", "error": "INVALID_INPUT"},
        {"id": "B", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 0, "total": 0},
    ]


def test_read_orders_from_file(tmp_path):
    orders = [{"id": "A", "subtotal": 0, "eligible": 0, "shipping": 0}]
    input_file = tmp_path / "input.json"
    input_file.write_text(json.dumps(orders), encoding="utf-8")
    assert bai3.read_orders(input_file) == orders


def test_read_orders_from_stdin(monkeypatch):
    orders = [{"id": "A", "subtotal": 0, "eligible": 0, "shipping": 0}]
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(orders)))
    assert bai3.read_orders() == orders


def test_supplied_sample_and_main_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(bai3, "DEFAULT_OUTPUT", str(tmp_path / "outputs"))
    monkeypatch.chdir(tmp_path)
    assert bai3.main(["--sample"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert json.loads(captured.out) == [
        {"id": "S1", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 30000, "total": 30000},
        {"id": "S2", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 30000, "total": 30001},
        {"id": "S3", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 30000, "total": 549999},
    ]


def test_main_processes_all_orders_from_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(bai3, "DEFAULT_OUTPUT", str(tmp_path / "outputs"))
    orders = [
        {"id": "A", "subtotal": 1200000, "eligible": 600000, "shipping": 30000},
        {"id": "B", "subtotal": 0, "shipping": 0},
        {"id": "C", "subtotal": 0, "eligible": 0, "shipping": 0},
    ]
    input_file = tmp_path / "input.json"
    input_file.write_text(json.dumps(orders), encoding="utf-8")
    assert bai3.main([str(input_file)]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert json.loads(captured.out) == [
        {"id": "A", "automatic_discount": 54000, "voucher_discount": 0,
         "shipping": 0, "total": 1146000},
        {"id": "B", "error": "INVALID_INPUT"},
        {"id": "C", "automatic_discount": 0, "voucher_discount": 0,
         "shipping": 0, "total": 0},
    ]


def test_malformed_json(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO('[{"id":'))
    with pytest.raises(json.JSONDecodeError):
        bai3.read_orders()


@pytest.mark.parametrize("input_text", ['{}', 'null', '123', '"text"'])
def test_top_level_must_be_array(input_text, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(input_text))
    with pytest.raises(ValueError, match="Đầu vào phải là một mảng JSON"):
        bai3.read_orders()


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        bai3.read_orders(tmp_path / "missing.json")


def test_main_reports_input_error(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("{"))
    assert bai3.main([]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Lỗi bài 3:" in captured.err


def test_main_rejects_extra_arguments(capsys):
    assert bai3.main(["one.json", "two.json"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Cách chạy:" in captured.err


def test_run_saves_same_json_as_stdout(tmp_path, monkeypatch, capsys):
    orders = [{"id": "A", "subtotal": 1200000, "eligible": 600000, "shipping": 30000}]
    expected = [{
        "id": "A", "automatic_discount": 54000, "voucher_discount": 0,
        "shipping": 0, "total": 1146000,
    }]
    output_folder = tmp_path / "new_outputs"
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(orders)))
    bai3.run(output_folder=output_folder)
    captured = capsys.readouterr()
    assert captured.err == ""
    assert json.loads(captured.out) == expected
    output_file = output_folder / "bai3_output.json"
    assert json.loads(output_file.read_text(encoding="utf-8")) == expected


def test_run_replaces_previous_output(tmp_path, monkeypatch, capsys):
    output_file = tmp_path / "bai3_output.json"
    output_file.write_text("previous content", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", io.StringIO("[]"))
    bai3.run(output_folder=tmp_path)
    assert json.loads(output_file.read_text(encoding="utf-8")) == []
    assert json.loads(capsys.readouterr().out) == []


@pytest.mark.parametrize("arguments", [[], ["-"]], ids=["no_argument", "dash"])
def test_main_reads_stdin_and_saves_output(arguments, tmp_path, monkeypatch, capsys):
    orders = [{"id": "A", "subtotal": 0, "eligible": 0, "shipping": 0}]
    expected = [{
        "id": "A", "automatic_discount": 0, "voucher_discount": 0,
        "shipping": 0, "total": 0,
    }]
    monkeypatch.setattr(bai3, "DEFAULT_OUTPUT", str(tmp_path))
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(orders)))
    assert bai3.main(arguments) == 0
    assert json.loads(capsys.readouterr().out) == expected
    output_file = tmp_path / "bai3_output.json"
    assert json.loads(output_file.read_text(encoding="utf-8")) == expected
