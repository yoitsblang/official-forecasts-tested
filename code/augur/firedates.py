"""F317: does the expected containment date of a wildfire come true? Plan: research/firedates/PLAN.md"""
import sys, zipfile
from pathlib import Path
from .paths import DATA

D = DATA / "fires209"
USE = ["INCIDENT_ID", "FIRE_EVENT_ID", "INCIDENT_NAME", "START_YEAR", "DISCOVERY_DATE", "REPORT_TO_DATE", "EXPECTED_CONTAINMENT_DATE", "ANTICIPATED_COMPLETION_DATE", "INC209R_IDENTIFIER", "INCIDENT_NUMBER", "PROJ_INCIDENT_AREA", "PCT_CONTAINED_COMPLETED", "STATUS", "ACRES", "NEW_ACRES", "WF_FSR", "POO_STATE", "SUPPRESSION_METHOD", "INCTYP_ABBREVIATION", "TOTAL_PERSONNEL", "TOTAL_AERIAL", "GROWTH_POTENTIAL", "TERRAIN", "FUEL_MODEL", "STR_THREATENED", "STR_DESTROYED", "EST_IM_COST_TO_DATE", "PROJECTED_FINAL_IM_COST", "EVACUATION_IN_PROGRESS", "COMPLEX", "POO_LATITUDE", "POO_LONGITUDE", "EVENT_FINAL_ACRES", "CAUSE"]


def load():
    """the reports, one row each, as a small table"""
    import pandas as pd
    f = D / "reports.parquet"
    if not f.exists():
        P = [c for c in pd.read_csv(zipfile.ZipFile(D / "wild/w.zip").open("ics209plus-wildfire/ics209-plus-wf_sitreps_1999to2020.csv"), usecols=USE, dtype=str, encoding="latin1", chunksize=30000)]; X = pd.concat(P, ignore_index=True)
        for c in ("DISCOVERY_DATE", "REPORT_TO_DATE", "EXPECTED_CONTAINMENT_DATE", "ANTICIPATED_COMPLETION_DATE"): X[c] = pd.to_datetime(X[c], errors="coerce", format="mixed")
        for c in ("START_YEAR", "PCT_CONTAINED_COMPLETED", "ACRES", "NEW_ACRES", "WF_FSR", "TOTAL_PERSONNEL", "TOTAL_AERIAL", "STR_THREATENED", "STR_DESTROYED", "EST_IM_COST_TO_DATE", "PROJECTED_FINAL_IM_COST", "POO_LATITUDE", "POO_LONGITUDE", "EVENT_FINAL_ACRES", "PROJ_INCIDENT_AREA"): X[c] = pd.to_numeric(X[c], errors="coerce")
        new = X.START_YEAR >= 2014; X.loc[new, "EXPECTED_CONTAINMENT_DATE"] = X.ANTICIPATED_COMPLETION_DATE[new]                     # box 43 of the new form: "For Wildfire incidents, this is the expected containment date"
        X.sort_values(["INCIDENT_ID", "REPORT_TO_DATE"]).reset_index(drop=True).to_parquet(f)
    return pd.read_parquet(f)


