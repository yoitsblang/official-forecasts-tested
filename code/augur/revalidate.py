"""F530: Medicare's renewal dates and what happens to small practices that let them pass.
python -m augur.revalidate get 2026-12-01 [more dates]     streams one monthly list, keeps ids, dates, state and specialty only
Rules: research/revalidate/PLAN.md"""
import csv, io, os, re, sys, time
import numpy as np, pandas as pd, requests
D = "AUGUR_DATA/revalidate/"
H = {"User-Agent": "ResearchClient/1.0"}


def urls():
    import json
    out = {}
    for x in json.load(open("AUGUR_DATA/schoolaid/cmscat.json", encoding="utf8"))["dataset"]:
        for y in x["distribution"]:
            m = re.match(r"Revalidation Due Date List : (\d{4}-\d\d-\d\d)", y.get("title") or x["title"])
            if m and y.get("downloadURL"): out[m[1]] = y["downloadURL"]
    return out


def days(c):
    """a date column as whole days since 1970, 0 = no date"""
    out = np.zeros(len(c), "int32"); k = c.str.contains(r"\d").to_numpy()
    if k.any(): x = pd.to_datetime(c[k], errors="coerce", format="mixed"); out[np.flatnonzero(k)] = ((x - pd.Timestamp(1970, 1, 1)).dt.days.fillna(-1)).astype("int32")
    return out


def get(*when):
    U = urls()
    for day in when:
        f = D + day + ".pkl"
        if os.path.exists(f): continue
        if os.path.exists(D + "ct_" + day + ".csv"): os.remove(D + "ct_" + day + ".csv")
        t0 = time.time(); r = requests.get(U[day], headers=H, stream=True, timeout=180); r.raise_for_status(); r.raw.decode_content = True; r.raw.auto_close = False
        parts = []
        for d in pd.read_csv(io.TextIOWrapper(r.raw, encoding="utf8", errors="replace"), dtype=str, keep_default_na=False, chunksize=50000, on_bad_lines="skip"):
            i = d["Enrollment ID"]; date = lambda c: days(d[c])
            p = pd.DataFrame(dict(id=pd.to_numeric(i.str[1:], errors="coerce").fillna(0).astype("int64") * np.where(i.str[0] == "O", -1, 1), npi=pd.to_numeric(d["National Provider Identifier"], errors="coerce").fillna(0).astype("int64"), due=date("Revalidation Due Date"), adj=date("Adjusted Due Date"), st=d["Enrollment State Code"].astype("category"), kind=d["Enrollment Type"].astype("category"), spec=d["Enrollment Specialty"].astype("category"), to=pd.to_numeric(d["Individual Total Reassign To"], errors="coerce").fillna(0).astype("int32"), members=pd.to_numeric(d["Receiving Benefits Reassignment"], errors="coerce").fillna(0).astype("int32")))
            parts.append(p)
            if day == max(U): d[d["Enrollment State Code"] == "CT"].to_csv(D + "ct_" + day + ".csv", mode="a", index=False, header=not os.path.exists(D + "ct_" + day + ".csv"))
        p = pd.concat(parts, ignore_index=True)
        for c in ("st", "kind", "spec"): p[c] = p[c].astype("category")
        p.to_pickle(f); print(day, len(p), "rows", int((p.due > 0).sum()), "with a due date", int((p.adj > 0).sum()), "adjusted", round(time.time() - t0), "s", flush=True)


