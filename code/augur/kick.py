"""F334: will a Kickstarter campaign reach its goal? (plan research/kick/PLAN.md; Claude, 2026-12-26). python -m augur.kick get 2019 2023"""
from __future__ import annotations
import json, re, sys, time, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, requests

D = DATA / "kick"; UA = {"User-Agent": "augur-research/0.5 (public research)"}
KEEP = ["id", "name", "blurb", "goal", "pledged", "state", "country", "currency", "deadline", "launched_at", "state_changed_at", "created_at", "backers_count", "static_usd_rate", "usd_pledged", "staff_pick", "spotlight", "category", "creator"]


def slim(z):
    """One crawl, columns that say nothing about a person; of the creator only the number stays, to know two campaigns of the same one."""
    L = []
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.lower().endswith(".csv"):
                with f.open(n) as h: L.append(pd.read_csv(h, usecols=lambda c: c in KEEP, dtype=str, encoding_errors="replace", on_bad_lines="skip"))
    d = pd.concat(L, ignore_index=True); d["owner"] = d.creator.str.extract(r'"id":\s*(\d+)')[0]; d["cat"] = d.category.str.extract(r'"slug":\s*"([^"]+)"')[0]; d = d.drop(columns=["creator", "category"])
    for c in ("goal", "pledged", "deadline", "launched_at", "state_changed_at", "created_at", "backers_count", "static_usd_rate", "usd_pledged"):
        if c in d: d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.drop_duplicates("id")


def get(a, b):
    """Monthly files of the years a to b, one after the other; kept slim, the big file goes."""
    for u in (D / "list.txt").read_text().split():
        m = re.search(r"Kickstarter_(\d{4})-(\d\d)-(\d\d)", u)
        if not (int(a) <= int(m[1]) <= int(b)) or "json" in u: continue
        o = D / f"{m[1]}{m[2]}{m[3]}.parquet"; z = D / "zip" / u.split("/")[-1]
        if o.exists(): continue
        for k in range(3):
            try:
                with requests.get(u, headers=UA, stream=True, timeout=(20, 120)) as r:
                    r.raise_for_status()
                    with open(z, "wb") as h:
                        for c in r.iter_content(1 << 20): h.write(c)
                d = slim(z); d.to_parquet(o); z.unlink(); print(time.strftime("%H:%M"), o.stem, len(d), flush=True); break
            except Exception as e: print(u[-40:], type(e).__name__, str(e)[:150], flush=True); time.sleep(20)
    print("done", flush=True)


PRE = ("20190601", "20210401", "20210520"); EXAM = ("20240401", "20260630", "20260930")


def live(a, b, until):
    """Campaigns at their first live crawl between a and b. Won = found successful later, or seen live at 100% or more and not found again.
    A campaign that is never found again did not win: failures leave the public lists, winners almost never do (`cover`)."""
    F = [f for f in sorted(D.glob("2*.parquet")) if pd.Timestamp(a) <= pd.Timestamp(f.stem) <= pd.Timestamp(until)]; A = []; fin = {}; seen = set(); top = {}; old = {}
    for f in F:
        d = pd.read_parquet(f); day = pd.Timestamp(f.stem); now = day.timestamp() + 43200; v = d[d.state == "live"]
        for i, s in zip(v.id, v.pledged / v.goal): top[i] = max(top.get(i, 0), s)
        w = d[(d.state == "successful") & (d.deadline < now)].drop_duplicates("id"); before = w.groupby("owner").size()
        if day <= pd.Timestamp(b): n = v[~v.id.isin(seen) & (v.deadline > now) & (v.launched_at < now)].copy(); n["crawl"] = day; n["now"] = now; n["before"] = n.owner.map(before).fillna(0); A.append(n); seen |= set(v.id)
        x = d[(d.state != "live") & d.id.isin(seen)]
        for i, s, u in zip(x.id, x.state, x.usd_pledged): fin.setdefault(i, (s, u))
    q = pd.concat(A, ignore_index=True); q["end"] = [fin.get(i, (None, 0))[0] for i in q.id]; q["end_usd"] = [fin.get(i, (None, np.nan))[1] for i in q.id]; q["top"] = q.id.map(top); q["won"] = ((q.end == "successful") | ((q.top >= 1) & q.end.isna())).astype(int)
    q["days"] = (q.deadline - q.launched_at) / 86400; q["age"] = (q.now - q.launched_at) / 86400; q["gone"] = (q.age / q.days).clip(0, 1); q["share"] = q.pledged / q.goal; q["usd"] = (q.goal * q.static_usd_rate).clip(1); q["main"] = q.cat.str.split("/").str[0].fillna("?"); q["w"] = 1 / np.clip(q.days / 30.4, .05, 1); return q


