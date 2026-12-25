"""Is your house taxed fairly? Connecticut home sales beside the town's assessed value (F326)   python -m augur.cthouse get | practice | exam
Plan: research/cthouse/PLAN.md. Data: data.ct.gov 5mzw-sjtu (Office of Policy and Management). Address, serial number, remarks and map point are never asked for."""
import sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "cthouse"; COLS = "listyear,daterecorded,town,assessedvalue,saleamount,propertytype,residentialtype,nonusecode"


def ask(**q):
    u = "https://data.ct.gov/resource/5mzw-sjtu.csv?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()})
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research"}), timeout=120).read().decode("utf8")
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise err


def get():
    D.mkdir(parents=True, exist_ok=True)
    def one(y):
        f = D / f"{y}.csv"
        if f.exists(): return y, "on file"
        t = ask(select=COLS, where=f"listyear={y}", order="serialnumber,daterecorded,town,:id", limit=200000); f.write_text(t, encoding="utf8", newline=""); return y, t.count("\n") - 1
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, range(2001, 2025)): print(*r, flush=True)


HOMES = {2022: "i7xw-titi", 2023: "ezgm-i4uu", 2024: "pqrn-qghw", 2025: "rny9-6ak2", 2026: "ibe8-9i3q"}
KEEP = "town_id property_city valuation_year appraised_total assessed_total pre_yr_assessed_total state_use state_use_description style_desc grade_desc condition_description neighborhood ayb eyb living_area effective_area stories total_rooms number_of_bedroom number_of_baths number_of_half_baths fin_bsm_area land_acres occupancy sale_price sale_date qualified prior_sale_price prior_sale_date".split()


def homes(y):
    """every property of one yearly file, without owner, address, map place or any number that leads to them"""
    f = D / f"homes_{y}.parquet"
    if f.exists(): return y, "on file"
    import io, json
    u = "" if y == 2023 else "_"; cols = [c.replace("_", u) for c in KEEP]
    def part(o):
        q = "https://data.ct.gov/resource/" + HOMES[y] + ".csv?" + urllib.parse.urlencode({"$select": ",".join(cols), "$order": ":id", "$limit": 100000, "$offset": o})
        for i in range(5):
            try: return urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "research"}), timeout=300).read().decode("utf8")
            except Exception as e: err = e; time.sleep(5 * (i + 1))
        raise err
    with ThreadPoolExecutor(3) as ex: T = list(ex.map(part, range(0, 1500000, 100000)))
    d = pd.concat([pd.read_csv(io.StringIO(t), dtype=str) for t in T if t.count("\n") > 1]); d.columns = KEEP; d.reset_index(drop=True).to_parquet(f); return y, len(d)


def allhomes():
    for y in HOMES: print(*homes(y), flush=True)


def towns():
    """{town number: (name, last revaluation year)}; the schedule names the next one, a town with 2026 or 2027 had its last one five years before"""
    import json
    out = {}
    for x in json.load(open(D / "docs/sched.json")): n = int(x["cycle_1"]); out[int(x["town_code"])] = (x["town"], n)
    return out


