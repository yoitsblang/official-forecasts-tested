"""F324: is it worth fighting? Insurance refusals, tickets, property tax.   python -m augur.fightit get"""
import io, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA

D = DATA / "fightit"; H = {"User-Agent": "ResearchClient/1.0"}
IMR = "https://data.chhs.ca.gov/dataset/b79b3447-4c10-4ae6-84e2-1076f83bb24e/resource/3340c5d7-4054-4d03-90e0-5f44290ed095/download/independent-medical-review-imr-determinations-trends.csv"
NYC, COOK = "https://data.cityofnewyork.us/resource/", "https://datacatalog.cookcountyil.gov/resource/"


def soda(base, i, tries=3, wait=110, **q):
    """a question to a city's server, counted there"""
    u = f"{base}{i}.json?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()})
    for t in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=wait))
        except Exception as e:
            if t == tries - 1: raise
            time.sleep(5 * (t + 1))


def imr():
    """California's list through the portal's own interface, cut in two files at once: practice up to 2022, exam from 2023"""
    import pandas as pd
    D.mkdir(parents=True, exist_ok=True); u = "https://data.chhs.ca.gov/api/3/action/datastore_search?resource_id=3340c5d7-4054-4d03-90e0-5f44290ed095&limit=10000&offset="; R = []
    while True:
        r = json.load(urllib.request.urlopen(urllib.request.Request(u + str(len(R)), headers=H), timeout=110))["result"]["records"]; R += r
        if len(r) < 10000: break
        time.sleep(1)
    x = pd.DataFrame(R).astype(str); y = next(c for c in x if "year" in c.lower()); x["y"] = x[y].astype(float).astype(int); x[x.y <= 2022].to_parquet(D / "imr_practice.parquet"); x[x.y >= 2023].to_parquet(D / "imr_exam.parquet"); print("insurance", list(x.columns), x.y.value_counts().sort_index().to_dict(), flush=True)


ASK = {"parking": (NYC, "nc67-uf89", dict(select="violation,violation_status,count(*) as n,sum(fine_amount) as fine,sum(reduction_amount) as less", group="violation,violation_status"), "issue_date like '%/{y}'"),
       "oath": (NYC, "jz4z-kudi", dict(select="issuing_agency,charge_1_code,hearing_result,count(*) as n,sum(total_violation_amount) as fine,sum(penalty_imposed) as imposed", group="issuing_agency,charge_1_code,hearing_result"), "violation_date between '{y}-01-01T00:00:00' and '{y}-12-31T23:59:59'"),
       "board": (COOK, "7pny-nedm", dict(select="class,township_code,result,attorneycode as who,count(*) as n,sum(assessor_totalvalue) as before,sum(bor_totalvalue) as after,avg(assessor_totalvalue) as mean_before", group="class,township_code,result,who"), "tax_year='{y}'"),
       "assessor": (COOK, "y282-6ig3", dict(select="class,township_code,appeal_type,change,case(agent_code is null,'self',true,'attorney') as who,count(*) as n,sum(mailed_tot) as before,sum(certified_tot) as after", group="class,township_code,appeal_type,change,who"), "year='{y}'")}


def parking():
    """all hearings by kind of ticket, state of hearing and year of the ticket, in one question; years from 2023 go unseen into their own file"""
    r = []
    for st in ("NOT GUILTY", "GUILTY REDUCTION", "GUILTY"):
        f = D / f"parking_{st.replace(' ', '_')}.json"
        if not f.exists(): f.write_text(json.dumps(soda(NYC, "nc67-uf89", tries=2, wait=400, select="violation,substring(issue_date,7,4) as y,count(*) as n,sum(fine_amount) as fine,sum(reduction_amount) as less", where=f"violation_status='HEARING HELD-{st}'", group="violation,y", limit=50000)), encoding="utf8"); print(st, "loaded", flush=True)
        r += [dict(v, violation_status=st) for v in json.loads(f.read_text(encoding="utf8"))]
    old = [v for v in r if v.get("y", "0") <= "2022"]; new = [v for v in r if v.get("y", "0") > "2022"]; (D / "parking_practice.json").write_text(json.dumps(old), encoding="utf8"); (D / "parking_exam.json").write_text(json.dumps(new), encoding="utf8"); print("parking", len(old), "groups in practice,", len(new), "in the exam file", flush=True)


