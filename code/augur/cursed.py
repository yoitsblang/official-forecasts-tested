"""F344: is there such a thing as a cursed restaurant location?   python -m augur.cursed build | practice | exam
Source: City of Chicago, business licenses since 2002 (data.cityofchicago.org r5kz-chrr)."""
import json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "cursed"; FOOD, SHOP = 1006, 1010; Y = 365.25
TYPE = "ST|AVE|RD|BLVD|DR|PL|CT|PKWY|PKY|LN|TER|HWY|PLZ|SQ|WAY|EXPY|ROW"


def spot(s):
    """House number and street, without suite or floor."""
    s = s.fillna("").str.upper().str.replace(r"[^A-Z0-9 -]", " ", regex=True).str.replace(r"\s+", " ", regex=True).str.strip(); a = s.str.extract(rf"^(\d+)(?:-\d+)? ([NSEW]) (.+? (?:{TYPE}))\b"); b = s.str.extract(r"^(\d+)(?:-\d+)? ([NSEW]) ([A-Z]+)"); c = a.where(a[0].notna(), b); return (c[0] + " " + c[1] + " " + c[2]).where(c[0].notna(), "")


def lives(code):
    """One row per account and address: first start, last end of the first unbroken run (gaps up to a year)."""
    t = pd.read_csv(D / "lic.csv", usecols=["account_number", "site_number", "doing_business_as_name", "address", "city", "community_area", "license_code", "business_activity", "application_type", "license_start_date", "expiration_date", "license_status", "license_status_change_date", "latitude", "longitude"], low_memory=False); t = t[(t.license_code == code) & (t.city.str.upper().str.strip() == "CHICAGO")]
    for c in ("license_start_date", "expiration_date", "license_status_change_date"): t[c] = pd.to_datetime(t[c], errors="coerce")
    t = t[t.license_start_date.notna() & t.expiration_date.notna()].copy(); t["spot"] = spot(t.address); t = t[t.spot != ""]; stop = t.license_status.isin(["AAC", "REV"]) & t.license_status_change_date.notna(); t["end"] = t.expiration_date.where(~stop, t[["expiration_date", "license_status_change_date"]].min(axis=1)); t = t[t.end > t.license_start_date].sort_values(["account_number", "spot", "license_start_date"]); k = ["account_number", "spot"]
    far = t.groupby(k).end.cummax(); prev = far.groupby([t.account_number, t.spot]).shift(); t["run"] = ((t.license_start_date - prev).dt.days > 365).astype(int); t["run"] = t.groupby(k).run.cumsum()
    g = t.groupby(k + ["run"]).agg(start=("license_start_date", "min"), end=("end", "max"), first=("application_type", "first"), name=("doing_business_as_name", "last"), act=("business_activity", "first"), ca=("community_area", "last"), lat=("latitude", "last"), lon=("longitude", "last"), terms=("license_start_date", "size")).reset_index(); g["life"] = (g.end - g.start).dt.days / Y; return g.sort_values("start").reset_index(drop=True)


def same(a, b):
    f = lambda s: re.sub(r"\b(INC|LLC|CORP|CO|THE|RESTAURANT|GRILL|CAFE|AND|LTD)\b|[^A-Z0-9 ]", "", str(s).upper()).strip(); a, b = f(a), f(b); return bool(a and b and (a == b or (len(a) > 4 and len(b) > 4 and (a in b or b in a)) or SequenceMatcher(None, a, b).ratio() >= .8))


def openings(g, back=10):
    """Every new place with what was known about its address on the opening day."""
    O = []; acc = g.groupby("account_number").start.apply(list).to_dict()
    for s, v in g.groupby("spot"):
        R = v.to_dict("records")
        for i, r in enumerate(R):
            if r["run"] != 0 or r["first"] not in ("ISSUE", "C_LOC"): continue
            d = r["start"]; P = [p for p in R if p["start"] < d and p["account_number"] != r["account_number"]]; live = [p for p in P if p["end"] > d]; over = any((min(a["end"], b["end"], d) - max(a["start"], b["start"])).days > 800 for x, a in enumerate(P) for b in P[x + 1:]) if len(P) > 1 else False
            P = sorted((p for p in P if (d - p["end"]).days < back * Y), key=lambda p: min(p["end"], d)); L = [(min(p["end"], d) - p["start"]).days / Y for p in P]; L = [l if p["first"] in ("ISSUE", "C_LOC") or l >= 3 else np.nan for l, p in zip(L, P)]; streak = 0      # begun before the records: unknown
            for l in reversed(L):
                if not l < 3: break
                streak += 1
            O.append(dict(account_number=r["account_number"], spot=s, start=d, end=r["end"], life=r["life"], ca=r["ca"], lat=r["lat"], lon=r["lon"], act=r["act"], name=r["name"], moved=r["first"] == "C_LOC", before=len(L), last=L[-1] if L else np.nan, last_known=bool(P and P[-1]["first"] in ("ISSUE", "C_LOC")), streak=streak, live=len(live), shared=len(live) >= 2 or over, takeover=bool(P) and same(r["name"], P[-1]["name"]), vacant=max(0, (d - P[-1]["end"]).days) if P else np.nan, others=sum(x < d for x in acc[r["account_number"]])))
    return pd.DataFrame(O).sort_values("start").reset_index(drop=True)


