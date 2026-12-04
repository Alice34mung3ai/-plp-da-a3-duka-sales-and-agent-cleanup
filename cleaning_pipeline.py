"""Reusable cleaning pipeline for the mobile-money agent network extract."""
import numpy as np
import pandas as pd

TYPE_MAP = {"deposit": "Deposit", "withdrawal": "Withdrawal"}


def _entry(log, step, issue, dimension, column, rows, action):
    log.append({"step": step, "issue": issue, "dimension": dimension,
                "column": column, "rows_affected": int(rows), "action": action})


def clean_agent_data(txns, agents):
    """Clean the agent transaction extract and merge it with the agent register.

    Rules: 1 drop duplicate txn_id; 2 standardise txn_type; 3 convert amount
    and txn_date; 4 flag IQR outliers; 5 impute missing amounts with the
    median per txn_type and flag them; 6 left-join agents.

    Returns (clean_df, log) where log is a DataFrame of every rule applied.
    """
    log = []
    df = txns.copy()
    n0 = len(df)

    # 1. Uniqueness
    dup = df.duplicated(subset="txn_id", keep="first")
    df = df.loc[~dup].copy()
    _entry(log, 1, "Duplicate transactions (repeated txn_id)", "Uniqueness",
           "txn_id", dup.sum(), "Dropped, kept first occurrence")

    # 2. Consistency
    raw_type = df["txn_type"]
    norm = raw_type.astype(str).str.strip().str.lower().map(TYPE_MAP)
    _entry(log, 2, "Inconsistent case/whitespace in txn_type", "Consistency",
           "txn_type", (norm != raw_type).sum(), "Stripped, lower-cased, mapped")
    df["txn_type"] = norm
    df["agent_id"] = df["agent_id"].astype(str).str.strip().str.upper()

    # 3. Validity / types
    was_missing = df["amount"].isna()
    amt = pd.to_numeric(df["amount"], errors="coerce")
    invalid_str = amt.isna() & ~was_missing
    _entry(log, 3, "Missing amount (NaN)", "Completeness", "amount",
           was_missing.sum(), "Left NaN until step 5")
    _entry(log, 3, "Non-numeric amount text (e.g. 'N/A')", "Validity", "amount",
           invalid_str.sum(), "Coerced to NaN until step 5")
    df["amount"] = amt

    iso = pd.to_datetime(df["txn_date"], format="%Y-%m-%d", errors="coerce")
    slash = iso.isna() & df["txn_date"].notna()
    iso[slash] = pd.to_datetime(df.loc[slash, "txn_date"].str.replace("/", "-"),
                                format="%Y-%m-%d", errors="coerce")
    _entry(log, 3, "Dates using '/' instead of '-'", "Validity", "txn_date",
           slash.sum(), "Normalised to datetime")
    _entry(log, 3, "Unparseable dates", "Validity", "txn_date",
           iso.isna().sum(), "Left as NaT")
    df["txn_date"] = iso.dt.strftime("%Y-%m-%d")

    # 4. Outliers (IQR on observed amounts, before imputation)
    q1, q3 = df["amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["is_outlier"] = (df["amount"] < lo) | (df["amount"] > hi)
    _entry(log, 4, f"IQR outliers (fences {lo:,.0f} to {hi:,.0f})", "Accuracy",
           "amount", df["is_outlier"].sum(), "Flagged, retained for review")
    _entry(log, 4, "Repeated round value KES 250,000", "Accuracy", "amount",
           (df["amount"] == 250000).sum(), "Flagged; verify with source system")

    # 5. Completeness
    df["amount_imputed"] = df["amount"].isna()
    med = df.loc[~df["is_outlier"]].groupby("txn_type")["amount"].median()
    df.loc[df["amount_imputed"], "amount"] = (
        df.loc[df["amount_imputed"], "txn_type"].map(med))
    _entry(log, 5, "Missing/invalid amounts imputed", "Completeness", "amount",
           df["amount_imputed"].sum(), "Median by txn_type; amount_imputed=True")

    # 6. Merge (left join so no transactions are lost)
    known = df["agent_id"].isin(agents["agent_id"])
    out = df.merge(agents.rename(columns={"county": "agent_county"}),
                   on="agent_id", how="left", validate="m:1")
    out["unknown_agent"] = ~known.values
    out["agent_county"] = out["agent_county"].fillna("Unknown")
    _entry(log, 6, "Transactions from agents not in register", "Integrity",
           "agent_id", (~known).sum(), "Kept; county='Unknown'; unknown_agent=True")
    assert len(out) == len(df), "merge changed row count"

    out["week"] = pd.to_datetime(out["txn_date"]).dt.to_period("W").dt.start_time
    return out, pd.DataFrame(log)