def cover(q):
    """Winners that were never found finished, by quarter of the crawl; nothing else is counted."""
    k = q[q.top >= 1]; return k.assign(z=k.crawl.dt.to_period("Q").astype(str)).groupby("z").end.apply(lambda s: [len(s), round(float(s.isna().mean()), 3)]).to_dict()


SB = [-1, .001, .01, .05, .1, .2, .3, .5, .75, 1, 1e9]; GB = [-1, .1, .25, .5, .75, 1.01]
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))


def tables(tr, te):
    """Rulers for A: on schedule or not; pledged share by time gone, shrunk. For B: one share, share by category."""
    m = tr.won.mean(); r = lambda k, a, b, n=20: ((g := tr.assign(k=k(tr)).groupby("k").won.agg(["sum", "size"])) is not None) and k(te).map((g["sum"] + n * m) / (g["size"] + n)).fillna(m).values
    s = lambda d: pd.Series((d.share >= d.gone).values, index=d.index); c = lambda d: pd.cut(d.share, SB, right=False, labels=False) * 10 + pd.cut(d.gone, GB, labels=False)
    return dict(onpace=r(s, 0, 0), table=r(c, 0, 0), one=np.full(len(te), m), bycat=r(lambda d: d.main, 0, 0))


def xs(d, running=True):
    """What anybody can see: before the start, and while it runs."""
    L = lambda v: np.log1p(np.clip(v, 0, None)); X = pd.DataFrame(dict(usd=np.log(d.usd), days=d.days, us=(d.country == "US") * 1, gb=(d.country == "GB") * 1, month=pd.to_datetime(d.launched_at, unit="s").dt.month, before=L(d.before), blurb=d.blurb.fillna("").str.len(), name=d.name.fillna("").str.len() if False else d["name"].fillna("").str.len(), lead=L((d.launched_at - d.created_at) / 86400)))
    if running: X["share"] = np.log(d.share + 1e-4); X["gone"] = d.gone; X["age"] = d.age; X["left"] = d.days - d.age; X["pace"] = np.log(d.share + 1e-4) - np.log(d.gone + .02); X["backers"] = L(d.backers_count); X["each"] = L(d.pledged * d.static_usd_rate / np.maximum(d.backers_count, 1)); X["need"] = np.log(np.maximum(d.usd * (1 - d.share), .1) / np.maximum(d["days"] - d.age, .1)); X["pick"] = (d.staff_pick.astype(str).str.lower() == "true") * 1
    for c in CATS: X["c_" + c] = (d.main == c) * 1
    X["sub"] = d["sub"].values; return X


CATS = "art comics crafts dance design fashion film%20&%20video food games journalism music photography publishing technology theater".split()


def fit(tr, te, running=True, seeds=2):
    """Trees; the share won by subcategory comes from the years learned from."""
    import lightgbm as lgb
    m = tr.won.mean(); g = tr.groupby("cat").won.agg(["sum", "size"]); g = np.log((g["sum"] + 30 * m) / (g["size"] - g["sum"] + 30 * (1 - m))); a, b = (d.assign(sub=d.cat.map(g).fillna(np.log(m / (1 - m)))) for d in (tr, te)); A, B = xs(a, running), xs(b, running); par = dict(objective="binary", learning_rate=.03, num_leaves=31, min_data_in_leaf=80, feature_fraction=.7, bagging_fraction=.8, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=6)
    if running: par["monotone_constraints"] = [1 if c in ("share", "backers", "pick", "before") else 0 for c in A]
    M = [lgb.train(dict(par, seed=s), lgb.Dataset(A, tr.won, weight=tr.get("tw")), 500) for s in range(seeds)]; fit.m, fit.cols = M, list(A); return np.mean([x.predict(B) for x in M], 0)


