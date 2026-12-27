"""Picture for the finding on running the tap (F356).   python -m augur.tapflush_chart [file]"""
import sys

from .tapflush import load


def draw(out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    b = load("exam"); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    G = [(0, .5, "0"), (.5, 1.5, "1"), (1.5, 2.5, "2"), (2.5, 4.5, "3 to 4"), (4.5, 9.5, "5 to 9")]; v = []; n = []
    for lo, hi, _ in G: q = b[(b.p1 >= lo) & (b.p1 < hi)]; v.append(100 * float((q.p2 >= 10).mean())); n.append(len(q))
    fig, a = plt.subplots(figsize=(10.6, 5.6), dpi=190); a.bar(range(5), v, width=.62, color=["#9aa5b1"] * 3 + ["#c4512d"] * 2)
    for i, x in enumerate(v): a.text(i, x + .5, f"{x:.1f}%", ha="center", fontsize=14, fontweight="bold", color=INK)
    a.set_xticks(range(5), [f"{g[2]}\n{k:,} kits" for g, k in zip(G, n)], fontsize=11.5, color=INK); a.set_yticks([]); a.tick_params(length=0); a.set_ylim(0, max(v) * 1.15); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
    a.set_xlabel("Lead in the first bottle, right after opening the tap (parts per billion)", fontsize=11, color=SOFT, labelpad=8)
    fig.suptitle("A first glass that looks fine can be followed by a bad one", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .885, "Homes with 10 parts per billion of lead or more after the tap has run one to two minutes", fontsize=11.5, color=SOFT)
    fig.text(.03, .02, "New York City's free home test kits, 2023 to 2025. Source: NYC Open Data k5us-nav4.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.03, right=.985, top=.85, bottom=.23); fig.savefig(out); print([round(x, 2) for x in v], n)


if __name__ == "__main__": draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/tap-flush.png")