def ask(kind, *Y):
    """one year of one source, counted on the city's server; kept as a file"""
    D.mkdir(parents=True, exist_ok=True); base, i, q, w = ASK[kind]
    for y in Y:
        f = D / f"{kind}_{y}.json"
        if f.exists(): continue
        t = time.time(); r = soda(base, i, **q, where=w.format(y=y), limit=50000); assert len(r) < 50000, "cut off"; f.write_text(json.dumps(r), encoding="utf8"); print(kind, y, len(r), "groups", sum(int(v["n"]) for v in r), "cases", round(time.time() - t), "s", flush=True)


C = ["DiagnosisCategory", "DiagnosisSubCategory", "TreatmentCategory", "TreatmentSubCategory", "Type", "AgeRange", "PatientGender", "IMRType"]


def insurance(first, last, x):
    """year by year: chance that a refusal is overturned, learned from earlier years; b1 = the last three years' share by kind of refusal"""
    import lightgbm as lgb, numpy as np, pandas as pd
    first, last = int(first), int(last); x = x.reset_index(drop=True); x["win"] = x.Determination.str.contains("Overturn").astype(int); F = x[C].apply(lambda c: c.astype("category").cat.codes); L = lambda p: np.log(p / (1 - p)); S = lambda z: 1 / (1 + np.exp(-z)); out = []; z = 0
    for y in range(first - 1, last + 1):
        te = x[x.y == y].copy(); r = x[(x.y < y) & (x.y >= y - 3)]; m = r.win.mean(); g = r.groupby("Type").win.agg(["sum", "size"]).reindex(te.Type).fillna(0); te["b1"] = (g["sum"].values + 15 * m) / (g["size"].values + 15); tr = (x.y < y) & (x.y >= y - 8); w = .6 ** (y - 1 - x.y[tr])
        te["raw"] = np.mean([lgb.train(dict(objective="binary", learning_rate=.03, num_leaves=15, min_data_in_leaf=40, feature_fraction=.7, bagging_fraction=.7, bagging_freq=1, lambda_l2=10, cat_smooth=20, cat_l2=20, verbose=-1, seed=s, num_threads=2), lgb.Dataset(F[tr], x.win[tr], weight=w, categorical_feature=C), 350).predict(F[x.y == y]) for s in range(2)], 0); te["p"] = S(L(te.raw) + z); out.append(te); z = 0
        for _ in range(20): p = S(L(te.raw) + z); z += (te.win - p).sum() / (p * (1 - p)).sum()
    return pd.concat(out[1:])


def judge(o, seed=1):
    """the insurance part of the claims"""
    import numpy as np, pandas as pd
    a, b = ((o.b1 - o.win) ** 2).values, ((o.p - o.win) ** 2).values; r = np.random.default_rng(seed); B = [(lambda i: 1 - b[i].sum() / a[i].sum())(r.integers(0, len(a), len(a))) for _ in range(1000)]; k = o.p.rank(pct=True); band = o.groupby(pd.cut(o.p, [0, .2, .3, .4, .5, .6, .7, .8, .9, 1])).agg(n=("win", "size"), said=("p", "mean"), was=("win", "mean")).round(3)
    return dict(n=len(o), won=round(o.win.mean(), 3), by_year={int(y): [len(g), round(g.win.mean(), 3)] for y, g in o.groupby("y")}, by_type={t: [len(g), round(g.win.mean(), 3)] for t, g in o.groupby("Type")}, better=round(1 - b.sum() / a.sum(), 4), range=np.percentile(B, [2.5, 97.5]).round(4).tolist(), top_tenth=round(o.win[k > .9].mean(), 3), low_tenth=round(o.win[k <= .1].mean(), 3), bands=json.loads(band.reset_index(drop=True).to_json(orient="records")))


