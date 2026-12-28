"""F410. Rows of single homes out of the 3.6 GB worker-day file, by byte ranges (the file is sorted by home). No names in it, only system numbers."""
import io, os, sys, time, urllib.error, urllib.request
import pandas as pd

B = "https://data.cms.gov/sites/default/files/"
U = {"2020Q2": B + "2023-05/f61b8bd0-c4d4-4d18-835f-c1a57c723659/PBJ_employeedetail_CY2020Q2.csv",
     "2020Q3": B + "2023-05/0d9eec4f-2fc4-4af1-8cc9-de66d182f66b/PBJ_employeedetail_CY2020Q3.csv",
     "2020Q4": B + "2023-05/67d9a38e-8ef4-43ba-8785-f344d2e1d66e/PBJ_employeedetail_CY2020Q4_0.csv",
     "2021Q1": B + "2023-05/b432a28e-bdc6-4020-9b5c-72c6625bc302/PBJ_employeedetail_CY2021Q1_0.csv",
     "2021Q2": B + "2023-05/3abaf7b3-5dea-41bc-bc3f-99f0406531d9/PBJ_employeedetail_CY2021Q2.csv",
     "2021Q3": B + "2023-05/5aff92dc-fa72-47dd-b438-a5b4791666db/PBJ_employeedetail_CY2021Q3.csv",
     "2021Q4": B + "2023-04/87d0cbf1-a0c8-4058-aa9e-70e8e982db9e/PBJ_employeedetail_CY2021Q4.csv",
     "2022Q1": B + "2023-05/d1804d50-aea7-4573-bd63-1b7c47b82d12/PBJ_employeedetail_CY2022Q1.csv",
     "2022Q2": B + "2023-05/1457ac40-92cb-4155-830b-e6819c0e70c9/PBJ_employeedetail_CY2022Q2.csv",
     "2022Q3": B + "2023-04/PBJ_employeedetail_CY2022Q3.csv",
     "2022Q4": B + "2023-04/PBJ_employeedetail_CY2022Q4.csv",
     "2023Q1": B + "2023-06/0ff00eb9-e032-49ab-9f19-5f6e0977321f/PBJ_employeedetail_CY2023Q1.csv",
     "2023Q2": B + "2023-10/227f42ad-b125-475d-abf1-6ecf3c53e086/PBJ_employeedetail_CY2023Q2.csv",
     "2023Q3": B + "2024-01/009f82da-932f-4daf-82dc-25f33b655a45/PBJ_employeedetail_CY2023Q3.csv",
     "2023Q4": B + "2024-04/b84e5743-bd7b-4870-bc5d-90926e0f8553/PBJ_employeedetail_CY2023Q4.csv",
     "2024Q1": B + "2024-07/de75a2ea-6ec2-4166-9f6b-6ac3ffd009b4/PBJ_employeedetail_CY2024Q1.csv",
     "2024Q2": B + "2024-10/a284dec3-92da-4de4-a1a2-3c91e15c43e7/PBJ_employeedetail_CY2024Q2.csv",
     "2024Q3": B + "2025-01/6de27774-59d8-482b-ba01-99c6e9ec4f4b/PBJ_employeedetail_CY2024Q3.csv",
     "2024Q4": B + "2025-04/87d7dc06-d0f9-4c3b-b065-807448ee76c5/PBJ_employeedetail_CY2024Q4.csv",
     "2025Q1": B + "2025-07/e7273343-a91d-496d-9b5a-5e9ed83bc004/PBJ_employeedetail_CY2025Q1.csv",
     "2025Q2": B + "2025-10/5fff5702-1bf6-4175-87c3-2cac6ec76d98/PBJ_employeedetail_CY2025Q2.csv",
     "2025Q3": B + "2026-01/0855891b-fbdb-4598-a0ac-4642cef19e42/PBJ_employeedetail_CY2025Q3.csv",
     "2025Q4": B + "2026-04/578ad799-62c0-49be-ac83-9c3938d483c6/PBJ_employeedetail_CY2025Q4.csv",
     "2026Q1": B + "2026-07/075d677a-54d9-4281-bb50-404c6c38c06a/PBJ_employeedetail_CY2026Q1.csv",
     "2026Q2": B + "2026-10/4fd2a9be-24a7-4999-b1d7-252866ef96f5/PBJ_employeedetail_CY2026Q2.csv"}
C = ["home", "state", "q", "date", "id", "job", "ctr", "hrs", "note"]


LAST = [0.0]; N = {}


