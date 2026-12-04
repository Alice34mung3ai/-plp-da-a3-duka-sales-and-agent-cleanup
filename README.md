# Duka Sales and Agent Network Data Cleanup

A two-part Python and spreadsheet data analysis project covering Duka Electronics sales and a mobile-money agent transaction extract.

## Project Overview

### Engagement 1: Duka Electronics sales review

Explores 1,000 synthetic electronics orders from January to June 2026 to support the half-year sales review. The analysis derives revenue and date features, compares weekday and weekend performance, ranks branches and products, and exports a focused subset of premium online orders.

### Engagement 2: Mobile-money agent network audit

Audits and cleans a transaction extract containing 600 unique transactions after duplicate removal. The pipeline standardises transaction types and dates, handles missing and invalid amounts, flags outliers, and safely joins transactions to the agent register.

## Executive Summary

> The Duka Executive Summary is based on the final output of `duka_sales_exploration.ipynb`. Replace this section with the notebook's five required sentences once the notebook has been executed and approved.

## Agent Data: Before and After

| Stage | Rows |
|---|---:|
| Raw `agent_transactions.csv` | 612 |
| After removing duplicate `txn_id` rows (12 removed) | 600 |
| After left join to the agent register | 600 |

The join retains 7 transactions associated with unknown agents and assigns their county as `Unknown`.

## Repository Contents

| Path | Purpose |
|---|---|
| `generate_data.py` | Generates the Duka and mobile-money datasets using the required seeds |
| `duka_sales_exploration.ipynb` | Sales exploration, derived fields, rankings, filtering, and export |
| `excel/duka_branch_summary.xlsx` | Branch totals, `SUMIFS`, `XLOOKUP`, and PivotTable analysis |
| `outputs/premium_online_coast_capital.csv` | Premium online orders from Nairobi and Mombasa |
| `cleaning_pipeline.py` | Reusable `clean_agent_data(txns, agents)` cleaning pipeline |
| `agent_cleanup.ipynb` | Agent audit, cleaning, validation, summaries, and reporting |
| `outputs/agent_transactions_clean.csv` | Cleaned and merged transaction output |

The generated CSV files (`duka_sales.csv`, `agents.csv`, and `agent_transactions.csv`) are intentionally not committed.

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate the datasets

```bash
python generate_data.py
```

This writes:

- `duka_sales.csv`
- `agents.csv`
- `agent_transactions.csv`

### 3. Run the Duka sales notebook

Open `duka_sales_exploration.ipynb` in Jupyter or Google Colab, then choose **Restart and Run All**. The notebook writes `outputs/premium_online_coast_capital.csv`.

### 4. Run the agent-cleanup notebook

Open `agent_cleanup.ipynb` and choose **Restart and Run All**. It imports `clean_agent_data` from `cleaning_pipeline.py`, processes the agent datasets, and writes `outputs/agent_transactions_clean.csv`.

### Google Colab

Upload `generate_data.py` and `cleaning_pipeline.py`, run `generate_data.py`, and then run both notebooks. Use **Runtime → Restart and run all** for reproducible execution.

## Cleaning Methodology

The agent pipeline applies six documented steps:

1. **Uniqueness:** Remove duplicate `txn_id` values, keeping the first occurrence.
2. **Consistency:** Strip whitespace and standardise `txn_type` to `Deposit` or `Withdrawal`.
3. **Validity:** Convert amounts to numeric values and dates to ISO `YYYY-MM-DD` format. Slash-formatted dates are normalised.
4. **Accuracy:** Use the IQR method to calculate `is_outlier`; outliers are flagged rather than removed.
5. **Completeness:** Impute missing amounts with the median for the same transaction type and set `amount_imputed=True`.
6. **Integrity:** Use a left join to retain unknown agents, set their county to `Unknown`, and set `unknown_agent=True`.

The repeated KES 250,000 values are retained and flagged for verification against the source system.

## Agent Cleanup Results

The cleaning audit identified:

- 12 duplicate `txn_id` rows removed
- 376 inconsistent transaction-type values standardised
- 20 missing or invalid amounts identified and imputed
- 5 slash-formatted transaction dates normalised
- 40 IQR outliers flagged
- 5 repeated KES 250,000 values flagged
- 7 transactions associated with agents absent from the register
- 0 duplicate `txn_id` values remaining after cleaning

## Reproducibility and Data Quality

- Raw datasets are generated deterministically from fixed random seeds.
- Cleaning logic is separated into a reusable Python module.
- Cleaning actions are documented in a row-level audit log.
- The left join preserves all valid transactions, even when the agent record is missing.
- Outliers and imputed values are retained as flags so downstream users can distinguish reviewed, inferred, and original values.

## Outputs

- Cleaned agent transactions: `outputs/agent_transactions_clean.csv`
- Premium Duka orders: `outputs/premium_online_coast_capital.csv`
- Spreadsheet branch summary: `excel/duka_branch_summary.xlsx`