def houses(kind, *Y):
    """Cook County, houses: with and without an attorney; 'same' puts attorneys on the mix of class, township and year of the people who came alone"""
    import pandas as pd
    x = pd.concat([pd.DataFrame(json.loads((D / f"{kind}_{y}.json").read_text(encoding="utf8"))).assign(y=int(y)) for y in Y])
    for c in ("n", "before", "after"): x[c] = pd.to_numeric(x[c])
    x["cls"] = x["class"].astype(str).str.replace("-", "").str.replace(r"^(\d{3})00$", r"\1", regex=True); x = x[x.cls.str.match(r"^2\d\d$") & (x.cls != "299")].copy(); x["win"] = (x.result == "Decrease") if kind == "board" else (x.change == "change"); x["who"] = x.who.replace({"Attorney": "attorney", "Individual/Pro Se": "self"}); x = x[x.who.isin(["attorney", "self"])]; x["w"] = x.n * x.win
    sh = lambda g: dict(n=int(g.n.sum()), won=round(float(g.w.sum() / g.n.sum()), 3), cut=round(float(1 - g[g.win].after.sum() / g[g.win].before.sum()), 3)); g = x.groupby(["y", "cls", "township_code", "who"])[["n", "w"]].sum().unstack().fillna(0); g.columns = ["_".join(c) for c in g.columns]; g = g[(g.n_self > 0) & (g.n_attorney > 0)]; W = g.n_self
    return dict(all={k: sh(v) for k, v in x.groupby("who")}, by_year={f"{y} {k}": sh(v) for (y, k), v in x.groupby(["y", "who"])}, same=dict(alone=round(float(g.w_self.sum() / W.sum()), 3), attorney=round(float((W * g.w_attorney / g.n_attorney).sum() / W.sum()), 3)))


def tickets(*Y):
    """New York City's hearing office: won = dismissed, lost = in violation or sustained, no show = default; by agency and code of the first charge"""
    import numpy as np, pandas as pd
    x = pd.concat([pd.DataFrame(json.loads((D / f"oath_{y}.json").read_text(encoding="utf8"))).assign(y=int(y)) for y in Y]); x["charge_1_code"] = x.charge_1_code.fillna("")
    for c in ("n", "fine", "imposed"): x[c] = pd.to_numeric(x[c])
    r = x.hearing_result.fillna(""); x["o"] = np.select([r.str.upper().str.startswith("DISMISSED"), r.isin(["IN VIOLATION", "Sustained"]), r.str.upper().str.contains("DEFAULT"), r.isin(["SETTL IN-VIO", "ADMIT IN-VIO", "POP IN-VIOL", "STIPULATED"])], ["won", "lost", "noshow", "settled"], "open"); return x


def held(old, new, least=30):
    """does the share won by agency and code in the old years tell the new ones? against one share for all and the agency's share"""
    import pandas as pd
    k = ["issuing_agency", "charge_1_code"]; t = lambda x, k: x[x.o.isin(["won", "lost"])].groupby(k + ["o"]).n.sum().unstack().reindex(columns=["won", "lost"]).fillna(0); a, g, b = t(old, k), t(old, k[:1]), t(new, k); m = a.won.sum() / a.values.sum(); g["p1"] = (g.won + 20 * m) / (g.won + g.lost + 20); j = b.join(a, rsuffix="_old").fillna(0).join(g[["p1"]], on="issuing_agency"); j["p1"] = j.p1.fillna(m); j["p2"] = (j.won_old + 20 * j.p1) / (j.won_old + j.lost_old + 20); e = lambda p: float((j.won * (1 - p) ** 2 + j.lost * p ** 2).sum()); z = j[(j.won_old + j.lost_old >= least) & (j.won + j.lost >= least)]
    return dict(cases=int(b.values.sum()), better_agency=round(1 - e(j.p1) / e(m), 3), better_code=round(1 - e(j.p2) / e(m), 3), kinds=len(z), rank=round(float((z.won_old / (z.won_old + z.lost_old)).corr(z.won / (z.won + z.lost), method="spearman")), 3))


