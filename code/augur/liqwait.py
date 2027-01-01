"""F712: waiting time for a New York liquor licence from one look at the waiting list (plan research/liqwait/PLAN.md).  python -m augur.liqwait [seal]"""
import json, sys
import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression

D = "AUGUR_DATA/liqwait/"; A = pd.Timestamp("2027-01-01"); STEP = 30; EDGE = np.r_[np.arange(0, 391, STEP)]
KIND = {"restaurant": ("Restaurant",), "grocery": ("Grocery Store",), "bar or tavern (food and beverage business)": ("Food & Beverage Business",), "liquor store": ("Liquor Store",)}
OFFICE = {1: "New York City office", 2: "Albany office", 3: "Buffalo office"}


def load():
    p = pd.read_parquet(D + "pending.parquet"); p["r"] = pd.to_datetime(p.received_date); m = p.application_id.str.extract(r"-(\d\d)-(\d+)"); p["yy"] = m[0]; p["num"] = pd.to_numeric(m[1]); p["office"] = p.num // 100000
    p["day"] = (p.r.dt.normalize() - pd.Timestamp("2024-01-01")).dt.days; p["age"] = (A - p.r.dt.normalize()).dt.days
    return p[p.office.isin([1, 2, 3])]


def intake(p):
    """numbers handed out per 30-day age step and office, read off the order of the numbers; the count starts again each January"""
    O = {}
    for z, g in p.dropna(subset=["r"]).groupby("office"):
        cum = {}
        for y, h in g.groupby("yy"):
            h = h.sort_values("day"); x = h.groupby("day").num.max().cummax(); cum[y] = (x.index.values.astype(float), x.values.astype(float) % 100000)
        def total(day):                                                  # numbers used from January 1, 2025 to that day
            d25, d26, d27 = 366, 731, 1096; s = 0.
            for y, a, b in (("25", d25, d26), ("26", d26, d27)):
                if y in cum and day > a: s += np.interp(min(day, b), np.r_[a, cum[y][0]], np.r_[0, cum[y][1]])
            return s
        now = (A - pd.Timestamp("2024-01-01")).days; O[z] = np.array([total(now - a) - total(now - b) for a, b in zip(EDGE[:-1], EDGE[1:])])
    return O


def curve(age, office, W, zs):
    """share still waiting at the middle of each age step"""
    n = np.zeros(len(EDGE) - 1); w = np.zeros(len(EDGE) - 1)
    for z in zs: n += np.histogram(age[office == z], EDGE)[0]
    for z in zs: w += W[z]
    # weeks 2 to 8 old: days 14 to 56 = part of steps 0 and 1
    k = ((age >= 14) & (age < 56) & np.isin(office, zs)).sum(); share = sum(W[z][0] * 16 / 30 + W[z][1] * 26 / 30 for z in zs); c = k / share
    raw = n / (c * w); mid = (EDGE[:-1] + EDGE[1:]) / 2; s = IsotonicRegression(increasing=False, y_min=0, y_max=1).fit_transform(mid[1:], raw[1:], sample_weight=w[1:]); return np.r_[0, 35, mid[2:]], np.r_[1, 1, s[1:]], raw, c


def when(x, s, q):
    """age at which the share waiting falls to q; None if it does not within a year"""
    i = np.where(s <= q)[0]
    if not len(i): return None
    i = i[0]; return float(x[i] if s[i - 1] == s[i] else x[i - 1] + (s[i - 1] - q) / (s[i - 1] - s[i]) * (x[i] - x[i - 1]))


