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

Missing IDs and malformed amount values stop processing with an error because the assignment does not define exclusion codes for those cases. Automated tests use pytest.

## Exercise 2

Calculate payments from a JSON array in a file, from standard input, or using the supplied sample:

```bash
uv run python src/bai2.py docs/sample_v1.json
uv run python src/bai2.py --sample
uv run python src/bai2.py < docs/sample_v1.json
```

The script applies the automatic discount and free shipping rules, returns `INVALID_INPUT` for invalid entries, and continues processing the other entries. Monetary inputs must be integers from 0 to 1,000,000,000; booleans, strings, nulls, and decimals are rejected. Voucher discounts are always zero.

Results are printed as one JSON array and saved to `outputs/bai2_output.json`, replacing the previous result on each successful run. The supplied sample result is also recorded in `outputs/bai2_sample_output.json`.

Missing or non-string IDs, non-object entries, and repeated IDs return `INVALID_INPUT`. Missing IDs are represented as null. Automated tests use pytest.

## Exercise 3

Run v2 with a JSON file, the supplied sample, or standard input:

```bash
uv run python src/bai3.py docs/sample_v2.json
uv run python src/bai3.py --sample
uv run python src/bai3.py < docs/sample_v2.json
```

Each order additionally requires `eligible`, an integer from zero to `subtotal`. Discounts use `eligible`; free shipping and the payment total use the full `subtotal`. Results are printed as JSON and saved to `outputs/bai3_output.json`, replacing the previous result on each successful run.

Bài 3 tests cover discount and shipping boundaries, invalid or missing `eligible`, JSON input, batch processing, saved output, and compatibility with all 54 Bài 2 input cases when `eligible = subtotal`.

## Tests

Install the dependencies and run all tests:

```bash
uv pip install -r requirements.txt
uv run python -m pytest -v
```

Run each exercise separately:

```bash
uv run python -m pytest tests/test_bai1.py -v
uv run python -m pytest tests/test_bai2.py -v
uv run python -m pytest tests/test_bai3.py -v
```

Bài 1 tests cover exclusion priority, CSV row numbers, currency conversion, customer totals, report contents, and generated files. Bài 2 tests cover payment boundaries, input validation, JSON input, saved output, and all 54 cases in `docs/test.json` with independently calculated expected values.

Tests use pytest fixtures and parameterization. Generated files go into temporary directories, leaving `outputs/` unchanged.