def named(d, y):
    """the town of every row. The town number is wrong in the source for ten towns (West Hartford has Hartford's, Manchester has Chester's ...), so the name decides.
    In the 2023 file the name is a postal area and often missing; there the rows stand in blocks, town after town in alphabetical order"""
    T = towns(); names = {n.upper(): c for c, (n, _) in T.items()}; inv = {c: n for n, c in names.items()}; A = sorted(names)
    c = d.property_city.astype(str).str.upper().str.replace(r"\.CSV|REVAL|[\d]|TOWN OF|CITY OF", "", regex=True).str.strip().replace({"BEACONFALLS": "BEACON FALLS"}); by = c.map(names); i = pd.to_numeric(d.town_id, errors="coerce"); i = i.where(i.isin(list(inv)))
    if y != 2023: return by.fillna(i)
    run = (i.fillna(-1) != i.fillna(-1).shift()).cumsum(); G = [(k, x.index, i[x.index[0]], by[x.index]) for k, x in d.groupby(run)]; out = by.copy(); got = {}
    twins = lambda n: [m for m in A if m == n or m.endswith(" " + n) or (n == "CHESTER" and m.endswith("CHESTER"))]
    for k, x, n, b in G:
        if pd.notna(n) and len(twins(inv[n])) == 1: got[k] = inv[n]
        elif len(x) >= 50 and b.notna().any() and pd.notna(n):
            v = [inv[z] for z in b.value_counts().index if inv[z] in twins(inv[n])]
            if v: got[k] = v[0]
        elif pd.isna(n) and b.notna().any(): got[k] = None      # several towns can share such a block: only rows with a name count
    K = [k for k, *_ in G]
    for j, (k, x, n, b) in enumerate(G):
        if k in got or len(x) < 50: continue
        lo = next((got[z] for z in reversed(K[:j]) if got.get(z)), ""); hi = next((got[z] for z in K[j + 1:] if got.get(z)), "~"); C = [m for m in (twins(inv[n]) if pd.notna(n) else A) if lo < m < hi and m not in got.values() and not (by == names[m]).any()] or [m for m in (twins(inv[n]) if pd.notna(n) else []) if lo < m < hi]
        if len(C) == 1: got[k] = C[0]
    for k, x, n, b in G:
        if got.get(k): out[x] = names[got[k]]
    return out


def load(y):
    """homes of one yearly file with clean numbers; no sale is looked at here"""
    d = pd.read_parquet(D / f"homes_{y}.parquet"); num = lambda c: pd.to_numeric(d[c].astype(str).str.replace(r"[$, ]", "", regex=True), errors="coerce")
    code = named(d, y)
    u = (d.state_use_description.fillna("") + " " + d.style_desc.fillna("")).str.upper(); su = d.state_use_description.fillna("").str.upper()
    condo = u.str.contains("CONDO") & ~su.str.contains("COMM|OFF|IND|RETAIL|GARAGE|LAND"); multi = u.str.contains(r"TWO FAM|2 FAM|THREE FAM|3 FAM|FOUR FAM|4 FAM|TWO-FAM|THREE-FAM|FOUR-FAM|2-FAM|3-FAM|4-FAM|2-4|DUPLEX|TRIPLEX") & ~su.str.contains("COMM"); single = su.str.contains(r"SINGLE|SING|ONE FAM|1 FAM|RESIDENTIAL|RES DWELL|DWELLING|SFR|RES |RES\.|^RES$") & ~su.str.contains("COMM|LAND|VAC|IND|APART|OUTB|IMPR|EXEMPT")
    o = pd.DataFrame(dict(code=code, type=np.select([condo, multi, single], ["condo", "multi", "single"], ""), v=num("appraised_total"), a=num("assessed_total"), area=num("living_area"), eff=num("effective_area"), ayb=num("ayb"), eyb=num("eyb"), rooms=num("total_rooms"), beds=num("number_of_bedroom"), baths=num("number_of_baths"), half=num("number_of_half_baths"), acres=num("land_acres"), hood=d.neighborhood.astype(str).str.strip().str.upper(), cond=d.condition_description.astype(str).str.strip().str.upper(), grade=d.grade_desc.astype(str).str.strip().str.upper(), style=d.style_desc.astype(str).str.strip().str.upper(), q=d.qualified.astype(str).str.strip().str.upper(), price=num("sale_price"), date=pd.to_datetime(d.sale_date.astype(str).str.extract(r"^([\d/\-]+)")[0], errors="coerce", format="mixed"), pprice=num("prior_sale_price"), pdate=pd.to_datetime(d.prior_sale_date.astype(str).str.extract(r"^([\d/\-]+)")[0], errors="coerce", format="mixed")))
    o["v"] = o.v.where(o.v > 0, o.a / .7); o = o[(o.type != "") & o.code.between(1, 169) & (o.v >= 10000) & o.area.between(300, 12000)].copy(); o["code"] = o.code.astype(int); return o.reset_index(drop=True)


KEY = ["code", "type", "area", "ayb", "acres", "rooms"]; CACHE = {}


def year(y):
    if y not in CACHE: CACHE[y] = load(y)
    return CACHE[y]


def alike(i, X, y):
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.model_selection import KFold, cross_val_predict
    from threadpoolctl import threadpool_limits
    with threadpool_limits(1): return i, cross_val_predict(HistGradientBoostingRegressor(max_iter=150, learning_rate=.1, min_samples_leaf=15, random_state=0), X, y, cv=KFold(4, shuffle=True, random_state=0))


