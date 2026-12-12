"""Task 1 - Clean Nesavu Handlooms order data and answer business questions."""
import os
import sqlite3
import sys

import matplotlib

matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt
import pandas as pd

COLUMNS = [
    "order_id", "order_date", "customer_id", "state", "zone", "category",
    "quantity", "unit_price", "payment", "courier", "delivered_late", "returned",
]
ZONES = ["Tamil Nadu", "Other South", "Rest of India"]


def load_raw(path):
    """Read every value as text, exactly as stored in the CSV."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def parse_date(text):
    """Read 'YYYY-MM-DD' or 'DD-MM-YYYY' into a Timestamp."""
    if len(text.split("-")[0]) == 4:
        return pd.to_datetime(text, format="%Y-%m-%d")
    return pd.to_datetime(text, format="%d-%m-%Y")


# AI-assisted (Claude), checked by me against the Check yourself table
def clean_orders(raw):
    """Apply rules R1-R8 and return a new DataFrame (raw is not changed)."""
    df = raw.copy()

    # R1 - strip spaces at the start and end of every value
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2 - category in Title case, payment in UPPER case
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3 - "Rs 1,250" -> 1250
    df["unit_price"] = (
        df["unit_price"].str.replace("Rs", "", regex=False)
        .str.replace(",", "", regex=False).str.strip().astype(int)
    )

    # R4 - two date formats into one datetime column
    df["order_date"] = pd.to_datetime(df["order_date"].apply(parse_date))

    # R5 - Yes/No (any case) -> 1/0
    for col in ["delivered_late", "returned"]:
        df[col] = (df[col].str.lower() == "yes").astype(int)

    # R6 - drop repeated order_id rows, keep the first
    df = df.drop_duplicates(subset="order_id", keep="first")

    # R7 - quantity must be a whole number >= 1
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    df = df[qty.notna() & (qty >= 1) & (qty % 1 == 0)].copy()
    df["quantity"] = df["quantity"].astype(float).astype(int)

    # R8 - revenue column, original column order, fresh index
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype(int)
    return df[COLUMNS + ["revenue"]].reset_index(drop=True)


# AI-assisted (Claude), checked by me against the Check yourself table
def kpis(df):
    """Headline numbers for the owner."""
    orders = len(df)
    revenue = int(df["revenue"].sum())
    per_customer = df.groupby("customer_id").size()
    return {
        "orders": orders,
        "customers": int(df["customer_id"].nunique()),
        "revenue": revenue,
        "aov": round(revenue / orders, 2),
        "repeat_customer_pct": round((per_customer >= 2).mean() * 100, 1),
        "late_pct": round(df["delivered_late"].mean() * 100, 1),
        "return_pct": round(df["returned"].mean() * 100, 1),
    }


# AI-assisted (Claude), checked by me against the Check yourself table
def late_rate_table(df):
    """Late-delivery % by courier (rows) and zone (columns), plus 'All'."""
    table = df.pivot_table(index="courier", columns="zone",
                           values="delivered_late", aggfunc="mean") * 100
    table = table[ZONES]
    table["All"] = df.groupby("courier")["delivered_late"].mean() * 100
    table = table.sort_index().round(1)
    table.columns.name = None
    return table


def run_queries(df, sql_path="queries.sql"):
    """Load df into an in-memory SQLite table called orders and run every '-- name:' query in sql_path."""
    con = sqlite3.connect(":memory:")
    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)
    results, name, lines = {}, None, []
    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)
    con.close()
    return results


# AI-assisted (Claude), checked by me against the Check yourself table
def save_charts(df, out_dir="out"):
    """Monthly revenue bar chart and late % by zone and courier."""
    monthly = df.groupby(df["order_date"].dt.strftime("%Y-%m"))["revenue"].sum()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(monthly.index, monthly.values, color="#4C72B0")
    ax.set_title("Revenue by month, 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    plt.xticks(rotation=45)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "monthly_revenue.png"))
    plt.close(fig)

    table = late_rate_table(df)
    ax = table.T.plot(kind="bar", figsize=(9, 4), color=["#DD8452", "#4C72B0"])
    ax.set_title("Late deliveries by zone and courier (Simpson's paradox)")
    ax.set_xlabel("Zone")
    ax.set_ylabel("Late deliveries (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "late_by_courier.png"))
    plt.close()


# AI-assisted (Claude), checked by me against the Check yourself table
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "data/orders.csv"

    raw = load_raw(path)
    clean = clean_orders(raw)
    k = kpis(clean)

    os.makedirs("out", exist_ok=True)
    out = clean.copy()
    out["order_date"] = out["order_date"].dt.strftime("%Y-%m-%d")
    out.to_csv("out/orders_clean.csv", index=False)
    save_charts(clean)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(clean)}")
    print(f"Revenue: Rs {k['revenue']}")
    print(f"Average order value: Rs {k['aov']:.2f}")
    print(f"Repeat customers: {k['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {k['late_pct']:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
