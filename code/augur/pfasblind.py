"""F421: results under 4 ng/L count as zero in the yearly average for PFOA and PFOS. For whom does that decide?
python -m augur.pfasblind      (EPA UCMR 5 files, https://www.epa.gov/dwucmr)
A place is a facility NUMBER plus a sample point: some systems use one facility name for several wells."""
import json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "ucmr5"; W = DATA / "water/x"; CUT = 4.05; HID = 3.99

def places():
    """One row per sampling place and substance with a full set of results."""
    d = pd.read_pickle(D / "two.pkl")      # PFOA and PFOS rows of the raw files, values in ng/L
    d["date"] = pd.to_datetime(d.CollectionDate, format="mixed"); d["hidden"] = d.AnalyticalResultsSign.eq("<"); d["lo"] = d.v.where(~d.hidden, 0.0); d["hi"] = d.v.where(~d.hidden, HID)
    key = ["PWSID", "PWSName", "State", "Size", "FacilityID", "FacilityWaterType", "SamplePointID", "Contaminant"]
    g = d.groupby(key, dropna=False).agg(n=("SampleEventCode", "nunique"), samples=("lo", "size"), paper=("lo", "mean"), most=("hi", "mean"), seen=("hidden", lambda h: int((~h).sum())), last=("date", "max")).reset_index()      # all samples of a place pooled, as in EPA's own table
    g["need"] = np.where(g.FacilityWaterType.eq("GW"), 2, 4); return g, g[g.n >= g.need].copy()

def main():
    allp, g = places(); g["kind"] = np.select([g.paper.round(4) >= CUT, g.most.round(4) < CUT], ["over", "under"], "can't tell")
    pop = pd.read_csv(W / "SDWA_PUB_WATER_SYSTEMS.csv", dtype=str, usecols=["PWSID", "POPULATION_SERVED_COUNT"], encoding="latin1").drop_duplicates("PWSID").set_index("PWSID").POPULATION_SERVED_COUNT.astype(float)
    o = dict(places=len(allp), full=len(g), systems_full=int(g.PWSID.nunique()))
    for c, x in g.groupby("Contaminant"): o[c] = dict(systems=int(x.PWSID.nunique()), over={k: int(v) for k, v in x[x.kind == "over"].groupby("Size").PWSID.nunique().items()}, over_all=int(x[x.kind == "over"].PWSID.nunique()), cant_tell=int(x[x.kind == "can't tell"].PWSID.nunique()))
    s = g.assign(o=g.kind == "over", c=g.kind == "can't tell").groupby(["PWSID", "PWSName", "State"]).agg(o=("o", "max"), c=("c", "max"), seen=("seen", "sum")).reset_index(); s["pop"] = s.PWSID.map(pop)
    c = s[~s.o & s.c]; o["either"] = dict(systems=len(s), over=int(s.o.sum()), over_people=float(s[s.o]["pop"].sum()), cant_tell=len(c), cant_tell_people=float(c["pop"].sum()), pop_missing=int(c["pop"].isna().sum()), seen_but_clearly_under=int((~s.o & ~s.c & (s.seen > 0)).sum()), nothing_seen=int((s.seen == 0).sum()))
    o["CT"] = dict(systems=int((s.State == "CT").sum()), over=int((s.o & (s.State == "CT")).sum()), cant_tell=sorted(c[c.State == "CT"].PWSID)); return o, g, s

if __name__ == "__main__":
    o, g, s = main(); print(json.dumps(o, indent=1)); g.to_parquet(D / "places.parquet"); s.to_parquet(D / "systems.parquet"); Path("research/pfasblind/audit.json").write_text(json.dumps(o, indent=1), encoding="utf8")
    x = g[(g.State == "CT") & (g.kind == "can't tell")]; print(x[["PWSID", "PWSName", "FacilityID", "Contaminant", "n", "seen", "paper", "most", "last"]].to_string())