def cases(a, b):
    """one row per report with a date ahead: when the fire was really contained, by the first report at 100% (day) and by the day entered in that report (said)"""
    import numpy as np, pandas as pd
    X = load(); X = X[X.START_YEAR.between(a, b) & X.INCTYP_ABBREVIATION.isin(["WF", "WFU"]) & X.REPORT_TO_DATE.notna()]; R = []
    for inc, g in X.groupby("INCIDENT_ID", sort=False):
        d = g.REPORT_TO_DATE.dt.normalize().to_numpy().astype("datetime64[D]").astype(int); e = g.EXPECTED_CONTAINMENT_DATE.dt.normalize().to_numpy().astype("datetime64[D]").astype(float); e[g.EXPECTED_CONTAINMENT_DATE.isna()] = np.nan; pc = g.PCT_CONTAINED_COMPLETED.to_numpy(float); full = np.flatnonzero(pc >= 100); fin = g.STATUS.eq("F").to_numpy(); c = full[0] if len(full) else None
        stop = c if c is not None else len(g); moved, last, k = 0, None, 0
        for i in range(stop):
            if np.isnan(e[i]) or e[i] < d[i] or fin[i] or e[i] - d[i] > 400: continue
            if last is not None and e[i] > last: moved += 1
            last = e[i]; day = said = np.nan
            if c is not None: day = d[c]; said = e[c] if d[i] <= e[c] <= d[c] and e[c] >= d[c - 1] - 1 else d[c]
            R.append((inc, i, k, moved, d[i], e[i], day, said, d[-1], pc[-1])); k += 1
    C = pd.DataFrame(R, columns=["fire", "at", "nth", "moved", "seen", "due", "day", "said", "end", "endpct"]); X = X.assign(at=X.groupby("INCIDENT_ID").cumcount()); C = C.merge(X.drop(columns=["EXPECTED_CONTAINMENT_DATE", "REPORT_TO_DATE", "FIRE_EVENT_ID", "INCTYP_ABBREVIATION"]).rename(columns={"INCIDENT_ID": "fire"}), on=["fire", "at"])
    C["ahead"] = C.due - C.seen; C["late"] = C.day - C.due; C["late2"] = C.said - C.due; C["known"] = C.day.notna() | (C.end > C.due + 1); C["kept"] = np.where(C.known, (C.late <= 1).astype(float), np.nan); C["kept2"] = np.where(C.known, (C.late2 <= 1).astype(float), np.nan); return C


def raw():
    """the forms as filed, one parquet per year (in the clean file the projected cost is only a copy of the cost to date)"""
    import io, pandas as pd
    z = zipfile.ZipFile(D / "src/s.zip"); (D / "raw").mkdir(exist_ok=True)
    for i in z.infolist():
        n = i.filename
        if "__MACOSX" in n or "/excel/20" not in n: continue
        y, f = n.split("/")[2:4]
        if f not in ("SIT209_HISTORY_INCIDENT_209_REPORTS.csv", "SIT209_HISTORY_INCIDENTS.csv", "SIT209_HISTORY_INCIDENT_209_REPORTS.xlsx", "SIT209_HISTORY_INCIDENTS.xlsx", "IMSR_IMSR_209_INCIDENTS.xlsx", "IMSR_IMSR_209_INCIDENTS_T.xlsx", "IMSR_INCIDENT_INFORMATIONS.xlsx"): continue
        o = D / "raw" / f"{y}_{'reports' if 'REPORTS' in f else 'incidents'}{'_info' if 'INFORMATIONS' in f else ''}.parquet"
        if o.exists(): continue
        X = pd.read_csv(z.open(n), encoding="latin1", dtype=str, low_memory=False) if f.endswith("csv") else pd.read_excel(io.BytesIO(z.read(n)), dtype=str); X.to_parquet(o); print(o.name, X.shape, flush=True)


FEAT = ["ahead", "pct", "acres", "grow", "speed", "people", "air", "month", "doy", "nth", "moved", "age", "threat", "burnt", "fs", "state", "round", "size_past"]


def frame(C):
    """what stood in the report on that day, and nothing later"""
    import numpy as np, pandas as pd
    Z = pd.DataFrame(index=C.index); day = pd.to_datetime(C.seen.astype("int64"), unit="D"); due = pd.to_datetime(C.due.astype("int64"), unit="D"); L = lambda x: np.log1p(x.clip(lower=0))
    Z["ahead"] = C.ahead; Z["pct"] = C.PCT_CONTAINED_COMPLETED; Z["acres"] = L(C.ACRES); Z["grow"] = L(C.NEW_ACRES) - L(C.ACRES); Z["speed"] = L(C.WF_FSR); Z["people"] = L(C.TOTAL_PERSONNEL); Z["air"] = C.TOTAL_AERIAL; Z["month"] = day.dt.month; Z["doy"] = due.dt.dayofyear; Z["nth"] = C.nth; Z["moved"] = C.moved
    Z["age"] = ((day - C.DISCOVERY_DATE.dt.normalize()).dt.days).clip(0, 400); Z["threat"] = L(C.STR_THREATENED); Z["burnt"] = L(C.STR_DESTROYED); Z["fs"] = C.SUPPRESSION_METHOD.map({"FS": 0, "C": 1, "PZP": 2, "M": 3}); Z["state"] = C.POO_STATE.fillna("??").map(lambda x: sum(ord(c) * 31 ** k for k, c in enumerate(str(x)[:2]))).astype(float); Z["round"] = due.dt.strftime("%m-%d").isin(["09-30", "10-01", "10-15", "10-31", "11-01", "11-15", "11-30", "12-01", "12-31"]).astype(float); Z["size_past"] = C.ahead / (1 + Z.age); return Z[FEAT]


