"""How long do towns and counties take to pay a bill, by the month of their budget year?
Raw payment files: see the links in finding 204. One bill = same vendor, bill number, bill date and payment number. Wait = payment date minus the date on the bill.
python -m augur.latebills <folder with the raw files>  -> research/paywait/count.json"""
import sys, json, pandas as pd
CARDS = "BANK|CITIBANK|JP ?MORGAN|WELLS FARGO|AMERICAN EXPRESS|P-CARD|CAPITAL ONE|^PNC|ONE TIME PAY|MISCELLANEOUS VENDOR|^CC-|^PC-"
# file, vendor, vendor name, bill number, date on the bill, payment number, payment date, amount, first month of the budget year
PLACES = {
 "Baton Rouge, LA": ("batonrouge", "vendor_name", "vendor_name", "invoice_number", "invoice_date", "check_number", "check_date", "line_item_amount", 1),
 "Fulton County, GA": ("fulton", "vendor_code", "vendor_legal_name", "vendor_invoice_no", "vendor_invoice_date", "check_no", "disb_date", "amount", 1),
 "Framingham, MA": ("framingham", "vendor_number", "vendor_name", "invoice_number", "invoice_date", "check_number", "check_date", "item_amount", 7),
 "West Hollywood, CA": ("weho", "vendor_code", "vendor_name", "invoice_number", "invoice_date", "check", "check_date", "amount_paid", 7),
 "Moreno Valley, CA": ("pw_moreno", "vendor_id", "vendor", "invoice_id", "invoice_date", "payment_id", "payment_date", "amount", 7),
 "Montgomery County, MD": ("pw_montgomery", "vendor_id", "vendor", "invoice_id", "inv_date", "payment_id", "payment_date", "amount", 7),
 "Carson City, NV": ("carson", "vendor_number", "vendorname", "invoice_number", "invoice_date", "payment_number", "payment_issue_date", "invoice_amount", 7),
 "Los Angeles, CA": ("pw_la", "vendor_id", "vendor_name", "invoice_id", "invoice_date", "check_no", "payment_date", None, 7)}
STATUS = ["payment_status", "check_status", "invoice_status", "payment_type", "invoice_paid_void", "invoice_amount", "demand"]
def bills(folder, place):
    f, v, n, inv, i, chk, p, a, fy = PLACES[place]; want = {v, n, inv, i, chk, p, a, *STATUS}
    d = pd.read_csv(f"{folder}/{f}.csv", dtype=str, usecols=None if f == "weho" else (lambda c: c in want))
    if f == "batonrouge": d = d[(d.invoice_status == "P") & (d.payment_type != "Wire")]
    elif f == "fulton": d = d[d.check_status != "Cancelled"]
    elif f == "framingham": d = d[d.invoice_paid_void.fillna("").str[:1].str.upper() == "P"]
    elif f == "weho":   # a voided check stands there twice, as Issued and as Void
        void = set(d[d.check_status == "Void"].check); d = d[(d.check_status == "Issued") & ~d.check.isin(void)].drop_duplicates([c for c in d.columns if c != "src"]); d["amount_paid"] = d.amount_paid.fillna(d.invoice_amount)
    elif "payment_status" in d: d = d[~d.payment_status.fillna("").str.lower().str.contains("void|cancel|stop")]
    d = d[d[inv].notna() & d[i].notna() & d[p].notna() & ~d[n].fillna("").str.upper().str.contains(CARDS)].copy()
    d["usd"] = pd.to_numeric(d[a].str.replace(",", ""), errors="coerce") if a else 1.0
    g = d.groupby(list(dict.fromkeys([v, inv, i, chk])), dropna=False).agg(usd=("usd", "sum"), paid=(p, "min")).reset_index(); g = g[g.usd > 0]
    g = pd.DataFrame(dict(vendor=g[v], bill=pd.to_datetime(g[i], errors="coerce", format="mixed"), paid=pd.to_datetime(g.paid, errors="coerce", format="mixed"))); g["wait"] = (g.paid - g.bill).dt.days
    return g[g.wait.between(0, 730)], fy
def count(folder, place):
    x, fy = bills(folder, place); m = x.bill.dt.month; x = x.assign(year=x.bill.dt.year + ((m >= fy) if fy > 1 else 0), pos=(m - fy) % 12 + 1, late=(x.wait > 30) * 1.0)
    n = x.year.value_counts(); a, b = x.paid.min(), x.paid.max(); start = lambda y: pd.Timestamp(int(y) - (fy > 1), fy, 1); full = [int(y) for y in sorted(n.index) if n[y] >= 3000 and start(y + 1) + pd.Timedelta(days=90) <= b and start(y) >= a - pd.Timedelta(days=62)]
    x = x[x.year.isin(full)]; s = x.groupby("pos").late.mean(); md = x.groupby("pos").wait.median(); e = x[x.pos.isin([1, 12])]; u = e.groupby(["year", "pos"]).late.mean().unstack()
    z = u[1].rename(lambda y: y - 1).to_frame("first").join(u[12].rename("before"), how="inner")   # the first month against the month just before it
    w = e.groupby(["vendor", "year", "pos"]).late.mean().unstack().dropna(); d = (w[1] - w[12]).groupby("vendor").mean()
    return dict(bills=len(x), first_year=full[0], last_year=full[-1], years=len(full), budget_year_starts=fy, middle_wait=float(x.wait.median()), over30=round(float(x.late.mean()), 4), over60=round(float((x.wait > 60).mean()), 4), over30_by_month=[round(float(z), 4) for z in s], middle_first=float(md[1]), middle_last=float(md[12]), against_month_before=[int((z['first'] > z.before).sum()), len(z)], years_first_worse=int((u[1] > u[12]).sum()), same_vendors=len(d), same_vendor_gap=round(float(d.mean()), 4), same_vendor_error=round(float(1.96 * d.std() / len(d) ** .5), 4))
if __name__ == "__main__":
    R = {}
    for k in PLACES: R[k] = count(sys.argv[1], k); print(k, R[k], flush=True)
    json.dump(R, open("research/paywait/count.json", "w"), indent=1)
