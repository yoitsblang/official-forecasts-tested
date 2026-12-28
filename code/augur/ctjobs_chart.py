"""Picture for finding 71: small business awards in Connecticut, job check finished or still pending, by year of contract."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=150):
    r = json.load(open("research/ctjobs/audit.json", encoding="utf8"))["small_business_by_year"]; ink, blue, red, pale = "#22262b", "#3b6ea8", "#d5573b", "#9db8d4"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); Y = [str(y) for y in range(2012, 2020)]; done = [r[y].get("met", 0) + r[y].get("not met", 0) + r[y].get("closed", 0) for y in Y]; wait = [r[y].get("pending", 0) for y in Y]
    f, x = plt.subplots(figsize=(9.6, 4)); i = range(len(Y)); x.bar(i, done, color=pale, width=.66); x.bar(i, wait, bottom=done, color=red, width=.66)
    for k, a, b in zip(i, done, wait): x.text(k, a + b + 6, f"{b} open", ha="center", color=red, weight="bold"); a > 20 and x.text(k, a / 2, a, ha="center", va="center", color=ink)
    x.set_xticks(list(i), Y); x.set_yticks([]); x.tick_params(length=0); [x.spines[q].set_visible(False) for q in ("top", "right", "left")]; x.set_title("Did the jobs come? Connecticut's small business awards by year of contract", loc="left", fontsize=12, color=ink); x.set_ylim(0, 455); x.text(7.4, 400, "red: check still \"pending\"", ha="right", color=red); x.text(7.4, 372, "blue: checked, or company closed", ha="right", color=blue)
    f.tight_layout(); f.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
