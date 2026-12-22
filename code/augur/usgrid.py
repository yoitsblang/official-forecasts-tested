"""Part AL: tomorrow's electricity demand against every US grid operator's own day-ahead forecast (research/LESSONS_PLAN.md; Claude, 2026-12-22).   python -m augur.usgrid

Same code and settings as Part AJ (augur/eurogrid.py), chosen before either was scored. Data: EIA-930 as republished by Catalyst Cooperative (PUDL v2026.12.0, CC-BY)."""
import sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from . import eurogrid as E

P = DATA / "misses/pudl"; OUT = E.OUT.with_name("usgrid.json"); EAST = "PJM NYIS ISNE FPL DUK CPLE FPC SC SCEG TEC FMPP JEA CPLW TAL GVL HST SEC NSB LGEE".split(); WEST = "CISO BPAT NEVP PSEI LDWP PACW PGE AVA SCL GCPD TPWR IID BANC TIDC DOPD CHPD".split(); MOUNT = "PACE PSCO AZPS SRP WACM IPCO PNM TEPC NWMT WALC EPE WAUW".split(); SEEN = "PJM MISO ERCO SWPP CISO NYIS ISNE".split()


def table():
    x = pd.read_parquet(P / "eia930.parquet", columns=["balancing_authority_code_eia", "datetime_utc", "demand_forecast_mwh", "demand_reported_mwh"]); x.columns = ["c", "t", "f", "a"]; x["c"] = x.c.astype(str); days = pd.date_range("2015-07-01", "2026-12-05"); idx = pd.date_range(days[0], periods=24 * len(days), freq="h"); V = {}
    for c, g in x.groupby("c"):
        g = g.dropna(subset=["f", "a"]); g = g[(g.f > 0) & (g.a > 0)]
        if len(g) < 40000 or g.a.median() < 200: continue                             # tiny operators: a single factory is their whole demand
        off = -5 if c in EAST else -8 if c in WEST else -7 if c in MOUNT else -6; g = g.set_index(g.t + pd.Timedelta(hours=off - 1))[["a", "f"]]; g = g[~g.index.duplicated()].reindex(idx)      # the stamp is the end of the hour
        med = g.a.rolling(24 * 28, min_periods=24).median().shift(48); bad = ~(g.a.between(med / 4, med * 4) & g.f.between(med / 4, med * 4)) & med.notna(); g[bad.values] = np.nan      # broken meters: judged only by the past
        V[c] = [g[k].values.reshape(len(days), 24).astype("float64") for k in ("a", "f")]
    return E.panel(V, days), list(V)


if __name__ == "__main__":
    T, U = table(); new = [c for c in U if c not in SEEN]; print(len(T), len(U), "operators,", len(new), "never scored:", *new, flush=True)
    if sys.argv[1:] != ["check"]:
        Q = E.walk(T, pd.date_range("2018-01-01", "2026-01-01", freq="YS"), months=12, cap=1_200_000); Q.to_parquet(P / "scored.parquet"); need = int(np.ceil(.75 * len(new))); old = [c for c in U if c in SEEN]
        E.score(Q[Q.d < "2025-01-01"], new, old, OUT, need, 2018, 2024); E.score(Q[Q.d >= "2025-01-01"], new, old, OUT.with_name("usgrid_2025_26.json"), need, 2025, 2026)
