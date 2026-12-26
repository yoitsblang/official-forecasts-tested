"""Picture for the finding on ride prices (F340).   python -m augur.surge_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/ride-prices.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = json.loads((R / "research/surge/exam.json").read_text())["all"]; K = json.loads((R / "research/surge/break.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    u = E["Uber"]; L = [("For comparison: ordinary price, 15 min later", 100 * K["ordinary"]["15"][2], "#9aa5ab"), ("Wait 15 minutes", 100 * u["1.25"]["15"]["down10"], "#2f6f8f"), ("Wait 1 hour", 100 * u["1.25"]["60"]["down10"], "#2f6f8f"), ("Walk to the best zone within a mile", 100 * K["walk"]["1.25-1.5"][1], "#2f6f8f"), ("Look at Lyft, outside Manhattan", 100 * K["Lyft by the ride itself"]["5 elsewhere 1.25"][2], "#c0392b"), ("Look at Lyft, starting in Manhattan", 100 * K["Lyft by the ride itself"]["5 Manhattan 1.25"][2], "#c0392b")]
    fig, a = plt.subplots(figsize=(10.6, 4.7), dpi=200)
    for i, (t, v, c) in enumerate(L): a.barh(-i, v, height=.66, color=c); a.text(v + 1, -i, f"{v:.0f}%", va="center", fontsize=13, fontweight="bold", color=INK); a.text(-1.2, -i, t, ha="right", va="center", fontsize=11, color=INK)
    a.set_xlim(0, 85); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    fig.suptitle("Uber costs 25 to 50% more than usual: what gets you a price at least 10% lower?", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .855, "How often each move finds a price at least 10% lower", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "New York City, January, April, July and September 2026. Middle price of the rides in one zone in 5 minutes. The grey bar is plain chance.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.36, right=.985, top=.83, bottom=.08); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
