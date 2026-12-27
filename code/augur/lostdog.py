"""F357: how many days does an owner have to fetch a lost dog from the shelter? Open records of several shelters (research/lostdog/PLAN.md).
python -m augur.lostdog get practice|exam ; kinds ; practice"""
import io, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D, R = DATA / "lostdog", Path("research/lostdog"); UA = "ResearchClient/1.0"
#        host, table, arrival, exit, dog filter, kept columns
SRC = dict(
    Sonoma=("data.sonomacounty.ca.gov", "924a-vesw", "intake_date", "outcome_date", "upper(type)='DOG'", "impound_number id, intake_type, outcome_type, outcome_subtype, intake_condition"),
    Norfolk=("data.norfolk.gov", "vfm4-5wv6", "intake_date", "outcome_date", "upper(animal_type)='DOG'", "animal_id id, intake_type, outcome_type, outcome_subtype"),
    Montgomery=("data.montgomerycountymd.gov", "e2zi-m2b7", "in_date", "out_date", "upper(animal_type)='DOG'", "animal_id id, in_type intake_type, out_type outcome_type, out_subtype outcome_subtype"),
    Riverside=("data.countyofriverside.us", "9k7b-e6f8", "impound_date", "disposition_date", "upper(animaltype)='DOG'", "impound_no id, typeofimpound intake_type, dispositiontype outcome_type"),
    Dallas=("www.dallasopendata.com", "txcn-ne83", "intake_date", "outcome_date", "upper(animal_type)='DOG' and intake_date>='2015-01-01'", "impound_number id, intake_type, outcome_type, outcome_subtype, due_out, chip_status, tag_type, intake_condition"),
    AustinIn=("datahub.austintexas.gov", "wter-evkm", "datetime", None, "upper(animal_type)='DOG'", "animal_id id, intake_type, intake_condition"),
    AustinOut=("datahub.austintexas.gov", "9t4d-g238", "datetime", None, "upper(animal_type)='DOG'", "animal_id id, outcome_type, outcome_subtype"))


def page(host, table, q):
    r = urllib.request.Request(f"https://{host}/resource/{table}.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": UA})
    for k in range(4):
        try: return pd.read_csv(io.BytesIO(urllib.request.urlopen(r, timeout=300).read()), dtype=str)
        except Exception as e:
            if k == 3: raise
            time.sleep(10 * (k + 1))


SJ = dict(practice=("01a2587e-5d08-705e-a3d7-3d684cbcb580", "01a2587e-5d11-7057-838a-79b04a5e93db", "01a2587e-5d1a-735d-8183-2a87281c6347"), exam=("01a2587e-5cf6-7408-88b8-19f6102f6382", "01a2587e-5cfb-763d-bb1a-1c36d22b88ab", "01a2587e-5d00-752e-8eb2-5db60bb59807"))
KEEP = ["day_in", "day_out", "id", "intake_type", "outcome_type", "outcome_subtype"]


def raw(u, q=None):
    r = urllib.request.Request(u + ("?" + urllib.parse.urlencode(q) if q else ""), headers={"User-Agent": UA}); return urllib.request.urlopen(r, timeout=300).read()


def more(which):
    """Three shelters outside Socrata: San Jose (one file per fiscal year), Long Beach, Louisville. Arrival days cut to the same years."""
    lo, hi = ("0", "2025-01-01") if which == "practice" else ("2025-01-01", "2026-12-01")
    def sj():
        x = pd.concat([pd.read_csv(io.BytesIO(raw(f"https://data.sanjoseca.gov/api/public/catalog/resources/{i}/download", dict(format="csv"))), dtype=str) for i in SJ[which]])
        return x[x.AnimalType == "DOG"].rename(columns=dict(IntakeDate="day_in", OutcomeDate="day_out", AnimalID="id", IntakeType="intake_type", OutcomeType="outcome_type", OutcomeSubtype="outcome_subtype"))
    def lb():
        w = "animal_type='DOG' and intake_date" + ("<date'2025-01-01'" if which == "practice" else ">=date'2025-01-01'")
        x = pd.read_csv(io.BytesIO(raw("https://longbeach.opendatasoft.com/api/explore/v2.1/catalog/datasets/animal-shelter-intakes-and-outcomes/exports/csv", dict(where=w, select="animal_id,intake_date,intake_type,intake_subtype,outcome_date,outcome_type,outcome_subtype"))), sep=";", dtype=str, encoding="utf-8-sig")
        return x.rename(columns=dict(intake_date="day_in", outcome_date="day_out", animal_id="id"))
    def lv():
        L, o = [], 0
        while True:
            j = json.loads(raw("https://services1.arcgis.com/79kfd2K6fskCAkyg/arcgis/rest/services/Animal_IO_Data/FeatureServer/0/query", dict(where=f"animaltype='DOG' AND indate>='{lo}' AND indate<'{hi}'", outFields="animalid,intype,indate,outtype,outsubtype,outdate", orderByFields="ObjectId", resultOffset=o, resultRecordCount=1000, f="json")))["features"]; L += [z["attributes"] for z in j]; o += 1000
            if len(j) < 1000: break
        return pd.DataFrame(L).rename(columns=dict(indate="day_in", outdate="day_out", animalid="id", intype="intake_type", outtype="outcome_type", outsubtype="outcome_subtype"))
    for n, g in (("SanJose", sj), ("LongBeach", lb), ("Louisville", lv)):
        f = D / f"{n}_{which}.parquet"
        if f.exists(): continue
        x = g()[KEEP]; x = x[(x.day_in >= lo) & (x.day_in < hi)].reset_index(drop=True); x.to_parquet(f); print(n, len(x), x.day_in.min(), x.day_in.max(), flush=True)


