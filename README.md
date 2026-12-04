# -plp-da-a3-duka-sales-and-agent-cleanup
Summary

Engagement 1: Duka Electronics. Exploration of 1,000 orders (January to June 2026) for the half-year sales review. The notebook inspects the data, derives revenue, month, weekday, is_weekend and price_band, ranks branches and products, compares weekend and weekday sales, finds the best and worst months, and exports Premium online orders from Nairobi and Mombasa. A spreadsheet (excel/duka_branch_summary.xlsx) reproduces the branch revenue ranking with SUMIFS and XLOOKUP and adds a PivotTable by branch and channel; its totals are checked against pandas in the notebook.

Engagement 2: Mobile money agent network. Audit and cleaning of an unreliable transaction extract (600 transactions plus injected problems) across five counties. The cleaning rules live in cleaning_pipeline.py as clean_agent_data(txns, agents), which returns the clean DataFrame and a cleaning log. The notebook produces the data-quality audit table, post-merge validation, a county summary by transaction type, a weekly pivot by county, and a Data Quality Report organised by six dimensions, including a privacy paragraph under the Kenya Data Protection Act 2019.

Agent data: before and after
Stage	Rows
Raw agent_transactions.csv	612
After removing duplicate txn_id rows (12 removed)	600
After left join to agent register	600 (7 transactions from unknown agents kept, county set to "Unknown")
Duka Executive Summary

Copy the five sentences from the Executive Summary cell of duka_sales_exploration.ipynb here once the notebook is finished.

...
...
...
...
...
Repository contents
Path	Purpose
generate_data.py	Both dataset generators, unchanged (Duka seed 2026, agent network seed 44)
duka_sales_exploration.ipynb	Engagement 1 notebook
excel/duka_branch_summary.xlsx	SUMIFS table, XLOOKUP region column and PivotTable
outputs/premium_online_coast_capital.csv	Premium online orders, Nairobi and Mombasa
cleaning_pipeline.py	clean_agent_data(txns, agents) returning (clean_df, log)
agent_cleanup.ipynb	Engagement 2 notebook
outputs/agent_transactions_clean.csv	Cleaned and merged agent transactions
requirements.txt	Python dependencies

Raw generated CSVs (duka_sales.csv, agents.csv, agent_transactions.csv) are not committed; regenerate them as below.

How to regenerate the data and run the notebooks
Install dependencies: pip install -r requirements.txt
Generate the datasets: python generate_data.py. This writes duka_sales.csv, agents.csv and agent_transactions.csv to the current folder.
Open duka_sales_exploration.ipynb and choose Restart and Run All. It reads duka_sales.csv and writes outputs/premium_online_coast_capital.csv.
Open agent_cleanup.ipynb and choose Restart and Run All. It imports clean_agent_data from cleaning_pipeline.py, reads agents.csv and agent_transactions.csv, and writes outputs/agent_transactions_clean.csv.

In Google Colab, run generate_data.py first (or paste its contents into the first cell), upload cleaning_pipeline.py to the session, then run the notebooks.

Key cleaning decisions (agent data)
Duplicates: removed on txn_id, keeping the first occurrence.
txn_type: stripped, lower-cased and mapped to exactly Deposit and Withdrawal.
amount and txn_date: converted to numeric and datetime; dates written with "/" are normalised; output dates are ISO (YYYY-MM-DD).
Missing amounts: imputed with the median for the same transaction type and flagged with amount_imputed.
Outliers: flagged with the IQR method in is_outlier, not removed. The KES 250,000 values are flagged for verification against the source system.
Unknown agents: kept using a left join, with county "Unknown", so no transactions are lost.