SAN = lambda x: x.issuing_agency.fillna("").str.contains("SANITATION|DOS - ENF")


def city(x):
    """shares by year, by agency, sanitation together, and what the missed hearing costs"""
    t = x.groupby(["y", "o"]).n.sum().unstack().fillna(0); a = x.groupby(["issuing_agency", "o"]).n.sum().unstack().fillna(0); s = x[SAN(x)].groupby("o").n.sum(); c = lambda g: round(float(g.won / (g.won + g.lost)), 3); m = lambda q: round(float(q[q.fine > 0].imposed.sum() / q[q.fine > 0].n.sum()))
    return dict(by_year={int(y): dict(heard=int(r.won + r.lost), won=c(r), noshow=int(r.noshow)) for y, r in t.iterrows()}, all=dict(heard=int(t.won.sum() + t.lost.sum()), won=c(t.sum()), noshow=int(t.noshow.sum())), sanitation=dict(heard=int(s.won + s.lost), won=c(s), noshow=int(s.noshow)), agencies={k: [int(r.won + r.lost), c(r), int(r.noshow)] for k, r in a.iterrows() if r.won + r.lost >= 1500}, sanitation_imposed={o: m(x[SAN(x) & (x.o == o)]) for o in ("lost", "noshow", "settled")})


def practice():
    """the practice numbers again, by the code of the exam"""
    import pandas as pd
    print(json.dumps(judge(insurance(2017, 2022, pd.read_parquet(D / "imr_practice.parquet"))))); print(json.dumps(houses("board", *range(2017, 2023)))); print(json.dumps(houses("assessor", 2021, 2022)))


def exam_ad(save="research/fightit/exam_ad.json"):
    """claims 1 to 9"""
    import pandas as pd
    x = pd.concat([pd.read_parquet(D / "imr_practice.parquet"), pd.read_parquet(D / "imr_exam.parquet")], ignore_index=True); o = insurance(2023, 2026, x); o.drop(columns=["Findings"]).to_parquet(D / "imr_forecast.parquet"); R = dict(insurance=judge(o)); x["win"] = x.Determination.str.contains("Overturn"); k = ["TreatmentCategory", "TreatmentSubCategory"]; a = x[(x.y >= 2017) & (x.y <= 2022)].groupby(k).win.agg(["size", "mean"]); b = x[x.y >= 2023].groupby(k).win.agg(["size", "mean"]); j = a.join(b, lsuffix="_old", rsuffix="_new").dropna(); j = j[(j.size_old >= 60) & (j.size_new >= 40)]; R["order"] = dict(treatments=len(j), rank=round(float(j.mean_old.corr(j.mean_new, method="spearman")), 3)); R["treatments"] = [[*i, int(r.size_old), round(r.mean_old, 3), int(r.size_new), round(r.mean_new, 3)] for i, r in j.sort_values("mean_new").iterrows()]
    R["board"] = houses("board", 2023, 2024, 2025); R["assessor"] = houses("assessor", 2023, 2024, 2025); Path(save).write_text(json.dumps(R, indent=1), encoding="utf8", newline="\n"); print(json.dumps(R))


def exam_c(save="research/fightit/exam_c.json"):
    """claims 10 to 14: tickets of 2023 to 2025"""
    x = tickets(2023, 2024, 2025); R = dict(city=city(x), held=held(tickets(2021, 2022), x)); Path(save).write_text(json.dumps(R, indent=1), encoding="utf8", newline="\n"); print(json.dumps(R))


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
