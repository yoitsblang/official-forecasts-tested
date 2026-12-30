"""F526: one billing number suddenly takes over a service nationwide. Rules: research/marketjump/PLAN.md
python -m augur.marketjump get | practice | exam | young"""
import csv, io, json, os, re, sys, time, urllib.request
import numpy as np, pandas as pd
D = "AUGUR_DATA/marketjump/"; H = {"User-Agent": "ResearchClient/1.0"}; KEEP = 50_000


def links():
    out = {}
    for x in json.load(open("AUGUR_DATA/schoolaid/cmscat.json", encoding="utf8"))["dataset"]:
        for z in x["distribution"]:
            t = z.get("title", ""); m = re.match(r"Medicare (Physician & Other Practitioners|Durable Medical Equipment, Devices & Supplies) - by (Provider and Service|Supplier and Service) : (20\d\d)", t)
            if m and z.get("downloadURL"): out[("doc" if m[1][0] == "P" else "equip", int(m[3]))] = z["downloadURL"]
    return out


def get():
    """Reads each national file as it streams by; keeps the national total of every code and the lines of at least $50,000."""
    os.makedirs(D, exist_ok=True)
    for (k, y), u in sorted(links().items(), key=lambda t: (t[0][0] != "equip", t[0][1])):
        f = D + f"{k}_{y}.parquet"
        if os.path.exists(f): continue
        t0 = time.time(); tot = {}; big = []; n = 0; r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=300); rd = csv.reader(io.TextIOWrapper(r, encoding="utf8", errors="replace")); h = next(rd); ix = {c.lower(): i for i, c in enumerate(h)}
        g = lambda *a: next(ix[c] for c in a if c in ix)
        npi, code, desc, srv, ben = g("rndrng_npi", "suplr_npi"), g("hcpcs_cd"), g("hcpcs_desc"), g("tot_srvcs", "tot_suplr_srvcs"), g("tot_benes", "tot_suplr_benes"); amt = g("avg_mdcr_alowd_amt", "avg_suplr_mdcr_alowd_amt"); nm, st, city, typ, ent = g("rndrng_prvdr_last_org_name", "suplr_prvdr_last_name_org"), g("rndrng_prvdr_state_abrvtn", "suplr_prvdr_state_abrvtn"), g("rndrng_prvdr_city", "suplr_prvdr_city"), g("rndrng_prvdr_type", "suplr_prvdr_spclty_desc"), g("rndrng_prvdr_ent_cd", "suplr_prvdr_ent_cd")
        for w in rd:
            n += 1
            try: a = float(w[srv].replace(",", "")) * float(w[amt].replace(",", ""))
            except (ValueError, IndexError): continue
            tot[w[code]] = tot.get(w[code], 0) + a
            if a >= KEEP: big.append((w[npi], w[code], w[desc][:120], a, w[srv], w[ben], w[nm], w[city], w[st], w[typ], w[ent]))
        b = pd.DataFrame(big, columns=["npi", "code", "desc", "usd", "services", "patients", "name", "city", "state", "type", "ent"]); b.to_parquet(f + ".p"); pd.Series(tot, name="usd").rename_axis("code").reset_index().to_parquet(D + f"{k}_{y}_total.parquet"); os.replace(f + ".p", f); print(k, y, "lines", n, "kept", len(b), "national $M", round(sum(tot.values()) / 1e6), "seconds", round(time.time() - t0), flush=True); time.sleep(3)
    print("DONE")


def load():
    out, T = [], {}
    for k, y in links():
        d = pd.read_parquet(D + f"{k}_{y}.parquet"); d["kind"], d["year"] = k, y; out.append(d); t = pd.read_parquet(D + f"{k}_{y}_total.parquet").set_index("code").usd; T[(k, y)] = t
    d = pd.concat(out).groupby(["kind", "year", "npi", "code"], as_index=False).agg(usd=("usd", "sum"), desc=("desc", "first"), name=("name", "first"), city=("city", "first"), state=("state", "first"), type=("type", "first"), ent=("ent", "first")); return d, T


