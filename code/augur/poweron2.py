"""F319, second part: the same count for Nova Scotia Power and Rocky Mountain Power, whose maps give no outage numbers. Plan: research/poweron/PLAN.md
python -m augur.poweron2 read ns|rmp [part of parts]      copies of the map -> one row per outage and state, like augur/poweron.py"""
import json, re, subprocess, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from .poweron import COLS, D

FILES = {"ns": ["data/outages.json"], "rmp": ["maplistUT.json", "maplistWY.json", "maplistID.json"]}; MT = ZoneInfo("America/Denver"); BEFORE = re.compile(r"(\d\d?):(\d\d) ([AP]M) on (\d\d?)/(\d\d?)")


def point(s):
    """first point of an encoded line"""
    out, i = [], 0
    for _ in range(2):
        r = k = 0
        while True:
            b = ord(s[i]) - 63; i += 1; r |= (b & 31) << k; k += 5
            if b < 32: break
        out.append(~(r >> 1) if r & 1 else r >> 1)
    return out[0] / 1e5, out[1] / 1e5


def iso(v):
    try: return int(datetime.strptime(v, "%Y-%m-%dT%H:%M:%S%z").timestamp())
    except (ValueError, TypeError): return None


def mountain(v, now):
    """'Before 11:00 AM on 12/25' without a year: the year that lies closest to the copy"""
    m = BEFORE.search(v or "")
    if not m: return None
    h = int(m[1]) % 12 + 12 * (m[3] == "PM"); best = None
    for y in {datetime.fromtimestamp(now, MT).year + k for k in (-1, 0, 1)}:
        try: t = int(datetime(y, int(m[4]), int(m[5]), h, int(m[2]), tzinfo=MT).timestamp())
        except ValueError: continue
        if best is None or abs(t - now) < abs(best - now): best = t
    return best


def ns(L, now):
    out = []
    for o in L:
        d = o["desc"]; g = o.get("geom") or {}; p = (g.get("p") or g.get("a") or [None])[0]
        if not p: continue
        la, lo = point(p)
        for q in (d.get("outages") or [d]) if d.get("cluster") else [d]:
            c = q.get("cust_a") or {}; s = iso(q.get("start"))
            if s: out.append((s, iso(q.get("etr")), None, None, "", q.get("cause") or "", c.get("val"), la, lo, "", "masked" if c.get("masked") else ""))
    return out


def rmp(L, now):
    out = []
    for o in L.get("outages") or []:
        s = mountain(o.get("reported"), now); many = (o.get("outCount") or 1) > 1
        if s or many: out.append((s or 0, None if many else mountain(o.get("etr"), now), None, None, o.get("crewStatus") or "", o.get("cause") or "", o.get("custOut"), o.get("latitude"), o.get("longitude"), o.get("zip") or "", "group" if many else ""))
    return out


