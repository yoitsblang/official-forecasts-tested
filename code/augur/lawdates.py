"""F571: what Connecticut's law book and the acts of 2026 set for the year 2027. ITEMS is the hand-read calendar; `count` counts the raw dates; `check` tests that every source page answers and that the date stands in the named text."""
import re, sys, glob, gzip, pickle, subprocess
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"; PAT = rf"(?:{MONTHS}) \d{{1,2}}, 2027"
B = {6: "HB-05127", 12: "HB-05003", 13: "HB-05514", 14: "SB-00397", 15: "SB-00005", 16: "SB-00233", 21: "SB-00009", 22: "SB-00196", 24: "SB-00413", 33: "HB-05374", 37: "HB-05468", 50: "HB-05143", 63: "HB-05464", 79: "SB-00218", 56: "HB-05377", 64: "SB-00004", 68: "SB-00001", 76: "SB-00477", 81: "SB-00294", 90: "SB-00452", 98: "SB-00116", 100: "HB-05222", 102: "SB-00087", 122: "SB-00307", 127: "HB-05340", 128: "HB-05349", 130: "HB-05563", 142: "HB-05518"}
act = lambda n: f"https://www.cga.ct.gov/2026/act/pa/pdf/2026PA-{n:05d}-R00{B[n]}-PA.pdf"
CH = {"31-57r": "sup/chap_557", "7-101b": "sup/chap_097", "22a-42": "sup/chap_440", "22a-50": "sup/chap_441", "22a-381d": "sup/chap_446i", "10-220": "sup/chap_170", "8-13dd": "sup/chap_124b", "7-294ee": "current/pub/chap_104", "7-436i": "sup/chap_113", "8-23": "sup/chap_126", "52-584c": "current/pub/chap_926", "12-219": "sup/chap_208", "12-217xx": "sup/chap_208", "22a-246d": "current/pub/chap_446d", "22a-905j": "sup/chap_446z", "16-245a": "sup/chap_283", "16-243n": "sup/chap_283", "10-550d": "sup/chap_184c", "19a-59o": "sup/chap_368a", "17a-673c": "current/pub/chap_319j", "4-216b": "sup/chap_055a", "10-76aaa": "sup/chap_164"}
# day, who (h home, f firm, t town or school, s state office or large company), short name, what it says, source: act number + section, or section of the statutes
ITEMS = [
 ("2027-01-01", "h", "Cash totals may be rounded to five cents", "Only in a shop and only for cash. Totals ending in 1, 2, 6 or 7 go down, in 3, 4, 8 or 9 up.", (128, "2")),
 ("2027-01-01", "h", "Tax credit for people who look after a relative at home", "Half of the costs, up to $2,000 a year, for incomes under $50,000 (couples $100,000), if a health professional certifies that the relative needs help with two daily activities. You apply to the tax department first. All credits together stop at $1.8 million a year. It lowers a tax bill but is never paid out in cash.", (68, "271")),
 ("2027-01-01", "h", "Find a towed car online", "The motor vehicle department has to run a public search page. Tow yards report a car within 48 hours.", (24, "29")),
 ("2027-01-01", "h", "Doctors, dentists and vets: new limits on offering credit", "No offer of a patient credit card while you are sedated or being treated, and a set text to hand over before the terms are discussed.", (6, "1")),
 ("2027-01-01", "h", "Cold caps during chemotherapy", "Health policies that cover chemotherapy have to cover scalp cooling, at least as well as Medicare does. It starts when a policy is issued or renewed.", (33, "4 and 5")),
 ("2027-01-01", "h", "Volunteer drivers keep their car insurance", "An insurer can’t refuse to renew or raise the price only because somebody drives for a charity.", (102, "2")),
 ("2027-01-01", "h", "No resale of tickets the seller doesn’t have", "A reseller must hold the ticket or have a written contract with the venue. Private holders of sports season tickets may resell single games they hold if they name the game, date and seat.", (100, "30")),
 ("2027-01-01", "h", "Safety rules for AI companions", "The program has to notice talk of suicide or self-harm and point the person to help.", (15, "5")),
 ("2027-01-01", "h", "Store balloons come with a weight", "Shops that scan bar codes can’t hand over a helium balloon without one. The fine is $20.", (90, "2")),
 ("2027-01-01", "h", "Ticket prices with all fees from the first click", "The price can’t rise while you are buying. If a live event is cancelled, the money comes back within 30 days, fees included.", (100, "32")),
 ("2027-01-01", "h", "Extra payments on a new home loan", "For loans made from this day on a home the borrower lives in, the lender must accept early payments and count them toward the debt.", (79, "2")),
 ("2027-01-01", "h", "First-home savings come off the state income tax", "For what was put into a special account in 2026 and 2027: up to $2,500 a year, couples $5,000. There are income limits of $125,000 and $250,000.", (68, "277")),
 ("2027-01-01", "h", "A cheaper generic has to cost you less", "If a health plan covers a brand drug and a cheaper generic or biosimilar exists, at least one of them sits on a tier with a lower price for the patient. It starts when the plan is issued or renewed.", (68, "461")),
 ("2027-01-01", "h", "Carpool and bus lanes that open part of the day", "The state may set them up and check them by camera. The first fine is $75.", (63, "5 and 6")),
 ("2027-07-01", "h", "Leaving public school for lessons at home", "A parent signs a form in person. It counts only after the school has asked the children’s department for a records check of the adults in the home.", (37, "1")),
 ("2027-02-15", "h", "Solar sellers at your door only from 9 to 7", "A town may set shorter hours. An appointment you made yourself can be at any time.", (16, "2")),
 ("2027-07-01", "h", "No personal prices from your data", "Shops and delivery apps can’t charge you more because of data they hold on you. Discounts and loyalty programs stay allowed.", (130, "11")),
 ("2027-07-01", "h", "Streaming ads no louder than the show", "The rule already known from television now reaches streaming.", (64, "20")),
 ("2027-07-01", "h", "Absentee ballot application by itself, every time", "A voter can ask the town clerk once and then gets the application for each election.", (76, "37")),
 ("2027-10-01", "h", "Told in writing when software helps decide on a job", "This counts for applicants and for people already employed, before the decision is made.", (15, "10")),
 ("2027-10-01", "h", "Callery pear can’t be sold or planted any more", "The tree is also known as Bradford pear. Existing trees are not mentioned.", ("22a-381d", "")),
 ("2027-10-01", "h", "Neonicotinoid insecticides end on lawns and most other plants", "Farming, seeds, trees, ornamental shrubs, pet care and indoor use are left out. The fine is up to $2,500.", ("22a-50", "")),
 ("2027-01-01", "f", "Paid sick leave from the first worker", "Until now the law began at 11 workers.", ("31-57r", "")),
 ("2027-01-01", "f", "Builders answer for a subcontractor’s unpaid wages", "For construction contracts signed from this day. Left out are contracts with government agencies, owner-occupied homes, and one- or two-family houses unless more than 15 are built on one site.", (12, "55")),
 ("2027-01-01", "f", "Hotels, motels and inns register", "$50 a year with fewer than 15 rooms, $200 with 15 or more.", (98, "1")),
 ("2027-01-01", "f", "Firms that trade in personal data must register first", "Without it they can’t sell such data. Registration costs $2,500 a year.", (64, "2")),
 ("2027-01-01", "f", "Letters that offer to file your state papers must say they are advertising", "In 24-point type, with the note that you can file directly with the state.", (81, "7")),
 ("2027-01-01", "f", "Doctors’ offices tell new patients how long records are kept", "In writing, with how to ask for a copy.", (13, "4")),
 ("2027-01-01", "f", "Health insurers get 12 months to take a payment back", "After that they can’t undo an authorized service because of a paperwork mistake. Fraud, double payment and a few other cases are left out.", (56, "2")),
 ("2027-01-01", "f", "Tax credit for helping workers commute", "25% of the cost in the first year, falling to 5% in the fifth, for firms with five or more workers. The state has to approve the plan first.", (21, "1")),
 ("2027-01-01", "f", "Capital base tax falls to 1.1 mills", "It was 1.6 mills in 2026 and goes to zero in 2028.", ("12-219", "")),
 ("2027-01-01", "f", "Plastic drink bottles need 25% recycled content", "This falls on the producer. Very small producers are left out.", ("22a-246d", "")),
 ("2027-01-01", "f", "Battery makers and importers join a take-back program", "This counts for portable and medium batteries and for products with removable ones. Whoever stays out can’t sell them here. Car batteries are not covered.", ("22a-905j", "")),
 ("2027-01-01", "f", "Home helper agencies give eight paid hours of training", "New people get it within 90 days, the others every year.", (50, "1")),
 ("2027-07-01", "f", "Tow firms on the state police list finish a safety course", "It is about working next to moving traffic. People hired later get up to a year.", (24, "35")),
 ("2027-07-01", "f", "New cleaning or security firm keeps the old crew for 90 days", "It covers schools, malls, bank branches, warehouses, industrial sites, large offices, housing with 50 units and other places, and also a building that is sold. The client gives 15 days’ notice.", (12, "9")),
 ("2027-01-01", "t", "Wetlands commission members finish their training", "For everybody who served or worked there on January 1, 2026.", ("22a-42", "")),
 ("2027-01-01", "t", "Police have a rule for license plate readers", "Every police agency adopts the state’s model policy or a stricter one.", (14, "14")),
 ("2027-01-01", "t", "Constable-only police units meet state standards", "They had more time than regular departments.", ("7-294ee", "")),
 ("2027-03-01", "t", "Wetlands commissions report on training", "A yearly statement to the town’s governing body that members and staff did it.", ("22a-42", "")),
 ("2027-04-01", "t", "Schools name a secure address for safety plans", "Hospitals can then send a child’s safety plan to the school if the family agrees.", (13, "20")),
 ("2027-06-01", "t", "Regional councils recommend an affordable housing goal for each town", "Some towns are exempt, and the state has to approve the goals. Again every ten years.", ("8-13dd", "")),
 ("2027-06-30", "t", "First fifth of school buildings has its air system inspected", "The rest follow, 20% a year.", ("10-220", "")),
 ("2027-07-01", "t", "Every town website ends in .gov", "Old addresses forward to the new one or go offline.", ("7-101b", "")),
 ("2027-07-01", "t", "New town workers join a new pension tier", "Only in towns that belong to the state-run retirement system, and later where a union contract is still running.", ("7-436i", "")),
 ("2027-10-01", "t", "A town may take $50,000 off the assessed value of a main home", "The town council or the selectmen decide. It starts with the October 2027 list, and the owner has to apply by November 1 or loses it for that year.", (68, "224")),
 ("2027-10-01", "t", "Last day to sue over older public construction", "For work finished before October 1, 2017, the state and towns can’t bring a claim about faulty construction after this day. Longer written warranties, wilful misconduct, environmental and asbestos work and some other claims are left out.", ("52-584c", "")),
 ("2027-10-01", "t", "New town plans use climate projections", "This counts for plans of conservation and development adopted from this day.", ("8-23", "")),
 ("2027-10-01", "t", "Septic inspectors apply for the new certificate", "For those approved before October 1, 2026.", (142, "21")),
 ("2027-01-01", "s", "Report card on birth care, hospital by hospital", "On the health department’s website, then every year.", ("19a-59o", "")),
 ("2027-01-01", "s", "26% of electricity from the greenest class", "It was 25% in 2026.", ("16-245a", "")),
 ("2027-01-01", "s", "A plan for charging firms that earn more with fewer workers", "The state budget office owes the legislature a plan for such a yearly charge. It is only a plan. Nobody pays anything yet.", (68, "274")),
 ("2027-07-01", "s", "Child care fees by income", "The Office of Early Childhood sets one scale for families in Early Start CT.", ("10-550d", "")),
 ("2027-07-01", "s", "Hospitals can’t sell their main building and rent it back", "No exceptions are named.", (22, "1")),
 ("2027-07-01", "s", "A new panel decides on hospital projects", "New health facilities and changes of owner need its approval. When a hospital closes a service, the panel can only approve or change the plan for care elsewhere. Nursing homes are exempt.", (68, "227 to 237")),
 ("2027-07-01", "s", "Nonprofits’ state contracts follow prices", "Rates for human services rise with last year’s inflation in the Northeast.", ("4-216b", "")),
 ("2027-07-01", "s", "List of double utility poles, twice a year", "Pole keepers name the companies that haven’t moved their wires off an old pole.", (12, "45")),
 ("2027-10-01", "s", "Power companies propose prices by time of day", "For homes and for businesses. The regulator then decides.", ("16-243n", "")),
 ("2027-12-01", "s", "Decision on what follows today’s solar programs", "The utility regulator’s final order is due.", (127, "1 to 3")),
 ("2027-12-31", "s", "Prices for special education services", "The education department sets a rate for each service.", ("10-76aaa", "")),
]
url = lambda s: act(s[0]) if isinstance(s[0], int) else "https://www.cga.ct.gov/" + ("2026/" if CH[s[0]].startswith("sup") else "") + CH[s[0]] + ".htm#sec_" + s[0]
label = lambda s: f"Public Act 26-{s[0]}, section{'s' if ' ' in s[1] else ''} {s[1]}" if isinstance(s[0], int) else f"General Statutes, section {s[0]}"


