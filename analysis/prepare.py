"""Rebuild public aggregates and a local-only R input from the original workbook."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
PRIVATE = ROOT / "private"
ORDER = "T0968"
PRIVATE.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
book = pd.ExcelFile(sys.argv[1])
t = book.parse("Transactions").drop_duplicates().copy()
t.columns = "id date sku customer name qty list_price discount cost".split()
p = book.parse("Products")
p.columns = "sku product category subcategory unit".split()

# Known formatting variants, verified against names in these two sheets.
for frame in (t, p):
    frame["sku"] = frame.sku.str.strip().str.upper().replace({"P041!": "P041"})
t["customer"] = t.customer.str.replace(r"[\s*-]", "", regex=True)
assert t.id.is_unique and t.groupby("customer").name.nunique().max() == 1
assert set(p[p.sku.isna()]["product"]) <= set(p[p.sku.notna()]["product"])
p = p.dropna(subset=["sku"]).drop_duplicates()
# Resolve only the common attributes when subcategories disagree.
conflict = p.groupby("sku").subcategory.nunique()
p.loc[p.sku.isin(conflict[conflict > 1].index), "subcategory"] = None
p = p.drop_duplicates()
assert len(p) == 50 and p.sku.is_unique
t = t.merge(p, on="sku", how="left", validate="many_to_one")
assert len(t) == 999 and t.loc[t.sku.notna(), "product"].notna().all()
t["date"] = pd.to_datetime(t.date, errors="coerce")
t["year"] = t.date.dt.year
t["month"] = t.date.dt.month
# The two extreme values were checked against other prices and costs for the same SKU.
valid = (t.year.isin([2024, 2025]) & t.qty.ne(0) & t.qty.notna()
         & t.list_price.gt(0) & t.id.ne("T0102")
         & t.discount.ge(0) & t.discount.lt(t.list_price))
t = t[valid].copy()
t["price"] = (t.list_price - t.discount).round(2)
t["sales"] = (t.price * t.qty).round(2)
cost_ok = t.cost.gt(0) & t.id.ne("T0611")
t["matched_sales"] = t.sales.where(cost_ok)
t["profit"] = ((t.price - t.cost) * t.qty).where(cost_ok).round(2)
assert len(t) == 989 and cost_ok.sum() == 986
r = t.loc[t.qty.gt(0) & t.sku.notna(), ["id","sku","year","qty","price"]].copy()
r.columns = ["Transaction_ID","Product_ID","Year","Quantity_sold","Unit_Selling_Price"]
r.Year = r.Year.astype(int)
assert len(r) == 985
r.to_csv(PRIVATE / "pricing.csv", index=False)

def save(df, name):
    df.round(2).to_csv(OUT / (name + ".csv"), index=False)

money = ["sales", "matched_sales", "profit"]
monthly = t.groupby(["year","month"])[money].sum().reset_index()
monthly[["year","month"]] = monthly[["year","month"]].astype(int)
save(monthly, "monthly")
prior = t[t.year == 2024]
base = prior.groupby("customer").sales.sum()
annual, segments, retention = [], [], []
for label, frame in [("2024",prior), ("2025",t[t.year == 2025]),
                     ("2025_ex_order",t[(t.year == 2025) & t.id.ne(ORDER)])]:
    annual.append([label,len(frame),frame.profit.count(),*frame[money].sum()])
    if label == "2024":
        continue
    c = frame.groupby("customer").sales.sum().round(2)
    common = base.index.intersection(c.index)
    retention.append([label,len(base),len(common),base[common].sum(),c[common].sum()])
    tier = pd.cut(c, [float("-inf"),250,1000,float("inf")], right=False,
                  labels=["Small","Medium","Large"])
    for group, values in c.groupby(tier,observed=True):
        segments.append([label,group,len(values),values.sum()])
save(pd.DataFrame(annual,columns=["scenario","sales_rows","profit_rows",*money]),"annual")
save(pd.DataFrame(segments,columns=["scenario","tier","customers","sales"]),"segments")
save(pd.DataFrame(retention,columns=["scenario","base","retained","prior_sales","current_sales"]),"retention")
pens = t[(t.sku == "P011") & (t.year == 2025)].sort_values("sales",ascending=False)
labels = t[(t.sku == "P029") & (t.year == 2025)]
groups = {"Pens / two largest sales":pens.iloc[:2], "Pens / other":pens.iloc[2:],
          "Labels / bulk order":labels[labels.id == ORDER], "Labels / other":labels[labels.id != ORDER]}
save(pd.DataFrame([[k,len(v),*v[money].sum()] for k,v in groups.items()],
                  columns=["group","rows",*money]),"products")