def compare(te, a, b, seed=4, n=1000):
    A, B = ll(te[a], te.won).values, ll(te[b], te.won).values; r = np.random.default_rng(seed); g = lambda i: 100 * (1 - B[i].mean() / A[i].mean()); c = [g(r.integers(0, len(A), len(A))) for _ in range(n)]; return [round(float(g(slice(None))), 2), *np.percentile(c, [2.5, 97.5]).round(2).tolist()]


def add(tr, te):
    te = te.copy(); T = tables(tr, te)
    for k, v in T.items(): te[k] = v
    te["ours"] = fit(tr, te); te["b_ours"] = fit(tr, te, running=False); return te


def grid(q):
    k = pd.DataFrame(dict(s=pd.cut(q.share, SB, right=False).astype(str), g=pd.cut(q.gone, GB).astype(str), won=q.won)); o = [str(x) for x in pd.IntervalIndex.from_breaks(SB, closed="left").astype(str)]; return {a: {b: [len(v), round(float(v.won.mean()), 3)] for b, v in x.groupby("g")} for a, x in sorted(k.groupby("s"), key=lambda z: float(z[0][1:].split(",")[0]))}


def goals(q):
    """What a goal twice as high goes with: over all, inside the same subcategory, and between campaigns of the same creator."""
    from sklearn.linear_model import LogisticRegression
    z = np.log2(q.usd); f = lambda X: round(float(LogisticRegression(C=100, max_iter=500).fit(X, q.won, sample_weight=q.w).coef_[0][0]), 3); D1 = pd.get_dummies(q.cat.fillna("?")).values.astype(float); o = q.assign(z=z)[q.groupby("owner").id.transform("size") >= 2].sort_values(["owner", "now"]); a = o.groupby("owner").first(); b = o.groupby("owner").last(); d = (b.z - a.z); up, dn = d >= 1, d <= -1
    return dict(logodds_per_doubling_all=f(z.values[:, None]), same_subcategory=f(np.c_[z.values, D1]), same_creator=dict(goal_doubled_or_more=[int(up.sum()), round(float(a.won[up].mean()), 3), round(float(b.won[up].mean()), 3)], goal_halved_or_more=[int(dn.sum()), round(float(a.won[dn].mean()), 3), round(float(b.won[dn].mean()), 3)], about_same=[int((~up & ~dn).sum()), round(float(a.won[~up & ~dn].mean()), 3), round(float(b.won[~up & ~dn].mean()), 3)]))


def alike(q, col, bins=None):
    """Share won against other campaigns of the same subcategory, goal band, length band and creator's earlier wins: [n, won, others alike, difference]."""
    k = q.cat.fillna("?") + pd.cut(q.usd, [0, 500, 1000, 2500, 5000, 10000, 25000, 50000, 1e5, 1e12]).astype(str) + pd.cut(q.days, [0, 20, 29, 31, 45, 61]).astype(str) + np.minimum(q.before, 2).astype(str); g = q.won.groupby(k); n = g.transform("size"); e = (g.transform("sum") - q.won) / (n - 1).clip(lower=1); z = q.assign(e=e)[n >= 5]; b = pd.cut(z[col], bins) if bins else z[col]
    return {str(a): [len(v), round(float(v.won.mean()), 3), round(float(v.e.mean()), 3), round(float((v.won - v.e).mean()), 3)] for a, v in z.groupby(b, observed=True)}


HALF = [-1, .01, .05, .1, .15, .2, .25, .3, .4, .5, .75, 1, 1e9]


