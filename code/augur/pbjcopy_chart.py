"""F410 picture: daily nurse hours of two pairs of nursing homes before, during and after the copied quarter."""
import json, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as md
D = "AUGUR_DATA/nursing/day/"; J = json.load(open("research/pbjcopy/private_homes.json")); H = ["rndon", "rnadmin", "rn", "lpnadmin", "lpn", "cna", "natrn", "medaide"]


def series(h, Q): d = pd.concat([pd.read_parquet(f"{D}{q}.parquet", filters=[("home", "==", h)]) for q in Q]); return d.set_index("date")[H].sum(axis=1).sort_index()


def main(out="public_repo/findings/img/copied-staffing.png"):
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11}); f, ax = plt.subplots(2, 1, figsize=(11, 8.2)); B, O = "#1F5FA8", "#E07B1A"
    P = [("Two nursing homes in Nebraska", *J["Nebraska"], ["2025Q4", "2026Q1", "2026Q2"], "2026-01-01", "2026-04-01", "identical for 90 days", "Home B's staffing stars: 3 before, 1 with the other home's hours, 3 after"),
         ("Two nursing homes in Indiana", *J["Indiana"], ["2025Q4", "2026Q1", "2026Q2"], "2026-04-01", "2026-07-01", "identical on 88 of 91 days", "Home B's staffing stars: 1 before, 3 with the other home's hours (Medicare's November 2026 file)")]
    for x, (t, a, b, Q, s, e, w, n) in zip(ax, P):
        A, Z = series(a, Q), series(b, Q); s, e = pd.Timestamp(s), pd.Timestamp(e); x.axvspan(s, e, color="#FFF1C9", zorder=0); x.plot(Z.index, Z, color=O, lw=3.6, alpha=.75, label="Home B", solid_capstyle="round"); x.plot(A.index, A, color=B, lw=1.2, label="Home A")
        top = max(A.max(), Z.max()) * 1.2; x.set_ylim(0, top); x.text(s + (e - s) / 2, top * .94, w, ha="center", va="center", fontweight="bold", color="#7A5200"); x.set_title(t, loc="left", fontweight="bold", fontsize=13); x.text(0, -.17, n, transform=x.transAxes, color="#444", va="top")
        x.set_ylabel("Nurse and aide hours a day"); x.set_xlim(A.index.min(), A.index.max()); x.xaxis.set_major_locator(md.MonthLocator()); x.xaxis.set_major_formatter(md.DateFormatter("%b\n%Y" if False else "%b")); x.grid(axis="y", color="#E6E6E6"); x.spines[["top", "right"]].set_visible(False); x.legend(frameon=False, loc="lower left", ncol=2)
    f.text(.01, .005, "October 2025 to June 2026. Source: Payroll Based Journal, data.cms.gov; stars from Medicare's provider files.", color="#777", fontsize=9); f.tight_layout(rect=(0, .02, 1, 1), h_pad=2.5); f.savefig(out, dpi=150); plt.close(f)


if __name__ == "__main__": main()
