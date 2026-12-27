"""F373: Connecticut's checkbook: vouchers paid twice, and purchases that stop just under the quote line (research/ctbuy/PLAN.md; Claude, 2026-12-27).
Run: python -m augur.ctbuy get 2022 2023 ... | audit | exam"""
from __future__ import annotations
import io, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA

import numpy as np, pandas as pd, requests

D = DATA / "ctbuy"; R = Path("research/ctbuy"); UA = {"User-Agent": "ResearchClient/1.0"}
COLS = "fiscal_year,department,account,expense_category,vendor_id,vendor_type,payment_id,payment_status,payment_description,payment_date,invoice_id,invoice_line_number,invoice_line_distribution_number,amount,contract_number,purchase_order_number,purchase_order_line_number"


def page(year, per, off, n=50000):
    for k in range(8):
        try:
            r = requests.get("https://data.ct.gov/resource/ajdm-rvz7.csv", params={"$select": ":id," + COLS, "$where": f"fiscal_year={year} and fiscal_year_period={per}", "$order": ":id", "$limit": n, "$offset": off}, headers=UA, timeout=180)
            r.raise_for_status(); return pd.read_csv(io.StringIO(r.text), dtype=str)
        except Exception:
            if k == 7: raise
            time.sleep(5 + 5 * k)


def month(a):
    year, per = a; f = D / f"y{year}_{per:02d}.parquet"
    if f.exists(): return year, per, "have"
    L, off = [], 0
    while True:
        x = page(year, per, off); L.append(x); off += len(x)
        if len(x) < 50000: break
    x = pd.concat(L); assert not x[":id"].duplicated().any(); x["amount"] = x.amount.astype(float); x.to_parquet(f); return year, per, len(x)


def get(years):
    D.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(month, [(y, p) for y in years for p in range(1, 13)]): print(*r, flush=True)


def load(years, cols=None):
    L = [pd.read_parquet(D / f"y{y}_{p:02d}.parquet", columns=cols) for y in years for p in range(1, 13)]; return pd.concat(L, ignore_index=True)


def twice(years):
    """The same voucher line with two or more payment numbers, none canceled, same amount."""
    key = ["invoice_id", "invoice_line_number", "invoice_line_distribution_number"]; O = {}
    for y in years:
        x = load([y]); allc = [c for c in x.columns if c != ":id"]; same = x.duplicated(allc, keep="first"); z = x[~same & x.invoice_id.notna()]
        ok = z[~z.payment_status.fillna("").str.contains("cancel|void|stop", case=False) & ~z.payment_description.fillna("").str.contains("cancel", case=False)]
        g = ok.groupby(key, dropna=False); n = g.payment_id.transform("nunique"); m = ok[n > 1]
        a = m.groupby(key + ["amount"], dropna=False).payment_id.nunique(); a = a[a > 1].reset_index(name="n"); a = a[a.amount.abs() > 0]
        O[y] = dict(rows=len(x), total=round(float(x.amount.sum()), 2), copies=int(same.sum()), copies_usd=round(float(x[same].amount.sum()), 2), no_voucher=int(x.invoice_id.isna().sum()), lines_with_two_payments=int(len(m.drop_duplicates(key))), same_amount=len(a), same_amount_usd=round(float((a.amount * (a.n - 1)).sum()), 2), status=x.payment_status.value_counts(dropna=False).head(8).to_dict(), descr=x.payment_description.value_counts(dropna=False).to_dict())
        print(y, json.dumps(O[y]), flush=True)
    return O


def giro():
    """Every payment by the state's second transfer kind, with the budget line names (all years of the current file)."""
    f = D / "giro.parquet"
    if not f.exists():
        L = []
        while not L or len(L[-1]) == 50000:
            r = requests.get("https://data.ct.gov/resource/ajdm-rvz7.csv", params={"$select": ":id,fiscal_year,payment_id,payment_date,invoice_id,amount", "$where": "payment_method='Giro - EFT'", "$order": ":id", "$limit": 50000, "$offset": 50000 * len(L)}, headers=UA, timeout=180); r.raise_for_status(); L.append(pd.read_csv(io.StringIO(r.text), dtype=str))
        pd.concat(L).to_parquet(f)
    return set(pd.read_parquet(f, columns=["payment_id"]).payment_id)


