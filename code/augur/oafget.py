"""Official aftershock forecasts and the quakes that followed, from the public USGS catalog (ComCat).

  python -m augur.oafget forecasts     every quake with an official aftershock forecast, and the versions nearest to fixed waiting times
  python -m augur.oafget deleted       the forecasts that were taken out of the archive (after "forecasts"); a normal search does not show them
  python -m augur.oafget catalog       US earthquakes since 2000 (magnitude 2.5 or more where the network sees them)
  python -m augur.oafget world         earthquakes of magnitude 4.5 or more worldwide since 2010 (only if the file is not there yet)
"""
import json, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA

D = DATA / "oaf"
API = "https://earthquake.usgs.gov/fdsnws/event/1/query?"
H = {"User-Agent": "ResearchClient/1.0"}
WAITS = [0.014, 0.25, 1, 3, 7, 14, 30]                 # days after the quake: 20 minutes, 6 hours, 1, 3, 7, 14 and 30 days
BOX = {"conus": (24.5, 50, -130, -65, 2.5), "alaska": (50, 72, -180, -130, 2.9), "alaska2": (50, 60, 170, 180, 2.9), "caribbean": (16.5, 20.5, -69.5, -62.5, 2.9), "hawaii": (18, 23.5, -161, -154, 2.5), "marianas": (11, 21.5, 141.5, 149, 3.9)}


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60) as r: time.sleep(.25); return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 204): return None
            time.sleep(10 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    print("gave up", url[:140], flush=True)


def save(url, p):
    if p.exists() and p.stat().st_size > 0: return True
    b = get(url)
    if b: p.write_bytes(b); return True
    return False


def forecasts():
    import csv, io
    b = get(API + "producttype=oaf&starttime=2015-01-01&format=csv&orderby=time-asc"); (D / "events.csv").write_bytes(b)
    ids = [r["id"] for r in csv.DictReader(io.StringIO(b.decode("utf8")))]
    with ThreadPoolExecutor(2) as x: list(x.map(lambda i: save(API + f"eventid={i}&format=geojson&includesuperseded=true", D / f"detail/{i}.json"), ids))
    jobs = []
    for i in ids:
        p = D / f"detail/{i}.json"
        if not p.exists(): continue
        j = json.loads(p.read_text(encoding="utf8")); t0 = j["properties"]["time"]; V = [v for v in j["properties"]["products"]["oaf"] if "forecast.json" in v["contents"]]; V.sort(key=lambda v: v["updateTime"]); take = {}
        for w in WAITS:                                # the first version made at or after the waiting time, not later than half as long again (or 3 hours)
            for v in V:
                a = (v["updateTime"] - t0) / 864e5
                if w * .9 <= a <= max(w * 1.6, w + .125): take[v["updateTime"]] = v; break
        for n, (u, v) in enumerate(take.items()):
            jobs.append((v["contents"]["forecast.json"]["url"], D / f"fc/{i}_{u}.json"))
            if n == 0 and "forecast_data.json" in v["contents"]: jobs.append((v["contents"]["forecast_data.json"]["url"], D / f"fc/{i}_{u}_data.json"))
    print(len(ids), "quakes,", len(jobs), "files", flush=True)
    with ThreadPoolExecutor(2) as x: ok = list(x.map(lambda q: save(*q), jobs))
    print("done", sum(ok), "of", len(ok), flush=True)


def versions(i, folder):
    """Files to fetch for one quake: the versions nearest to the waiting times."""
    p = D / f"{folder}/{i}.json"
    if not p.exists(): return []
    j = json.loads(p.read_text(encoding="utf8")); t0 = j["properties"]["time"]; V = sorted([v for v in j["properties"]["products"].get("oaf", []) if "forecast.json" in v["contents"]], key=lambda v: v["updateTime"]); take = {}
    for w in WAITS:
        for v in V:
            a = (v["updateTime"] - t0) / 864e5
            if w * .9 <= a <= max(w * 1.6, w + .125): take[v["updateTime"]] = v; break
    if V: take[V[0]["updateTime"]] = V[0]              # and always the first one
    return [(v["contents"]["forecast.json"]["url"], D / f"fcdel/{i}_{u}.json") for u, v in sorted(take.items())] + [(V[0]["contents"]["forecast_data.json"]["url"], D / f"fcdel/{i}_{V[0]['updateTime']}_data.json") for _ in V[:1] if "forecast_data.json" in V[0]["contents"]]


def deleted(part=0, of=1):
    import csv, io
    (D / "deldetail").mkdir(exist_ok=True); (D / "fcdel").mkdir(exist_ok=True); p = D / "events_deleted.csv"; save(API + "producttype=oaf&includedeleted=true&starttime=2025-01-01&format=csv&orderby=time-asc", p); live = {r["id"] for r in csv.DictReader(io.StringIO((D / "events.csv").read_text(encoding="utf8")))}
    ids = [r["id"] for r in csv.DictReader(io.StringIO(p.read_text(encoding="utf8"))) if r["id"] not in live][int(part)::int(of)]; n = 0
    for i in ids:
        save(API + f"eventid={i}&format=geojson&includesuperseded=true", D / f"deldetail/{i}.json"); n += sum(save(*q) for q in versions(i, "deldetail"))
    print("part", part, len(ids), "quakes", n, "files", flush=True)


def catalog():
    jobs = []
    for k, (a, b, c, d, m) in BOX.items():
        for y in range(2000, 2027):
            for q in range(1, 13, 3):
                e = f"{y + (q == 10)}-{(q + 3) if q < 10 else 1:02d}-01"
                jobs.append((API + f"format=csv&starttime={y}-{q:02d}-01&endtime={e}&minlatitude={a}&maxlatitude={b}&minlongitude={c}&maxlongitude={d}&minmagnitude={m}&eventtype=earthquake&orderby=time-asc&limit=20000", D / f"cat/{k}_{y}_{q:02d}.csv"))
    with ThreadPoolExecutor(2) as x: ok = list(x.map(lambda q: save(*q), jobs))
    print("catalog", sum(ok), "of", len(ok), flush=True)


def world():
    import io, pandas as pd
    p = DATA / "quakes/m45_2010_2026.parquet"
    if p.exists(): print("already there"); return
    p.parent.mkdir(parents=True, exist_ok=True); M = pd.date_range("2010-01-01", pd.Timestamp.now(), freq="MS"); Q = [pd.read_csv(io.BytesIO(get(API + f"format=csv&starttime={a:%Y-%m-%d}&endtime={a + pd.offsets.MonthBegin(1):%Y-%m-%d}&minmagnitude=4.5&eventtype=earthquake&orderby=time-asc&limit=20000")), usecols=["time", "latitude", "longitude", "depth", "mag"]) for a in M]
    q = pd.concat(Q, ignore_index=True); q["time"] = pd.to_datetime(q.time, format="ISO8601"); q.to_parquet(p); print(len(q))


if __name__ == "__main__": {"forecasts": forecasts, "catalog": catalog, "world": world, "deleted": deleted}[sys.argv[1]](*sys.argv[2:])