def rng(u, a, b):
    """one request at a time, two seconds apart; waits when the server asks for it"""
    for k in range(6):
        time.sleep(max(0, 2 - (time.time() - LAST[0]))); LAST[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ResearchClient/1.0", "Range": f"bytes={a}-{b}"}), timeout=120) as r: return r.read(), int(r.headers["Content-Range"].split("/")[1])
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = min(int(e.headers.get("Retry-After") or 300), 1800); print(time.strftime("%H:%M:%S"), "server asks to wait", w, flush=True); time.sleep(w)
    raise RuntimeError("still 429")


def key(u, x):
    t = rng(u, x, x + 400)[0].decode("latin-1"); return t[t.index("\n") + 1:].split(",")[0].strip('"')


KNOWN = {}


def home(q, h):
    """guess the place from the homes before it (weighted by their nurse hours), then close in; keys seen are remembered per file"""
    u = U[q]; K = KNOWN.setdefault(q, {})
    if not K:
        K[0] = ""; K[rng(u, 0, 10)[1]] = "~"; d = pd.read_parquet(f"AUGUR_DATA/nursing/day/{q}.parquet", columns=["home", "rn", "lpn", "cna"]); w = d.groupby("home")[["rn", "lpn", "cna"]].sum().sum(axis=1).sort_index(); N[q] = (w.cumsum() / w.sum())
    n = max(K); c = N[q]; g = float(c[c.index < h].iloc[-1]) if (c.index < h).any() else 0.0; step = 3_000_000
    for t in range(40):
        lo = max(x for x, k in K.items() if k < h); hi = min(x for x, k in K.items() if k >= h)
        if hi - lo <= 1_500_000: break
        def f(k): return 0.0 if k == "" else 1.0 if k == "~" else float(c[c.index <= k].iloc[-1]) if (c.index <= k).any() else 0.0
        fl, fh = f(K[lo]), f(K[hi]); m = lo + (hi - lo) * min(max((g - fl) / max(fh - fl, 1e-9), .02), .98); m = int((lo + hi) / 2 if t > 12 else m - 400_000 if t % 2 == 0 else m + 400_000); m = min(max(m, lo + 100_000), hi - 100_000); K[m] = key(u, m)
    t = b""; a = lo
    while True:
        t += rng(u, a, min(a + step, n) - 1)[0]; a += step; e = t.rstrip(b"\n").rsplit(b"\n", 2); last = e[-2].split(b",")[0].strip(b'"').decode(); K[a - 300] = key_of(t) if a < n else "~"
        if last > h or a >= n: break
    if a >= n: K.pop(a - 300, None)
    d = pd.read_csv(io.BytesIO(t[t.index(b"\n") + 1:t.rindex(b"\n")]), header=None, names=C, dtype={"home": str, "note": str, "ctr": str}); return d[d.home == h].reset_index(drop=True)


def key_of(t): return t.rstrip(b"\n").rsplit(b"\n", 2)[-2].split(b",")[0].strip(b'"').decode()


def compare(q, a, b):
    x, y = home(q, a), home(q, b); K = ["date", "job", "hrs"]; sx = x.groupby(K).size(); sy = y.groupby(K).size(); both = pd.concat([sx, sy], axis=1).fillna(0).min(axis=1).sum(); ix, iy = set(x.id), set(y.id)
    p = x[x.id.isin(iy)].merge(y, on=["date", "id", "job"], suffixes=("", "2")); return dict(q=q, a=a, b=b, rows_a=len(x), rows_b=len(y), same_day_job_hours=int(both), workers_a=len(ix), workers_b=len(iy), same_numbers=len(ix & iy), same_number_day_job=len(p), and_same_hours=int((p.hrs == p.hrs2).sum())), x, y


O = "AUGUR_DATA/nursing/copy/"


def get(q, h):
    f = f"{O}w_{q}_{h}.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    for k in range(4):
        try: d = home(q, h); d.to_parquet(f); return d
        except Exception as e: err = e; time.sleep(10 * (k + 1))
    print("FAILED", q, h, err, flush=True); return None


def owners():
    """whose workers are they: share of the hours by numbers the home also had in the quarter before or after"""
    P = pd.concat([pd.read_csv(O + "pairs.csv", dtype=dict(a=str, b=str)), pd.read_csv(O + "pairs_2026Q2.csv", dtype=dict(a=str, b=str))]); P = P[(P.odd_same >= 20) | ((P.odd_same >= 10) & (P.same >= .8 * P.days))]; P = P[P.q >= "2020Q3"]
    Q = sorted(U); bad = {(h, r.q) for r in P.itertuples() for h in (r.a, r.b)}; need = set()
    for r in P.itertuples():
        i = Q.index(r.q)
        for h in (r.a, r.b): need |= {(Q[j], h) for j in (i - 1, i, i + 1) if 0 <= j < len(Q)}
    print(len(P), "pairs,", len(need), "home quarters", flush=True)
    for t in sorted(need, reverse=True): get(*t)
    R = []
    for r in P.itertuples():
        i = Q.index(r.q); x, y = get(r.q, r.a), get(r.q, r.b); row = dict(q=r.q, a=r.a, b=r.b, sa=r.sa, sb=r.sb, days=r.days, same=r.same, odd_same=r.odd_same)
        if x is None or y is None: R.append(row); continue
        K = ["date", "job", "hrs"]; row["rows_a"], row["rows_b"] = len(x), len(y); row["rows_same"] = int(pd.concat([x.groupby(K).size(), y.groupby(K).size()], axis=1).fillna(0).min(axis=1).sum())
        for n, h, w in (("a", r.a, x), ("b", r.b, y)):
            ids = set()
            for j in (i - 1, i + 1):
                if 0 <= j < len(Q) and (h, Q[j]) not in bad:
                    v = get(Q[j], h)
                    if v is not None: ids |= set(v.id)
            row["known_" + n] = round(float(w[w.id.isin(ids)].hrs.sum() / max(w.hrs.sum(), 1e-9)), 3) if ids else None
        ka, kb = row["known_a"], row["known_b"]; row["owner"] = "" if ka is None or kb is None else "a" if ka >= .5 and kb < .2 else "b" if kb >= .5 and ka < .2 else "?"; R.append(row)
    R = pd.DataFrame(R); R.to_csv(O + "owners.csv", index=False); print(R.to_string()); print(R.owner.value_counts())


if __name__ == "__main__" and sys.argv[1:] == ["owners"]: owners()
