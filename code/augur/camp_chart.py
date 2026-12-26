"""Picture for the finding on sold-out campgrounds (F338).   python -m augur.camp_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/sold-out-campgrounds.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    C = json.loads((R / "research/camp/exam.json").read_text())["cutoff"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, ax = plt.subplots(1, 2, figsize=(10.6, 6.2), dpi=200)
    for a, k, t in ((ax[0], "0", "Online booking until the day itself"), (ax[1], "4", "Online booking closes four days before")):
        g = [C[y][k] for y in ("2024", "2025")]; n = [v["nights"] for v in g]; d = [sum(v["days"].get(str(i), 0) * m for v, m in zip(g, n)) / sum(n) for i in range(15)]; best = max(range(15), key=lambda i: d[i])
        for i in range(15):
            y = i - 14
            if k == "4" and i < 4: a.text(.1, -y - 14, "closed", va="center", fontsize=9.5, color=SOFT)
            else: a.barh(-y - 14, d[i], height=.7, color="#c0392b" if i == best else "#2f6f8f"); a.text(d[i] + .12, -y - 14, f"{d[i]:.1f}%", va="center", fontsize=10, color=INK)
            a.text(-.2, -y - 14, "same day" if i == 0 else f"{i} day{'s' if i > 1 else ''} before", ha="right", va="center", fontsize=10, color=INK)
        a.set_xlim(0, 8); a.set_ylim(-14.6, .6); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]; a.set_title(t, loc="left", fontsize=11.5, color=INK)
    fig.suptitle("Sold-out campgrounds: when cancelled sites are booked again", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.98); fig.text(.03, .905, "Share of all sites that came back, by day before the night", fontsize=10, color=SOFT)
    fig.text(.03, .016, "Recreation.gov, nights that were full 30 days before, October 2023 to September 2025. The rest came back more than 14 days before.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.115, right=.985, top=.85, bottom=.055, wspace=.32); fig.savefig(R / out); print(out, d)


if __name__ == "__main__": draw()