def walk(C, years):
    """chance that the date is kept, learned from fires of earlier years only; next to it the share kept so far at the same distance"""
    import lightgbm as lgb, numpy as np, pandas as pd
    C = C[C.kept2.notna()].copy(); Z = frame(C); w = 1 / C.groupby("fire").fire.transform("size"); band = pd.cut(C.ahead, [-1, 0, 1, 3, 7, 14, 30, 60, 999], labels=False); C["ours"], C["base"] = np.nan, np.nan
    for y in years:
        a, b = C.START_YEAR < y, C.START_YEAR == y; m = lgb.LGBMClassifier(n_estimators=250, learning_rate=.03, num_leaves=15, min_child_samples=60, subsample=.7, subsample_freq=1, colsample_bytree=.6, reg_lambda=10, num_threads=2, verbose=-1, random_state=1).fit(Z[a], C.kept2[a], sample_weight=w[a]); C.loc[b, "ours"] = m.predict_proba(Z[b])[:, 1]
        t = (C.kept2 * w)[a].groupby(band[a]).sum() / w[a].groupby(band[a]).sum(); C.loc[b, "base"] = band[b].map(t)
    C["w"] = w; return C[C.ours.notna()]


def costs(a, b):
    """every report with a projected final cost (raw forms) below 100% contained, with the cost in the fire's last report if that one is at 100% or final"""
    import numpy as np, pandas as pd
    X = load(); X = X[X.START_YEAR.between(a, b) & X.INCTYP_ABBREVIATION.isin(["WF", "WFU"])].copy(); num = lambda c: pd.to_numeric(c, errors="coerce"); X["proj"] = np.nan
    if a <= 2013:
        R = pd.concat([pd.read_parquet(D / f"raw/{y}_incidents.parquet", columns=["INCIDENT_NUMBER", "REPORT_DATE", "COSTS_TO_DATE", "EST_FINAL_COSTS"]) for y in range(max(a, 2001), min(b, 2013) + 1)]); R = pd.DataFrame(dict(num=R.INCIDENT_NUMBER.str.strip().str.upper(), d=pd.to_datetime(R.REPORT_DATE, errors="coerce", format="mixed").dt.normalize(), c=num(R.COSTS_TO_DATE).fillna(-1).round(), p=num(R.EST_FINAL_COSTS))).dropna(subset=["p"]); R = R[R.p > 0].groupby(["num", "d", "c"]).p.max()
        k = pd.MultiIndex.from_arrays([X.INCIDENT_NUMBER.str.strip().str.upper(), X.REPORT_TO_DATE.dt.normalize(), X.EST_IM_COST_TO_DATE.fillna(-1).round()]); X["proj"] = R.reindex(k).to_numpy()
    if b >= 2014:
        R = pd.concat([pd.read_parquet(D / f"raw/{y}_reports.parquet", columns=["INC209R_IDENTIFIER", "PROJECTED_FINAL_IM_COST"]) for y in range(max(a, 2014), b + 1)]); R["k"] = num(R.INC209R_IDENTIFIER); R["p"] = num(R.PROJECTED_FINAL_IM_COST); R = R[R.p > 0].drop_duplicates("k").set_index("k").p; new = X.START_YEAR >= 2014; X.loc[new, "proj"] = num(X.INC209R_IDENTIFIER[new]).map(R)
    g = X.groupby("INCIDENT_ID"); X["paid"] = g.EST_IM_COST_TO_DATE.transform("last"); X["closed"] = (g.PCT_CONTAINED_COMPLETED.transform("last") >= 100) | (g.STATUS.transform("last") == "F"); X["left"] = (g.REPORT_TO_DATE.transform("max") - X.REPORT_TO_DATE).dt.days
    X = X[X.proj.gt(0) & ~(X.PCT_CONTAINED_COMPLETED >= 100) & (X.STATUS != "F") & X.closed & X.paid.gt(0)].copy(); X["nth"] = X.groupby("INCIDENT_ID").cumcount(); X["r"] = X.paid / X.proj; return X


