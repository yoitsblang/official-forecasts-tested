"""Picture for the finding on pay by company (F343).   python -m augur.wages_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/company-pay.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    G = json.loads((R / "research/wages/exam_fixed.json").read_text())["2026"]["last_without_level"]["groups"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    T = [("top tenth", "Top tenth"), ("top quarter", "Top quarter"), ("middle half", "Middle half"), ("lowest quarter", "Lowest quarter"), ("lowest tenth", "Lowest tenth")]; fig, a = plt.subplots(figsize=(10.6, 4.6), dpi=200); a.axvline(0, color="#bbbbbb", lw=1, zorder=0)
    for i, (k, t) in enumerate(T):
        l, n = G[k]["last_pct"], G[k]["now_pct"]; f = lambda v: f"{'+' if v > 0 else '−'}{abs(v):.0f}%"
        a.barh(-i + .19, l, height=.32, color="#b9c6cd"); a.barh(-i - .17, n, height=.38, color="#2f6f8f" if n > 0 else "#c0392b"); d = 1 if n > 0 else -1; a.text(l + d * .7, -i + .19, f(l), ha="left" if d > 0 else "right", va="center", fontsize=9.5, color=SOFT); a.text(n + d * .7, -i - .17, f(n), ha="left" if d > 0 else "right", va="center", fontsize=12, fontweight="bold", color=INK); a.text(-39, -i, t, ha="left", va="center", fontsize=11, color=INK)
    a.set_xlim(-39.5, 40); a.set_ylim(-4.6, .6); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    fig.suptitle("Companies that paid well last year pay well again", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .86, "Middle offer against other companies for the same job in the same county. Gray: 2025, the year that sorts them. Color: 2026.", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "US offers filed for H-1B visas, base pay, 6,488 companies with five or more offers in both fiscal years.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.03, right=.985, top=.84, bottom=.08); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
