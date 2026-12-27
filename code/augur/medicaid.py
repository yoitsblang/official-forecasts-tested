"""F375: Medicaid payments (HHS file, service months 2018 to 2024) against the federal ban list and the list of shut-off provider numbers. Rules: research/medicaid/PLAN.md.

python -m augur.medicaid lists    ban list, shut-off list and provider register into small tables (no names of people, no birth dates kept)
python -m augur.medicaid hits     goes through the payment file once and keeps every row with a banned, shut-off or not yet existing number
python -m augur.medicaid sums     the counts of the plan
python -m augur.medicaid final    the numbers of the public page (after `hits` and `filler`)
python -m augur.medicaid filler   the rows of the number that carries the repeated 8s
python -m augur.medicaid drugs    the same for the drug file, by the one who prescribed"""
from __future__ import annotations
import io, sys, time, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.csv as pc, pyarrow.parquet as pq

D = DATA / "medicaid"; pa.set_cpu_count(2); pa.set_io_thread_count(2)
day = lambda s, f: pd.to_datetime(s, format=f, errors="coerce")


def lists():
    c = pd.read_csv(D / "leie.csv", dtype=str, keep_default_na=False, encoding="latin1")
    b = pd.DataFrame(dict(npi=pd.to_numeric(c.NPI, errors="coerce").fillna(0).astype("int64"), org=(c.BUSNAME != "") & (c.LASTNAME == ""), general=c.GENERAL, special=c.SPECIALTY, state=c.STATE, type=c.EXCLTYPE, ban=day(c.EXCLDATE, "%Y%m%d"),
                          rein=c.REINDATE, waiver=(c.WAIVERDATE != "00000000") & (c.WAIVERDATE != ""), wstate=c.WVRSTATE))
    print("ban list", len(b), "with a number", (b.npi > 1e9).sum(), "of them waiver", b[b.npi > 1e9].waiver.sum(), "same number twice", b[b.npi > 1e9].npi.duplicated().sum()); b[b.npi > 1e9].to_parquet(D / "ban.parquet")
    z = zipfile.ZipFile(D / "deact.zip"); x = pd.read_excel(io.BytesIO(z.read(z.namelist()[0])), header=None, dtype=str); print(x.head(4).to_string())
    x = x[x[0].str.fullmatch(r"\d{10}", na=False)]; o = pd.DataFrame(dict(npi=x[0].astype("int64"), off=pd.to_datetime(x[1], errors="coerce"))); print("shut off", len(o), "no date", o.off.isna().sum(), o.off.min(), o.off.max()); o.to_parquet(D / "off.parquet")
    z = zipfile.ZipFile(D / "nppes.zip"); n = [i for i in z.namelist() if i.startswith("npidata") and "header" not in i][0]; t0 = time.time()
    C = {"NPI": "npi", "Entity Type Code": "kind", "Provider Organization Name (Legal Business Name)": "org", "Provider Business Practice Location Address City Name": "city", "Provider Business Practice Location Address State Name": "state",
         "Healthcare Provider Taxonomy Code_1": "tax", "Provider Enumeration Date": "start", "NPI Deactivation Date": "off", "NPI Reactivation Date": "on"}
    with z.open(n) as f:
        r = pc.open_csv(f, read_options=pc.ReadOptions(block_size=1 << 25, use_threads=False), convert_options=pc.ConvertOptions(include_columns=list(C), column_types={k: pa.string() for k in C})); w = None; k = 0
        for t in r:
            d = t.to_pandas().rename(columns=C); d["npi"] = d.npi.astype("int64")
            for q in ("start", "off", "on"): d[q] = day(d[q], "%m/%d/%Y")
            t = pa.Table.from_pandas(d, preserve_index=False); w = w or pq.ParquetWriter(D / "register.parquet", t.schema); w.write_table(t.cast(w.schema)); k += len(d)
        w.close(); print("register", k, f"{time.time() - t0:.0f} s")


def look(keys, vals, x, miss):
    i = np.searchsorted(keys, x).clip(0, len(keys) - 1); return np.where(keys[i] == x, vals[i], miss)