def score(C, O, J):
    """all numbers of the claims from a table of dates, one with our chances and one of costs"""
    import numpy as np, pandas as pd
    r = lambda x: round(float(x), 4); G = np.random.default_rng(1); news = lambda z: z[(z.ACRES >= 1000) & (z.ahead >= 7)]; H = {}
    def S(z):
        k = z[z.known]; late = (k.late2 >= 7) | k.day.isna(); b = [G.integers(0, len(k), len(k)) for _ in range(1000)] if len(k) else []; v = k.kept2.to_numpy()
        return dict(fires=len(z), known=len(k), entered=r(k.kept2.mean()), entered95=[r(x) for x in np.percentile([v[i].mean() for i in b], (2.5, 97.5))] if b else None, report=r(k.kept.mean()), early2=r((k.late2 <= -2).mean()), late7=r(late.mean()), never=r(k.day.isna().mean()), q=[r(x) for x in k.late2.quantile([.1, .25, .5, .75, .9])], q_report=[r(x) for x in k.late.quantile([.1, .25, .5, .75, .9])])
    F = C[C.nth == 0]; H["all_first"] = S(F); H["first_2plus"] = S(F[F.ahead >= 2]); H["news_first"] = S(news(F)); H["news_full_suppression"] = S(news(F)[lambda z: z.SUPPRESSION_METHOD == "FS"])
    H["ahead"] = {f"{a}-{b}": S(F[F.ahead.between(a, b)]) for a, b in ((1, 1), (2, 3), (4, 7), (8, 14), (15, 30), (31, 400))}
    e = pd.to_datetime(C.due.astype("int64"), unit="D").dt.strftime("%m-%d").isin(["09-30", "10-01", "10-15", "10-31", "11-01", "11-15", "11-30", "12-01", "12-31"]); H["season_end"] = S(news(C[(C.nth == 0) & e])); H["news_no_season_end"] = S(news(C[(C.nth == 0) & ~e]))
    N = news(C); H["moves"] = {n: S(N[q].drop_duplicates("fire")) for n, q in (("none", N.moved == 0), ("once", N.moved == 1), ("twice+", N.moved >= 2), ("any", N.moved >= 1))}; H["years"] = {int(y): S(z) for y, z in news(F).groupby("START_YEAR")}; H["times_moved"] = N.groupby("fire").moved.max().clip(upper=3).value_counts(normalize=True).sort_index().round(3).to_dict()
    N = news(O); f = N.groupby("fire").apply(lambda z: pd.Series(dict(o=((z.ours - z.kept2) ** 2).mean(), b=((z.base - z.kept2) ** 2).mean()))); g = [1 - f.o.to_numpy()[i].mean() / f.b.to_numpy()[i].mean() for i in (G.integers(0, len(f), len(f)) for _ in range(2000))]; H["model"] = dict(fires=len(f), ours=r(f.o.mean()), base=r(f.b.mean()), gain=r(1 - f.o.mean() / f.b.mean()), gain95=[r(x) for x in np.percentile(g, (2.5, 97.5))])
    H["bins"] = [dict(at=str(k), n=len(z), fires=int(z.fire.nunique()), said=r(np.average(z.ours, weights=z.w)), was=r(np.average(z.kept2, weights=z.w))) for k, z in N.groupby(pd.cut(N.ours, [0, .35, .5, .65, .8, 1]), observed=True)]
    K = J[J.nth == 0]; M = lambda z: dict(fires=len(z), middle=r(z.r.median()), within=r(z.r.between(.8, 1.25).mean()), over=r((z.r > 1.25).mean()), double=r((z.r >= 2).mean()), under=r((z.r < .8).mean()), paid=r(z.paid.sum() / 1e6), projected=r(z.proj.sum() / 1e6), ratio=r(z.paid.sum() / z.proj.sum()), ratio_cut=r((lambda y: y.paid.sum() / y.proj.sum())(z.drop((z.paid - z.proj).nlargest(3).index))))
    H["cost"] = {n: M(z) for n, z in (("all", K), ("1M+", K[K.proj >= 1e6]), ("under5M", K[K.proj < 5e6]), ("5M+", K[K.proj >= 5e6]), ("under1M", K[K.proj < 1e6]), ("last", J.groupby("INCIDENT_ID").tail(1)))}; H["cost_years"] = {int(y): M(z) for y, z in K[K.proj >= 1e6].groupby("START_YEAR")}; return H


