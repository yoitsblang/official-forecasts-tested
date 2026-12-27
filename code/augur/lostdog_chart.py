"""Picture for the finding on lost dogs (F357).   python -m augur.lostdog_chart [file]"""
import sys

import numpy as np

from . import lostdog as L

NAME = dict(Dallas="Dallas", Austin="Austin*", LongBeach="Long Beach", SanJose="San Jose", Montgomery="Montgomery Co., MD", Louisville="Louisville", Norfolk="Norfolk", Sonoma="Sonoma County")


def draw(out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    INK, SOFT, RED, BLUE = "#191919", "#666666", "#c4512d", "#2f6690"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); K = [1, 3, 5, 7, 10]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180, gridspec_kw=dict(width_ratios=[1, 1.12]))
    d = L.dallas("exam"); d = d[d.due > 0]
    for c, col, t, xy in ((0, RED, "no chip\n(held 3 days)", (1.1, 23)), (1, BLUE, "chip\n(held 5 days)", (6.45, 24.5))): y = 100 * L.curve(d[d.chip == c], 13).other_today; a.plot(range(13), y, color=col, lw=2.6, marker="o", ms=5); a.text(*xy, t, color=col, fontsize=11.5, fontweight="bold", va="bottom")
    a.set_ylim(0, 34); a.set_xlim(-.3, 12.3); a.set_xticks(range(0, 13, 2)); a.set_yticks([0, 10, 20, 30], ["0", "10", "20", "30%"]); a.tick_params(length=0, labelsize=10.5, colors=SOFT); a.grid(axis="y", color="#e6e6e6", lw=.8); a.set_axisbelow(True); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
    a.set_xlabel("Days since the dog came in", fontsize=11, color=SOFT); a.set_title("Dallas: of the dogs still there, how many leave\nto somebody else that day", loc="left", fontsize=12, color=INK, pad=10)
    Z = {}
    for n in NAME: x = L.load(n, "exam"); x = x[x.t < "2025-04-01"] if n == "Austin" else x; Z[n] = 100 * L.net(x)[K]
    o = sorted(NAME, key=lambda n: -Z[n][3]); M = np.array([Z[n] for n in o]); b.imshow(M, aspect="auto", cmap=LinearSegmentedColormap.from_list("r", ["#fbf3ef", "#e9a58c", RED]), vmin=0, vmax=65)
    for i in range(len(o)):
        for j in range(5): b.text(j, i, f"{M[i, j]:.0f}%", ha="center", va="center", fontsize=12, fontweight="bold", color="white" if M[i, j] > 46 else INK)
    b.set_xticks(range(5), [f"day {k}" for k in K], fontsize=11, color=INK); b.set_yticks(range(len(o)), [NAME[n] for n in o], fontsize=11, color=INK); b.tick_params(length=0); b.xaxis.tick_top(); [s.set_visible(False) for s in b.spines.values()]
    b.set_title("Already gone if the owner first comes on ...", loc="left", fontsize=12, color=INK, pad=10)
    fig.suptitle("The shelter keeps a lost dog for its owner for a few days. Then it goes fast", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "Stray dogs, 2025 and 2026. Gone = adopted, rescued, in foster care, moved or dead. *Austin: January to March 2025. Source: the cities' and counties' open shelter records.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.045, right=.985, top=.79, bottom=.15, wspace=.36); fig.savefig(out); print({NAME[n]: Z[n].round(1).tolist() for n in o})


if __name__ == "__main__": draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/lost-dogs.png")
