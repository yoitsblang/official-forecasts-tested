"""F401: hospital price files, one table for the fixed list of services. python -m augur.ctprice load|show"""
import csv, json, sys, zipfile, io, re, os
from pathlib import Path
from .paths import DATA
import pandas as pd
D = DATA / "hosp"
CODES = "70551 70553 72148 73721 74177 70450 71046 76700 77067 77063 45378 45380 43239 80053 80061 85025 84443 83036 99283 99284".split()
FILES = dict(norwalk="norwalk.zip", danbury="danbury.zip", sharon="sharon.zip", nwestchester="nwestchester.zip", stvincents="stvincents.csv",
             hartford="hartford.csv", manchester="manchester.csv", westchestermc="westchestermc.csv", uconn="uconn.bin", stfrancis="stfrancis.zip",
             stmarys="stmarys.zip", johnson="johnson.zip", ctchildrens="ctchildrens.csv")
csv.field_size_limit(10**8)

def num(x):
    try: return float(str(x).replace("$", "").replace(",", ""))
    except ValueError: return None

def stream(p):
    """an open text stream, read line by line: whole files here grow to several GB in memory (December 28, 2026: 20 GB once)"""
    with open(p, "rb") as f: head = f.read(2)
    def op():
        if head != b"PK": return open(p, "rb")
        z = zipfile.ZipFile(p); return z.open(max(z.namelist(), key=lambda n: z.getinfo(n).file_size))
    enc = "utf-8-sig"
    with op() as f:
        dec = __import__("codecs").getincrementaldecoder("utf-8")()
        try:
            while b := f.read(1 << 22): dec.decode(b)
        except UnicodeDecodeError: enc = "cp1252"
    return io.TextIOWrapper(op(), encoding=enc, errors="replace", newline="")

def from_json(t):
    d = json.load(t); meta = dict(name=d.get("hospital_name"), date=d.get("last_updated_on"), version=d.get("version"), items=len(d["standard_charge_information"]))
    out = []
    for r in d["standard_charge_information"]:
        cs = [c["code"] for c in r["code_information"] if c["type"] in ("CPT", "HCPCS") and c["code"] in CODES]
        if not cs: continue
        for s in r["standard_charges"]:
            base = dict(desc=r["description"], code=cs[0], setting=s.get("setting"), cls=s.get("billing_class"), mod=",".join(s.get("modifier_code", []) or []) if isinstance(s.get("modifier_code"), list) else s.get("modifier_code") or s.get("modifiers"),
                        gross=s.get("gross_charge"), cash=s.get("discounted_cash"), note=s.get("additional_generic_notes"))
            for p in s.get("payers_information") or [{}]:
                out.append(dict(base, payer=p.get("payer_name"), plan=p.get("plan_name"), neg=p.get("standard_charge_dollar"), pct=p.get("standard_charge_percentage"),
                                algo=p.get("standard_charge_algorithm"), med=p.get("median_amount"), cnt=p.get("count"), method=p.get("methodology"), pnote=p.get("additional_payer_notes")))
    return meta, out

def from_csv(t):
    rd = csv.reader(t); h0 = next(rd); v = next(rd); h = [x.strip() for x in next(rd)]
    m = dict(zip([x.strip() for x in h0], v)); meta = dict(name=m.get("hospital_name"), date=m.get("last_updated_on"), version=m.get("version"))
    ix = {k: i for i, k in enumerate(h)}; ci = [(ix[k], ix.get(k + "|type")) for k in h if re.fullmatch(r"code\|\d+", k)]
    wide = [k for k in h if k.startswith("standard_charge|") and k.endswith("|negotiated_dollar") and k.count("|") == 3]
    g = lambda r, k: (r[ix[k]].strip() if k in ix and ix[k] < len(r) else "")
    out = []; n = 0
    for r in rd:
        n += 1
        c = [r[a].strip() for a, b in ci if a < len(r) and r[a].strip() in CODES and (b is None or r[b].strip() in ("CPT", "HCPCS"))]
        if not c: continue
        base = dict(desc=g(r, "description"), code=c[0], setting=g(r, "setting").lower(), cls=g(r, "billing_class").lower(), mod=g(r, "modifiers"),
                    gross=num(g(r, "standard_charge|gross")), cash=num(g(r, "standard_charge|discounted_cash")), note=g(r, "additional_generic_notes"))
        if wide:
            for k in wide:
                _, pa, pl, _ = k.split("|"); s = f"|{pa}|{pl}"; q = f"standard_charge{s}|"
                ne, pc, al = g(r, k), g(r, q + "negotiated_percentage"), g(r, q + "negotiated_algorithm")
                if ne or pc or al:
                    out.append(dict(base, payer=pa, plan=pl, neg=num(ne), pct=num(pc), algo=al, med=num(g(r, "median_amount" + s)), cnt=g(r, "count" + s), method=g(r, q + "methodology"), pnote=g(r, "additional_payer_notes" + s)))
            out.append(dict(base))
        else:
            out.append(dict(base, payer=g(r, "payer_name"), plan=g(r, "plan_name"), neg=num(g(r, "standard_charge|negotiated_dollar")), pct=num(g(r, "standard_charge|negotiated_percentage")),
                            algo=g(r, "standard_charge|negotiated_algorithm"), med=num(g(r, "median_amount")), cnt=g(r, "count"), method=g(r, "standard_charge|methodology"), pnote=g(r, "additional_payer_notes")))
    meta["items"] = n
    return meta, out

def load(names):
    for n in names:
        p = D / FILES[n]
        if not p.exists(): print(n, "missing"); continue
        try:
            t = stream(p); js = t.read(20).lstrip("\ufeff \r\n")[:1] == "{"; t.close(); t = stream(p); meta, out = (from_json if js else from_csv)(t); t.close()
        except Exception as e: print(n, "ERROR", type(e).__name__, str(e)[:200]); continue
        d = pd.DataFrame(out); d.insert(0, "hosp", n)
        for c in ("mod", "cnt", "note", "pnote", "algo"):
            if c in d: d[c] = d[c].fillna("").astype(str)
        d.to_pickle(D / f"t_{n}.pkl"); print(n, meta, len(d), "rows; codes", d.code.nunique(), "| settings", d.setting.value_counts().to_dict(), "| class", d.cls.value_counts(dropna=False).to_dict(), flush=True)

if __name__ == "__main__":
    load(sys.argv[2:] or list(FILES))
