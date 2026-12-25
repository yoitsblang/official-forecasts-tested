"""The picture for the grant-forecast finding.   python -m augur.grant_chart"""
import datetime as dt, json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/grant-forecasts.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    C = json.loads((R / "research/grants/once.json").read_text())["copies"]; INK, SOFT, S = "#191919", "#666666", (("Opened by its date, or within two weeks", "#257de0", ("on time",)), ("Opened later", "#7db0f5", ("within a year", "later")), ("Not opened within a year, or so far", "#f47230", ("never",)))
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(10.5, 6.4), dpi=150); y, T = 0, []
    for c, v in C.items():
        v = v["ahead"]; y += 1.45 if c in ("20240120", "20250127") else 1; x = 0; d = dt.date(int(c[:4]), int(c[4:6]), int(c[6:])); T.append((y, f"{d:%B} {d.day}, {d.year}", v["n"]))
        for _, col, ks in S:
            w = 100 * sum(v[k] for k in ks) / v["n"]
            if w: ax.barh(y, max(0, w - .35), left=x, height=.66, color=col)
            if w >= 5: ax.text(x + w / 2, y, f"{w:.0f}%", ha="center", va="center", fontsize=10.5, color=INK if col != "#257de0" else "white")
            elif w: ax.text(x + w + .7, y, f"{w:.0f}%", ha="left", va="center", fontsize=10.5, color=INK)
            x += w
    ax.margins(y=.01); ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([]); ax.set_yticks([t[0] for t in T], [f"{t[1]}   ({t[2]})" for t in T], fontsize=10.5, color=INK); ax.tick_params(length=0, pad=8); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("What became of federal grants announced with a date", x=.02, ha="left", fontsize=15, fontweight="bold", color=INK, y=.98); fig.legend([plt.Rectangle((0, 0), 1, 1, color=s[1]) for s in S], [s[0] for s in S], loc="upper left", bbox_to_anchor=(.01, .935), ncol=3, frameon=False, fontsize=11, labelcolor=INK, handlelength=1, handleheight=1)
    fig.text(.02, .012, "Forecasts on Grants.gov whose date was still ahead on the day shown (number in brackets), followed to December 23, 2026. Lists kept by the Internet Archive.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .035, 1, .885)); fig.savefig(R / out, facecolor="white"); print(out)


if __name__ == "__main__": draw()
