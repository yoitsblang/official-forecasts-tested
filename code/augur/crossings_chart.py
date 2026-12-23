"""The picture for finding 18: what the government's crossing tool expects, what ours expects, what happened.   python -m augur.crossings_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(outs=("public_repo/findings/img/rail-crossings.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/crossings/summary.json").read_text()); INK, SOFT, GRID, BLUE, RED = "#191919", "#666666", "#e6e6e6", "#257de0", "#c2410c"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150, gridspec_kw=dict(width_ratios=[1.25, 1])); G = J["by past crashes"]; L = [("0", "No crash"), ("1", "One crash"), ("2", "Two crashes"), ("3 or more", "Three or more")]
    for i, (k, n) in enumerate(L):
        y = len(L) - 1 - i
        for w, c, dy in (("tool", RED, .13), ("ours", BLUE, -.13)): v, lo, hi = G[k][w]; a.plot([lo, hi], [y + dy] * 2, color=c, lw=2, solid_capstyle="round"); a.plot(v, y + dy, "o" if w == "ours" else "s", color=c, ms=9, mec="white", mew=1.5); a.text(hi * 1.07 if w == "tool" and v > 1 or w == "ours" else lo / 1.07, y + dy, f"{v:.2f}", fontsize=10.5, color=INK, va="center", ha="left" if w == "tool" and v > 1 or w == "ours" else "right")
    a.axvline(1, color=INK, lw=1.2); a.set_xscale("log"); a.set_xlim(.12, 3); a.set_xticks([.2, .5, 1, 2], ["a fifth", "half", "right", "double"]); a.minorticks_off(); a.set_yticks(range(len(L)), [n for _, n in L][::-1]); a.set_ylim(-.6, len(L) - .3)
    a.set_title("Crashes expected against crashes that happened", loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); a.text(0, 1.035, "crossings by their crashes in the five years before; line: 95% range", transform=a.transAxes, fontsize=10.5, color=SOFT)
    for x, c, m, n in ((.02, RED, "s", "Government tool"), (.30, BLUE, "o", "Ours")): a.plot(x + .01, .035, m, color=c, ms=8, transform=a.transAxes, clip_on=False); a.text(x + .035, .035, n, transform=a.transAxes, fontsize=10.5, va="center", color=INK)
    P = list(J["lists"].items()); y = 0
    for (n, d), t in zip(P, ("Quiet crossings ours called worst", "One-crash crossings ours called safest")):
        b.text(0, -y + .62, t, fontsize=11, color=INK, fontweight="bold")
        for k, c, m in (("tool", RED, "Tool expected"), ("ours", BLUE, "Ours expected"), ("hit", INK, "Happened")): b.barh(-y, d[k], height=.62, color=c); b.text(d[k] + 10, -y, f"{d[k]:.0f}", va="center", fontsize=10.5, color=INK); b.text(-12, -y, m, va="center", ha="right", fontsize=10.5, color=INK); y += 1
        y += 1.1
    b.set_xlim(0, 760); b.set_ylim(-y + 1.3, 1.1); b.set_yticks([]); b.set_xticks([0, 200, 400, 600]); b.set_title("Two lists of 1,000 crossings, made each January", loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); b.text(0, 1.035, "crashes in the year that followed, 2020 to 2025 together", transform=b.transAxes, fontsize=10.5, color=SOFT)
    for z in (a, b): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis="x", color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .015, "US public crossings, FRA inventory as it stood each January 1 and Form 57 crash reports. Tool: our copy of GXAPS, checked on 158 of its live numbers (off by 4% at most).", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2.5)
    for o in outs: fig.savefig(R / o, facecolor="white"); print(o)


def draw_old(outs=("public_repo/findings/img/rail-old-new.png",)):
    """the formula of the 1980s, its replacement, and what happened"""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/crossings/replaced.json").read_text()); INK, SOFT, GRID, TEAL, RED = "#191919", "#666666", "#e6e6e6", "#008a6e", "#c2410c"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, a = plt.subplots(figsize=(10.5, 5.2), dpi=150); y = 0
    for k, t in (("none", "Crossings without a crash in five years"), ("one", "Crossings with exactly one")):
        d = J[f"counts, {k}"]; a.text(0, -y + .62, t, fontsize=12, color=INK, fontweight="bold")
        for w, c, n in (("old", TEAL, "Formula of the 1980s expected"), ("new", RED, "Its replacement, in use now"), ("happened", INK, "Happened")): a.barh(-y, d[w], height=.62, color=c); a.text(d[w] + 70, -y, f"{d[w]:,}", va="center", fontsize=11.5, color=INK); a.text(-90, -y, n, va="center", ha="right", fontsize=11.5, color=INK); y += 1
        y += 1.1
    a.set_xlim(0, 7900); a.set_ylim(-y + 1.3, 1.1); a.set_yticks([]); a.set_xticks([0, 2000, 4000, 6000], ["0", "2,000", "4,000", "6,000"]); a.set_title("Crashes at US rail crossings in the next year, expected and real", loc="left", fontsize=13.5, color=INK, fontweight="bold", pad=24); a.text(0, 1.03, "predicted each January 1 from 2020 to 2025, six years together", transform=a.transAxes, fontsize=11, color=SOFT)
    a.set_facecolor("white"); a.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); a.grid(axis="x", color=GRID, lw=.8); a.set_axisbelow(True); [s.set_visible(False) for s in a.spines.values()]
    fig.text(.02, .012, "Public crossings, FRA inventory as it stood each January 1 and Form 57 crash reports. Both formulas: our copies, checked on the public tool's own numbers.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1))
    for o in outs: fig.savefig(R / o, facecolor="white"); print(o)


if __name__ == "__main__": draw(); draw_old()
