"""Picture for finding 70: what the charity kept, and what the contract promised."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=150):
    p = json.load(open("research/charity/audit.json", encoding="utf8"))["page"]; ink, blue, red, pale = "#22262b", "#3b6ea8", "#d5573b", "#9db8d4"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); k, m = p["kept"], p["minimum"]
    A = [("Nothing, or a loss", k["nothing"], red), ("Under 25 cents", k["under_quarter"], pale), ("25 to 50 cents", k["quarter_to_half"], pale), ("Half or more", k["half_or_more"], blue)]; B = [("No minimum", m["zero"], red), ("1 cent or less", m["one_percent_or_less"], red), ("1 to 25 cents", m["under_quarter"], pale), ("25 cents or more", m["quarter_or_more"], blue)]
    f, X = plt.subplots(1, 2, figsize=(10.6, 3.7))
    for x, L, n, t in ((X[0], A, p["reports"], f"What the charity kept of each dollar\n{p['reports']:,} money reports"), (X[1], B, p["campaigns"], f"What the contract promised it at least\n{p['campaigns']:,} campaigns")):
        for i, (q, v, c) in enumerate(L[::-1]): x.barh(i, v / n, color=c, height=.6); x.text(v / n + .008, i, f"{v / n * 100:.0f}%", va="center", color=ink)
        x.set_yticks(range(4), [q[0] for q in L[::-1]]); x.set_title(t, loc="left", fontsize=11.5, color=ink); x.set_xticks([]); x.set_xlim(0, .48); x.tick_params(length=0); [x.spines[q].set_visible(False) for q in x.spines]
    f.tight_layout(w_pad=4); f.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
