"""Picture for the audit of Connecticut's open data: two series as the state's files show them and as they are."""
import json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

STOPS = {2013: (127826, 127826), 2014: (614058, 614058), 2015: (242500, 242500), 2016: (554073, 554073), 2017: (542820, 542820), 2018: (1016722, 508361)}
CARE = {2010: (2486, 2486), 2011: (2633, 2633), 2012: (2072, 2072), 2013: (1965, 1965), 2014: (2111, 2111), 2015: (1943, 1943), 2016: (2328, 2328), 2017: (4650, 2325), 2018: (2211, 2211)}


def draw(out, dpi=163):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); fig, ax = plt.subplots(1, 2, figsize=(10.4, 4.3)); ink, blue, red = "#22262b", "#3b6ea8", "#d5573b"
    for a, d, t, f in ((ax[0], STOPS, "Traffic stops in the police-profiling file", lambda v: f"{v/1e6:.2f} M" if v >= 1e6 else f"{v/1e3:.0f} k"), (ax[1], CARE, "Children entering state care", lambda v: f"{v:,}")):
        x = list(d); real = [d[k][1] for k in x]; extra = [d[k][0] - d[k][1] for k in x]
        a.bar(x, real, color=blue, width=.68); a.bar(x, extra, bottom=[r * 1.012 if e else r for r, e in zip(real, extra)], color=red, width=.68)
        for k in x: a.text(k, d[k][0] * 1.03, f(d[k][0]), ha="center", fontsize=8.8, color=red if d[k][0] != d[k][1] else ink, fontweight="bold" if d[k][0] != d[k][1] else "normal")
        k = [q for q in x if d[q][0] != d[q][1]][0]; a.text(k, d[k][1] * .5, "real:\n" + f(d[k][1]), ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")
        a.set_title(t, loc="left", fontsize=11.5, color=ink, pad=12); a.set_xticks(x); a.set_yticks([]); a.set_ylim(0, max(v[0] for v in d.values()) * 1.14)
        for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    fig.text(.012, .015, "Blue: each record once. Red: the same records, entered a second time. data.ct.gov, read December 27, 2026. Care: fiscal years.\nStops: the file starts in October 2013, and April to September 2015 is missing from it.", fontsize=8.6, color="#666")
    fig.tight_layout(rect=(0, .08, 1, 1)); fig.savefig(out, dpi=dpi); plt.close(fig)


if __name__ == "__main__": draw(sys.argv[1] if len(sys.argv) > 1 else "research/ctportal/doubled.png")