# the Comptroller's printed budget reports, what was really booked
BOOKS = {2022: "https://osc.ct.gov/reports/annual/2022/Budgetar%202022.pdf", 2023: "https://osc.ct.gov/wp-content/uploads/2024/01/Budgetary_Final_Dec29.pdf", 2024: "https://osc.ct.gov/wp-content/uploads/2025/01/Budgetary-Report-Final.pdf"}


def book(year):
    import subprocess
    f = D / f"book_{year}.txt"
    if not f.exists():
        p = f.with_suffix(".pdf"); r = requests.get(BOOKS[year], headers=UA, timeout=180); r.raise_for_status(); p.write_bytes(r.content); subprocess.run(["pdftotext", "-raw", str(p), str(f)], check=True)
    return f


def audit(years=range(2020, 2027)):
    gi = giro(); O = dict(years={}, matches=[], lines={})
    for y in years:
        x = load([y]); T = doubled(x, gi); O["years"][y] = dict(rows=len(x), shown=round(float(x.amount.sum()), 2), second_rows=len(T), vouchers=int(T.invoice_id.nunique()), usd=round(float(T.amount.sum()), 2), largest_voucher=round(float(T.groupby("invoice_id").amount.sum().max()), 2)); print(y, O["years"][y], flush=True)
    v = O["years"].values(); O["all"] = {k: round(sum(i[k] for i in v), 2) for k in ("rows", "shown", "second_rows", "vouchers", "usd")}; print(O["all"])
    for y in BOOKS:
        a = lines(y, book(y)); t, c = a[a.twin != 0], a[a.twin == 0]; O["lines"][y] = dict(with_doubles=len(t), agree_as_shown=int(t.as_is.sum()), agree_without_doubles=int(t.without.sum()), clean=len(c), clean_agree=int(c.as_is.sum())); print(y, O["lines"][y], flush=True)
        for r in t[t.without].itertuples(): O["matches"].append(dict(year=y, line=r.department, agency=r.program, shown=round(r.all, 2), doubles=round(r.twin, 2), without=round(r.all - r.twin, 2))); print(O["matches"][-1])
    return O


def doubled(x, gi):
    """Rows that list the same voucher line, amount and day a second time as a "Giro - EFT" payment beside the ordinary one."""
    key = ["invoice_id", "invoice_line_number", "invoice_line_distribution_number", "amount", "payment_date"]
    z = x[~x.payment_description.eq("Canceled") & ~x.payment_status.fillna("").str.contains("Stop|Void")].copy(); z["g"] = z.payment_id.isin(gi)
    a = z.groupby(key, dropna=False).g.agg(["sum", "size"]); a = a[(a["sum"] == 1) & (a["size"] == 2)]; return z[z.g].merge(a.reset_index()[key], on=key)


def lines(year, book):
    """Budget lines against the Comptroller's printed budget report: is the checkbook's total in the book as it stands, or only once the second rows are taken out?"""
    import re
    f = D / f"sid_{year}.csv"
    if not f.exists():
        r = requests.get("https://data.ct.gov/resource/ajdm-rvz7.csv", params={"$select": "department,program,fund_code,invoice_id,invoice_line_number,invoice_line_distribution_number,amount,payment_date,payment_id,payment_status,payment_description", "$where": f"fiscal_year={year} and fund_code='11000'", "$limit": 900000}, headers=UA, timeout=300); r.raise_for_status(); f.write_text(r.text, encoding="utf8")
    x = pd.read_csv(f, dtype=str); x["amount"] = x.amount.astype(float); T = doubled(x, giro()); g = ["department", "program"]
    x = x[~x.payment_description.eq("Canceled")]; a = x.groupby(g).amount.sum().rename("all").to_frame(); a["twin"] = T.groupby(g).amount.sum(); a = a.fillna(0).reset_index(); a = a[a["all"] >= 100000]
    N = {int(v.replace(",", "")) for v in re.findall(r"\b\d{1,3}(?:,\d{3})+\b", Path(book).read_text(encoding="utf8", errors="ignore"))}
    hit = lambda v: any(int(round(v)) + k in N for k in (-1, 0, 1)); a["as_is"] = a["all"].map(hit); a["without"] = (a["all"] - a.twin).map(hit); return a