def get(which):
    if which != "practice": assert "## Claims for the exam" in (R / "PLAN.md").read_text(encoding="utf8"), "claims first"
    for n, (h, t, a, b, dog, cols) in SRC.items():
        if which == "exam" and n == "Dallas": t = "uyte-zi7f"   # the long table ends in October 2025
        f = D / f"{n}_{which}.parquet"
        if f.exists(): continue
        s = ", ".join(" as ".join(c.split()) for c in cols.split(", ")); lim = f"{a} < '2025-01-01'" if which == "practice" else f"{a} >= '2025-01-01' and {a} < '2026-12-01'"
        L, o = [], 0
        while True:
            x = page(h, t, {"$select": f"{a} as day_in" + (f", {b} as day_out" if b else "") + ", " + s, "$where": f"{dog} and {lim}", "$order": ":id", "$limit": 50000, "$offset": o}); L.append(x); o += 50000
            if len(x) < 50000: break
        x = pd.concat(L, ignore_index=True); x.to_parquet(f); print(n, len(x), x.day_in.min(), x.day_in.max(), flush=True)
    more(which)


OWNER = ("RETURN TO OWNER", "RETURNED TO OWNER", "RETURN TO OWNER/GUARDIAN", "RTO", "RTOS"); DROP = ("-", "MISSING", "DEAD ON ARRIVAL", "DOA", "LOST EXP", "FOUND EXP", "FOUND REPORT", "CLOSED", "OTHER", "TREATMENT", "CLINIC OUT", "DISPOSAL", "DISPOSAL OF DECEASED PET")
PLACES = ["Austin", "Dallas", "Montgomery", "Norfolk", "Riverside", "Sonoma", "SanJose", "LongBeach", "Louisville"]


def load(n, which, kind="STRAY"):
    """One row per dog that came in as a stray: day it left counted from arrival, and whether to its owner."""
    if n == "Austin":
        a, b = (pd.read_parquet(D / f"{x}_{which}.parquet") for x in ("AustinIn", "AustinOut"))
        for x in (a, b): x["t"] = pd.to_datetime(x.day_in.str[:19], errors="coerce")
        a, b = a.dropna(subset=["t"]).sort_values("t"), b.dropna(subset=["t"]).sort_values("t").rename(columns={"t": "out"}); b["leave"] = b.out; a["id"], b["id"] = a.id.astype(str), b.id.astype(str)
        d = pd.merge_asof(a, b[["id", "out", "leave", "outcome_type"]], left_on="t", right_on="out", by="id", direction="forward"); d["out"] = d.leave
    else:
        d = pd.read_parquet(D / f"{n}_{which}.parquet"); fix = lambda x: pd.to_datetime(x.str.replace(r"^00", "20", regex=True).str[:10], errors="coerce"); d["t"], d["out"] = fix(d.day_in), fix(d.day_out)
        d = d.drop_duplicates(["id", "day_in"])
    d = d[d.intake_type.str.upper().fillna("") == kind]; k = d.outcome_type.str.upper().fillna("-"); d = d.assign(owner=k.isin(OWNER), dead=k.str.startswith(("EUTH", "DIED", "UNASSISTED")), day=(d.out.dt.normalize() - d.t.dt.normalize()).dt.days)[~k.isin(DROP)]
    d = d[d.day.between(0, 365)]; d["m"] = d.t.dt.strftime("%Y-%m"); return d.reset_index(drop=True)