def acts():
    out = {}
    for f in sorted(glob.glob("AUGUR_DATA/deadlaw/acts26/PA*.txt.gz")):
        t = re.sub(r"\s+", " ", gzip.open(f, "rt", encoding="utf8", errors="replace").read()); out[int(f[-10:-7])] = re.sub(r"(?:Substitute )?(?:Senate|House) Bill No\. \d+ Public Act No\. 26-\d+ \d+ of \d+ ", "", t)
    return out


def count():
    L, S = pickle.load(open("AUGUR_DATA/lawdates.pkl", "rb")); h = {k: len(re.findall(PAT, v[1])) for k, v in L.items()}; h = {k: v for k, v in h.items() if v}
    A = acts(); n = {a: len(re.findall(PAT, t)) for a, t in A.items()}; print("law book: dates", sum(h.values()), "in sections", len(h)); print("acts of 2026: dates", sum(n.values()), "in acts", sum(v > 0 for v in n.values()), "of", len(n))
    import collections; c = collections.Counter(m for t in A.values() for m in re.findall(PAT, t)); b = collections.Counter(m for v in L.values() for m in re.findall(PAT, v[1])); print("acts", c.most_common(6)); print("book", b.most_common(6))


def check():
    L, S = pickle.load(open("AUGUR_DATA/lawdates.pkl", "rb")); A = acts(); import datetime as d
    for day, who, name, text, s in ITEMS:
        x = d.date.fromisoformat(day); t = f"{x:%B} {x.day}, {x.year}"; body = A[s[0]] if isinstance(s[0], int) else L["sec_" + s[0]][1]
        code = subprocess.run(["curl", "-s", "-o", "NUL", "-I", "-A", "ResearchClient/1.0", "-w", "%{http_code}", url(s).split("#")[0]], capture_output=True, text=True).stdout
        if t not in body or code != "200": print("LOOK", day, name, "| date in text:", t in body, "| link", code, url(s))
    print(len(ITEMS), "items")


if __name__ == "__main__": {"count": count, "check": check}[sys.argv[1]]()
