"""Picture for the finding "Is it worth fighting?" (F324).   python -m augur.fightit_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/fightit/tables.json"
PICK = ["Knee injections (hyaluronic acid)", "Weight loss drug", "Migraine drug", "Biologic drug (Humira, Stelara and others)", "Mental health: residential stay", "Diabetes drug", "MRI scan", "Cancer drug", "Pain medicine", "CT scan", "Bone or joint surgery", "Other lab test", "Nursing home or rehab stay"]


def draw(out="public_repo/findings/img/worth-fighting.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = {n: (p, k) for n, k, p in json.loads(F.read_text(encoding="utf8"))["care"]}; INK, SOFT, BLUE = "#191919", "#666666", "#2a78d6"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 6.2), dpi=200); L = sorted(((n, *T[n]) for n in PICK), key=lambda r: -r[1]); allp = T["Something else, or all kinds"][0]
    for i, (n, p, k) in enumerate(L): y = -i; ax.barh(y, p, height=.62, color=BLUE); ax.text(-1.5, y, n.replace(" (Humira, Stelara and others)", "").replace(" (hyaluronic acid)", ""), ha="right", va="center", fontsize=11.5, color=INK); ax.text(p + 1.5, y, f"{p}%", ha="left", va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.plot([allp, allp], [-len(L) + .5, .6], color=INK, lw=1, ls=(0, (4, 3)), zorder=0); ax.text(allp, .75, f"all refusals: {allp}%", ha="center", va="bottom", fontsize=9.5, color=SOFT); ax.set_xlim(0, 106); ax.set_ylim(-len(L) + .4, 1.3); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("The health plan said no. Outside doctors decide.", x=.03, ha="left", fontsize=15.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .905, "Share of refusals overturned by California's Independent Medical Review, 2023 to 2026", fontsize=10.5, color=SOFT); fig.text(.03, .02, "13 of 32 kinds of care, 8,237 decisions in all. Source: California Department of Managed Health Care.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.32, right=.97, top=.88, bottom=.06); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
