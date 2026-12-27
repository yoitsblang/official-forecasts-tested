"""Picture for finding 67: the filler in the federal Medicaid file, and payments before and after a ban or a shut-off."""
import json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=163):
    A = json.loads(Path("research/medicaid/audit.json").read_text()); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); fig, ax = plt.subplots(1, 2, figsize=(10.4, 4.3), width_ratios=(1, 1.1)); ink, blue, red, pale = "#22262b", "#3b6ea8", "#d5573b", "#b9c3cf"
    f = A["filler"]; real = (f["file_total"] - f["dollars"]) / 1e12; fake = f["dollars"] / 1e12; a = ax[0]
    a.bar([0], [real], color=blue, width=.55); a.bar([0], [fake], bottom=[real], color=red, width=.55); a.bar([1], [real], color=blue, width=.55)
    a.text(0, real + fake / 2, f"${fake:.2f} trillion\nof blanks counted\nas dollars", ha="center", va="center", color="white", fontsize=10); a.text(1, real + .5, f"${real:.2f} trillion", ha="center", color=ink); a.text(0, real + fake + .4, f"${real + fake:.1f} trillion", ha="center", color=ink)
    a.set_xticks([0, 1], ["File as published", "Without the blanks"]); a.set_title("Medicaid payments 2018 to 2024, added up", loc="left", fontsize=11.5, color=ink, pad=12); a.set_ylim(0, 24.5); a.set_yticks([])
    a = ax[1]
    for i, (k, n) in enumerate((("banned", "Banned"), ("shut_off", "Number shut off"))):
        w = A[k]["equal_windows"]; u, v = w["year_before"]["paid"], w["days_31_to_396"]["paid"]; y = 1 - i; a.barh([y + .2], [100], height=.32, color=pale); a.barh([y - .2], [100 * v / u], height=.32, color=red)
        a.text(98, y + .2, f"year before: ${u / 1e6:,.1f} million", ha="right", va="center", color=ink); a.text(100 * v / u + 1.5, y - .2, f"year after: ${v / 1e6:,.1f} million", va="center", color=ink)
    a.set_yticks([1, 0], ["Banned", "Number\nshut off"]); a.set_xticks([]); a.set_xlim(0, 103); a.set_title("Most of the money stops, a little does not", loc="left", fontsize=11.5, color=ink, pad=12)
    for x in ax:
        for s in ("top", "right", "left"): x.spines[s].set_visible(False)
        x.tick_params(length=0)
    ax[1].spines["bottom"].set_visible(False); fig.tight_layout(w_pad=3); fig.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 163)