def orders(years):
    """One row per purchase order: first payment day, sum of its payments within 12 months, contract or not, agency."""
    x = load(years, ["purchase_order_number", "amount", "payment_date", "contract_number", "payment_status", "payment_description", "vendor_id", "department", "expense_category"])
    x = x[x.purchase_order_number.notna() & ~x.payment_status.fillna("").str.contains("cancel|void|stop", case=False) & ~x.payment_description.fillna("").str.contains("cancel", case=False)]
    x["d"] = pd.to_datetime(x.payment_date); f = x.groupby("purchase_order_number").d.transform("min"); x = x[x.d < f + pd.Timedelta(days=365)]
    g = x.groupby("purchase_order_number"); P = pd.DataFrame(dict(first=g.d.min(), usd=g.amount.sum().round(2), contract=g.contract_number.apply(lambda s: s.notna().any()), vendor=g.vendor_id.first(), n=g.size())); P["agency"] = P.index.str[:3]
    return P.reset_index()


def pile(u, L, b=.10): return int(((u >= (1 - b) * L) & (u <= L)).sum()), int(((u > L) & (u <= (1 + b) * L)).sum())


FALSE = (15000, 35000, 40000, 60000, 75000, 150000)


def orders_fy(y):
    """Orders first paid October to June of fiscal year y, with what was paid on them until June 30."""
    x = load([y - 1, y], ["purchase_order_number", "amount", "payment_date", "contract_number", "payment_status", "payment_description", "fiscal_year"])
    x = x[x.purchase_order_number.notna() & ~x.payment_status.fillna("").str.contains("cancel|void|stop", case=False) & ~x.payment_description.fillna("").str.contains("cancel", case=False)]
    x["d"] = pd.to_datetime(x.payment_date); f = x.groupby("purchase_order_number").d.transform("min"); x = x[(f >= f"{y - 1}-10-01") & (f <= f"{y}-06-30")]
    x["c"] = x.contract_number.notna(); g = x.groupby("purchase_order_number"); P = pd.DataFrame(dict(usd=g.amount.sum().round(2), contract=g.c.any())); P["agency"] = P.index.str[:3]; P["y"] = y; return P[P.usd > 0].reset_index()


def exam(old=(2023, 2024, 2025), new=2026, n=3000):
    P = pd.concat([orders_fy(y) for y in (*old, new)]); P.to_parquet(D / "orders_exam.parquet"); O = {}
    ag = sorted(P.agency.unique()); W = np.random.default_rng(1).multinomial(len(ag), np.ones(len(ag)) / len(ag), n); W = np.vstack([np.ones(len(ag)), W])
    for nm, q in (("no_contract", P[~P.contract]), ("contract", P[P.contract])):
        def side(L, lo, hi, isnew):
            u = q.usd; m = (u >= lo * L if lo < 1 else u > L) & (u <= hi * L) & (q.y.eq(new) == isnew); return W @ q[m].agency.value_counts().reindex(ag).fillna(0).values
        def change(Ls):
            c = [sum(side(L, a, b, k) for L in Ls) for k in (False, True) for a, b in ((.9, 1), (1, 1.1))]; old_, new_ = c[0] / np.maximum(c[1], .5), c[2] / np.maximum(c[3], .5); return old_, new_, new_ / np.maximum(old_, 1e-9), [int(v[0]) for v in c]
        F = change(FALSE); r = dict(orders={int(y): int(v) for y, v in q.groupby("y").size().items()})
        for L in (5000, 25000, 50000, 100000, 200000):
            a, b, c, k = change([L]); r[L] = dict(old=round(a[0], 2), new=round(b[0], 2), change=round(c[0], 2), range=[round(float(v), 2) for v in np.quantile(c[1:], [.025, .975])], against_false=round(c[0] / F[2][0], 2), against_range=[round(float(v), 2) for v in np.quantile(c[1:] / F[2][1:], [.025, .975])], counts=k)
        r["false"] = dict(old=round(F[0][0], 2), new=round(F[1][0], 2), change=round(F[2][0], 2), range=[round(float(v), 2) for v in np.quantile(F[2][1:], [.025, .975])], counts=F[3]); O[nm] = r
    return O


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "get": get([int(x) for x in a[1:]])
    if a[0] == "twice": (R / "twice.json").write_text(json.dumps(twice([int(x) for x in a[1:]]), indent=1))
    if a[0] == "exam":
        O = exam(); (R / "piles_exam.json").write_text(json.dumps(O, indent=1))
        for k, v in O.items():
            for i, j in v.items(): print(k, i, j)
    if a[0] == "audit": (R / "audit.json").write_text(json.dumps(audit(), indent=1))
