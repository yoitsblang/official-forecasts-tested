"""Picture for the finding on septic systems (F364).   python -m augur.septic_chart [file]"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "research/septic"


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, PALE = "#191919", "#666666", "#c4512d", "#2f6690", "#c9d1d6"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    p, e = (json.loads((R / f"{n}.json").read_text(encoding="utf-8")) for n in ("practice", "exam")); K = "by age of the permit: n, field bad, overall unsatisfactory"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180, gridspec_kw=dict(width_ratios=[1.35, 1]))
    rows = [("under 10\nyears", "(0.0, 10.0]"), ("10 to 20", "(10.0, 20.0]"), ("20 to 30", "(20.0, 30.0]"), ("over 30", "(30.0, 60.0]"), ("no permit\non record", "none on record")]
    for i, (n, k) in enumerate(rows):
        v = 100 * e[K][k][1]; a.bar(i, v, width=.62, color=RED); a.text(i, v + 1, f"{v:.0f}%", ha="center", fontsize=15, fontweight="bold", color=INK)
        if p[K][k][0] >= 500: a.plot([i - .36, i + .36], [100 * p[K][k][1]] * 2, color=INK, lw=2)
    a.set_xticks(range(5), [n for n, _ in rows], fontsize=11.5, color=INK); a.set_ylim(0, 57); a.text(-.4, 50, "black line: 2012 to 2018", fontsize=10.5, color=INK)
    a.set_title("The drain field, the expensive part, is found bad:\nby the age of the last permit for the system", loc="left", fontsize=12, color=INK, pad=10)
    s, u, z = e["replaced from day 90 to 3 years"]["Satisfactory"][1], e["bad field: replaced within 3 years"][1], e["bad field: no permit of any kind within 3 years"][0]
    for i, (n, v, c) in enumerate((("System passed:\nnew one within\nthree years", s, BLUE), ("Drain field bad:\nnew system within\nthree years", u, RED), ("Drain field bad:\nno permit of any\nkind found", z, PALE))):
        b.bar(i, 100 * v, width=.6, color=c); b.text(i, 100 * v + 1, f"{100 * v:.0f}%", ha="center", fontsize=15, fontweight="bold", color=INK)
    b.set_xticks(range(3), ["System passed:\nnew one within\n3 years", "Drain field bad:\nnew system within\n3 years", "Drain field bad:\nno permit of any\nkind found"], fontsize=11, color=INK); b.set_ylim(0, 57)
    b.set_title("What the state's permits show afterwards", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b):
        q.set_yticks([]); q.tick_params(length=0); [q.spines[w].set_visible(False) for w in ("top", "right", "left")]
    fig.suptitle("Buying a house with a septic system? Look up the permit before you make an offer", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "13,636 inspections at home sales in Delaware, January 2019 to 2026; what came after: inspections until November 2023. Source: State of Delaware open data.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.03, right=.985, top=.79, bottom=.19, wspace=.08)
    fig.savefig(out)


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/septic-systems.png")