def build():
    for n, c in (("food", FOOD), ("shop", SHOP)): g = lives(c); g.to_parquet(D / f"{n}_lives.parquet"); o = openings(g); o["kind"] = kinds(o) if n == "food" else "shop"; o.to_parquet(D / f"{n}.parquet"); print(n, len(g), len(o), o.shared.mean().round(3), o.takeover.mean().round(3))


r3 = lambda v: round(float(v), 3)
EAT = r"\b(RESTAURANT\w*|REST|GRILLE?|CAFE\w*|COFFEE|PIZZ\w+|TAQUERI?A\w*|TACOS?|BURRITO\w*|KITCHEN|BBQ|BAR|BISTRO|SUSHI|THAI|WOK|CHINA|CHINESE|INDIAN|MEXICAN\w*|CHICKEN|WINGS|BURGERS?|SUBWAY|DINER|PUB|TAVERN|LOUNGE|SANDWICH\w*|SUBS|GYROS?|HOT DOGS?|DUNKIN|MCDONALD\w*|STARBUCKS|EATERY|TRATTORIA|STEAK\w*|NOODLES?|RAMEN|TEA|JUICE|ICE CREAM|FISH|SHRIMP|SEAFOOD|CANTINA|COCINA|POLLO|RISTORANTE|PANCAKE\w*|DELI|BAKERY|PANADERIA|DONUTS?)\b"
STORE = r"\b(MART|MARKET|GROCER\w*|SUPERMARKET\w*|SUPERMERCADO|MINI|STORE|FOODS?|DOLLAR|LIQUORS?|GAS|FUEL|SHELL|BP|CITGO|MOBIL|PHARMACY|WALGREENS?|CVS|CONVENIEN\w*|TOBACCO|DISCOUNT|PANTRY|ELEVEN|PRODUCE|FRUIT\w*|MEATS?|CARNICERIA|BEAUTY|WIRELESS|CELLULAR|FAMILY|CORNER|SHOP|PRODUCTS)\b"


def kinds(o):
    """Eat there or take away, or a shop with food: by the licenses the owner opened with at this address (within 120 days), then by words in the name."""
    t = pd.read_csv(D / "lic.csv", usecols=["account_number", "address", "license_code", "license_start_date", "business_activity"], low_memory=False); t = t[t.license_code.isin([1781, 1474, 1470, 1475, 1472, 1477])].copy(); t["spot"] = spot(t.address); t["d"] = pd.to_datetime(t.license_start_date, errors="coerce"); t["w"] = np.where(t.license_code.isin([1470, 1475]), "eat", np.where(t.license_code.isin([1781, 1474]), "store", "")); t = t[t.w != ""]; m = o.reset_index().merge(t[["account_number", "spot", "d", "w"]], on=["account_number", "spot"]); m = m[(m.d - m.start).dt.days.between(-120, 120)]
    w = m.groupby("index").w.agg(lambda v: "eat" if "eat" in set(v) else "store"); k = pd.Series(index=o.index, data=None, dtype=object); k.loc[w.index] = w; a = o.act.fillna(""); k = k.where(k.notna(), np.where(a.str.contains("Dining|Coffee or Drinks|Prepared Onsite"), "eat", None)); n = o.name.fillna("").str.upper().str.replace("'", ""); e, st = n.str.contains(EAT), n.str.contains(STORE); k = k.where(k.notna(), np.where(e & ~st, "eat", np.where(st & ~e, "store", "unclear"))); return k



def rows(n, a, b, years=3):
    """Openings of the years a to b with the outcome: gone within `years`. Main set: one place at a time, no sale under the same name."""
    o = pd.read_parquet(D / f"{n}.parquet"); o["gone"] = (o.life < years).astype(float); o["yr"] = o.start.dt.year; o["group"] = np.select([o.before == 0, o["last"].isna(), o.streak >= 3, o.streak == 2, o.streak == 1, o["last"] >= 5], ["no place before", "unknown", "three or more short", "two short", "one short", "last one 5 years or more"], "last one 3 to 5 years");  return o[(o.yr >= a) & (o.yr <= b)].reset_index(drop=True)


