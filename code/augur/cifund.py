"""F483: Connecticut's Community Investment Fund, its own report against itself and the checkbook. Rules: research/cifund/PLAN.md.
python -m augur.cifund count"""
import json, re, sys, urllib.parse, urllib.request
import pandas as pd
D = "AUGUR_DATA/cif/"

def read(f="ar26"):
    """One row per project; fields end at 'Grant Balance'."""
    t = open(D + f + ".txt", encoding="utf8", errors="replace").read().replace("\f", "\n"); t = t[[m.start() for m in re.finditer("PROJECT DETAIL", t)][-1]:]; t = re.sub(r"\n\s{20,}\d{1,3}\s*\n", "\n", t); out = []
    m = lambda k, b: (lambda x: float(re.sub(r"[^\d.-]", "", x[1]) or 0) if x else None)(re.search(k + r":?\s*\(?\$*\s*([\d,.\-]+)", b)); rnd = 1; start = 0
    for e in re.finditer(r"Grant\s+Balance:?\s*\(?\$?\s*-?\$?[\d,.]*|De-?allocated[^\n]*\n+\s*Project Phase[^\n]*\n+\s*Grant Award:?[^\n]*(?!\n+\s*Expenditures)", t, re.I):
        b = t[start:e.end()]; start = e.end(); r = re.findall(r"Round (\d+)\b", b.split("Contracting Status")[0][:700]); h = re.findall(r"ROUND (\d+)", b); rnd = int(h[-1]) if h else rnd
        aw = re.search(r"(?:^|\n)\s*Round \d+[ ]*(\S[^\n]*)?\n", b); inline = (aw[1] or "").strip() if aw and aw[1] else None; f = lambda k: (lambda x: x[1].strip() if x else "")(re.search(k + r":[ \t]*([^\n]*)", b))
        a, p = f("Awardee"), f("Project Name")
        if inline: a, p = inline, a or p
        out.append(dict(round=rnd, r=int(r[0]) if r else None, awardee=a, project=p, contract=f("Contracting Status"), phase=f("Project Phase"), award=m("Grant Award", b), spent=m("Expenditures", b), pct=m("% Expended", b), balance=m(r"Grant\s+Balance", b), text=re.sub(r"\s+", " ", b)))
    return pd.DataFrame(out)

def pay():
    q = {"$limit": 50000, "$where": "department='Community Investment Fund'"}; r = urllib.request.urlopen(urllib.request.Request("https://data.ct.gov/resource/ajdm-rvz7.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"}), timeout=170); p = pd.read_csv(r, low_memory=False); p.to_csv(D + "pay.csv", index=False); return p

def count():
    d = read(); d.to_pickle(D + "ar26.pkl"); print(len(d)); print(d.groupby("round").agg(n=("award", "size"), award=("award", "sum"), spent=("spent", "sum"), bal=("balance", "sum")).to_string()); print(d[["award", "spent", "pct", "balance"]].isna().sum().to_dict()); print(d.phase.value_counts().to_string()); print(d.contract.value_counts().to_string())
    p = pay(); p = p[~p.payment_status.astype(str).str.startswith("Void")]; print("checkbook all", p.amount.sum(), "to Sept 1", p[p.payment_date.str[:10] <= "2026-09-01"].amount.sum())

if __name__ == "__main__": count()