def hits():
    M = lambda s: s.values.astype("datetime64[D]").astype("int64"); FAR = 10 ** 7
    b = pd.read_parquet(D / "ban.parquet").sort_values("ban").drop_duplicates("npi", keep="last").sort_values("npi"); o = pd.read_parquet(D / "off.parquet").dropna().sort_values("off").drop_duplicates("npi", keep="last").sort_values("npi")
    r = pd.read_parquet(D / "register.parquet", columns=["npi", "start"]).sort_values("npi"); r = r[r.start.notna()]; bk, bv, ok, ov, rk, rv = b.npi.values, M(b.ban), o.npi.values, M(o.off), r.npi.values, M(r.start); del r
    f = pq.ParquetFile(D / "spend.parquet"); print(f.schema_arrow, f.metadata.num_rows, f.num_row_groups); N = f.schema_arrow.names; col = lambda *w: next(c for c in N if all(x in c.upper() for x in w))
    B, S, MO, P, CL, BE, H = col("BILLING"), col("SERVICING"), col("MONTH"), col("PAID"), col("TOTAL", "CLAIM"), col("PATIENTS"), col("HCPCS"); out = []; tot = {}; t0 = time.time(); n = 0; odd = 0
    for t in f.iter_batches(batch_size=2_000_000, columns=[B, S, MO, P, CL, BE, H], use_threads=False):
        d = t.to_pandas(); n += len(d); d.columns = ["bill", "serv", "month", "paid", "claims", "people", "code"]
        for c in ("bill", "serv"): d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0).astype("int64")
        m0 = pd.to_datetime(d.month.astype(str).str[:7] + "-01", errors="coerce"); d["month"] = m0; odd += m0.isna().sum(); a = M(m0); e = M(m0 + pd.offsets.MonthEnd(0))
        for y, g in d.paid.groupby(m0.dt.year): tot[y] = tot.get(y, 0) + g.sum()
        keep = np.zeros(len(d), bool)
        for c in ("bill", "serv"):
            x = d[c].values; ban, off, st = look(bk, bv, x, FAR), look(ok, ov, x, FAR), look(rk, rv, x, -FAR)
            d[c + "_ban"], d[c + "_off"], d[c + "_early"] = np.where(ban < FAR, a - ban, -FAR), np.where(off < FAR, a - off, -FAR), st - e; keep |= (ban < FAR) | (off < FAR) | (st - e >= 31)
        out.append(d[keep]); print(n, f"{time.time() - t0:.0f} s", sum(map(len, out)), flush=True) if n % 20_000_000 < 2_000_000 else None
    h = pd.concat(out); h.to_parquet(D / "hits.parquet"); pd.Series(tot).to_json(D / "total_year.json"); print("rows", n, "no month", odd, "kept", len(h), "all paid", f"{sum(tot.values()):,.0f}")


def sums():
    h = pd.read_parquet(D / "hits.parquet"); b = pd.read_parquet(D / "ban.parquet"); r = pd.read_parquet(D / "register.parquet").set_index("npi"); wv = set(b[b.waiver].npi); yr = h.month.dt.year
    h["st_b"], h["st_s"] = h.bill.map(r.state), h.serv.map(r.state); h["state"] = h.st_b.fillna(h.st_s)
    for k, nm in (("ban", "banned"), ("off", "shut off"), ("early", "not yet existing")):
        for lo, hi, w in ((31, 10 ** 6, "31 days or more after"), (366, 10 ** 6, "a year or more after"), (-365, 0, "the year before (made-up date)")) if k != "early" else ((31, 10 ** 6, "31 days or more before start"), (366, 10 ** 6, "a year or more before")):
            ok = lambda c: h[f"{c}_{k}"].between(lo, hi) & ~(h[c].isin(wv) if k == "ban" else False)
            B, S = ok("bill"), ok("serv"); A = B | S; g = lambda q, c: f"{h[q].paid.sum():>15,.0f} $ {h[q][c].nunique():>6} numbers {q.sum():>7} rows"
            print(f"{nm:17}{w:32} biller {g(B, 'bill')} | gave care, other billed {g(S & ~B, 'serv')} | both {h[A].paid.sum():,.0f} | Connecticut {h[A & (h.state == 'CT')].paid.sum():,.0f}")
            if lo == 31: print("    by year", {int(y): round(v / 1e6, 2) for y, v in h[A].paid.groupby(yr[A]).sum().items()}, "\n    states", {s: round(v / 1e6, 2) for s, v in h[A].groupby("state").paid.sum().nlargest(10).items()})


def drugs():
    M = lambda s: s.values.astype("datetime64[D]").astype("int64"); FAR = 10 ** 7; b = pd.read_parquet(D / "ban.parquet"); b = b[~b.waiver].sort_values("ban").drop_duplicates("npi", keep="last").sort_values("npi")
    o = pd.read_parquet(D / "off.parquet").dropna().sort_values("off").drop_duplicates("npi", keep="last").sort_values("npi"); r = pd.read_parquet(D / "register.parquet").set_index("npi"); out = []; tot = [0, 0.0]
    for t in pq.ParquetFile(D / "ndc.parquet").iter_batches(batch_size=2_000_000, use_threads=False):
        d = t.to_pandas(); d.columns = ["bill", "presc", "ndc", "month", "people", "lines", "paid"]; d = d[~d.ndc.astype(str).str.fullmatch(r"(\d)\1*")]; tot[0] += len(d); tot[1] += d.paid.sum()
        for c in ("bill", "presc"): d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0).astype("int64")
        d["month"] = pd.to_datetime(d.month.astype(str).str[:7] + "-01"); a = M(d.month)
        for c in ("bill", "presc"):
            for k, L, v in (("ban", b, "ban"), ("off", o, "off")): x = look(L.npi.values, M(L[v]), d[c].values, FAR); d[f"{c}_{k}"] = np.where(x < FAR, a - x, -FAR)
        out.append(d[(d[["bill_ban", "bill_off", "presc_ban", "presc_off"]] > -FAR).any(axis=1)])
    h = pd.concat(out, ignore_index=True); h.to_parquet(D / "drug_hits.parquet"); h["st"] = h.bill.map(r.state).replace("", np.nan).fillna(h.presc.map(r.state)); print(f"rows with a real drug code {tot[0]:,}, paid {tot[1]:,.0f}")
    for k in ("ban", "off"):
        for lo, hi, w in ((31, 10 ** 6, "31 days or more after"), (366, 10 ** 6, "a year or more after"), (-365, 0, "the year before (made-up date)")):
            for c in ("presc", "bill"):
                m = h[f"{c}_{k}"].between(lo, hi); g = h[m]; print(f"{k:4}{c:6}{w:32}{g.paid.sum():>14,.0f} $ {g[c].nunique():>5} numbers {len(g):>7} rows {g.lines.sum():>9,} lines | Connecticut {g[g.st == 'CT'].paid.sum():,.0f} from {g[g.st == 'CT'][c].nunique()}")
                if lo == 31: print("     by year", {int(y): round(v / 1e6, 2) for y, v in g.paid.groupby(g.month.dt.year).sum().items()}, "states", {s: round(v / 1e6, 2) for s, v in g.groupby("st").paid.sum().nlargest(8).items()}, "biggest", [round(v / 1e6, 2) for v in g.groupby(c).paid.sum().nlargest(6)])


