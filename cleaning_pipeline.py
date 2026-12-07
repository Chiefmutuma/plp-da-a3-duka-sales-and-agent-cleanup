"""Cleaning pipeline for the mobile-money agent transaction extract.

Usage:
    from cleaning_pipeline import clean_agent_data
    clean_df, log = clean_agent_data(txns, agents)
"""
import numpy as np
import pandas as pd

TXN_TYPE_MAP = {"deposit": "Deposit", "withdrawal": "Withdrawal"}


def _to_number(value):
    """Convert one raw amount to a float. Blank or non-numeric text becomes NaN."""
    if pd.isna(value):
        return np.nan
    try:
        return float(str(value).strip())
    except ValueError:          # raised for text such as "N/A"
        return np.nan


def clean_agent_data(txns, agents):
    """Clean the transaction extract and merge it with the agent register.

    Rules applied, in order:
      1. Uniqueness: drop repeated txn_id values (first occurrence kept).
      2. Consistency: strip spaces and standardise txn_type to "Deposit" or "Withdrawal".
      3. Validity: convert amount text to numbers; blank and non-numeric values are missing.
      4. Accuracy: flag amounts outside the IQR fences (Q1 - 1.5*IQR, Q3 + 1.5*IQR).
      5. Completeness: impute missing amounts with the median of valid, non-outlier
         amounts for the same txn_type, and set amount_imputed = True.
      6. Consistency and validity: convert yyyy/mm/dd dates to yyyy-mm-dd datetimes.
      7. Integrity: left-join to the agent register; unknown agents keep their
         transaction, get county "Unknown" and agent_known = False.

    Parameters
    ----------
    txns : DataFrame of raw transactions, with amount and txn_date as text.
    agents : DataFrame of the agent register (agent_id, county, onboarded).

    Returns
    -------
    clean_df : DataFrame with one row per unique transaction and the columns
        txn_id, agent_id, county, txn_type, amount, amount_imputed, is_outlier,
        txn_date (datetime), agent_known.
    log : DataFrame with one row per issue: issue, dimension, column,
        rows_affected and action.
    """
    log = []

    def record(issue, dimension, column, rows, action):
        log.append({"issue": issue, "dimension": dimension, "column": column,
                    "rows_affected": int(rows), "action": action})

    df = txns.copy()

    # 1. Uniqueness
    dup = df.duplicated(subset="txn_id", keep="first")
    record("Duplicate transaction rows (same txn_id)", "Uniqueness", "txn_id",
           dup.sum(), "Removed; first occurrence kept")
    df = df[~dup].copy()

    # 2. Consistency of txn_type
    cleaned_type = df["txn_type"].astype(str).str.strip().str.lower()
    unknown_type = ~cleaned_type.isin(TXN_TYPE_MAP)
    if unknown_type.any():
        raise ValueError(f"Unrecognised txn_type values: {df.loc[unknown_type, 'txn_type'].unique()}")
    nonstandard = df["txn_type"] != cleaned_type.map(TXN_TYPE_MAP)
    record("Inconsistent txn_type labels (case or spaces)", "Consistency", "txn_type",
           nonstandard.sum(), "Stripped and mapped to Deposit or Withdrawal")
    df["txn_type"] = cleaned_type.map(TXN_TYPE_MAP)

    # 3. Validity of amount
    numeric = df["amount"].apply(_to_number)
    blank = df["amount"].isna()
    invalid_text = df["amount"].notna() & numeric.isna()
    record("Blank amount", "Completeness", "amount", blank.sum(),
           "Treated as missing; imputed in step 5")
    record("Non-numeric amount text (e.g. 'N/A')", "Validity", "amount", invalid_text.sum(),
           "Treated as missing; imputed in step 5")

    # 4. Accuracy: IQR outliers on valid amounts
    valid = numeric.dropna()
    q1, q3 = valid.quantile(0.25), valid.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    is_outlier = numeric.notna() & ((numeric < lower) | (numeric > upper))
    record(f"Amount outside IQR fences ({lower:,.0f} to {upper:,.0f})", "Accuracy", "amount",
           is_outlier.sum(), "Flagged is_outlier; kept in data; excluded from imputation median")

    # 5. Completeness: impute missing amounts
    typical = numeric.where(numeric.notna() & ~is_outlier)
    medians = typical.groupby(df["txn_type"]).median()
    amount_imputed = numeric.isna()
    amount = numeric.where(~amount_imputed, df["txn_type"].map(medians))
    record("Missing or invalid amounts imputed (median by txn_type)", "Completeness", "amount",
           amount_imputed.sum(), "Imputed; amount_imputed = True")

    # 6. Validity and consistency of txn_date
    raw_date = df["txn_date"].astype(str)
    slash = raw_date.str.contains("/", regex=False)
    record("Dates in yyyy/mm/dd format", "Consistency", "txn_date", slash.sum(),
           "Converted to yyyy-mm-dd")
    txn_date = pd.to_datetime(raw_date.str.replace("/", "-", regex=False),
                              format="%Y-%m-%d", errors="coerce")
    if txn_date.isna().any():
        raise ValueError("Some txn_date values could not be parsed; inspect before continuing.")

    # 7. Integrity: merge with agent register
    register = agents.drop_duplicates(subset="agent_id")
    if len(register) != len(agents):
        raise ValueError("Agent register contains duplicate agent_id values.")
    merged = df[["txn_id", "agent_id", "txn_type"]].merge(
        register[["agent_id", "county"]], on="agent_id", how="left",
        indicator=True, validate="many_to_one")
    agent_known = merged["_merge"].eq("both").to_numpy()
    unknown = ~agent_known
    record("Transactions with agent_id not in agent register", "Integrity", "agent_id",
           unknown.sum(), "Kept; county set to 'Unknown'; agent_known = False")

    clean_df = pd.DataFrame({
        "txn_id": merged["txn_id"].to_numpy(),
        "agent_id": merged["agent_id"].to_numpy(),
        "county": merged["county"].fillna("Unknown").to_numpy(),
        "txn_type": merged["txn_type"].to_numpy(),
        "amount": amount.to_numpy(),
        "amount_imputed": amount_imputed.to_numpy(),
        "is_outlier": is_outlier.to_numpy(),
        "txn_date": txn_date.to_numpy(),
        "agent_known": agent_known,
    })

    assert len(clean_df) == len(df), "Row count changed during the merge."
    return clean_df, pd.DataFrame(log)
