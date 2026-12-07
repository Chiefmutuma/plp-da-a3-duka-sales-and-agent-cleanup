"""Dataset generators for PLP Week 3.

1. Duka Electronics sales (seed 2026, writes duka_sales.csv). Written by the student
   team with the leader's approval, since the Practicals generator was not available.
2. Mobile-money agent network (seed 44, writes agents.csv and agent_transactions.csv)
"""
import numpy as np
import pandas as pd


def make_duka_sales():
    """Duka Electronics sales generator (seed 2026). Writes duka_sales.csv.

    Built by the student team, with the leader's approval, because the
    Practicals generator was not available to them. 1,000 orders,
    January to June 2026.
    """
    rng = np.random.default_rng(2026)
    n = 1000

    products = pd.DataFrame({
        "product": ["Smartphone A", "Smartphone B", "Laptop Pro", "Laptop Basic",
                    "Tablet 10", "Smart TV 43", "Bluetooth Speaker", "Earbuds",
                    "Phone Charger", "Power Bank"],
        "category": ["Phones", "Phones", "Computers", "Computers", "Tablets",
                     "TV & Audio", "Audio", "Audio", "Accessories", "Accessories"],
        "unit_price": [32000, 18500, 85000, 45000, 22000, 38000, 4500, 2500, 1200, 3200],
        "weight": [0.14, 0.16, 0.06, 0.10, 0.10, 0.08, 0.12, 0.12, 0.07, 0.05],
    })
    pick = rng.choice(len(products), n, p=products["weight"] / products["weight"].sum())

    df = pd.DataFrame({
        "order_id": [f"ORD{i:04d}" for i in range(1, n + 1)],
        "order_date": (pd.Timestamp("2026-01-01")
                       + pd.to_timedelta(rng.integers(0, 181, n), unit="D"))
                      .strftime("%Y-%m-%d"),
        "branch": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"], n,
                             p=[0.30, 0.22, 0.18, 0.16, 0.14]),
        "channel": rng.choice(["Online", "In-store"], n, p=[0.45, 0.55]),
        "product": products.loc[pick, "product"].to_numpy(),
        "category": products.loc[pick, "category"].to_numpy(),
        "unit_price": products.loc[pick, "unit_price"].to_numpy(),
        "quantity": rng.choice([1, 2, 3, 4, 5], n, p=[0.45, 0.25, 0.15, 0.10, 0.05]),
    })
    df.to_csv("duka_sales.csv", index=False)
    return df


def make_agent_data():
    """Agent network generator (seed 44). Writes agents.csv and agent_transactions.csv."""
    rng = np.random.default_rng(44)

    n = 600

    agents = pd.DataFrame({
        "agent_id": [f"AG{i:03d}" for i in range(1, 21)],
        "county": rng.choice(["Nairobi", "Kiambu", "Nakuru", "Mombasa", "Kisumu"], 20),
        "onboarded": pd.date_range("2024-01-01", periods=20, freq="MS")
                       .strftime("%Y-%m-%d"),
    })

    txns = pd.DataFrame({
        "txn_id": [f"TX{i:05d}" for i in range(1, n + 1)],
        "agent_id": rng.choice(agents["agent_id"], n),
        "txn_type": rng.choice(["Deposit", "withdrawal", "DEPOSIT ",
                                "Withdrawal", "deposit"], n),
        "amount": rng.lognormal(7.5, 0.8, n).round(0).astype(str),
        "txn_date": (pd.to_datetime("2026-03-01")
                     + pd.to_timedelta(rng.integers(0, 60, n), unit="D"))
                    .strftime("%Y-%m-%d"),
    })

    idx = rng.choice(n, 30, replace=False)

    txns.loc[idx[:15], "amount"] = np.nan
    txns.loc[idx[15:20], "amount"] = "N/A"
    txns.loc[idx[20:25], "amount"] = "250000"
    txns.loc[idx[25:], "txn_date"] = txns.loc[idx[25:], "txn_date"].str.replace("-", "/")

    txns = pd.concat([txns, txns.sample(12, random_state=1)], ignore_index=True)

    txns.loc[rng.choice(len(txns), 8, replace=False), "agent_id"] = "AG099"

    agents.to_csv("agents.csv", index=False)
    txns.to_csv("agent_transactions.csv", index=False)


if __name__ == "__main__":
    make_agent_data()
    make_duka_sales()
