"""F413 picture: closings within a year of the lien, and who was behind on yearly reports before it. Numbers of the second count."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt


def main(out="public_repo/findings/img/quick-cash-closings.png"):
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.9), sharey=True)
    n = ["Cash advance company\n(609 firms)", "Lender hidden behind\na stand-in", "Equipment or\nvehicle lender", "Bank or credit union\n(9,846 firms)"]; c = ["#E07B1A", "#B9BFC9", "#8FA9C9", "#1F5FA8"]
    for x, v, t in ((ax[0], [17.6, 9.1, 3.5, 1.9], "Closing on file within a year after the lien"), (ax[1], [24.0, 17.1, 9.0, 5.3], "Already behind on yearly reports\nwhen the lien was filed")):
        x.barh(range(4), v, color=c, height=.62); x.set_xlim(0, 29); x.set_title(t, loc="left", fontweight="bold", fontsize=13); x.xaxis.set_visible(False); x.tick_params(length=0)
        for s in x.spines.values(): s.set_visible(False)
        for i, k in enumerate(v): x.text(k + .5, i, f"{k:.1f}%", va="center", fontweight="bold", fontsize=14)
    ax[0].set_yticks(range(4), n); ax[0].invert_yaxis()
    fig.text(.01, .015, "Connecticut firms with a first business lien from 2023 to 2025. Left: matched to the cash advance group by half-year, age and kind of firm. Behind: no yearly report for 15 months.\nSources: data.ct.gov (liens, business register); Virginia's and Connecticut's lists of registered providers.", color="#777", fontsize=9)
    fig.tight_layout(rect=(0, .09, 1, 1), w_pad=3); fig.savefig(out, dpi=140)


if __name__ == "__main__": main()
