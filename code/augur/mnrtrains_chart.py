"""Picture for the finding on Stamford's trains (F369).   python -m augur.mnrtrains_chart both | draw [file]"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "research/mnrtrains"


def both():
    """every weekday train with 100 days or more in 2025 and in 2026: share of bad days"""
    from . import mnrtrains as M
    o = M.table(); o = o[(o.period != "weekend") & o.day.isin(M.covered())]; f = lambda y: o[(o.day >= f"{y}-01-01") & (o.day <= f"{y}-12-31")].groupby(["train", "inb"]).agg(bad=("bad", "mean"), late=("bad", "sum"), n=("bad", "size"), stam=("stam", "last")); a, b = f(2025), f(2026); j = b.join(a, lsuffix="26", rsuffix="25", how="left").reset_index(); j = j[j.n26 >= 100]; k = j[j.n25 >= 100]
    w0, w1 = set(k.nlargest(20, "bad25").train), set(k.nlargest(20, "bad26").train); out = dict(rows=[[int(x.train), int(x.inb), int(x.stam26), round(100 * x.bad26, 1), int(x.late26), int(x.n26), None if not x.n25 >= 100 else round(100 * x.bad25, 1)] for x in j.itertuples()], both=len(k), rank=round(float(k.bad25.corr(k.bad26, method="spearman")), 2), worst20_again=len(w0 & w1), worst20_of_2025_in_2026=round(100 * float(k[k.train.isin(w0)].bad26.mean()), 1), all_2026=round(100 * float(k.bad26.mean()), 1)); (R / "trains.json").write_text(json.dumps(out)); return out


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, PALE = "#191919", "#666666", "#c4512d", "#2f6690", "#c9d1d6"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    t = json.loads((R / "trains.json").read_text()); X = t["rows"]; tm = lambda m: f"{(m // 60 - 1) % 12 + 1}:{m % 60:02d}"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=182, gridspec_kw=dict(width_ratios=[1.6, 1]))
    for i, c, n in ((0, PALE, "from New York"), (1, RED, "to New York")): z = [x for x in X if x[1] == i]; a.scatter([x[2] / 60 for x in z], [x[3] for x in z], s=34, color=c, edgecolor=INK, lw=.4, label=n, zorder=3 + i)
    for x in sorted((x for x in X if x[1] == 1), key=lambda x: -x[3])[:4]: a.annotate(f"{tm(x[2])}, {x[4]} of {x[5]} days", (x[2] / 60, x[3]), xytext=(8, 2), textcoords="offset points", fontsize=10.5, color=INK, fontweight="bold")
    a.set_xticks([6, 9, 12, 15, 18, 21, 24], ["6 AM", "9 AM", "noon", "3 PM", "6 PM", "9 PM", "midnight"], fontsize=10.5); a.set_xlim(4.5, 26); a.set_ylabel("bad days in 2026, %", fontsize=11, color=INK); a.set_xlabel("time at Stamford", fontsize=11, color=INK); a.legend(frameon=False, fontsize=10.5, loc="upper right")
    a.set_title("Every weekday train at Stamford, 2026:\nlate by 6 minutes or more, cancelled or ended early", loc="left", fontsize=12, color=INK, pad=10)
    z = [x for x in X if x[6] is not None]; b.scatter([x[6] for x in z], [x[3] for x in z], s=30, c=[RED if x[1] else PALE for x in z], edgecolor=INK, lw=.4, zorder=3); b.set_xlabel("bad days in 2025, %", fontsize=11, color=INK); b.set_ylabel("bad days in 2026, %", fontsize=11, color=INK)
    b.set_title(f"The same trains again: {t['worst20_again']} of the 20 worst\nof 2025 are among the 20 worst of 2026", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b): q.set_ylim(-.5, 24); q.tick_params(labelsize=10, colors=INK); [q.spines[w].set_visible(False) for w in ("top", "right")]
    fig.suptitle("“97% on time” hides the same few trains, day after day", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "Metro-North, New Haven Line trains that stop at Stamford, weekdays, trains with 100 days or more. Late means at the last stop. Source: the railroad's list of late trains (data.ny.gov) and its timetables.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.055, right=.985, top=.79, bottom=.17, wspace=.15); fig.savefig(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["both"]: o = both(); print({k: v for k, v in o.items() if k != "rows"})
    else: draw(sys.argv[2] if len(sys.argv) > 2 else "public_repo/findings/img/stamford-trains.png")