def cohort(Y):
    """homes of the towns revalued as of October 1 of Y, sold in the twelve months after, with what the owner could know before"""
    from joblib import Parallel, delayed
    T = towns(); C = [c for c, (_, n) in T.items() if n == (Y + 5 if Y == 2022 else Y)]; old, new = year(Y), year(Y + 1); m0, m1 = old.groupby("code").v.median(), new.groupby("code").v.median(); C = [c for c in C if c in m0 and c in m1 and m1[c] / m0[c] > 1.08]
    new = new[new.code.isin(C)].copy().reset_index(drop=True); old = old[old.code.isin(C)]
    u = old[~old.duplicated(KEY, keep=False) & old[KEY].notna().all(axis=1)]; u = u.set_index(KEY)[["v", "price", "date", "cond", "q"]].rename(columns=dict(v="v0", price="p0", date="d0", cond="c0", q="q0"))
    def enrich(h):
        h = h.join(u, on=KEY); twin = h.duplicated(KEY, keep=False); h.loc[twin, ["v0", "p0", "d0", "c0", "q0"]] = np.nan; h["lv"] = np.log(h.v); h["level"] = h.lv - h.code.map(np.log(m1)); j = np.log(h.v / h.v0); h["jump"] = (j - h.code.map(jm)).clip(-1.5, 1.5) if jm is not None else j; return h
    jm = None; new = enrich(new); jm = new.groupby("code").jump.median(); new["jump"] = (new.jump - new.code.map(jm)).clip(-1.5, 1.5)
    # what the town's other homes like this one are valued at: every home is predicted by a model that did not see it
    def X(h, full):
        o = pd.DataFrame(dict(area=np.log(h.area), ayb=h.ayb.where(h.ayb > 1600), type=h.type.map({"single": 0, "condo": 1, "multi": 2})))
        if full:
            o["acres"] = h.acres; o["eyb"] = h.eyb.where(h.eyb > 1600); o["baths"] = h.baths; o["half"] = h.half; o["beds"] = h.beds; o["rooms"] = h.rooms
            for c in ("hood", "cond", "grade", "style"): o[c] = h[c].map(h.groupby(c).size().rank(method="first", ascending=False)).clip(upper=200)
        return o
    for full in (0, 1):
        new[f"like{full}"] = np.nan
        J = [(h.index, X(h, full), h.lv.clip(*h.lv.quantile([.002, .998]))) for _, h in new.groupby("code") if len(h) >= 200]
        for i, q in Parallel(n_jobs=8)(delayed(alike)(*x) for x in J): new.loc[i, f"like{full}"] = new.lv[i] - q
    a = new[(new.date >= f"{Y}-10-01") & (new.date < f"{Y + 1}-04-01")]; parts = [a]
    if Y + 2 in HOMES:
        l = year(Y + 2); l = l[l.code.isin(C) & (l.date >= f"{Y + 1}-04-01") & (l.date < f"{Y + 1}-10-01")]; k = new[~new.duplicated(KEY, keep=False) & new[KEY].notna().all(axis=1)].set_index(KEY)[["v", "lv", "v0", "p0", "d0", "c0", "q0", "level", "jump", "like0", "like1"]]; l = l.drop(columns="v").join(k, on=KEY); parts.append(l[l.v.notna() & ~l.duplicated(KEY, keep=False)])
    s = pd.concat(parts).reset_index(drop=True); s["Y"] = Y; s["month"] = (s.date - pd.Timestamp(f"{Y}-10-01")).dt.days / 30.4; s = s[s.price >= 40000].copy(); new["Y"] = Y; return s, new.drop(columns=["price", "date", "pprice", "pdate"])


def build(half):
    r = [cohort(Y) for Y in ((2022, 2023) if half == "practice" else (2024, 2025))]; s, a = pd.concat([x[0] for x in r]).reset_index(drop=True), pd.concat([x[1] for x in r]).reset_index(drop=True)
    s.to_parquet(D / f"sold_{half}.parquet"); a.to_parquet(D / f"all_{half}.parquet"); print(half, "towns", a.groupby("Y").code.nunique().to_dict(), "homes", a.groupby("Y").size().to_dict(), "sold", s.groupby("Y").size().to_dict(), "qualified", (s.q == "Q").groupby(s.Y).sum().to_dict(), "old value found", round(s.v0.notna().mean(), 2), flush=True)


