"""F363: attempts to break the exam result. python -m augur.petdose_break"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from augur import petdose as p

OUT = Path(__file__).resolve().parents[1] / "research/petdose/break.json"
o = {}; T = {}
for part in ("practice", "exam"):
    g = p.load(part); g = g[g.r.notna()]; g = g[g.groupby("brand").brand.transform("size") >= 1000].reset_index(drop=True); T[part] = g
T["both"] = pd.concat([T["practice"], T["exam"]], ignore_index=True)
OUTS = {"stomach": lambda g: g[g.gut & ~g.fail], "vomiting only": lambda g: g[g.re.str.contains("vomit|emesis") & ~g.re.str.contains("diarr") & ~g.fail], "diarrhea only": lambda g: g[g.re.str.contains("diarr") & ~g.re.str.contains("vomit|emesis") & ~g.fail],
        "nerve without seizure": lambda g: g[g.nerve & ~g.seiz & ~g.fail], "seizure": lambda g: g[g.seiz & ~g.fail], "serious": lambda g: g[g.ser.astype(str).eq("true") & ~g.fail], "death": lambda g: g[g.re.str.contains("death") & ~g.fail], "did not work": lambda g: g[g.fail]}
for part, g in T.items():
    o[part] = {k: [len(f(g))] + p.counts(f(g)) for k, f in OUTS.items()}
    five = lambda h: h[np.round(h.lb) % 5 != 0]; ok = lambda h: h[~h.misdose]; one = lambda h: h[h.ndrug == 1]
    for n, c in (("without multiples of five pounds", five), ("without a word of wrong dose", ok), ("no other drug", one)): o[part][n] = {k: p.counts(c(OUTS[k](g))) for k in ("stomach", "nerve without seizure", "seizure")}
    o[part]["by size of dog"] = {f"{a}-{b} lb": {k: p.counts(OUTS[k](g)[lambda h: (h.lb >= a) & (h.lb < b)], lo=a, hi=b, deg=2) for k in ("stomach", "seizure")} for a, b in ((3, 24), (18, 50), (40, 120))}
    print(part, json.dumps(o[part]), flush=True)
# NexGard Plus: a brand and lines not seen in practice. Its own lines against NexGard's for the same dogs
g = T["exam"]
for k in ("stomach", "seizure"):
    h = OUTS[k](g); o[f"exam, NexGard Plus read with NexGard's lines, {k}"] = p.counts(h, lines={"NexGard Plus": "NexGard"}); o[f"exam, everybody with another brand's lines, {k}"] = p.counts(h, lines={"NexGard": "Simparica", "NexGard Plus": "Simparica", "Simparica Trio": "NexGard Plus", "Bravecto": "NexGard Plus", "Credelio": "Simparica", "Simparica": "NexGard"})
v = OUTS["stomach"](g); o["exam, stomach by who"] = {w: [int((v.who == w).sum())] + p.counts(v[v.who == w]) for w in v.who.value_counts().index[:4]}
v = OUTS["stomach"](T["both"]); o["both, stomach by who"] = {w: [int((v.who == w).sum())] + p.counts(v[v.who == w]) for w in v.who.value_counts().index[:4]}
OUT.write_text(json.dumps(o, indent=1), encoding="utf-8"); print(json.dumps({k: x for k, x in o.items() if k not in T}, indent=1))
