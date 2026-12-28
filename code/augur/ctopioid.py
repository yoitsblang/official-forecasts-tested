"""F426: do Connecticut towns' opioid settlement balances add up from one state report to the next?
python -m augur.ctopioid count    table.json (read from the state's PDF reports, checked against the printed totals) -> audit.json
python -m augur.ctopioid chart    the picture
Balances: gap = reported - (last balance + received - spent). "Off" = more than $100 and more than 1% of the expected balance."""
import json, sys
from pathlib import Path

R = Path(__file__).parents[1] / "research/ctopioid"
PRINTED = {"2024": [11846811.51, 2447622.67, 14878614.55], "2025": [7156742.58, 4481622.82, 17980936.04], "2026": [5348702.93, 5248156.17, 17936470.83]}


def off(gap, exp): return abs(gap) > 100 and abs(gap) > .01 * abs(exp)


def gaps(T):
    """town -> [(gap, expected) 2024-25, 2025-26, 2024-26]; a town without a 2026 report has only the first pair"""
    O = {}
    for t, y in T.items():
        a, b, c = y["2024"], y["2025"], y["2026"]; e1 = a[2] + b[0] - b[1]; O[t] = [(b[2] - e1, e1)]
        if c: e2 = b[2] + c[0] - c[1] - c[2]; e3 = e1 + c[0] - c[1] - c[2]; O[t] += [(c[3] - e2, e2), (c[3] - e3, e3)]
    return O


def count():
    T = json.loads((R / "table.json").read_text(encoding="utf8"))["towns"]; G = gaps(T); J = {"date": "2026-12-28", "totals": {}, "pairs": {}}
    for y in ("2024", "2025", "2026"):
        v = [x[y] for x in T.values() if x[y]]; s = [round(sum(x[0] for x in v), 2), round(sum(x[1] + (x[2] if y == "2026" else 0) for x in v), 2), round(sum(x[-1] for x in v), 2)]
        J["totals"][y] = {"towns": len(v), "town_lines": dict(zip(("received", "spent", "left"), s)), "printed": dict(zip(("received", "spent", "left"), PRINTED[y])), "difference": [round(p - q, 2) for p, q in zip(s, PRINTED[y])]}
    J["totals"]["2026"]["spent_on_other_uses"] = round(sum(x["2026"][2] for x in T.values() if x["2026"]), 2)
    for i, k in enumerate(("2024 to 2025", "2025 to 2026", "2024 to 2026")):
        g = [(t, *x[i]) for t, x in G.items() if len(x) > i]; o = sorted((x for x in g if off(x[1], x[2])), key=lambda x: x[1])
        J["pairs"][k] = {"towns": len(g), "off": len(o), "short": sum(x[1] < 0 for x in o), "short_sum": round(sum(x[1] for x in o if x[1] < 0), 2), "over": sum(x[1] > 0 for x in o), "over_sum": round(sum(x[1] for x in o if x[1] > 0), 2), "largest_short": [[t, round(a, 2)] for t, a, _ in o[:12]], "largest_over": [[t, round(a, 2)] for t, a, _ in o[::-1][:12]]}
    n = sorted(t for t, y in T.items() if y["2026"] and not any((y["2024"][1], y["2025"][1], y["2026"][1], y["2026"][2]))); J["nothing_spent_in_three_years"] = {"towns": n, "left": round(sum(T[t]["2026"][3] for t in n), 2)}
    J["largest_balances_2026"] = sorted(([t, y["2026"][3]] for t, y in T.items() if y["2026"]), key=lambda x: -x[1])[:10]
    (R / "audit.json").write_text(json.dumps(J, indent=1, ensure_ascii=False), encoding="utf8"); return J


def chart(out="public_repo/findings/img/opioid-balances.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    J = json.loads((R / "audit.json").read_text(encoding="utf8"))["pairs"]["2024 to 2026"]; o = J["largest_over"][:8]; s = J["largest_short"][:8]; r = s[::-1]; r = o[::-1][::-1] + r
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, a = plt.subplots(figsize=(12, 7.2)); y = range(len(r)); v = [x[1] / 1e3 for x in r]
    a.barh(y, v, color=["#D9541E" if x < 0 else "#3E6A93" for x in v], height=.68); a.plot([0, 0], [-.5, len(r) - .5], color="#777", lw=1.2)
    for i, (t, g) in enumerate(r): g /= 1e3; a.text(g + (6 if g > 0 else -6), i, f"${abs(g):,.0f}k {'more' if g > 0 else 'less'}", va="center", ha="left" if g > 0 else "right", color="#333"); a.text(-6 if g > 0 else 6, i, t, va="center", ha="right" if g > 0 else "left", fontweight="bold", color="#222")
    a.set_yticks([]); a.set_xticks([]); a.set_xlim(-330, 520); a.set_ylim(-.7, len(r) + .3)
    for k in a.spines.values(): k.set_visible(False)
    a.set_title(f"Opioid money: {J['off']} of {J['towns']} Connecticut towns report a balance that doesn't add up", loc="left", fontweight="bold", fontsize=15, pad=14)
    a.text(-330, len(r) - .3, "Balance reported on June 30, 2026, against the balance their own reports add up to. The 8 largest each way.", color="#555")
    fig.text(.03, .015, "Source: state reports of January 2025, November 2025 and November 2026. A gap is a mistake in a report until shown otherwise.", color="#777", fontsize=9.5); fig.subplots_adjust(left=.03, right=.985, top=.92, bottom=.05); fig.savefig(out, dpi=140)


if __name__ == "__main__": print(json.dumps(count(), indent=1, ensure_ascii=False)) if sys.argv[1:2] == ["count"] else chart()