def jumps(d, T, years):
    old = d.set_index(["kind", "year", "npi", "code"]).usd; R, C = [], []
    for k in ("equip", "doc"):
        for y in range(2015, 2025):
            if (k, y - 2) not in T: continue
            z = d[(d.kind == k) & (d.year == y)].copy(); a, b = T[(k, y)], T[(k, y - 2)]; z["nat"], z["nat2"] = z.code.map(a), z.code.map(b).fillna(0); z["before"] = old.reindex(pd.MultiIndex.from_arrays([z.kind, z.year - 2, z.npi, z.code])).fillna(0).to_numpy(); z["share"] = z.usd / z.nat
            ok = (z.usd >= 1e6) & (z.share >= .03) & (z.nat >= 1e7) & (z.nat2 >= 5e6); j = z[ok & (z.before <= z.usd / 10)]; R.append(j); slow = z[(z.usd >= 2e5) & (z.before >= z.usd / 2)]
            for r in j.itertuples():
                s = slow[slow.code == r.code]; s = s.iloc[np.argsort(np.abs(np.log(s.usd / r.usd)).to_numpy())[:5]]; C.append(s.assign(of=r.npi, ofyear=y))
    j = pd.concat(R).sort_values(["year", "usd"], ascending=[True, False]).drop_duplicates("npi"); c = pd.concat(C); c = c[c.set_index(["of", "ofyear"]).index.isin(j.set_index(["npi", "year"]).index) & ~c.npi.isin(j.npi)].drop_duplicates("npi")
    return j[j.year.isin(years)], c[c.ofyear.isin(years)]


def acted():
    b = pd.read_csv(D + "leie.csv", dtype=str); b = b[b.NPI.fillna("0").str.strip("0") != ""]; a = pd.DataFrame(dict(npi=b.NPI, when=pd.to_datetime(b.EXCLDATE, format="%Y%m%d", errors="coerce"), what="excluded " + b.EXCLTYPE)); r = pd.read_csv(D + "revoked.csv", dtype=str); n = next(c for c in r if c.upper() == "NPI" or c.upper().endswith("_NPI")); w = next(c for c in r if "EFCTV" in c.upper() or "EFF" in c.upper()); why = next((c for c in r if "RSN" in c.upper() or "REASON" in c.upper()), w)
    return pd.concat([a, pd.DataFrame(dict(npi=r[n], when=pd.to_datetime(r[w], errors="coerce"), what="revoked " + r[why].str[:80]))]).dropna(subset=["npi"]).sort_values("when")


def result(years):
    d, T = load(); j, c = jumps(d, T, years); a = acted(); first = a.drop_duplicates("npi").set_index("npi")
    for z in (j, c): z["when"], z["what"] = z.npi.map(first.when), z.npi.map(first.what)
    late = lambda z: z.when.notna() & (z.when.dt.year >= z.year)
    j["hit"], c["hit"] = late(j), late(c); print(list(years), "take-overs", len(j), "| acted against later", j.hit.sum(), round(j.hit.mean(), 3), "| slow growers", len(c), c.hit.sum(), round(c.hit.mean(), 4)); m = (j[j.hit].when - pd.to_datetime(j[j.hit].year.astype(str) + "-12-31")).dt.days / 30.44; print("months from the end of the year to the step", m.describe().round(1).to_dict()); print(j.groupby(["kind", "year"]).hit.agg(["size", "sum"]).to_string()); print("COMPANIES", [(n, len(z[z.ent == "O"]), int(z[z.ent == "O"].hit.sum()), round(z[z.ent == "O"].hit.mean(), 4)) for n, z in (("take-overs", j), ("slow", c))], "DOCTORS", [(n, len(z[z.ent == "I"]), int(z[z.ent == "I"].hit.sum())) for n, z in (("take-overs", j), ("slow", c))]); j.to_pickle(D + f"jumps_{min(years)}.pkl"); c.to_pickle(D + f"slow_{min(years)}.pkl"); return j, c


if __name__ == "__main__":
    w = sys.argv[1]; get() if w == "get" else result(dict(practice=range(2015, 2019), exam=range(2019, 2023), young=range(2023, 2025))[w])
