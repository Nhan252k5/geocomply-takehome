# GeoTech Account Takeover — Intern Case Study

Analysis of three customers' September 2020 transactions (Thao, Minh, Lan):
what happened, how to detect it, and how an AI investigation agent should handle disputes.

- **Part 1** — Data-quality checks, distance / implied-speed features, per-transaction verdicts, links between cases.
- **Part 2** — Rule choice under a 300-reviews-per-day budget, plus one new detection signal.
- **Part 3** — Design of an AI investigation agent (write-up only, no code).

## Repository structure

```
.
├── README.md
├── requirements.txt
├── data/
│   ├── customers.csv            # transcribed from the case PDF
│   └── transactions.csv         # transcribed from the case PDF (errors kept as-is)
├── src/                         # reusable, tested functions (no I/O side effects)
│   ├── load.py                  # read CSVs, normalise column names, parse timestamps
│   ├── dq_checks.py             # invalid coordinates, IPs, device-ID formats
│   ├── features.py              # haversine distance, implied speed vs previous txn
│   └── signals.py               # Part 2: new detection signal
├── sql/
│   └── shared_devices.sql       # devices used by more than one customer (DuckDB)
├── notebooks/
│   ├── part1_evidence.ipynb     # runs src/ + SQL, shows output and reasoning
│   └── part2_detection.ipynb    # precision / recall, demo of the new signal
├── tests/                       # pytest unit tests for src/
└── writeup/
    ├── report.md                # main write-up (≤ 3 pages), incl. Part 3 and agent flow
    └── appendix_verdicts.md     # Part 1 verdict table for all 21 transactions
```

Logic lives in `src/` so it can be unit-tested and reused; the notebooks only call those
functions and explain the results.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## How to run

**Tests** (from the repository root):

```bash
python -m pytest -q
```

**Notebooks:**

```bash
jupyter notebook notebooks/
```

Open `part1_evidence.ipynb`, then `part2_detection.ipynb`, and use **Kernel → Restart & Run All**.
The notebooks read from `data/`, so they can be re-run on new data.

**SQL query only** (from the repository root, using the `duckdb` Python package in `requirements.txt`; no DuckDB CLI needed):

```bash
python -c "import duckdb; print(duckdb.sql(open('sql/shared_devices.sql').read()).df())"
```

The query uses DuckDB syntax (`read_csv_auto`, `list`), so it does not run in SQLite.

### Adding a new transaction

Append a row to `data/transactions.csv` with the same columns, then re-run the notebooks.
The functions in `src/` need no changes. Some tests, however, check the exact results on the
current 21 transactions (for example, data-quality flags `[3, 7, 9]` and shared-device flags
`[8, 17, 18, 19, 20]`). If the new row has a data error or reuses a device, those expected
values must be updated; a failure there means the data changed, not that the code broke.

## Data notes and assumptions

- Both CSVs were typed in by hand from the case PDF. Values that look wrong (for example latitude
  `-92.253425` in #7 and IP `156.33.341.9` in #9) are kept **as given**, so the
  data-quality checks can detect them rather than having them silently "fixed".
- Device IDs that wrap across lines in the PDF table (#5, #7, #9) were rebuilt from the
  rendered table.
- All timestamps are **Vietnam time (GMT+7)**, as stated in the case, wherever the transaction
  took place. Local time at the transaction's location is derived only when needed.
- Column headers are normalised on load (lower case, spaces → `_`), so `Usual device`
  becomes `usual_device`, and so on.
- Further assumptions are listed in `writeup/report.md`.

## Write-up

See [`writeup/report.md`](writeup/report.md) for the answers to all three parts, the agent flow
diagram and a note on how AI tools were used. The full Part 1 verdict table is in
[`writeup/appendix_verdicts.md`](writeup/appendix_verdicts.md).
