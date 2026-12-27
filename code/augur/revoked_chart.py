"""Picture for finding 69: money left after each kind of lock, and who is still listed."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=150):
    p = json.load(open("research/revoked/audit.json", encoding="utf8"))["page"]; m = json.load(open("research/medicaid/audit.json", encoding="utf8")); k = "without_the_largest_of_the_year_before"; ink, blue, red, grey = "#22262b", "#3b6ea8", "#d5573b", "#dfe3e8"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5})
    w = lambda q: m[q]["equal_windows"]["days_31_to_396"]["paid"] / m[q]["equal_windows"]["year_before"]["paid"]; L = [("Provider number\nshut off", w("shut_off"), blue), ("Banned from all\nfederal programs", w("banned"), blue), ("Thrown out\nby Medicare", p["year_after"][k] / p["year_before"][k], red)]
    f, (a, b) = plt.subplots(1, 2, figsize=(10.6, 3.9), gridspec_kw=dict(width_ratios=[1.25, 1]))
    for i, (n, v, c) in enumerate(L[::-1]): a.barh(i, 1, color=grey, height=.5); a.barh(i, v, color=c, height=.5); a.text(v + .02, i, f"{v * 100:.0f}% left", va="center", color=ink)
    a.set_yticks(range(3), [x[0] for x in L[::-1]]); a.set_title("Medicaid money in the year after,\ncompared with the year before", loc="left", fontsize=11.5, color=ink); a.set_xlim(0, 1)
    s = p["still_listed_after_180_days"]; n, e = s["listed_without_those"], s["eligible"]; b.barh(0, e, color=grey, height=.34); b.barh(0, n, color=red, height=.34); b.text(0, .3, f"{n:,} still listed as active", color=red, va="bottom"); b.text(0, -.3, f"of {e:,} revoked for a felony, billing abuse\nor false information", va="top", color=ink); b.set_ylim(-1.2, 1.2); b.set_yticks([]); b.set_title("On a state's Medicaid list\nhalf a year later", loc="left", fontsize=11.5, color=ink)
    for x in (a, b): x.set_xticks([]); x.tick_params(length=0); [x.spines[q].set_visible(False) for q in x.spines]
    f.tight_layout(w_pad=4); f.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