def read(which, part=0, parts=1):
    git = ["git", "-C", str(D / f"{which}.git")]; every = np.array(sorted(int(x) for x in subprocess.run(git + ["log", "--format=%ct"], capture_output=True, text=True).stdout.split())); part, parts = int(part), int(parts); rows, tag, t0 = [], 0, time.time()
    for f in FILES[which]:
        V = [x.split() for x in subprocess.run(git + ["log", "--reverse", "--format=%ct %H", "--", f], capture_output=True, text=True).stdout.split("\n") if x]; n = len(V); a, b = n * part // parts, n * (part + 1) // parts; V = V[a:b]; p = subprocess.Popen(git + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE); live = {}; bad = 0
        for k, (t, h) in enumerate(V):
            t = int(t); p.stdin.write(f"{h}:{f}\n".encode()); p.stdin.flush(); head = p.stdout.readline().split()
            if head[-1] == b"missing": bad += 1; continue
            raw = p.stdout.read(int(head[2])); p.stdout.read(1)
            try: L = (ns if which == "ns" else rmp)(json.loads(raw), t)
            except (ValueError, KeyError, IndexError, TypeError, AttributeError): bad += 1; continue
            before = int(every[np.searchsorted(every, t) - 1]) if t > every[0] else t; at = {}; used = set()          # the last copy before this one, changed or not
            for i, q in live.items(): at.setdefault(q[2][0], []).append(i)
            for s in L:
                c = [(abs(live[i][2][7] - s[7]) + .7 * abs(live[i][2][8] - s[8]), i) for i in at.get(s[0], ()) if i not in used]; d, i = min(c, default=(9, None))
                if d < .045:
                    used.add(i); q = live[i]
                    if q[2] != s: rows.append((q[3], *q[2], q[0], before, t, 1)); live[i] = [t, t, s, q[3]]
                else: tag += 1; i = f"{which}{part}-{f[-7:-5]}-{tag}"; live[i] = [t, t, s, i]; used.add(i)
            for i in [i for i in live if i not in used]: q = live.pop(i); rows.append((q[3], *q[2], q[0], before, t, 0))
            if k % 2000 == 0: print(f, k, len(V), len(live), len(rows), round(time.time() - t0), "s", flush=True)
        rows += [(q[3], *q[2], q[0], q[0], None, 2) for q in live.values()]; p.stdin.close(); print(f, len(V), "copies,", bad, "unreadable", flush=True)
    x = pd.DataFrame(rows, columns=COLS + ["seen", "last", "next", "end"])
    for c in ("lat", "lon", "cust", "auto", "eta"): x[c] = pd.to_numeric(x[c], errors="coerce")
    x.to_parquet(D / f"{which}_states_{part}.parquet"); print(which, part, "states", len(x), "outages", x.id.nunique(), round(time.time() - t0), "s")


SPAN = {"ns": ("2021-01-01", "2026-12-24"), "rmp": ("2023-08-20", "2026-12-24")}; NOT = "planned|maintenance|shutoff|de-energ|safety settings"


def outages(which):
    """the main sample for one company: five customers or more, first seen within an hour of the start, unplanned, promise at least 30 minutes ahead, end known"""
    from .poweron import cases, link
    f = D / f"{which}_states.parquet"
    if not f.exists(): pd.concat([pd.read_parquet(p) for p in sorted(D.glob(f"{which}_states_*.parquet"))]).to_parquet(f)
    z = cases(which, *SPAN[which]); x = pd.read_parquet(f, columns=["id", "seen", "cause", "lat", "lon", "flag"]); z["raw"] = z.id.map(x.drop_duplicates(["id", "cause"]).groupby("id").cause.agg("|".join)).str.lower(); z["lost"] = False; g = x[x.flag == "group"]; single = ~z.id.isin(set(g.id))
    if len(g):                                                    # a mark for several outages appears or changes within 5 km as this one goes: its end is not known
        G = {t: (q.lat.values, q.lon.values) for t, q in g.groupby("seen")}; z["lost"] = [t in G and bool((np.hypot((G[t][0] - la) * 111, (G[t][1] - lo) * 85) <= 5).any()) for t, la, lo in zip(z.hi, z.lat, z.lon)]; z.loc[z.lost, "known"] = False
    z = link(z[single].reset_index(drop=True)); ok = z.t0.notna() & (z.born - z.start).between(-600, 3600) & ~z.raw.str.contains(NOT); n = dict(first_seen=int(len(z)), promised_unplanned=int(ok.sum()), of_those_end_unknown=round(float((~z.known[ok]).mean()), 3), five_or_more=int((ok & z.known & (z.cust >= 5) & (z.flag != "masked")).sum())); return z[ok & z.known], n


def pieces(m, z, km=30, late=7200):
    """a mark can break into several with the same start: over when the last one with the same start (2 minutes) within `km` that was on the map with it, or came at most `late` seconds after it went, is over"""
    z = z.sort_values("start").reset_index(drop=True); S = z.start.values.astype(float); L, H, n = [], [], []
    for st, la, lo, a, l, h in zip(m.start, m.lat, m.lon, m.born, m.lo, m.hi):
        i, j = np.searchsorted(S, [st - 120, st + 121]); g = z.iloc[i:j]; d = np.hypot((g.lat.values - la) * 111, (g.lon.values - lo) * 85); g = g[(d <= km) & (g.hi.fillna(g.lo).values >= a) & (g.born.values <= h + late)]; e = g.hi.fillna(g.lo); k = e.values.argmax() if len(g) else 0; more = len(g) and e.values[k] > h; L.append(g.lo.values[k] if more else l); H.append(e.values[k] if more else h); n.append(len(g))
    return m.assign(lo=L, hi=H, pieces=n)


