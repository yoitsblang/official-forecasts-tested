"""F613: New York's violations for missed energy audits (Local Law 87). Plan: research/energyaudit/PLAN.md. python -m augur.energyaudit count"""
import json, sys
from pathlib import Path
from .paths import DATA
import pandas as pd
D = DATA / "energyaudit"; OUT = Path(__file__).resolve().parents[1] / "research/energyaudit"


def load():
    """one row per violation; bin = building, y = issue year, late = second or further year"""
    x = pd.read_csv(D / "earcx.csv", dtype=str); n = pd.read_csv(D / "earcx_new.csv", dtype=str)[["violation_number", "violation_status"]]
    x["d"] = pd.to_datetime(x.issue_date.str.replace("^1024", "2024", regex=True), errors="coerce"); x["y"] = x.d.dt.year; x["late"] = x.description.str.contains("MULTIPLE"); x["open"] = x.violation_category.str.contains("ACTIVE"); x["why"] = x.disposition_comments.fillna("").str.upper(); return x, n


def count():
    x, n = load(); J = {}; J["rows"] = [len(x), len(n), len(set(x.number.str.replace("*", "", regex=False).str.lstrip("V")) & set(n.violation_number.str.lstrip("V*")))]
    J["by day"] = {str(k.date()): int(v) for k, v in x.groupby("d").size().items() if v >= 20}
    b = {y: set(g.bin) for y, g in x.groupby("y")}; J["buildings"] = {int(y): len(s) for y, s in b.items()}; J["again next year %"] = {int(y): round(100 * len(b[y] & b[y + 1]) / len(b[y]), 1) for y in b if y + 1 in b}
    J["still open %"] = {int(y): round(100 * g.open.mean(), 1) for y, g in x.groupby("y")}; z = x[x.y == 2024]; J["June 2024"] = dict(violations=len(z), buildings=z.bin.nunique(), open=int(z[z.open].bin.nunique()), first=int((~z.late).sum()), further=int(z.late.sum()))
    f = x.sort_values("d").groupby("bin").first(); f = f[f.y.between(2016, 2023)]; J["first violation, report handed in %"] = round(100 * f.why.str.contains("EER SUB|EER REC|EER ACC").mean(), 1); J["reasons"] = x.why.str[:24].value_counts().head(25).to_dict(); J["paid note %"] = round(100 * x.why.str.contains("PAID|INV").mean(), 1)
    k = x[x.y >= 2021].groupby("bin").y.nunique(); J["buildings written up in all of 2021 to 2024"] = int((k == 4).sum()); o = x[x.open].groupby("bin").size(); J["buildings with an open one"] = [len(o), int(o.sum())]
    print(json.dumps(J, indent=0)); (OUT / "count.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__": count()
