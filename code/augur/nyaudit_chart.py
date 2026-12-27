"""Picture for finding 68: what the state's files show against each record counted once."""
import json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=163):
    A = {f["id"]: f for f in json.loads(Path("research/nyportal/audit.json").read_text(encoding="utf8"))["files"]}; pick = lambda i, **k: next(x for x in A[i]["doubled"] if all(x[a] == b for a, b in k.items()))
    L = [("New welfare and food stamp cases\nchecked for fraud, Jan. to March 2026", pick("uubd-eei2", year="2026", quarter="1"), 1, ""), ("CUNY students,\nfall 2019", pick("366h-mnau", fall_term="Fall 2019"), 1, ""), ("Passengers boarding at\nNew York airports, 2022", pick("vpv5-zd4k", year="2022"), 1e6, " million"), ("Complaints about auto\ninsurers, 2024", pick("h2wd-9xfe", filing_year="2024"), 1, "")]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5}); fig, a = plt.subplots(figsize=(10.4, 4.4)); ink, blue, red = "#22262b", "#3b6ea8", "#d5573b"; w = lambda v, u, t: (f"{v / u:,.1f}" if u > 1 else f"{v:,.0f}") + t
    for i, (n, x, u, t) in enumerate(L):
        y = len(L) - 1 - i; r = x["shown"] / x["real"]; a.barh([y + .19], [r], height=.34, color=red); a.barh([y - .19], [1], height=.34, color=blue); a.text(r + .06, y + .19, f"file shows {w(x['shown'], u, t)}  ({r:.0f} times)", va="center", color=ink); a.text(1.06, y - .19, f"really {w(x['real'], u, t)}", va="center", color=ink)
    a.set_yticks(range(len(L)), [n for n, *_ in L][::-1]); a.set_xticks([]); a.set_xlim(0, 7); a.set_title("Added up as the files stand, and with each record once", loc="left", fontsize=11.5, color=ink, pad=12); [a.spines[s].set_visible(False) for s in ("top", "right", "left", "bottom")]; a.tick_params(length=0); fig.tight_layout(); fig.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 163)
