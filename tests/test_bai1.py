"""Kiểm tra lọc đơn hàng, doanh thu và các tệp kết quả của Bài 1."""

import csv
import json

import pytest

from src import bai1


@pytest.fixture
def write_orders(tmp_path):
    """Tạo CSV nhỏ trong thư mục tạm và trả về đường dẫn."""
    def write(rows):
        input_file = tmp_path / "orders.csv"
        with input_file.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(bai1.REQUIRED_COLUMNS)
            writer.writerows(rows)
        return input_file

    return write


def test_convert_currency_and_sum_by_customer(write_orders):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", 100000, "VND"],
        ["B", "C1", "COMPLETED", 2, "USD"],
        ["C", "C2", "COMPLETED", 50, "VND"],
        ["D", "C3", "PENDING", 100, "VND"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert clean == [
        {"order_id": "A", "customer_id": "C1", "revenue_vnd": 100000},
        {"order_id": "B", "customer_id": "C1", "revenue_vnd": 49200},
        {"order_id": "C", "customer_id": "C2", "revenue_vnd": 50},
    ]
    assert summary == {
        "valid_orders": 3,
        "revenue_vnd": 149250,
        "revenue_by_customer": {"C1": 149200, "C2": 50},
    }
    assert excluded == [{"row": 5, "order_id": "D", "reason": "STATUS"}]


def test_zero_amount_keeps_order_and_customer(write_orders):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", 0, "VND"],
        ["B", "C2", "COMPLETED", 0, "USD"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert len(clean) == 2
    assert excluded == []
    assert summary == {
        "valid_orders": 2, "revenue_vnd": 0,
        "revenue_by_customer": {"C1": 0, "C2": 0},
    }


def test_duplicate_keeps_first_valid_order(write_orders):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", 100, "VND"],
        ["A", "C1", "COMPLETED", 100, "VND"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert len(clean) == 1
    assert summary["revenue_vnd"] == 100
    assert excluded == [{"row": 3, "order_id": "A", "reason": "DUPLICATE"}]


def test_duplicate_keeps_first_invalid_order(write_orders):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", "", "VND"],
        ["A", "C1", "COMPLETED", "", "VND"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert clean == []
    assert summary["revenue_by_customer"] == {}
    assert excluded == [
        {"row": 2, "order_id": "A", "reason": "MISSING_AMOUNT"},
        {"row": 3, "order_id": "A", "reason": "DUPLICATE"},
    ]


def test_exclusion_priority_and_csv_row_numbers(write_orders):
    # Mỗi dòng có nhiều lỗi để kiểm tra lý do được ưu tiên.
    input_file = write_orders([
        ["A", "C1", "PENDING", "", "EUR"],
        ["A", "C1", "PENDING", "", "EUR"],
        ["B", "C1", "CANCELLED", -1, "EUR"],
        ["C", "C1", "COMPLETED", "", "EUR"],
        ["D", "C1", "COMPLETED", -1, "EUR"],
        ["E", "C1", "COMPLETED", 100, "EUR"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert clean == []
    assert summary["valid_orders"] == 0
    assert excluded == [
        {"row": 2, "order_id": "A", "reason": "STATUS"},
        {"row": 3, "order_id": "A", "reason": "DUPLICATE"},
        {"row": 4, "order_id": "B", "reason": "STATUS"},
        {"row": 5, "order_id": "C", "reason": "MISSING_AMOUNT"},
        {"row": 6, "order_id": "D", "reason": "NEGATIVE_AMOUNT"},
        {"row": 7, "order_id": "E", "reason": "CURRENCY"},
    ]


def test_header_only_csv(write_orders):
    input_file = write_orders([])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert clean == []
    assert excluded == []
    assert summary == {
        "valid_orders": 0, "revenue_vnd": 0, "revenue_by_customer": {},
    }


def test_missing_column_raises_error(tmp_path):
    input_file = tmp_path / "orders.csv"
    input_file.write_text("order_id,customer_id\nA,C1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="CSV thiếu cột"):
        bai1.clean_orders(input_file)


@pytest.mark.parametrize("amount", ["abc", "1.5", "100.0", "²", "+"])
def test_invalid_amount_does_not_stop_processing(write_orders, amount):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", amount, "VND"],
        ["B", "C2", "COMPLETED", 100, "VND"],
    ])
    clean, excluded, summary = bai1.clean_orders(input_file)
    assert clean == [{"order_id": "B", "customer_id": "C2", "revenue_vnd": 100}]
    assert excluded == [{"row": 2, "order_id": "A", "reason": "INVALID_AMOUNT"}]
    assert summary == {
        "valid_orders": 1, "revenue_vnd": 100, "revenue_by_customer": {"C2": 100},
    }


def test_main_writes_results_after_invalid_rows(write_orders, tmp_path, capsys):
    input_file = write_orders([
        ["", "C1", "COMPLETED", 100, "VND"],
        ["A", "", "COMPLETED", 100, "VND"],
        ["B", "C1", "COMPLETED", "abc", "VND"],
        ["B", "C1", "COMPLETED", 100, "VND"],
        ["C", "", "PENDING", "abc", "VND"],
        ["D", "C2", "COMPLETED", 2, "USD"],
    ])
    output_folder = tmp_path / "results"
    assert bai1.main([str(input_file), "--output-dir", str(output_folder)]) == 0
    with (output_folder / "excluded.csv").open(encoding="utf-8", newline="") as csv_file:
        assert list(csv.DictReader(csv_file)) == [
            {"row": "2", "order_id": "", "reason": "MISSING_ORDER_ID"},
            {"row": "3", "order_id": "A", "reason": "MISSING_CUSTOMER_ID"},
            {"row": "4", "order_id": "B", "reason": "INVALID_AMOUNT"},
            {"row": "5", "order_id": "B", "reason": "DUPLICATE"},
            {"row": "6", "order_id": "C", "reason": "STATUS"},
        ]
    with (output_folder / "clean.csv").open(encoding="utf-8", newline="") as csv_file:
        assert list(csv.DictReader(csv_file)) == [
            {"order_id": "D", "customer_id": "C2", "revenue_vnd": "49200"},
        ]
    assert json.loads((output_folder / "summary.json").read_text(encoding="utf-8")) == {
        "valid_orders": 1, "revenue_vnd": 49200, "revenue_by_customer": {"C2": 49200},
    }
    report = (output_folder / "report_analysis.txt").read_text(encoding="utf-8")
    assert "Số dòng dữ liệu: 6" in report
    assert "Số dòng bị loại: 5" in report
    assert capsys.readouterr().err == ""


def test_supplied_orders_and_reconciliation():
    clean, excluded, summary = bai1.clean_orders(bai1.DEFAULT_INPUT)
    assert len(clean) == 20
    assert len(excluded) == 30
    assert summary == {
        "valid_orders": 20, "revenue_vnd": 9849600,
        "revenue_by_customer": {
            "C01": 530000, "C02": 2160000, "C03": 1790000,
            "C04": 1180000, "C05": 1030000, "C06": 630000,
            "C07": 2529600,
        },
    }
    assert sum(row["revenue_vnd"] for row in clean) == 9849600
    assert sum(summary["revenue_by_customer"].values()) == 9849600
    assert len({row["order_id"] for row in clean}) == 20


def test_run_writes_csv_json_and_txt(write_orders, tmp_path, capsys):
    input_file = write_orders([
        ["A", "C1", "COMPLETED", 2, "USD"],
        ["B", "C2", "PENDING", 100, "VND"],
    ])
    output_folder = tmp_path / "results"
    bai1.run(input_file, output_folder)

    with (output_folder / "clean.csv").open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        assert reader.fieldnames == ["order_id", "customer_id", "revenue_vnd"]
        assert list(reader) == [
            {"order_id": "A", "customer_id": "C1", "revenue_vnd": "49200"},
        ]
    with (output_folder / "excluded.csv").open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        assert reader.fieldnames == ["row", "order_id", "reason"]
        assert list(reader) == [
            {"row": "3", "order_id": "B", "reason": "STATUS"},
        ]
    with (output_folder / "summary.json").open(encoding="utf-8") as json_file:
        assert json.load(json_file) == {
            "valid_orders": 1, "revenue_vnd": 49200,
            "revenue_by_customer": {"C1": 49200},
        }
    report = (output_folder / "report_analysis.txt").read_text(encoding="utf-8")
    assert "Khách có doanh thu cao nhất: C1" in report
    assert "49,200 VND" in report
    assert report in capsys.readouterr().out


def test_tied_customers_are_both_reported():
    summary = {"valid_orders": 2, "revenue_vnd": 200,
               "revenue_by_customer": {"C1": 100, "C2": 100}}
    report = bai1.make_report([], [], summary)
    assert "Khách có doanh thu cao nhất: C1, C2" in report
    assert "Doanh thu cao nhất theo khách: 100 VND" in report


def test_zero_revenue_customer_is_reported():
    summary = {"valid_orders": 1, "revenue_vnd": 0,
               "revenue_by_customer": {"C1": 0}}
    report = bai1.make_report([], [], summary)
    assert "Khách có doanh thu cao nhất: C1" in report
    assert "Doanh thu cao nhất theo khách: 0 VND" in report


def test_no_valid_orders():
    summary = {"valid_orders": 0, "revenue_vnd": 0, "revenue_by_customer": {}}
    report = bai1.make_report([], [], summary)
    assert "không có đơn hợp lệ" in report
    assert "Doanh thu cao nhất theo khách: 0 VND" in report