def broken(which):
    from .poweron import cases, table
    z, _ = outages(which); m = z[(z.cust >= 5) & (z.flag != "masked")]; A = cases(which, *SPAN[which]); size = lambda q: pd.cut(q.cust, [4, 99, 999, 1e9], labels=["5-99", "100-999", "1000+"]).astype(str); out = {}
    for km in (0, 3, 10, 30): q = pieces(m, A, km) if km else m.assign(pieces=1); t = table(q.assign(s=size(q)), "s").set_index("k").kept.to_dict(); out[km] = dict(all=float(table(q).kept[0]), **t, more_pieces=round(float((q.pieces > 1).mean()), 3), big_more=round(float((q.pieces > 1)[q.cust >= 1000].mean()), 3)); print(which, km, out[km], flush=True)
    return out


def exam(which):
    from pathlib import Path
    from .poweron import moves, table
    z, n = outages(which); m = z[(z.cust >= 5) & (z.flag != "masked")].copy(); small = z[~z.id.isin(set(m.id))]; over = (m.lo + m.hi) / 2; w = m.etor - m.t0; ratio = (over - m.t0) / w; q = moves(m, which); q["over"] = (q.lo + q.hi) / 2; q["kept"] = q.over <= q.etor; days = pd.to_datetime(m.t0, unit="s").dt.floor("D"); K = pd.DataFrame(dict(d=days, k=over <= m.etor)); B = K.groupby("d").k.agg(["sum", "size"]); r = np.random.default_rng(1); i = r.integers(0, len(B), (500, len(B))); boot = B["sum"].values[i].sum(1) / B["size"].values[i].sum(1); size = pd.cut(m.cust, [4, 99, 999, 1e9], labels=["5-99", "100-999", "1000+"])
    R = dict(sample=n, all=table(m).iloc[0].to_dict(), range95=np.percentile(boot, [2.5, 97.5]).round(3).tolist(), by_size=table(m.assign(s=size.astype(str)), "s").to_dict("records"), small=table(small).iloc[0].to_dict() if len(small) else None, second={int(k): [int(v["size"]), round(v["mean"], 3)] for k, v in q[q.n <= 4].groupby("n").kept.agg(["size", "mean"]).iterrows()}, moves_later=round(float((q.etor > q.before)[q.before.notna()].mean()), 3), last_time_kept=round(float((over <= m.finaletor).mean()), 3), ratio={str(k): round(float(ratio.quantile(k)), 2) for k in (.25, .5, .8, .9)}, twice=round(float((ratio <= 2).mean()), 3), three=round(float((ratio <= 3).mean()), 3), by_year={int(y): [int(g.size), round(float(g.mean()), 3)] for y, g in (over <= m.etor).groupby(pd.to_datetime(m.t0, unit="s").dt.year)}, late_done={h: round(float(((over - m.etor)[over > m.etor] <= 3600 * h).mean()), 3) for h in (1, 2, 4, 8, 12, 24)})
    b = {x["k"]: x["kept"] for x in R["by_size"]}; e = R["ratio"]; R["claims"] = dict(A=.5 <= R["all"]["kept"] <= .8, B=b.get("1000+", 1) <= b["5-99"] - .05, C=R["second"].get(2, [0, 1])[1] < R["second"][1][1], D=R["last_time_kept"] >= .85, E=.4 <= e["0.5"] <= .9 and 1.2 <= e["0.8"] <= 2.6 and 1.8 <= e["0.9"] <= 4.5, F=.72 <= R["twice"] <= .9)
    R = json.loads(json.dumps(R, default=lambda v: v.item() if hasattr(v, "item") else str(v))); Path(f"research/poweron/EXAM_{which}.json").write_text(json.dumps(R, indent=1), encoding="utf8"); [print(k, v) for k, v in R.items()]


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