def curve(d, K=15):
    """For every day k: dogs still there at its start, share gone to others so far, chance of an exit to others that day, chance to go home still, share of reunions done."""
    n = len(d); r = []
    for k in range(K): s = d[d.day >= k]; r.append(dict(k=k, there=len(s) / n, gone_before=float(((~d.owner) & (d.day < k)).mean()), other_today=float(((~s.owner) & (s.day == k)).mean()), home_today=float((s.owner & (s.day == k)).mean()), still_home=float(s.owner.mean()), reunions_done=float((d.owner & (d.day <= k)).sum() / max(1, d.owner.sum()))))
    return pd.DataFrame(r)


def holdday(c): x = c.other_today.values; j = np.diff(x)[:14]; return int(np.argmax(j)) + 1, float(j.max())


def dallas(which="practice"):
    d = load("Dallas", which); d["due"] = (pd.to_datetime(d.due_out.str[:10], errors="coerce") - d.t.dt.normalize()).dt.days; d["chip"] = d.chip_status.str.upper().map({"SCAN NO CHIP": 0, "SCAN CHIP": 1}); return d.dropna(subset=["chip"])


def net(d, K=15):
    """Chance that the dog has already gone to somebody else (or died) if its owner first comes on day k. Dogs fetched earlier leave the count on the day they are fetched."""
    s, o = 1.0, []
    for k in range(K): o.append(1 - s); a = d[d.day >= k]; h = int((a.owner & (a.day == k)).sum()); s *= 1 - int(((~a.owner) & (a.day == k)).sum()) / max(1, len(a) - h)
    return np.array(o)


def boot(d, f, B=400, seed=1): r = np.random.default_rng(seed); G = [g for _, g in d.groupby("m")]; return np.percentile([f(pd.concat([G[i] for i in r.integers(0, len(G), len(G))])) for _ in range(B)], [2.5, 97.5], axis=0)


def exam():
    out = {}; new = [n for n in PLACES if n != "Riverside"]
    for n in new:
        p = load(n, "practice"); p = p[p.t >= "2023-01-01"]; d = load(n, "exam")
        if n == "Austin": d = d[d.t < "2025-04-01"]
        c = curve(d); f, g, q = net(d), net(p), boot(d, net); out[n] = dict(n=len(d), first=str(d.t.min())[:10], last=str(d.t.max())[:10], home=float(d.owner.mean()), hold=holdday(c), gone={k: (float(f[k]), float(q[0][k]), float(q[1][k]), float(g[k])) for k in (1, 2, 3, 4, 5, 7, 10)}, done3=float(c.reunions_done[3]), done5=float(c.reunions_done[5])); print(n, out[n], flush=True)
    d = dallas("exam"); out["Dallas_chip"] = {str(c): (len(g), holdday(curve(g))) for c, g in d.groupby("chip")}; out["Dallas_due"] = {int(h): (len(g), holdday(curve(g))) for h, g in d.groupby("due") if len(g) >= 500 and h > 0}; print(out["Dallas_chip"], out["Dallas_due"])
    al = {n: pd.concat([load(n, "practice"), load(n, "exam")], ignore_index=True) for n in ("Montgomery", "Long Beach".replace(" ", ""), "Louisville", "SanJose", "Sonoma")}; A, B, C = "2024-07-01", "2025-06-30", "2026-07-01"
    m = al["Montgomery"]; x, y = m[(m.t >= A) & (m.t < B)], m[(m.t >= B) & (m.t < C)]; out["M_hold"] = dict(before=(len(x), holdday(curve(x))), after=(len(y), holdday(curve(y))), gone_before=net(x).round(3).tolist(), gone_after=net(y).round(3).tolist(), other_before=curve(x).other_today.round(3).tolist(), other_after=curve(y).other_today.round(3).tolist())
    def oc(g): g = g[g.day >= 1]; return np.array([g.owner.mean(), (g.owner & (g.day >= 4)).mean(), g.dead.mean(), g.day.clip(upper=60).mean(), net(g)[6]])
    r = np.random.default_rng(1); dr = lambda g: (lambda G: pd.concat([G[i] for i in r.integers(0, len(G), len(G))]))([z for _, z in g.groupby("m")]); K = ["home", "home4", "dead", "days", "gone6"]
    dif = lambda S: [oc(b) - oc(a) for a, b in S]; S = [(g[(g.t >= A) & (g.t < B)], g[(g.t >= B) & (g.t < C)]) for g in al.values()]; e = dif(S); W = [dif([(dr(a), dr(b)) for a, b in S]) for _ in range(400)]
    own, net4 = np.array([w[0] for w in W]), np.array([w[0] - np.mean(w[1:], axis=0) for w in W]); out["M_cut"] = dict(before=dict(zip(K, oc(x).round(4).tolist())), after=dict(zip(K, oc(y).round(4).tolist())), own={k: (float(e[0][i]), *np.percentile(own[:, i], [2.5, 97.5]).tolist()) for i, k in enumerate(K)}, against_four={k: (float(e[0][i] - np.mean([z[i] for z in e[1:]])), *np.percentile(net4[:, i], [2.5, 97.5]).tolist()) for i, k in enumerate(K)})
    print(json.dumps(out["M_hold"])); print(json.dumps(out["M_cut"], indent=1)); (R / "exam.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf8")


