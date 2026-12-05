# A06 Assignment

Python solutions for the three A06 exercises. Assignment instructions and sample inputs are in `docs/`.

## Setup

Python 3.10 or newer and `uv` are required. The project uses only the Python standard library.

```bash
uv venv
uv pip install -r requirements.txt
```

## Exercise 1

Run with the supplied input or choose another CSV and output directory:

```bash
uv run python src/bai1.py
uv run python src/bai1.py docs/orders.csv --output-dir outputs
```

The script preserves the first occurrence of each order ID, filters invalid orders, converts USD to VND, and writes these files under `outputs/`:

- `clean.csv`: valid orders and revenue in VND.
- `excluded.csv`: excluded CSV row numbers, order IDs, and reasons.
- `summary.json`: valid order count, total revenue, and revenue per customer.
- `report_analysis.txt`: Vietnamese report analysis, limitations, and reconciliation approach.

The supplied input produces 20 valid orders and total revenue of 9,849,600 VND. Customer C07 has the highest revenue at 2,529,600 VND.

Missing IDs and malformed amount values stop processing with an error because the assignment does not define exclusion codes for those cases. No automated test suite is included.
