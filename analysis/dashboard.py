"""Build the offline report using only the public summaries and Python's standard library."""
import csv
import json
from pathlib import Path
from math import isclose

root = Path(__file__).resolve().parents[1]
def read(name):
    with (root / "results" / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))

annual, monthly, segments, retention = map(read, ["annual","monthly","segments","retention"])
bulk = next(r for r in read("products") if r["group"] == "Labels / bulk order")
assert len(monthly) == 24
for i, row in enumerate(annual):
    for k in ("sales","profit","matched_sales"):
        total = sum(float(r[k]) for r in monthly if r["year"] == row["scenario"][:4])
        if i == 2:
            total -= float(bulk[k])
        assert isclose(total, float(row[k]), abs_tol=.005)
    if i:
        groups = [g for g in segments if g["scenario"] == row["scenario"]]
        assert sum(int(g["customers"]) for g in groups) == 126
        assert isclose(sum(float(g["sales"]) for g in groups)+28.36,float(row["sales"]),abs_tol=.005)
data = json.dumps([annual,monthly,segments,retention,bulk])
template = (root / "analysis/template.html").read_text(encoding="utf-8")
(root / "dashboard.html").write_text(template.replace("/*DATA*/",data), encoding="utf-8")