def near(o, k=12):
    """Expected share gone: the k nearest openings at other addresses, at most a year and a half apart; and the community area in the same years."""
    from scipy.spatial import cKDTree
    m = o.lat.notna(); X = np.c_[o.lat * 111.0, o.lon * 82.5]; t = (o.start - pd.Timestamp("2000-01-01")).dt.days.to_numpy() / 365.25; g = o.gone.to_numpy(); sp = o.spot.to_numpy(); e = np.full(len(o), np.nan); w = np.flatnonzero(m.to_numpy()); T = cKDTree(X[w])
    for i in w:
        _, j = T.query(X[i], k=min(400, len(w))); j = w[j]; j = j[(sp[j] != sp[i]) & (np.abs(t[j] - t[i]) <= 1.5)][:k]
        if len(j) >= 6: e[i] = g[j].mean()
    return e


def share(v): return dict(n=len(v), gone=r3(v.gone.mean()), around=r3(v.around.mean()), against_around=r3(v.gone.sum() / v.around.sum()) if v.around.sum() else None)


def ratio(o, a, b, times=1000):
    """Share gone in group a over group b, with a range by redrawing addresses."""
    z = o[o.group.isin(a + b)].assign(a=lambda d: d.group.isin(a)); s = z.groupby(["spot", "a"]).gone.agg(["sum", "size"]).unstack(fill_value=0).to_numpy(float); rng = np.random.default_rng(1); f = lambda m: (m[1] / m[3]) / (m[0] / m[2]); q = [f(s[rng.integers(0, len(s), len(s))].sum(0)) for _ in range(times)]; return [r3(f(s.sum(0))), r3(np.quantile(q, .025)), r3(np.quantile(q, .975))]


def facts(n, a, b):
    o = rows(n, a, b); o["around"] = near(o); m = o[~o.shared & ~o.takeover & (o.group != "unknown") & o.around.notna()]; S = ["one short", "two short", "three or more short"]; O = dict(openings=len(o), shared=share(o[o.shared]), sold_same_name=share(o[o.takeover & ~o.shared]), main=share(m), curve={str(y): r3((m.life < y).mean()) for y in (1, 2, 3, 5)})
    O["groups"] = {k: share(v) for k, v in m.groupby("group")}; O["short_over_long"] = ratio(m, S, ["last one 5 years or more"]); O["two_or_more_over_long"] = ratio(m, S[1:], ["last one 5 years or more"]); O["short_over_none"] = ratio(m, S, ["no place before"]); O["kind"] = {k: {g: share(w) for g, w in v.groupby("group")} for k, v in m.groupby("kind")}
    s = m[m.group.isin(S)]; O["short_before_by_vacancy"] = {k: share(v) for k, v in s.groupby(pd.cut(s.vacant, [-1, 0, 180, 730, 9999], labels=["none", "under half a year", "half to two years", "longer"]), observed=True)}; one = m.others == 0; O["owner"] = {"first place of the owner": share(m[one]), "second or later": share(m[~one])}; O["owner_after_short"] = {"first place of the owner": share(s[s.others == 0]), "second or later": share(s[s.others > 0])}
    # strict: the one before had really ended, and no overlap
    c = m[(m.live == 0) | (m.before == 0)]; O["strict_nothing_else_alive"] = {k: share(v) for k, v in c.groupby("group")}; return O


