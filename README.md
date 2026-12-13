# JRBA Section 2 – Data Scientist: Nesavu Handlooms

Name: Shoubhik Ghosh | Register number: TNU2023021100018

Analysis of Nesavu Handlooms' 2025 data: order cleaning and SQL questions (with Simpson's paradox), a checkout A/B test, a weekly orders forecast for Pongal 2026, and bug fixes to a statistics helper module with automated tests.

## How to run

Run every command from the top folder of this repository.

```
python -m venv .venv
.venv\Scripts\activate        (Windows)  or  source .venv/bin/activate  (Mac/Linux)
pip install -r requirements.txt
```

## Commands

| Command | Task | What it does |
|---|---|---|
| `python analysis.py` | Task 1 | Cleans orders.csv with 8 rules, prints 6 KPI lines, writes out/orders_clean.csv, out/monthly_revenue.png and out/late_by_courier.png |
| `python abtest.py` | Task 2 | Analyses the checkout A/B test: SRM check, sample size, z-test with 95% CI, revenue t-test and device segments with Bonferroni |
| `python forecast.py` | Task 3 | Fits the weekly orders regression, compares it with a baseline, prints the Pongal 2026 forecast and writes out/forecast.png |

Run the tests with `python -m pytest`.

## Files

- `queries.sql` – the 4 SQL queries for Task 1
- `AB_TEST_MEMO.md` – the A/B test decision memo
- `stats_utils.py` – statistics helpers (6 bugs fixed)
- `BUGS.md` – list of the bugs fixed
- `tests/test_ds.py` – automated tests (23 tests)