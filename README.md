# GeoTech Account Takeover — Intern Case Study

Analysis of three customers' September 2020 transactions (Thao, Minh, Lan):
what happened, how to detect it, and how an AI investigation agent should handle disputes.

- **Part 1** — Data-quality checks, distance / implied-speed features, per-transaction verdicts, links between cases.
- **Part 2** — Rule choice under a 300-reviews-per-day budget, plus one new detection signal.
- **Part 3** — Design of an AI investigation agent (write-up only, no code).

## Key findings

- **Thao — account takeover, partly proven.** Only #8 is classified as fraud: it uses the same device
  as Lan's disputed charge, within the same 19-minute window. #2 used that device 14 days earlier and
  #3–#7, #10 rest mainly on anomalies (new devices, odd locations), so they are *can't tell (lean fraud)*;
  #9 is *can't tell (split)*.
- **Lan — likely card testing, then a larger unauthorized charge.** Three small Steam charges
  (#17–#19), then the disputed 4.8M VND charge (#20), all on one device. Only #20 was disputed;
  card testing is an inference.
- **Minh — all legitimate.** Usual device throughout, every trip physically possible, VPN declared.
  The card freeze was probably not justified; step-up verification would have been enough.
- **Link.** Device `A8:20:66:58:8D:41` appears on both Thao's and Lan's accounts, suggesting a common
  actor or tool. Recommended action: flag it and investigate linked accounts; restrict only after
  analyst review.
- **Part 2.** Deploy **Rule B** for the 300-per-day analyst queue (≈ 90 fraud caught vs ≈ 30 for
  Rule A under random review); use Rule A for step-up OTP. New signal: *device used by a different
  customer in the past 30 days*, which catches Lan #20 where Rule B misses it.
- **Part 3.** The agent's verdict on #20 is right but its reasoning is wrong (wrong time zone, wrong
  IP, invented history, a false "never seen" claim). The design makes code compute every fact, makes the
  LLM cite a tool for every claim, checks those citations in code, and leaves every action to an analyst.

Details: [`writeup/report.pdf`](writeup/report.pdf) (3 pages).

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
│   ├── features.py              # haversine distance, implied speed vs previous valid txn
│   └── signals.py               # Part 2: rule metrics, Rule B, shared-device signal
├── sql/
│   └── shared_devices.sql       # devices used by more than one customer (DuckDB)
├── notebooks/
│   ├── part1_evidence.ipynb     # runs src/ + SQL, shows output and reasoning
│   └── part2_detection.ipynb    # precision / recall, demo of the new signal
├── tests/                       # pytest unit tests for src/
└── writeup/
    ├── report.pdf               # the write-up as submitted: 3 pages, fixed layout
    ├── report.md                # source of report.pdf
    ├── pdf.css                  # page layout used for report.pdf (A4, one page break per part)
    ├── figures/
    │   ├── make_figures.py      # draws the three figures from data/ with src/
    │   ├── connections.svg      # network: Thao and Lan share a device; Minh only an IP (Part 1.2)
    │   ├── timeline.svg         # the 19-minute shared-device sequence (Part 2)
    │   └── agent_flow.svg       # investigation agent flow (Part 3.2)
    └── appendix_verdicts.md     # Appendices A–G: verdict table, data errors, code output, notes
