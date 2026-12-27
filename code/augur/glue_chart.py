"""Picture for the finding on wind power at prices under zero (F348).   python -m augur.glue_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/wind-switched-off.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    X = json.loads((R / "research/glue/exam.json").read_text())["wind"]["came short by price, official"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    G = [("(60, 2000]", "over 60"), ("(20, 60]", "20 to 60"), ("(1, 20]", "1 to 20"), ("(-1, 1]", "about 0"), ("(-20, -1]", "-1 to -20"), ("(-600, -20]", "under -20")]; P = [("ES", "Spain", "#8a6bb0"), ("DE", "Germany", "#2f6f8f"), ("DK", "Denmark", "#5b9a68"), ("NL", "Netherlands", "#e08e45")]
    fig, a = plt.subplots(figsize=(10.6, 6), dpi=190); a.axhline(0, color="#bbbbbb", lw=1); last = {}
    for k, n, c in P: v = [100 * X[k][g] for g, _ in G]; a.plot(range(6), v, color=c, lw=2.6, marker="o", ms=7); last[k] = v[-1]
    y = dict(last); o = sorted(y, key=y.get)
    for p, q in zip(o, o[1:]): y[q] = max(y[q], y[p] + 2.6)
    for k, n, c in P: a.text(5.15, y[k], f"{n} {last[k]:+.0f}%", va="center", fontsize=11.5, fontweight="bold", color=c)
    a.set_xlim(-.3, 6.5); a.set_xticks(range(6), [n for _, n in G], fontsize=11, color=INK); a.tick_params(length=0); t = [-40, -30, -20, -10, 0, 10, 20]; a.set_yticks(t, [f"{v:+d}%" if v else "as forecast" for v in t], fontsize=10, color=SOFT); a.grid(axis="y", color="#eeeeee"); a.set_axisbelow(True); [s.set_visible(False) for s in a.spines.values()]; a.set_xlabel("Germany's price for that hour, set the day before (euro per megawatt hour)", fontsize=10.5, color=SOFT, labelpad=8)
    fig.suptitle("When power costs nothing, less wind power comes than officially forecast", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .9, "Wind power delivered against the grid operators' day-ahead forecast, all hours of the group added up.", fontsize=10.5, color=SOFT)
    fig.text(.03, .02, "January 2024 to December 21, 2026. Sources: ENTSO-E through Energy-Charts, SMARD.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.1, right=.985, top=.86, bottom=.16); fig.savefig(R / out); print({k: [round(100 * X[k][g], 1) for g, _ in G] for k, _, _ in P})


if __name__ == "__main__": draw()