def filler():
    import pyarrow.compute as C
    f = pq.ParquetFile(D / "spend.parquet"); out = [b.filter(m) for b in f.iter_batches(batch_size=4_000_000, use_threads=False) if C.any(m := C.fill_null(C.equal(b.column("SERVICING_PROVIDER_NPI_NUM"), "5200000300"), False)).as_py()]
    pa.Table.from_batches(out).to_pandas().to_parquet(D / "one.parquet"); print(sum(map(len, out)), "rows")


def final():
    """the numbers of the public page, from the kept rows only"""
    import json
    c = ["bill", "serv", "month", "paid", "code", "claims", "bill_ban", "serv_ban", "bill_off", "serv_off"]; h = pd.read_parquet(D / "hits.parquet", columns=c).reset_index(drop=True); b = pd.read_parquet(D / "ban.parquet"); wv = list(b[b.waiver].npi); R = {}
    h = h[(h[["bill_ban", "serv_ban", "bill_off", "serv_off"]] > -4000).any(axis=1)]; E8 = 888888888.88; o = pd.read_parquet(D / "one.parquet"); k = np.floor(o.TOTAL_PAID / E8 + 1e-9); tot = sum(json.load(open(D / "total_year.json")).values())
    R["filler"] = dict(file_total=round(tot, 2), lines=int(k.sum()), dollars=round(k.sum() * E8, 2), months=len(o), months_with=int((k > 0).sum()), all_lines=o.CLAIM_FROM_MONTH[(k == o.TOTAL_CLAIM_LINES) & ((o.TOTAL_PAID - k * E8).abs() < .01)].sort_values().tolist(), rest_per_line=[round(x, 2) for x in ((o.TOTAL_PAID - k * E8) / (o.TOTAL_CLAIM_LINES - k).where(lambda x: x > 0)).agg(["min", "max"])], patients_a_month=[int(o.TOTAL_PATIENTS.min()), int(o.TOTAL_PATIENTS.max())])
    for q in ("ban", "off"):
        a, z = h[f"bill_{q}"], h[f"serv_{q}"]
        if q == "ban": a, z = a.where(~h.bill.isin(wv), -10 ** 7), z.where(~h.serv.isin(wv), -10 ** 7)
        A, Z = a >= 31, z >= 31; g = h[A | Z]; who = pd.concat([h.bill[A], h.serv[Z & ~A]]); pos = h.paid.groupby(h.bill.where(A, h.serv)[A | Z]).sum(); r = dict(paid=round(g.paid.sum(), 2), numbers=int(who.nunique()), numbers_with_money=int((pos > 0).sum()), rows=len(g), top5_share=round(pos.nlargest(5).sum() / g.paid.sum(), 3), by_year={int(y): round(v) for y, v in g.paid.groupby(g.month.dt.year).sum().items()})
        w = {}
        for nm, lo, hi in (("year_before", -365, 0), ("days_31_to_396", 31, 396)):      # equal windows: only dates with both windows inside the file
            f = lambda x: x.between(lo, hi) & (h.month - pd.to_timedelta(x.clip(-4000, 40000), unit="D")).between("2018-12-31", "2023-10-31"); u, v = f(a), f(z); w[nm] = dict(paid=round(h.paid[u | v].sum()), numbers=int(pd.concat([h.bill[u], h.serv[v & ~u]]).nunique()))
        r["equal_windows"] = w; R["banned" if q == "ban" else "shut_off"] = r
    json.dump(R, open("research/medicaid/audit.json", "w", encoding="utf8", newline="\n"), indent=1); print(json.dumps(R, indent=1))


if __name__ == "__main__": globals()[sys.argv[1]]()
