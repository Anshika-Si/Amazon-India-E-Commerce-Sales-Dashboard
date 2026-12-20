"""Recalculate the sales case from the sales worksheet. See README for provenance."""
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "sales_dataset.xlsx"
raw = pd.read_excel(source, sheet_name="sales")
assert raw.shape == (128949, 23)
d = raw.drop_duplicates().copy()  # compare every column, never just the order ID
assert len(d) == 128943
d["OrderKey"] = pd.factorize(d["Order ID"])[0] + 1
assert d.OrderKey.min() == 1 and d.OrderKey.nunique() == 120352
d["MonthKey"] = pd.to_datetime(d.Date).dt.strftime("%Y-%m")
d["State"] = d["ship-state"].str.strip().str.upper().fillna("Unknown")
d["Category"] = d.Category.replace({"kurta": "Kurta"})
d["Channel"] = d["Sales Channel"]
d["Cancelled"] = d.Status.eq("Cancelled").astype(int)
d["StatusGroup"] = d.Status.map({
    "Shipped": "Shipped", "Shipped - Delivered to Buyer": "Delivered",
    "Cancelled": "Cancelled", "Shipped - Returned to Seller": "Return process",
    "Shipped - Returning to Seller": "Return process"
}).fillna("Other")

# Reproduce both assumptions, preserving the original amounts in memory.
observed = d.Amount.mask(d.Cancelled.eq(1), 0)
d["Imputed"] = observed.isna().astype(int)
d["NotebookINR"] = observed.fillna(observed.median()).round(2)
d["PositiveINR"] = observed.fillna(observed[observed > 0].median()).round(2)
assert observed.median() == 545 and observed[observed > 0].median() == 625
assert (d.Imputed.sum(), d.Cancelled.sum()) == (231, 18338)
assert round(d.NotebookINR.sum(), 2) == 71772313.62
assert round(d.PositiveINR.sum(), 2) == 71790793.62
print("Raw rows, cleaned lines, distinct IDs:", len(raw), len(d), d.OrderKey.nunique())
print("Non-cancelled, observed amounts only:", round(observed.sum(), 2))
print("Line cancellation:", d.Cancelled.mean())
by_order = d.groupby("OrderKey").Cancelled
print("Orders with any / all lines cancelled:", by_order.max().sum(), by_order.min().sum())
print("Recorded Set + Kurta share:", d.loc[d.Category.isin(["Set","Kurta"]), "Qty"].sum() / d.Qty.sum())
for col in ["NotebookINR", "PositiveINR"]:
    total = d[col].sum()
    print(col, "total, per line, per distinct ID:", round(total,2), round(total/len(d),2),
          round(total/d.OrderKey.nunique(),2))
    states = d.groupby("State")[col].sum().nlargest(2)
    print(states, "share:", states.sum()/total)
print(d.groupby("Fulfilment").Cancelled.agg(["size","sum","mean"]))
print(d.groupby("Channel").agg(lines=("OrderKey","size"), imputed=("Imputed","sum"),
                                value=("NotebookINR","sum")))
print(d.groupby("MonthKey").agg(lines=("OrderKey","size"), cancelled=("Cancelled","sum"),
                                 value=("NotebookINR","sum")))
fields = ["OrderKey","MonthKey","Category","State","Fulfilment","StatusGroup","Channel",
          "Qty","Cancelled","Imputed","NotebookINR","PositiveINR"]
d[fields].to_csv(HERE / "Sales.csv",index=False, float_format="%.2f")