def guess(n, a, b, c, d):
    """E: chance to be gone within three years. Learned on openings of a to b, whose three years were over before c; tried on c to d."""
    import lightgbm as lgb
    from sklearn.metrics import roc_auc_score
    p = pd.read_parquet(D / f"{n}.parquet"); p["gone"] = (p.life < 3).astype(float); p["yr"] = p.start.dt.year; p = p[~p.shared & ~p.takeover & ~((p.before > 0) & p["last"].isna())].copy(); p["k"] = p.kind.astype("category").cat.codes; p["month"] = p.start.dt.month; p["mv"] = p.moved.astype(int)
    plain = ["k", "ca", "lat", "lon", "others", "month", "mv"]; hist = plain + ["before", "last", "streak", "vacant", "live"]; t, e = p[(p.yr >= a) & (p.yr <= b)], p[(p.yr >= c) & (p.yr <= d)]; O = dict(learned_on=len(t), tried_on=len(e), gone=r3(e.gone.mean()))
    for name, F in (("without the past of the address", plain), ("with it", hist)): q = np.mean([lgb.LGBMClassifier(n_estimators=250, learning_rate=.03, num_leaves=15, min_child_samples=40, subsample=.8, subsample_freq=1, colsample_bytree=.8, reg_lambda=5, random_state=i, n_jobs=2, verbose=-1).fit(t[F], t.gone).predict_proba(e[F])[:, 1] for i in range(3)], axis=0); o = np.argsort(q); m = len(o) // 10; O[name] = dict(order=r3(roc_auc_score(e.gone, q)), error=r3(((q - e.gone) ** 2).mean()), riskiest_tenth_gone=r3(e.gone.to_numpy()[o[-m:]].mean()), safest_tenth_gone=r3(e.gone.to_numpy()[o[:m]].mean()))
    q = np.full(len(e), t.gone.mean()); O["everyone the same"] = dict(error=r3(((q - e.gone) ** 2).mean())); return O


def practice():
    o = {n: facts(n, 2006, 2013) for n in ("food", "shop")}; o["food"]["guess"] = guess("food", 2004, 2007, 2011, 2013); Path("research/cursed/practice.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def claims(o):
    S = ["one short", "two short", "three or more short"]; L = "last one 5 years or more"; C = {}
    P = [o["2014 to 2016"], o["2021 to 2023"]]; ev = lambda f: all(f(v["food"], v["shop"]) for v in P); tot = lambda G, K: (sum(G[k]["n"] * G[k]["gone"] for k in K if k in G), sum(G[k]["n"] for k in K if k in G), sum(G[k]["n"] * G[k]["around"] for k in K if k in G)); sh = lambda G, K: tot(G, K)[0] / tot(G, K)[1]; ag = lambda G, K: tot(G, K)[0] / tot(G, K)[2]
    C[1] = ev(lambda f, s: .30 <= f["main"]["gone"] <= .50); C[2] = ev(lambda f, s: f["short_over_long"][0] >= 1.3 and f["short_over_long"][1] > 1.1); C[3] = ev(lambda f, s: f["two_or_more_over_long"][0] >= 1.4); C[4] = ev(lambda f, s: f["groups"][L]["gone"] < f["groups"][S[0]]["gone"] < sh(f["groups"], S[1:])); C[5] = ev(lambda f, s: ag(f["groups"], S) >= 1.08 and f["groups"][L]["against_around"] <= .95)
    C[6] = ev(lambda f, s: sh(f["kind"]["eat"], S) / f["kind"]["eat"][L]["gone"] >= 1.25); C[7] = ev(lambda f, s: f["short_before_by_vacancy"]["half to two years"]["against_around"] >= 1.08); C[8] = ev(lambda f, s: f["owner"]["second or later"]["gone"] / f["owner"]["first place of the owner"]["gone"] <= .85); C[9] = ev(lambda f, s: 1.03 <= s["short_over_long"][0] <= 1.40 and s["short_over_long"][0] < f["short_over_long"][0])
    g = lambda f: (f["guess"]["with it"], f["guess"]["without the past of the address"]); C[10] = ev(lambda f, s: g(f)[0]["order"] - g(f)[1]["order"] >= .008 and g(f)[0]["error"] < g(f)[1]["error"]); return {k: bool(v) for k, v in C.items()}


def exam():
    """Once: openings 2014 to 2016 and 2021 to 2023; 2017 to 2020 (pandemic) apart."""
    o = {}
    for k, (a, b), (c, d) in (("2014 to 2016", (2014, 2016), (2005, 2011)), ("2021 to 2023", (2021, 2023), (2010, 2017)), ("2017 to 2020", (2017, 2020), None or (2010, 2013))): o[k] = {n: facts(n, a, b) for n in ("food", "shop")}; o[k]["food"]["guess"] = guess("food", c, d, a, b)
    o["claims"] = claims(o); Path("research/cursed/exam.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def show(o):
    for n, v in o.items():
        print("==", n)
        for k, w in v.items(): print(" ", k, w if not (isinstance(w, dict) and any(isinstance(z, dict) for z in w.values())) else ""); isinstance(w, dict) and [print("     ", i, j) for i, j in w.items() if isinstance(j, dict)]


if __name__ == "__main__":
    if sys.argv[1] == "build": build()
    if sys.argv[1] == "practice": show(practice())
    if sys.argv[1] == "exam":
        o = exam()
        for k, v in o.items(): print("#####", k); show(v) if k != "claims" else print(v)
