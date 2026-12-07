# plp-da-a3-duka-sales-and-agent-cleanup

Two client engagements for a Nairobi analytics consultancy: sales analysis for Duka Electronics, and an audit and cleaning of the mobile-money agent transaction extract.

## Status

| Part | Status |
|---|---|
| Engagement 2: agent network audit, cleaning, summaries | Complete |
| Engagement 1: Duka Electronics sales analysis | Pending (see below) |

## Engagement 2: Mobile money agent network

**Files:** `agent_cleanup.ipynb`, `cleaning_pipeline.py`, `outputs/agent_transactions_clean.csv`

**Row counts, before and after cleaning:** 612 raw transactions → 600 after removing 12 duplicate `txn_id` rows → 600 after the merge with the agent register. Seven of the 600 transactions (KES 27,156) reference agent AG099, which is not in the register; they are kept, with county "Unknown".

**Key findings:** The audit found duplicates, five spellings of `txn_type`, 20 missing or invalid amounts, five dates in yyyy/mm/dd format, 40 IQR outliers (including five entries of exactly KES 250,000 that drive the largest weekly spikes), and seven unknown-agent transactions. The full audit, with dimensions, is in Section 4 of the notebook and in the Data Quality Report at its end.

**How to run:**
1. `pip install -r requirements.txt`
2. Open `agent_cleanup.ipynb` and choose **Restart & Run All**. The first cell regenerates the raw data with `generate_data.py`, so the raw CSVs do not need to be committed.

## Engagement 1: Duka Electronics

Pending. The notebook `duka_sales_exploration.ipynb`, the Excel file `excel/duka_branch_summary.xlsx`, `outputs/premium_online_coast_capital.csv` and the Executive Summary will be added once the Duka generator from the Practicals section is pasted into `generate_data.py`, `make_duka_sales()`.

## Data generation

`generate_data.py` contains both generators:
- `make_agent_data()` (seed 44): writes `agents.csv` and `agent_transactions.csv`.
- `make_duka_sales()` (seed 2026): writes `duka_sales.csv`. Placeholder until the Practicals code is added.

Raw CSVs are listed in `.gitignore` and are not committed.