def report(q, te):
    q = q.copy(); q["lead"] = (q.launched_at - q.created_at) / 86400; q["hr"] = (pd.to_datetime(q.launched_at, unit="s", utc=True).dt.tz_convert("America/New_York").dt.hour // 3) * 3; q["wd"] = pd.to_datetime(q.launched_at, unit="s", utc=True).dt.tz_convert("America/New_York").dt.dayofweek; h = q[q.gone.between(.4, .6)]
    w = lambda g: [len(g), round(float(np.average(g.won, weights=g.w)), 3)]; R = dict(campaigns=len(q), won=w(q)[1], won_unweighted=round(float(q.won.mean()), 3), winners_missing=cover(q), never_found=round(float(q.end.isna().mean()), 3))
    R["naive"] = {k: dict(found_only=round(float((g[g.end.notna()].end == "successful").mean()), 3), true=round(float(g.won.mean()), 3), n=len(g)) for k, g in q.groupby(pd.cut(q.share, [-1, .05, .1, .2, .3, .5, 1, 1e9], right=False).astype(str))}
    R["grid"] = grid(q); R["goal"] = {str(k): w(g) for k, g in q.groupby(pd.cut(q.usd, [0, 1000, 2500, 5000, 10000, 25000, 50000, 1e5, 1e12]), observed=True)}; R["main"] = {k: w(g) for k, g in q.groupby("main")}; R["days"] = {str(k): w(g) for k, g in q.groupby(pd.cut(q.days, [0, 20, 29, 31, 45, 61]), observed=True)}; R["creator_won_before"] = {str(k): w(g) for k, g in q.groupby(pd.cut(q.before, [-1, 0, 1, 4, 1e9]), observed=True)}; R["goals"] = goals(q)
    u = te[te.share < 1]; R["forecast"] = dict(n=len(te), ours_on_table=compare(te, "table", "ours"), ours_on_table_below_100=compare(u, "table", "ours"), ours_on_pace=compare(te, "onpace", "ours"), start_on_one=compare(te, "one", "b_ours"), start_on_category=compare(te, "bycat", "b_ours"), by_year={int(y): compare(g, "table", "ours", n=50)[0] for y, g in te.groupby(te.crawl.dt.year)}, bands=[[lo, hi, len(v), round(float(v.ours.mean()), 3), round(float(v.won.mean()), 3)] for lo, hi in zip([0, .02, .1, .25, .4, .6, .75, .9, .98], [.02, .1, .25, .4, .6, .75, .9, .98, 1.01]) for v in [u[(u.ours >= lo) & (u.ours < hi)]] if len(v)], start_bands=[[lo, hi, len(v), round(float(v.b_ours.mean()), 3), round(float(v.won.mean()), 3)] for lo, hi in zip([0, .1, .25, .4, .6, .75, .9], [.1, .25, .4, .6, .75, .9, 1.01]) for v in [te[(te.b_ours >= lo) & (te.b_ours < hi)]] if len(v)]); R["draft_days"] = alike(q, "lead", [-1, 1, 3, 7, 14, 30, 60, 120, 365, 1e9]); R["draft_days_first_timers"] = alike(q[q.before == 0], "lead", [-1, 1, 3, 7, 14, 30, 60, 120, 365, 1e9]); R["hour_us"] = alike(q[q.country == "US"], "hr"); R["weekday"] = alike(q, "wd"); R["half_time"] = {str(a): [len(v), round(float(v.won.mean()), 3)] for a, v in h.groupby(pd.cut(h.share, HALF, right=False), observed=True)}
    late = q[q.gone >= .25]; R["under_10_after_a_quarter"] = w(late[late.share < .1]); m = 1 - q[q.top >= 1].groupby(q.crawl.dt.to_period("Q").astype(str)).end.apply(lambda s: s.isna().mean()); seen = (q.end == "successful") / q.crawl.dt.to_period("Q").astype(str).map(m); R["won_other_way"] = dict(all=round(float(np.average(seen, weights=q.w)), 3), half_time={str(a): round(float(seen[v.index].mean()), 3) for a, v in h.groupby(pd.cut(h.share, HALF, right=False), observed=True)}); return R


def exam():
    """Opened once: campaigns first seen live April 2024 to June 2026. Each year is forecast from practice and from campaigns that ended before that year."""
    f = Path("research/kick/exam.json"); assert not f.exists(), "already opened"; old = live(*PRE); q = live(*EXAM); L = []
    for y in (2024, 2025, 2026):
        cut = pd.Timestamp(y, 1, 1); tr = pd.concat([old, q[pd.to_datetime(q.deadline, unit="s") < cut]], ignore_index=True); tr["tw"] = .5 ** ((cut - tr.crawl).dt.days / 730); L.append(add(tr, q[q.crawl.dt.year == y]))
    te = pd.concat(L); te.to_parquet(D / "exam.parquet"); R = report(q, te); f.write_bytes(json.dumps(R, indent=1).encode()); print("\n".join(f"{k}: {v}" for k, v in R.items()))


def practice():
    q = live(*PRE); q.to_parquet(D / "practice_live.parquet"); cut = pd.Timestamp("2020-07-01"); tr = q[pd.to_datetime(q.deadline, unit="s") < cut]; te = add(tr, q[q.crawl >= cut]); R = report(q, te); Path("research/kick/practice.json").write_bytes(json.dumps(R, indent=1).encode()); print("\n".join(f"{k}: {v}" for k, v in R.items())); print(dict(sorted(zip(fit.cols, fit.m[0].feature_importance("gain").round()), key=lambda z: -z[1])[:14]))


def coverage():
    """The only thing looked at in the exam years before the claims: are winners found again?"""
    q = live(*EXAM); print(cover(q))


def tips(q=None):
    """Do the usual tips survive inside the same creator? Two campaigns in a row: change of the outcome on change of the choice, with a constant for "the second time". Not planned; done after the exam to break claims 8, 9, 11 and 12."""
    out = {}
    for name, q in (("2024-2026", pd.read_parquet(D / "exam.parquet")), ("2019-2021", pd.read_parquet(D / "practice_live.parquet"))):
        q = q.sort_values(["owner", "launched_at"]).copy(); l = pd.to_datetime(q.launched_at, unit="s", utc=True).dt.tz_convert("America/New_York"); d = (q.launched_at - q.created_at) / 86400
        F = {"goal half as high": -np.log2(q.usd), "30 days instead of 60": -(q.days / 30), "morning (6 to 11) instead of afternoon or evening (15 to 23), US": pd.Series(np.where(l.dt.hour.between(6, 11), 1., np.where(l.dt.hour.between(15, 23), 0., np.nan)), index=q.index).where(q.country == "US"), "Tuesday instead of the weekend": pd.Series(np.where(l.dt.dayofweek == 1, 1., np.where(l.dt.dayofweek >= 5, 0., np.nan)), index=q.index), "draft of 30 days or more instead of 7 or less": pd.Series(np.where(d >= 30, 1., np.where(d <= 7, 0., np.nan)), index=q.index)}; g = q.groupby("owner"); X = pd.DataFrame({k: v.groupby(q.owner).diff() for k, v in F.items()}); dy = g.won.diff(); lost = g.won.shift() == 0; R = {}
        size = np.log2(q.usd).groupby(q.owner).diff(); gap = (q.days / 30).groupby(q.owner).diff()
        for k in F:
            for who, m in (("all", dy.notna()), ("after a failure", dy.notna() & lost), ("after a win", dy.notna() & ~lost)):
                i = m & X[k].notna(); base = [np.ones(i.sum()), X[k][i]] + ([] if "goal" in k else [size[i].clip(-6, 6)]) + ([] if "days" in k and "instead of 60" in k else [gap[i]]); A = np.column_stack(base); y = dy[i].values.astype(float); b, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ b; C = np.linalg.inv(A.T @ A); s = np.sqrt((C @ (A.T * e ** 2) @ A @ C)[1, 1]); R[f"{k} | {who}"] = [int(i.sum()), int((X[k][i] != 0).sum()), round(100 * float(b[1]), 1), round(196 * float(s), 1)]
        Z = np.column_stack([np.ones(len(q)), pd.get_dummies(q.cat.fillna("?")).values[:, 1:].astype(float), np.log2(q.usd), np.log1p(q.before)])      # different people: same subcategory, goal and earlier wins held equal
        for k, v in F.items():
            i = v.notna().values; A = np.column_stack([v[i].astype(float), Z[i] if "goal" not in k else np.delete(Z[i], -2, 1)]); y = q.won.values[i].astype(float); b, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ b; C = np.linalg.pinv(A.T @ A); s = np.sqrt((C @ (A.T * e ** 2) @ A @ C)[0, 0]); R[f"{k} | different people"] = [int(i.sum()), None, round(100 * float(b[0]), 1), round(196 * float(s), 1)]
        out[name] = R
    m = q = pd.read_parquet(D / "exam.parquet"); z = q.crawl.dt.to_period("Q").astype(str) + q.main; k = q.top >= 1; miss = q[k].groupby(z[k]).end.apply(lambda s: (s.isna().sum() + 1) / (len(s) + 20)); seen = (q.end == "successful") / (1 - z.map(miss).fillna(.05)); out["won, corrected by quarter and category"] = dict(all=round(float(np.average(seen, weights=q.w)), 3), games=round(float(np.average(seen[q.main == "games"], weights=q.w[q.main == "games"])), 3)); Path("research/kick/tips.json").write_bytes(json.dumps(out, indent=1).encode()); print("\n".join(f"{a}: {b}" for n in out for a, b in [(n, "")] + list(out[n].items())))


def seal(day="20261214"):
    """Forward test: chances for all campaigns live on the last crawl, from what had ended before. Outcomes come with the crawls of January to March 2027 (`score`)."""
    import hashlib
    f = Path(f"ledger/kick_{day}.json"); assert not f.exists(), "sealed already"; tr = pd.concat([live(*PRE), pd.read_parquet(D / "exam.parquet")], ignore_index=True); cut = pd.Timestamp(day); tr = tr[tr.deadline < pd.Timestamp("20260831").timestamp()].copy(); tr["tw"] = .5 ** ((cut - tr.crawl).dt.days / 730)
    d = pd.read_parquet(D / f"{day}.parquet"); w = d[(d.state == "successful")].groupby("owner").size(); now = cut.timestamp() + 43200; q = d[(d.state == "live") & (d.deadline > now) & (d.launched_at < now)].copy(); q["now"] = now; q["crawl"] = cut; q["before"] = q.owner.map(w).fillna(0); q["days"] = (q.deadline - q.launched_at) / 86400; q["age"] = (now - q.launched_at) / 86400; q["gone"] = (q.age / q.days).clip(0, 1); q["share"] = q.pledged / q.goal; q["usd"] = (q.goal * q.static_usd_rate).clip(1); q["main"] = q.cat.str.split("/").str[0].fillna("?"); q["w"] = 1.; tr["won"] = tr.won.astype(int); T = dict(table=tables(tr, q.assign(won=0))["table"]); q["ours"] = fit(tr, q); O = {i: [round(float(a), 4), round(float(b), 4), round(float(s), 3)] for i, a, b, s in zip(q.id, q.ours, T["table"], q.share)}; u = q.share < 1
    f.write_bytes(json.dumps(dict(made=time.strftime("%Y-%m-%d %H:%M"), rule="won = found successful, or seen live at 100% or more and never found again; columns: ours, table, pledged share", expect=dict(campaigns=len(q), below_100=int(u.sum()), will_make_it_below_100=round(float(q.ours[u].sum())), all=round(float(q.ours.sum()))), chances=O)).encode()); print(json.loads(f.read_text())["expect"], hashlib.sha256(f.read_bytes()).hexdigest())


def score(day="20261214", until="20270331"):
    """After the crawls up to March 2027 are loaded (`get 2027 2027`): the sealed chances against what came."""
    S = json.loads(Path(f"ledger/kick_{day}.json").read_text())["chances"]; q = live(day, day, until); q = q[q.id.isin(S)].copy(); q["ours"] = [S[i][0] for i in q.id]; q["table"] = [S[i][1] for i in q.id]; u = q[q.share < 1]; print("campaigns", len(q), "winners missing", cover(q), "below 100%: said", round(float(u.ours.sum())), "came", int(u.won.sum()), "of", len(u), "less error than the table", compare(u, "table", "ours"))


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