def index():
    """Connecticut house prices (FHFA all-transactions index), log, at any day"""
    i = pd.read_csv(D / "docs/CTSTHPI.csv"); i.columns = ["d", "x"]; d = pd.to_datetime(i.d).astype("datetime64[ns]").astype("int64") + 45 * 86400 * 10**9; return lambda t: np.interp(pd.Series(t).astype("datetime64[ns]").astype("int64"), d, np.log(i.x))


def ready(s, slope=None, qualified=True):
    """outcomes and clues. slope: common monthly change of value over price, from the same sales, one per year of revaluation"""
    s = s[(s.q == "Q") | (not qualified)].copy(); s["r"] = np.log(s.v / s.price); s = s[s.r.abs() < np.log(3)].copy()
    b = {Y: np.polyfit(g.month - g.month.mean(), g.r - g.groupby("code").r.transform("median"), 1)[0] for Y, g in s.groupby("Y")}; s["o"] = s.r - s.Y.map(b) * s.month; s["n"] = s.o - s.groupby("code").o.transform("median"); s["high"] = (s.o >= np.log(1.1)) * 1; s["highn"] = (s.n >= np.log(1.1)) * 1
    t0 = pd.to_datetime(s.Y.astype(str) + "-10-01").astype("datetime64[ns]"); d0 = pd.to_datetime(s.d0).astype("datetime64[ns]"); d0 = d0.where((d0 < t0) & (d0 >= "1950-01-01")); s["yrs"] = (t0 - d0).dt.days / 365.25; HP = index(); ok = (s.p0 >= 40000) & (s.yrs <= 25); s["paid"] = np.nan
    s.loc[ok, "paid"] = s.lv[ok] - (np.log(s.p0[ok]) + HP(t0[ok]) - HP(d0[ok])); s["age"] = (s.Y - s.ayb).clip(0, 250); return s, b


def bymonth(s):
    """outcome with prices followed month by month inside each town (they stand still until February, then jump), not with the straight line of the claims. Added after the second count"""
    s = s.copy(); m = s.month.astype(int).clip(0, 11); s["line"] = s.o; s["curve"] = 0.
    for Y, g in s.groupby("Y"):
        k = (g.r - g.groupby("code").r.transform("median")).abs() < .5; mm = m[g.index]; e = pd.Series(0., index=range(12))
        for _ in range(30): t = (g.r - mm.map(e))[k].groupby(g.code[k]).mean(); e = (g.r - g.code.map(t))[k].groupby(mm[k]).mean().reindex(range(12)).ffill(); e -= e[0]
        s.loc[g.index, "curve"] = mm.map(e)
    s["o"] = s.r - s.curve; s["high"] = (s.o >= np.log(1.1)) * 1; return s


OWN = "level la age90 age0 condo multi held heldm pmid phigh plow pm".split()


def clues(s):
    """what an owner can type in"""
    o = pd.DataFrame(index=s.index); o["level"] = s.level.fillna(0).clip(-1.5, 1.5); o["la"] = np.log(s.area) - 7.4; a = s.age.fillna(60); o["age90"] = (a > 90) * 1.; o["age0"] = (a < 10) * 1.; o["condo"] = (s.type == "condo") * 1.; o["multi"] = (s.type == "multi") * 1.
    o["held"] = (s.yrs > 12) * 1.; o["heldm"] = s.yrs.isna() * 1.; p = s.paid; o["plow"] = (p <= np.log(.95)) * 1.; o["pmid"] = ((p > np.log(.95)) & (p <= np.log(1.1))) * 1.; o["phigh"] = (p > np.log(1.1)) * 1.; o["pm"] = p.isna() * 1.; return o[OWN]


def fifths(v, y): r = v.rank(pct=True); return [round(float(y[(r > i / 5) & (r <= (i + 1) / 5)].mean()), 3) for i in range(5)]


