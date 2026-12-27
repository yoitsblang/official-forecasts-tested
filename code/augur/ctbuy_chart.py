"""Picture for finding 66: payments the state's checkbook lists twice, and one budget line against the Comptroller's books."""
import json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=163):
    A = json.loads(Path("research/ctbuy/audit.json").read_text()); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); fig, ax = plt.subplots(1, 2, figsize=(10.4, 4.3), width_ratios=(1.15, 1)); ink, blue, red = "#22262b", "#3b6ea8", "#d5573b"
    y = list(A["years"]); v = [A["years"][k]["usd"] / 1e6 for k in y]; a = ax[0]; a.bar(y, v, color=red, width=.68)
    for i, k in enumerate(v): a.text(i, k + .7, f"${k:.1f} M", ha="center", fontsize=9, color=ink)
    a.set_title("Payments listed a second time, by fiscal year", loc="left", fontsize=11.5, color=ink, pad=12); a.set_ylim(0, max(v) * 1.14); a.set_yticks([])
    m = next(k for k in A["matches"] if k["line"].startswith("Community Care")); a = ax[1]; b = [m["shown"] / 1e6, m["without"] / 1e6, m["without"] / 1e6]
    a.bar([0], [b[1]], color=blue, width=.62); a.bar([0], [b[0] - b[1]], bottom=[b[1] * 1.008], color=red, width=.62); a.bar([1], [b[2]], color="#7d8894", width=.62)
    a.text(0, b[0] + .25, f"${m['shown']:,.0f}", ha="center", fontsize=9.5, color=red, fontweight="bold"); a.text(1, b[2] + .25, f"${m['without']:,.0f}", ha="center", fontsize=9.5, color=ink); a.text(0, b[1] / 2, f"without the\nsecond rows\n${m['without']:,.0f}", ha="center", va="center", color="white", fontsize=8.6, fontweight="bold")
    a.set_xticks([0, 1], ["Public checkbook", "Comptroller's printed books"]); a.set_yticks([]); a.set_ylim(0, b[0] * 1.14); a.set_xlim(-.6, 1.6); a.set_title("One line: community care coordination, 2023", loc="left", fontsize=11.5, color=ink, pad=12)
    for a in ax:
        for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    fig.text(.012, .015, "Red: the same voucher line, amount and day, listed again under a second payment number.\nSource: data.ct.gov (ajdm-rvz7), read December 27, 2026, and the Comptroller's budget report for fiscal 2023.", fontsize=8.6, color="#666")
    fig.tight_layout(rect=(0, .08, 1, 1)); fig.savefig(out, dpi=dpi); plt.close(fig)


if __name__ == "__main__": draw(sys.argv[1] if len(sys.argv) > 1 else "research/ctbuy/doubled.png")
