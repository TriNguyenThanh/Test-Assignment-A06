# A06 — Bài thực hành

Ba chương trình dòng lệnh cho các bài đối soát đơn hàng và tính thanh toán. Mã nguồn dùng thư viện chuẩn Python; `pytest` được dùng để chạy kiểm thử.

## Nội dung

| Bài | Chức năng |
| --- | --- |
| 1 | Làm sạch dữ liệu đơn hàng, quy đổi USD sang VND và tạo báo cáo doanh thu. |
| 2 | Tính giảm giá và phí giao hàng theo tổng tiền sản phẩm. |
| 3 | Tính giảm giá theo `eligible`; phí giao hàng và tổng tiền vẫn dựa trên `subtotal`. |

## Cài đặt

Cần Python 3.10 trở lên và [uv](https://docs.astral.sh/uv/).

```bash
uv venv
uv pip install -r requirements.txt
```

## Chạy chương trình

Mở menu tương tác; nhấn Enter ở lời nhắc đường dẫn để dùng dữ liệu mẫu:

```bash
uv run python src/main.py
```

Hoặc chạy từng bài trực tiếp:

```bash
uv run python src/bai1.py [orders.csv] [--output-dir outputs]
uv run python src/bai2.py [file.json | --sample | -]
uv run python src/bai3.py [file.json | --sample | -]
```

Bài 1 mặc định đọc `docs/orders.csv`. Bài 2 và Bài 3 đọc JSON từ stdin nếu không truyền đối số hoặc truyền `-`; dùng `--sample` để đọc file mẫu tương ứng. Ví dụ:

```bash
uv run python src/bai2.py docs/test_sample_v1.json
uv run python src/bai3.py docs/test_sample_v2.json
```

## Kết quả và dữ liệu

- Bài 1 ghi `clean.csv`, `excluded.csv`, `summary.json` và `report_analysis.txt` vào `outputs/` (hoặc thư mục chỉ định bằng `--output-dir`).
- Bài 2 và Bài 3 in mảng JSON ra stdout, đồng thời ghi lần lượt vào `outputs/bai2_output.json` và `outputs/bai3_output.json`. Mỗi lần chạy sẽ thay tệp kết quả trước đó.
- Đầu vào không hợp lệ của Bài 2 và Bài 3 trả về `INVALID_INPUT`; các đơn còn lại vẫn được xử lý. ID cần là chuỗi và duy nhất. Bài 3 yêu cầu `eligible` là số nguyên từ 0 đến `subtotal`.
- Bài 1 ghi dòng lỗi vào `excluded.csv` rồi tiếp tục xử lý các dòng còn lại. Ngoài các lý do loại trong đề, chương trình dùng thêm `MISSING_ORDER_ID` (thiếu mã đơn), `MISSING_CUSTOMER_ID` (thiếu mã khách hàng) và `INVALID_AMOUNT` (số tiền không đúng định dạng số nguyên).
- Lỗi ở cấp tệp như thiếu tiêu đề, thiếu cột bắt buộc hoặc không thể đọc/ghi tệp vẫn được báo lỗi.

Dữ liệu mẫu và mô tả đề bài nằm trong [`docs/`](docs/), gồm [`DE_BAI.md`](docs/DE_BAI.md), `orders.csv`, `sample_v1.json` và `sample_v2.json`.

## Kiểm thử

```bash
uv run python -m pytest -v
```

Chạy riêng một nhóm kiểm thử:

```bash
uv run python -m pytest tests/test_bai1.py -v
uv run python -m pytest tests/test_bai2.py -v
uv run python -m pytest tests/test_bai3.py -v
uv run python -m pytest tests/test_integration_bai3.py -v
```

## Cách sử dụng AI trong dự án

AI được sử dụng để hỗ trợ các công việc sau:

- Phân tích đề bài và bộ dữ liệu đầu vào.
- Viết các hàm chức năng cho từng bài.
- Viết kiểm thử đơn vị (unit test).
- Xây dựng bộ kiểm thử tích hợp (integration test) dựa trên đề bài và bộ dữ liệu.
- Rà soát, đối chiếu kết quả chạy chương trình với kết quả mong đợi trong các tệp kiểm thử.