def outcomes(g): g = g[g.day >= 1]; return dict(home=g.owner.mean(), home6=(g.owner & (g.day >= 6)).mean(), dead=g.dead.mean(), live=(~g.owner & ~g.dead).mean(), days=g.day.clip(upper=60).mean())


def did(d, a0, a1, b0, b1, B=1000, seed=1):
    """Change of the treated minus change of the others, whole arrival months drawn again."""
    def one(x, y): o = {(s, c): outcomes(z[z.chip == c]) for s, z in (("a", x), ("b", y)) for c in (0, 1)}; return {k: (o["b", 1][k] - o["a", 1][k]) - (o["b", 0][k] - o["a", 0][k]) for k in o["a", 1]}, o
    x, y = d[(d.t >= a0) & (d.t < a1)], d[(d.t >= b0) & (d.t < b1)]; e, o = one(x, y); r = np.random.default_rng(seed); gx, gy = [[g for _, g in z.groupby("m")] for z in (x, y)]
    W = pd.DataFrame([one(*[pd.concat([G[i] for i in r.integers(0, len(G), len(G))]) for G in (gx, gy)])[0] for _ in range(B)]); return e, {k: tuple(np.percentile(W[k], [2.5, 97.5])) for k in W}, o, {(s, c): int(((z.chip == c) & (z.day >= 1)).sum()) for s, z in (("a", x), ("b", y)) for c in (0, 1)}


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        d = dallas(); g = d[(d.t >= "2017-01-01") & (d.t < "2019-07-01") & (d.due > 0)]; print(g.groupby(["chip", "m"]).due.median().unstack(0).T.to_string()); print("chip share by month", d[(d.t >= "2017-01-01") & (d.t < "2019-07-01")].groupby("m").chip.mean().round(3).to_dict())
        for n, w in (("the cut", ("2017-07-01", "2018-06-27", "2018-07-01", "2019-07-01")), ("placebo a year earlier", ("2016-07-01", "2017-07-01", "2017-07-01", "2018-06-27")), ("placebo a year later", ("2018-07-01", "2019-07-01", "2019-07-01", "2020-03-01"))):
            e, ci, o, N = did(d, *w, B=400); print("==", n, N); [print(f"  {k:6s} chip {o['a', 1][k]:.3f} -> {o['b', 1][k]:.3f}; none {o['a', 0][k]:.3f} -> {o['b', 0][k]:.3f}; difference {e[k]:+.3f} ({ci[k][0]:+.3f} to {ci[k][1]:+.3f})") for k in e]
    if sys.argv[1] == "practice":
        for n in PLACES:
            d = load(n, "practice"); c = curve(d); h, j = holdday(c); print(f"== {n}: {len(d)} strays, home {d.owner.mean():.3f}, dead {d.dead.mean():.3f}; largest rise on day {h} (+{j:.3f}); by two-year spans", {int(y): holdday(curve(g))[0] for y, g in d.groupby(d.t.dt.year // 2 * 2) if len(g) > 400}); print(c.round(3).to_string(index=False))
    if sys.argv[1] == "exam": exam()
    if sys.argv[1] == "get": get(sys.argv[2])
    if sys.argv[1] == "kinds":
        for f in sorted(D.glob("*_practice.parquet")):
            x = pd.read_parquet(f); print("==", f.stem, len(x)); [print("  ", c, x[c].fillna("-").str.upper().value_counts().head(22).to_dict()) for c in ("intake_type", "outcome_type", "chip_status", "tag_type") if c in x]