def paid(a, b):
    """the final cost of a fire from the raw forms (2014 on; the clean file before), typing errors out: a last value more than five times above or below the middle of the up to five values before it is replaced by that middle"""
    import numpy as np, pandas as pd
    X = load(); X = X[X.START_YEAR.between(a, b) & X.INCTYP_ABBREVIATION.isin(["WF", "WFU"])]; c = X.EST_IM_COST_TO_DATE.copy(); num = lambda v: pd.to_numeric(v, errors="coerce")
    if b >= 2014: R = pd.concat([pd.read_parquet(D / f"raw/{y}_reports.parquet", columns=["INC209R_IDENTIFIER", "EST_IM_COST_TO_DATE"]) for y in range(max(a, 2014), b + 1)]).assign(k=lambda z: num(z.INC209R_IDENTIFIER)).drop_duplicates("k").set_index("k").EST_IM_COST_TO_DATE; r = num(X.INC209R_IDENTIFIER).map(num(R)); c = r.where(r.notna(), c)
    O, n = {}, 0
    for k, v in c[c > 0].groupby(X.INCIDENT_ID):
        v = v.to_numpy(float); m = np.median(v[-6:-1]) if len(v) > 2 else np.nan; bad = len(v) > 2 and not .2 <= v[-1] / m <= 5; O[k] = m if bad else v[-1]; n += bad
    return pd.Series(O), n


def exam(go=""):
    """2014 to 2020, once"""
    import json, time, pandas as pd
    o = Path("research/firedates/EXAM.json")
    if go != "open": C = cases(1999, 2013); H = score(C, walk(C, range(2006, 2014)), costs(2001, 2013)); Path("research/firedates/PRACTICE.json").write_text(json.dumps(H, indent=1), encoding="utf8"); return show(H)
    if o.exists(): raise SystemExit("already opened")
    A = pd.concat([pd.read_parquet(D / "practice.parquet"), cases(2014, 2020)], ignore_index=True); A.to_parquet(D / "all.parquet"); P = walk(A, range(2014, 2021)); P.to_parquet(D / "exam_p.parquet"); H = score(A[A.START_YEAR >= 2014], P, costs(2014, 2020)); H["opened"] = time.strftime("%Y-%m-%d %H:%M"); o.write_text(json.dumps(H, indent=1), encoding="utf8"); show(H)


def show(H):
    for k, v in H.items(): print(k, v) if not isinstance(v, dict) or not any(isinstance(x, dict) for x in v.values()) else [print(k, a, b) for a, b in v.items()]