def report(s, m, n=500, seed=0):
    """every number of the claims; m: the frozen owner forecast; ranges by drawing whole towns"""
    rng = np.random.default_rng(seed); p = m.predict_proba(clues(s).values)[:, 1]; y = s.high.values; s = s.assign(p=p, e=(p - y) ** 2, e0=(y.mean() - y) ** 2); G = [g for _, g in s.groupby("code")]
    def one(s):
        a = s[s.yrs <= 15]; j = s.jump.rank(pct=True); k = s.p.rank(pct=True); L = lambda v: np.log(v) - np.log(s.groupby("code")[v.name].transform("median")); t = lambda b: float(b.mean()) if len(b) else np.nan
        A, B, C = fifths(L(s.v), s.highn), fifths(L(s.price), s.highn), fifths(L(s.v) + L(s.price), s.highn)
        return dict(share=t(s.high), share20=t(s.o >= np.log(1.2)), share_neighbors=t(s.highn), gain=1 - s.e.sum() / s.e0.sum(), top_tenth=t(s.high[k > .9]), low_tenth=t(s.high[k <= .1]), paid_low=t(a.high[a.paid <= np.log(.95)]), paid_high=t(a.high[a.paid > np.log(1.1)]), held_over_12=t(s.high[s.yrs > 12]), held_3_12=t(s.high[s.yrs.between(3, 12)]), jump_top=t(s.high[j > .8]), jump_rest=t(s.high[j <= .8]), old_90=t(s.high[s.age > 90]), newer=t(s.high[s.age <= 90]), by_value_low=A[0], by_value_high=A[4], by_price_low=B[0], by_price_high=B[4], by_middle_low=C[0], by_middle_high=C[4], ratio_value=A[4] / A[0], ratio_price=B[0] / B[4], ratio_middle=C[0] / C[4])
    b = one(s); W = pd.DataFrame([one(pd.concat([G[i] for i in rng.integers(len(G), size=len(G))])) for _ in range(n)] or [b]); return {k: [round(float(v), 4), round(float(W[k].quantile(.025)), 4), round(float(W[k].quantile(.975)), 4)] for k, v in b.items()} | dict(n=len(s), towns=len(G), n_paid_low=int(((s.yrs <= 15) & (s.paid <= np.log(.95))).sum()), n_paid_high=int(((s.yrs <= 15) & (s.paid > np.log(1.1))).sum()), n_jump=int(s.jump.notna().sum()))


def owner(half="practice"):
    from sklearn.linear_model import LogisticRegression
    s, _ = ready(pd.read_parquet(D / f"sold_{half}.parquet")); return LogisticRegression(C=.3, max_iter=2000).fit(clues(s).values, s.high)


def show(half):
    import json
    m = owner(); s, b = ready(pd.read_parquet(D / f"sold_{half}.parquet")); R = dict(half=half, monthly={int(k): round(float(v), 4) for k, v in b.items()}, model=dict(zip(OWN, m.coef_[0].round(3).tolist())) | dict(start=round(float(m.intercept_[0]), 3)), all=report(s, m)); R["each year"] = {int(Y): {k: v for k, v in report(g, m, 0).items() if k in ("share", "gain", "top_tenth", "low_tenth", "paid_low", "paid_high", "n", "towns", "ratio_value", "ratio_price", "ratio_middle")} for Y, g in s.groupby("Y")}
    f = s[s.month >= 4]; R["sold from February on"] = {k: report(f, m, 0)[k] for k in ("share", "gain", "top_tenth", "low_tenth", "n")}; u, _ = ready(pd.read_parquet(D / f"sold_{half}.parquet"), qualified=False); R["all sales, qualified or not"] = {k: report(u, m, 0)[k] for k in ("share", "gain", "top_tenth", "low_tenth", "paid_low", "paid_high", "n")}
    (Path(__file__).resolve().parents[1] / f"research/cthouse/{half}.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps(R["all"])); print(json.dumps({k: v for k, v in R.items() if k != "all"}))


if __name__ == "__main__" and sys.argv[1] == "show": show(sys.argv[2]); sys.exit()
if __name__ == "__main__": (build(sys.argv[2]) if sys.argv[1] == "build" else None) or sys.argv[1] == "build" or globals()[sys.argv[1]]()