def main():
    p = load(); W = intake(p); rng = np.random.default_rng(712); a = pd.read_parquet(D + "active.parquet"); q = pd.read_parquet(D + "inactive.parquet"); O = {"intake per 30 days, newest first": {OFFICE[z]: W[z].round().astype(int).tolist() for z in W}}
    I = pd.concat([a[["licensepermitid", "originalissuedate", "description"]].set_axis(["id", "i", "d"], axis=1), q[["license_permit_id", "original_issue_date", "description"]].set_axis(["id", "i", "d"], axis=1)]); I["i"] = pd.to_datetime(I.i, errors="coerce"); I["yy"] = I.id.str.extract(r"^\w+-(\d\d)-")[0]
    I = I[(I.yy == "26") & (I.i >= "2026-07-01")]
    jobs = [(k, (1, 2, 3)) for k in KIND] + [(k, zs) for k in ("restaurant", "grocery") for zs in ((1,), (2, 3))]
    for k, zs in jobs:
        g = p[p.description.isin(KIND[k]) & p.office.isin(zs) & p.age.notna()]; age, of = g.age.values, g.office.values; x, s, raw, c = curve(age, of, W, zs); B = []
        for _ in range(1000):
            i = rng.integers(0, len(g), len(g)); xx, ss, *_ = curve(age[i], of[i], W, zs); B.append([when(xx, ss, v) or 999 for v in (.75, .5, .25)])
        B = np.quantile(B, [.1, .9], axis=0); r = dict(waiting=len(g), filed_per_30_days=round(c * sum(W[z][:12].mean() for z in zs), 1), raw=raw.round(2).tolist(), still={int(u): round(float(v), 2) for u, v in zip(x, s)})
        for j, (n, v) in enumerate((("quarter_left", .75), ("half_left", .5), ("three_quarters_left", .25))): w = when(x, s, v); r[n] = [None if w is None else round(w), *B[:, j].round().astype(int).tolist()]
        if zs == (1, 2, 3):
            out = I.d.isin(KIND[k]).sum() / 184; r["issued_per_30_days"] = round(out * 30, 1); r["little_mean"] = round(len(g) / out); r["curve_mean_from_filings"] = round(len(g) / (c * sum(W[z][:12].mean() for z in zs) / 30))
        O[k + ("" if zs == (1, 2, 3) else " " + "+".join(OFFICE[z] for z in zs))] = r
    json.dump(O, open("research/liqwait/result.json", "w"), indent=1)
    for k, v in O.items(): print(k, json.dumps(v))


def temp():
    """share of those waiting who hold a temporary permit at the same name and street, by age"""
    p = load(); a = pd.read_parquet(D + "active.parquet"); n = lambda v: v.fillna("").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True); t = a[a.description == "Temporary retail"]; K = set(n(t.legalname) + "|" + n(t.actualaddressofpremises).str[:8])
    p["temp"] = (n(p.legalname) + "|" + n(p.actual_address_of_premises).str[:8]).isin(K); b = pd.cut(p.age, [-1, 14, 29, 44, 59, 89, 119, 179, 364, 3000], labels=["0-14", "15-29", "30-44", "45-59", "60-89", "90-119", "120-179", "180-364", "365+"]); O = {}
    for k, v in KIND.items(): g = p[p.description.isin(v)]; O[k] = {str(x): [int(len(e)), round(float(e.temp.mean()), 2)] for x, e in g.groupby(b[g.index], observed=True)}
    r = p[p.description == "Restaurant"]; nyc = r.premises_county.isin(["New York", "Kings", "Queens", "Bronx", "Richmond"]); m = r.age.between(30, 179)
    for k, e in (("restaurant 30-179 days, New York City", r[m & nyc]), ("restaurant 30-179 days, rest of the state", r[m & ~nyc])): O[k] = [len(e), round(float(e.temp.mean()), 2)]
    O["all waiting"] = [len(p), round(float(p.temp.mean()), 2)]; json.dump(O, open("research/liqwait/temp.json", "w"), indent=1); print(json.dumps(O))


def seal():
    p = load(); W = intake(p); L = []
    for k, v in KIND.items():
        g = p[p.description.isin(v) & p.age.notna()].copy(); x, s, *_ = curve(g.age.values, g.office.values, W, (1, 2, 3)); S = lambda d: np.interp(d, x, s)
        tail = -np.log(max(s[-1], .02) / s[-7]) / (x[-1] - x[-7])                     # past a year: the last six months' speed goes on
        SS = lambda d: np.where(d <= x[-1], S(d), s[-1] * np.exp(-tail * (d - x[-1])))
        for e in ("2027-01-31", "2027-02-28", "2027-03-31", "2027-06-30"): g["p_" + e] = 1 - SS(g.age + (pd.Timestamp(e) - A).days) / SS(g.age)
        L.append(g[["application_id", "description", "age"] + [c for c in g if c.startswith("p_")]])
    Z = pd.concat(L); Z.to_csv("research/liqwait/sealed_20270101.csv", index=False, float_format="%.3f"); print(len(Z)); print(Z.groupby("description")[[c for c in Z if c.startswith("p_")]].agg("sum").round(0).to_string()); print(Z.groupby(pd.cut(Z.age, [-1, 60, 120, 180, 3000]))[["p_2027-01-31", "p_2027-03-31"]].mean().round(2).to_string())


if __name__ == "__main__": dict(seal=seal, temp=temp).get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