def tables():
    """after the exam: how far off, who, and what later reports are worth (2014 to 2020, fires of 1,000 acres or more, date a week or more ahead)"""
    import json, numpy as np, pandas as pd
    A = pd.read_parquet(D / "all.parquet"); A = A[A.START_YEAR >= 2014]; N = A[(A.ACRES >= 1000) & (A.ahead >= 7)]; F = N[N.nth == 0]; k = F[F.known]; late = k.late2.where(k.day.notna(), 9999); T = {}
    B = [("more than a week early", -9999, -8), ("4 to 7 days early", -7, -4), ("2 or 3 days early", -3, -2), ("within a day", -1, 1), ("2 or 3 days late", 2, 3), ("4 to 7 days late", 4, 7), ("8 to 30 days late", 8, 30), ("over a month late", 31, 9998), ("never reported", 9999, 9999)]; T["spread"] = {n: round(100 * float(late.between(u, v).mean()), 1) for n, u, v in B}
    T["fires"], T["known"] = len(F), len(k); T["if_unknown"] = [round(float(k.kept2.sum() / len(F)), 3), round(float((k.kept2.sum() + (~F.known).sum()) / len(F)), 3)]
    S = lambda z: dict(fires=len(z), kept=round(100 * float(z.kept2.mean())), report_day=round(100 * float(z.kept.mean())), early2=round(100 * float((z.late2 <= -2).mean())), late7=round(100 * float(((z.late2 >= 7) | z.day.isna()).mean())))
    pc = k.PCT_CONTAINED_COMPLETED.fillna(0); T["groups"] = {n: S(k[q]) for n, q in (("California", k.POO_STATE == "CA"), ("Alaska", k.POO_STATE == "AK"), ("all other states", ~k.POO_STATE.isin(["CA", "AK"])), ("10,000 acres or more", k.ACRES >= 1e4), ("less than a quarter contained", pc < 25), ("a quarter or more contained", pc >= 25))}
    M = N[N.known].copy(); M["w"] = 1 / M.groupby("fire").fire.transform("size"); age = ((pd.to_datetime(M.seen, unit="D") - M.DISCOVERY_DATE.dt.normalize()).dt.days).clip(0, 400); q = lambda c: {str(n): [int(z.fire.nunique()), round(100 * float(np.average(z.kept2, weights=z.w)))] for n, z in M.groupby(c, observed=True)}
    T["all_reports_by_age_of_fire"] = q(pd.cut(age, [-1, 3, 7, 14, 30, 60, 400], labels=["0 to 3 days", "4 to 7", "8 to 14", "15 to 30", "31 to 60", "over 60"])); T["all_reports_by_percent_contained"] = q(pd.cut(M.PCT_CONTAINED_COMPLETED.fillna(0), [-1, 10, 50, 75, 99.9], labels=["0 to 10", "11 to 50", "51 to 75", "76 to 99"])); T["all_reports_by_people_on_the_fire"] = q(pd.cut(M.TOTAL_PERSONNEL, [-1, 100, 300, 700, 1e6], labels=["up to 100", "101 to 300", "301 to 700", "over 700"]))
    d = lambda x: str(pd.Timestamp(int(x), unit="D").date()); names = {"CAMP": 2018, "THOMAS": 2017, "KINCADE": 2019, "CARR": 2018, "CAMERON PEAK": 2020, "SOBERANES": 2016, "EAGLE CREEK": 2017, "CREEK": 2020, "GRIZZLY CREEK": 2020}; g = k[[names.get(str(n).upper().strip()) == y for n, y in zip(k.INCIDENT_NAME, k.START_YEAR)]]
    T["known_fires"] = [dict(name=str(r.INCIDENT_NAME).title(), state=r.POO_STATE, seen=d(r.seen), due=d(r.due), contained=d(r.said), report=d(r.day), late=int(r.late2)) for r in g.itertuples()]; Path("research/firedates/tables.json").write_text(json.dumps(T, indent=1), encoding="utf8"); print(json.dumps(T, indent=0)[:3800])


def repairs():
    """fires whose later costs in the clean file were raised tenfold or more after one mistyped report that the next report had already put right"""
    import json, pandas as pd
    num = lambda c: pd.to_numeric(c, errors="coerce"); X = load(); X = X[X.START_YEAR >= 2014].copy(); R = pd.concat([pd.read_parquet(D / f"raw/{y}_reports.parquet", columns=["INC209R_IDENTIFIER", "EST_IM_COST_TO_DATE"]) for y in range(2014, 2021)]); R["k"] = num(R.INC209R_IDENTIFIER); X["raw"] = num(X.INC209R_IDENTIFIER).map(num(R.drop_duplicates("k").set_index("k").EST_IM_COST_TO_DATE)); X = X[(X.raw > 0) & (X.EST_IM_COST_TO_DATE > 0)]; O = []
    for i, g in X.groupby("INCIDENT_ID"):
        r, c = g.raw.to_numpy(), g.EST_IM_COST_TO_DATE.to_numpy()
        if c[-1] / r[-1] < 9.5: continue
        up = [j for j in range(1, len(r) - 1) if r[j] >= 5 * r[j - 1] and r[j] >= 5 * r[j + 1] and r[-1] >= .9 * r[j - 1] and r[-1] < 5 * r[j - 1]]
        if up: j = up[0]; O.append(dict(incident_id=i, name=str(g.INCIDENT_NAME.iloc[-1]).title(), state=g.POO_STATE.iloc[-1], year=int(g.START_YEAR.iloc[-1]), report_before=r[j - 1], mistyped=r[j], report_after=r[j + 1], last_on_form=r[-1], last_in_clean_file=c[-1], reports_changed=int((c / r >= 5).sum())))
    O.sort(key=lambda o: o["last_on_form"] - o["last_in_clean_file"]); Path("research/firedates/cost_repairs.json").write_text(json.dumps(O, indent=1), encoding="utf8"); print(len(O), "fires,", round(sum(o["last_in_clean_file"] - o["last_on_form"] for o in O) / 1e9, 3), "billion too much"); [print(*list(o.values())[1:]) for o in O]


