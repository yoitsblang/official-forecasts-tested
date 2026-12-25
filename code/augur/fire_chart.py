"""Picture for the wildfire containment date finding (F317).   python -m augur.fire_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/wildfire-containment-dates.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads((R / "research/firedates/tables.json").read_text()); V = T["spread"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=150); L = list(V.items()); C = ["#257de0"] * 3 + ["#8a8a8a"] + ["#f47230"] * 5
    ax.bar(range(len(L)), [v for _, v in L], color=C, width=.74)
    for i, (_, v) in enumerate(L): ax.text(i, v + .5, f"{v:.0f}%", ha="center", fontsize=12, color=INK)
    e, m, l = sum(v for _, v in L[:3]), L[3][1], sum(v for _, v in L[4:]); top = 25.5
    for a, b, t in ((-.4, 2.4, f"contained earlier: {e:.0f}%"), (2.6, 3.4, f"on time: {m:.0f}%"), (3.6, 8.4, f"later, or never at 100%: {l:.0f}%")): ax.plot([a, b], [top - 1.4] * 2, color=SOFT, lw=1); ax.text((a + b) / 2, top - .8, t, ha="center", fontsize=11.5, color=INK, fontweight="bold")
    W = {"more than a week early": "over a week\nearly", "never reported": "closed below\n100%"}; ax.set_xticks(range(len(L)), [W.get(n, n.replace(" days ", " days\n").replace("month ", "month\n").replace("within a", "within\na")) for n, _ in L], fontsize=10.5, color=SOFT); ax.set_ylim(0, 27.5); ax.set_yticks([]); ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]; ax.axhline(0, color="#bbbbbb", lw=1)
    fig.suptitle("The first containment date for a big wildfire is seldom the day", x=.02, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.02, .895, f"{T['known']} US wildfires of 1,000 acres or more, 2014 to 2020, first official date at least a week ahead", fontsize=11, color=SOFT)
    fig.text(.02, .015, "Daily fire reports (ICS-209-PLUS). Closed below 100%: the reports went on past the date and ended without full containment. 119 more fires stopped reporting before the date: left out.".replace("119", str(T["fires"] - T["known"])), fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .035, 1, .88)); fig.savefig(R / out, facecolor="white"); print(out)


if __name__ == "__main__": draw()