```

Logic lives in `src/` so it can be unit-tested and reused; the notebooks only call those
functions and explain the results.

## Technical stack

| Tool | Used for |
|---|---|
| Python 3.10+ (tested on 3.11.9) | All analysis code |
| pandas (with NumPy) | Loading, data-quality checks, distance and speed features, signals |
| `ipaddress`, `re` (standard library) | IP and device-ID validation |
| DuckDB | SQL query on the CSV file directly (`read_csv_auto`), no database server |
| pytest | Unit tests for `src/` |
| Jupyter | Notebooks that run the code and show the evidence |
| matplotlib | The three report figures (`writeup/figures/make_figures.py`) |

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

## Test results

`python -m pytest -q` → **19 passed** (pandas 2.3, DuckDB 1.4, Python 3.11.9).

| File | Tests | What they check |
|---|---|---|
| `tests/test_dq_checks.py` | 5 | Latitude range, IP validity, `.0` heuristic, device-ID format; the case data flags exactly #3, #7, #9 |
| `tests/test_features.py` | 3 | Haversine Hanoi–HCMC ≈ 1,140 km; Lan #20 → #21 is impossible travel; #8 is compared with #6 because #7 has an invalid latitude |
| `tests/test_signals.py` | 11 | Precision / recall / expected catch for Rules A and B; fraud overlap ≥ 40; Rule B under both readings of "new device"; shared-device signal (30- and 7-day windows, same customer not flagged); invalid inputs raise `ValueError` |

### Adding a new transaction

Append a row to `data/transactions.csv` with the same columns, then re-run the notebooks.
The functions in `src/` need no changes. Some tests, however, check the exact results on the
current 21 transactions (for example, data-quality flags `[3, 7, 9]` and shared-device flags
`[8, 17, 18, 19, 20]`). If the new row has a data error or reuses a device, those expected
values must be updated; a failure there means the data changed, not that the code broke.

## Design decisions

- **Logic in `src/`, notebooks only call it.** The same functions are unit-tested, used by the notebooks
  and reusable on new data.
- **Bad values are kept, not fixed.** The CSVs keep the PDF's errors so the checks can find them.
  *Invalid* values (latitude −92.25, IP `156.33.341.9`) are excluded from reasoning; *suspicious* ones
  (IP ending in `.0`, ocean or White House coordinates) are flagged but never trusted as evidence.
  The `.0` check is a heuristic: without a subnet mask it cannot prove a network address.
- **Speed is measured from the previous transaction with valid coordinates**, so one bad GPS value
  (#7) does not break the next comparison (#8).
- **Verdicts follow written rules.** *Fraud* needs a strong link to a disputed transaction (same device,
  same short sequence); an anomaly alone gives *can't tell* with a direction. A verdict is a
  classification under these rules, not a ground-truth label.
- **Real-time signals look only at the past.** `rule_b_flag` and `shared_device_flag` use only earlier
  transactions. The notebook's `device_shared` column uses all data and is for retrospective
  investigation only.
- **"New device" is an explicit parameter.** `first_seen` and `not_usual` are different rules and give
  different results on Lan #20; an unknown value raises an error instead of running silently.
- **Inputs are validated.** `rule_metrics` rejects impossible inputs (no flags, no fraud, more fraud than
  flags, negative capacity) instead of dividing by zero.
- **SQL in DuckDB.** It reads the CSV directly, so the query runs with `pip install` only.
- **The AI agent never acts.** Code computes facts, the LLM cites a tool for every claim, a code check
  verifies the citations, and an analyst makes every decision.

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

**Read [`writeup/report.pdf`](writeup/report.pdf)**: the answers to all three parts, the agent flow
diagram and a note on how AI tools were used, in **3 pages** (A4, 1.6 cm margins, 10.5 pt). The PDF fixes
the layout, so the page count does not depend on how the Markdown is displayed. Its links open the
appendix on GitHub. [`writeup/report.md`](writeup/report.md) is the same text as Markdown. Supporting detail is in
[`writeup/appendix_verdicts.md`](writeup/appendix_verdicts.md): the verdict table for all 21 transactions
(A), data errors (B), code output (C), Rule B on the case data (D), core code (E), extended notes (F) and
the Mermaid flow diagram (G).

To redraw the figures after changing the data: `python writeup/figures/make_figures.py`.

To rebuild the PDF after editing `report.md` (needs [pandoc](https://pandoc.org) and a Chromium browser):

```bash
pandoc writeup/report.md -s --css writeup/pdf.css --self-contained --resource-path writeup --metadata pagetitle="Account Takeover at GeoTech — Write-up" -o report.html
# open report.html in Chrome / Edge and print to PDF, A4, no headers or footers
```

In the submitted PDF, links to `appendix_verdicts.md` were also rewritten to their GitHub URLs, so they
work outside the repository.