def after():
    """what the second count asked for: closed files as the end of a fire, and costs without mistyped projections, first day apart from later"""
    import json, numpy as np, pandas as pd
    X = load(); X = X[X.INCTYP_ABBREVIATION.isin(["WF", "WFU"])]; last = X.groupby("INCIDENT_ID").tail(1).set_index("INCIDENT_ID"); first = X.groupby("INCIDENT_ID").REPORT_TO_DATE.min(); A = pd.read_parquet(D / "all.parquet"); H = {}
    for a, b in ((1999, 2013), (2014, 2020)):
        F = A[A.START_YEAR.between(a, b) & (A.nth == 0) & (A.ACRES >= 1000) & (A.ahead >= 7)]; fin = F.fire.map(last.STATUS).eq("F"); end = (F.fire.map(last.REPORT_TO_DATE.dt.normalize()) - pd.Timestamp(0)).dt.days; no = F.day.isna(); c = F.said.where(~no, end.where(fin)); k = c.notna() | F.known; H[f"{a} closed counts as contained"] = dict(kept=round(float(((c - F.due) <= 1)[k].mean()), 3), fires=int(k.sum()), never_at_100=int(no.sum()), of_these_closed=int((no & fin).sum()))
    for a, b in ((2001, 2013), (2014, 2020)):
        J = costs(a, b); m = J.groupby("INCIDENT_ID").proj.apply(lambda s: np.median(s.to_numpy()[1:6]) if len(s) > 1 else np.nan); K = J[J.nth == 0].copy(); K["p2"] = K.INCIDENT_ID.map(paid(a, b)[0]); K = K[K.p2 > 0]; m = K.INCIDENT_ID.map(m); day = (K.REPORT_TO_DATE - K.INCIDENT_ID.map(first)).dt.total_seconds() / 86400 <= 1; typo = ((K.proj >= 5 * m) & (K.proj >= 5 * K.p2)) | ((K.proj >= 5e7) & (K.proj >= 20 * K.p2)); K["r"] = K.p2 / K.proj; ok = ~typo; big = K.proj >= 1e6; H[f"{a} mistyped projections, 5M+"] = int((typo & (K.proj >= 5e6)).sum())
        for n, z in (("5M+", K[ok & (K.proj >= 5e6)]), ("under 5M", K[ok & (K.proj < 5e6)]), ("1M+", K[ok & big]), ("1M+ first day", K[ok & big & day]), ("1M+ later", K[ok & big & ~day])): y = z.drop((z.p2 - z.proj).nlargest(3).index); H[f"{a} {n}"] = dict(fires=len(z), middle=round(float(z.r.median()), 2), within=round(float(z.r.between(.8, 1.25).mean()), 3), double=round(float((z.r >= 2).mean()), 3), half=round(float((z.r <= .5).mean()), 3), ratio=round(float(z.p2.sum() / z.proj.sum()), 2), without_three=round(float(y.p2.sum() / y.proj.sum()), 2))
    Path("research/firedates/after_rebuild.json").write_text(json.dumps(H, indent=1), encoding="utf8"); [print(k, v) for k, v in H.items()]


if __name__ == "__main__": {"exam": lambda: exam(*sys.argv[2:]), "after": after, "raw": raw, "repairs": repairs, "tables": tables, "load": lambda: print(load().shape)}[sys.argv[1]]()