def slim(*when):
    """a month's list, only enrollment number, NPI and due date (a few MB on disk)"""
    for day in when or sorted(d for d in urls() if d >= "2025"):
        f = D + "slim_" + day + ".npz"
        if os.path.exists(f): continue
        full = os.path.exists(D + day + ".pkl"); I, N, U = [], [], []
        if full: p = pd.read_pickle(D + day + ".pkl"); I, N, U = [p.id.to_numpy()], [p.npi.to_numpy()], [p.due.to_numpy()]
        else:
            r = requests.get(urls()[day], headers=H, stream=True, timeout=180); r.raise_for_status(); r.raw.decode_content = True; r.raw.auto_close = False
            for d in pd.read_csv(io.TextIOWrapper(r.raw, encoding="utf8", errors="replace"), dtype=str, keep_default_na=False, chunksize=50000, on_bad_lines="skip", usecols=["Enrollment ID", "National Provider Identifier", "Revalidation Due Date"]):
                i = d["Enrollment ID"]; I.append((pd.to_numeric(i.str[1:], errors="coerce").fillna(0).astype("int64") * np.where(i.str[0] == "O", -1, 1)).to_numpy()); N.append(pd.to_numeric(d["National Provider Identifier"], errors="coerce").fillna(0).astype("int64").to_numpy()); U.append(days(d["Revalidation Due Date"]))
        i, n, u = map(np.concatenate, (I, N, U)); _, k = np.unique(i, return_index=True); np.savez_compressed(f, id=i[k], npi=n[k], due=u[k]); print(day, len(k), int((u[k] > 0).sum()), flush=True)


def curve():
    """who leaves the list after a due date, and who comes back"""
    import glob
    B = {f[-14:-4]: np.load(f) for f in sorted(glob.glob(D + "slim_*.npz"))}; B = {k: {c: z[c] for c in ("id", "npi", "due")} for k, z in B.items()}; days_ = sorted(B); at = {d: (pd.Timestamp(d) - pd.Timestamp(1970, 1, 1)).days for d in days_}
    who = pd.concat([pd.read_pickle(D + d + ".pkl")[["id", "st", "kind", "spec", "to", "members"]].astype({"st": str, "kind": str, "spec": str}) for d in ("2025-01-01", "2025-07-01", "2026-01-01")]).drop_duplicates("id").set_index("id")
    has = lambda d, i: np.isin(i, B[d]["id"], assume_unique=True); out = []; rng = np.random.default_rng(530)
    for m in pd.period_range("2025-06", "2026-03", freq="M"):
        due = (m.end_time.normalize() - pd.Timestamp(1970, 1, 1)).days; first = [d for d in days_ if at[d] <= due - 60][-1]; z = B[first]
        g = z["id"][z["due"] == due]; n0 = z["id"][z["due"] == 0]; n0 = np.sort(rng.choice(n0, 200000, replace=False)); start = [d for d in days_ if at[d] >= due + 1][0]
        for name, i in (("date", g), ("none", n0)):
            i = np.sort(i[has(start, i)]); after = [d for d in days_ if due + 45 <= at[d] <= due + 225]; late = [d for d in days_ if at[d] > due + 45]
            P = np.array([has(d, i) for d in late]); w = len(after); off = ~P[:w].all(0); k = (~P[:w]).argmax(0); back = np.zeros(len(i), bool); gap = np.full(len(i), np.nan)
            for j in np.flatnonzero(off):
                r = np.flatnonzero(P[k[j]:, j])
                if len(r): back[j] = True; gap[j] = at[late[k[j] + r[0]]] - at[late[k[j]]]
            q = who.reindex(i); out.append(pd.DataFrame(dict(due=str(m), group=name, id=i, off=off, month=np.where(off, k + 1, 0), back=back, gap=gap, st=q.st.values, kind=q.kind.values, spec=q.spec.values, to=q.to.values, members=q.members.values)))
        a, b = out[-2], out[-1]; print(m, "from", first, "n", len(a), "off %.3f back %.3f | none off %.3f back %.3f" % (a.off.mean(), a[a.off].back.mean(), b.off.mean(), b[b.off].back.mean()), "by list", a[a.off].month.value_counts().sort_index().to_dict(), flush=True)
    d = pd.concat(out, ignore_index=True); d.to_pickle(D + "curve.pkl"); return d


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
