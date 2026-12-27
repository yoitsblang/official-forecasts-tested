"""Picture for the finding on bedbug forms (F360).   python -m augur.bedbugs_chart [file]"""
import json
import sys

from . import bedbugs as B


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, PALE = "#191919", "#666666", "#c4512d", "#2f6690", "#e6e6e6"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    e, k = (json.loads((B.OUT / f"{n}.json").read_text(encoding="utf-8")) for n in ("exam", "break"))
    rows = [("All 600 buildings", e["record, form 0"]), ("Under 20 homes", e["small, large"][0]), ("100 homes and more", e["small, large"][1]),
            ("Owner had already signed\nthat the bedbugs were treated", k["exam"]["owner signed for the repair before filing"][0])]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180, gridspec_kw=dict(width_ratios=[1.25, 1]))
    for i, (n, v) in enumerate(rows):
        a.barh(-i, 100, color=PALE, height=.56)
        a.barh(-i, 100 * v, color=RED, height=.56)
        a.text(100 * v - 1.5, -i, f"{100 * v:.0f}%", ha="right", va="center", fontsize=14, fontweight="bold", color="white")
        a.text(-2, -i, n, ha="right", va="center", fontsize=11.5, color=INK)
    a.set_xlim(0, 100)
    a.set_title("The city found bedbugs in the building that year.\nThe owner's form for tenants says: 0 apartments", loc="left", fontsize=12, color=INK, pad=10)
    A = [("city finds\nbedbugs", e["form 0: record or not, violation"]), ("tenant complains\nof bedbugs", e["form 0: record or not, complaint"])]
    for i, (n, v) in enumerate(A):
        for j, (z, c) in enumerate(((v[1], "#9aa7b0"), (v[0], BLUE))):
            b.bar(i + (j - .5) * .36, 100 * z, width=.33, color=c)
            b.text(i + (j - .5) * .36, 100 * z + .4, f"{100 * z:.1f}%" if z < .1 else f"{100 * z:.0f}%", ha="center", fontsize=13, fontweight="bold", color=INK)
    b.set_xticks([0, 1], [n for n, _ in A], fontsize=11.5, color=INK)
    b.set_ylim(0, 24)
    b.text(-.36, 21.4, "city had found bedbugs the year before", color=BLUE, fontsize=11, fontweight="bold")
    b.text(-.36, 19.9, "like buildings, no city finding", color="#75838d", fontsize=11, fontweight="bold")
    b.set_title("Forms that say 0: what happens in the\nnine months after the form", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b):
        q.set_yticks([])
        q.tick_params(length=0)
        [q.spines[s].set_visible(False) for s in ("top", "right", "left")]
    a.spines["bottom"].set_visible(False)
    a.set_xticks([])
    fig.suptitle("New York's bedbug form for tenants often says zero where the city had just found them", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "Buildings with three or more homes, years ending October 2024 and October 2025. Like buildings = same size and district. Source: New York City open data (owners' filings, housing violations, complaints).", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.2, right=.985, top=.79, bottom=.13, wspace=.1)
    fig.savefig(out)


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/bedbug-forms.png")
