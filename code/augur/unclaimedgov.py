"""F424: "unclaimed property" that belongs to public bodies, in California's public file.
python -m augur.unclaimedgov cut <zip> <out.parquet>   keep only rows whose owner name has a government-like word (no other rows are stored)"""
from __future__ import annotations
import re, sys, zipfile
import pandas as pd

WIDE = re.compile(r"\b(CITY|CTY|TOWN|TOWNSHIP|TWP|VILLAGE|BOROUGH|BORO|COUNTY|CNTY|CO OF|PARISH OF|STATE|ST OF|COMMONWEALTH|SCHOOLS?|SCH|DISTRICT|DIST|USD|ISD|UNIVERSITY|UNIV|COLLEGES?|UC|CSU|REGENTS|DEPT|DEPARTMENT|TREASURY|TREASURER|TREAS|COMPTROLLER|CONTROLLER|HOUSING AUTH\w*|AUTHORITY|AUTH|US|U S|USA|UNITED STATES|FEDERAL|INTERNAL REVENUE|IRS|I R S|MUNICIPAL\w*|POLICE|SHERIFFS?|FIRE|COURTS?|MEDICAID|MEDICARE|MEDI-?CAL|SOCIAL SECURITY|SSA|BUREAU|COMMISSION|COMMISSIONER|AGENCY|LIBRARY|HOSPITAL|PUBLIC|BOARD OF|BD OF|ATTORNEY GENERAL|DISTRICT ATTORNEY|TAX COLLECTOR|FRANCHISE TAX|SECRETARY OF|POSTAL|POSTMASTER|USPS|VETERANS|ARMY|NAVY|AIR FORCE|MARINE CORPS|GOVERNMENT|GOVT|FEMA|HUD|FDIC|EDD|DMV|CALTRANS|WATER|SANITATION|SANITARY|TRANSIT|PORT OF|AIRPORT)\b")
USE = ["PROPERTY_ID", "PROPERTY_TYPE", "CASH_REPORTED", "SHARES_REPORTED", "NO_OF_OWNERS", "OWNER_NAME", "OWNER_CITY", "OWNER_STATE", "OWNER_COUNTRY_CODE", "CURRENT_CASH_BALANCE", "NUMBER_OF_PENDING_CLAIMS", "NUMBER_OF_PAID_CLAIMS", "HOLDER_NAME", "HOLDER_STATE"]


def cut(src, out, log=print):
    keep, tot = [], []
    with zipfile.ZipFile(src) as z:
        for i in z.infolist():
            if not i.filename.lower().endswith(".csv"): continue
            n = 0; cash = 0.
            with z.open(i) as f:
                for c in pd.read_csv(f, usecols=USE, dtype=str, chunksize=400_000, encoding="latin1", on_bad_lines="warn", engine="c"):
                    n += len(c); b = pd.to_numeric(c.CURRENT_CASH_BALANCE, errors="coerce"); cash += float((b[~c.PROPERTY_ID.duplicated()]).sum()); m = c.OWNER_NAME.fillna("").str.upper().str.contains(WIDE); keep.append(c[m])
            tot.append((i.filename, n, cash)); log(i.filename, n, round(cash), "kept", sum(map(len, keep)), flush=True)
    d = pd.concat(keep, ignore_index=True); d["OWNER_NAME"] = d.OWNER_NAME.str.upper().str.replace(r"\s+", " ", regex=True).str.strip()
    for k in ("CASH_REPORTED", "SHARES_REPORTED", "CURRENT_CASH_BALANCE", "NO_OF_OWNERS", "NUMBER_OF_PENDING_CLAIMS", "NUMBER_OF_PAID_CLAIMS"): d[k] = pd.to_numeric(d[k], errors="coerce")
    d.to_parquet(out); log("rows", sum(t[1] for t in tot), "cash", sum(t[2] for t in tot), "kept", len(d)); return d

STATES = "ALABAMA|ALASKA|ARIZONA|ARKANSAS|COLORADO|CONNECTICUT|CONN|DELAWARE|FLORIDA|GEORGIA|HAWAII|IDAHO|ILLINOIS|INDIANA|IOWA|KANSAS|KENTUCKY|LOUISIANA|MAINE|MARYLAND|MASSACHUSETTS|MICHIGAN|MINNESOTA|MISSISSIPPI|MISSOURI|MONTANA|NEBRASKA|NEVADA|NEW HAMPSHIRE|NEW JERSEY|NEW MEXICO|NEW YORK|NORTH CAROLINA|NORTH DAKOTA|OHIO|OKLAHOMA|OREGON|PENNSYLVANIA|RHODE ISLAND|SOUTH CAROLINA|SOUTH DAKOTA|TENNESSEE|TEXAS|UTAH|VERMONT|VIRGINIA|WASHINGTON|WEST VIRGINIA|WISCONSIN|WYOMING"
# words that make a name private even if it looks public
PRIV = re.compile(r"\b(BANK|BANKERS|BANCORP|CREDIT UNION|C U|FCU|CU|SAVINGS|S & L|F S B|FSB|LOAN ASSN|INSURANCE|INS|ASSURANCE|CLUB|CLUBS|CHURCH|TEMPLE|LLC|L L C|INC|INCORPORATED|CORP|CORPORATION|LTD|LP|L P|LLP|COMPANY|FOUNDATION|FOUNDAT\w*|FNDTN|EMPLOYEES?|EES|EMP|UNION|LOCAL \d+|PTA|PTSA|PTO|BOOSTERS?|ASB|ASSOCIATED STUDENTS?|STUDENTS?|ALUMNI|ALUMNAE|FRIENDS|RELIEF|BENEVOLENT|ATHLETIC|LEAGUE|TEAM|BAND|CITY OF HOPE|CITY OF INDUSTRY HOTEL|REALTY|PROPERTIES|HOMEOWNERS?|HOA|H O A|APARTMENTS?|APTS|CONDO\w*|CHAMBER|CAFE|GRILL|MISSION|HOTEL|INN|MOTEL|PLAZA|MEDICAL GR\w*|TITLE|TOWING|SUPPLY|MARKET|LIQUORS?|AUTO|MOTORS|TOYOTA|HONDA|FORD|DENTAL|PHARMACY|RADIOLOGY|ANESTHESIA|PHYSICIANS?|ASSOCIATES|LEGION|AUXILIARY|SOCIETY|MUSEUM|RETIRED|RETIREES|OFFICERS|FIREFIGHTERS|FIREMENS?|POLICEMENS?|TEACHERS|FACULTY|FEDERATION|COUNCIL OF THE|REPUBLICAN|DEMOCRATIC|COMMITTEE|CAMPAIGN|MUTUAL|SCHOLARSHIP|MEMORIAL FUND|DELI|PIZZA|TRUST|TR|ESTATE|C/O|CATHOLIC|CHRISTIAN|LUTHERAN|BAPTIST|ADVENTIST|MONTESSORI|ACADEMY OF|PREPARATORY|DIOCESE|JEWISH|HEBREW|BIBLE|COLLECTIONS?)\b|CREDIT UN|^REGAL |\bAGG\b|AGGREGATE|PRORATED|\bFAO\b|AUTOMOB\w*|ALZHEIMER|HALL CEO|THERAPY|SPECIALISTS?\b|UNITED WAY|^LEADERSHIP|STOPPERS|CITIZENS FOR|\bPETS\b|\bPAIN\b|\b(NORTH|SOUTH|EAST|WEST|TRI|INTER|CROSS|MID|BI|CENTRAL) COUNTY\b|CITY OF ANGELS|ALMA FUERTE|FIRE PROTECTION(?! (DIST|DEPARTMENT))|FIRE DEPARTMENT COFFEE|CHAPTER|VOLUNTEER|EVALUATORS?|PUBLIC STORAGE|\bFBO\b|\bCENTER FOR THE\b|\bASPIRE\b|GREEN DOT|KIPP|FED CR|FED CU|\bCR UN")
FED = [("Treasury / IRS", r"^(THE )?(UNITED STATES?|US|USA) (TREASUR\w*|TRES\w*|TEASURY|TREAS)\b|^US TREASURY|^DEPARTMENT OF (THE )?TREASURY|^INTERNAL REV\w*( SERV\w*| SVC\w*)?\b|^IRS\b|^TREASURER OF (THE )?(UNITED STATES|US)\b|^INTERNAL REVENUE"),
       ("Homeland Security / immigration", r"^((THE )?(US|UNITED STATES) )?DEPARTMENT OF HOMELAND|^HOMELAND SECURITY|^(US )?(CITIZENSHIP|CUSTOMS)\b|^USCIS\b|^US (IMMIGRATION|COAST GUARD|CITIZEN)|^IMMIGRATION (AND|&) NAT|^FEMA\b|^FEDERAL EMERGENCY"),
       ("Medicare", r"^MEDICARE( (PART|PROGRAM|A|B|D|PAYMENT|PREMIUM|CLAIMS|MSP|SECONDARY|RECOVERY|SERVICES).*)?$|^CENTERS? FOR MEDICARE|^CMS MEDICARE|^US MEDICARE"),
       ("Social Security", r"^(US )?SOCIAL SECURITY( ADMIN\w*.*)?$|^SSA$"),
       ("Veterans Affairs", r"^((THE )?(US|UNITED STATES) )?DEPARTMENT OF (VETERAN\w*|VETERA NS|VA)\b|^VETERANS? (ADMIN\w*|AFFAIRS)\b|^VA (MEDICAL|HOSPITAL|HEALTH|REGIONAL|PALO|LONG BEACH|SAN DIEGO|LOMA|GREATER)|^US VETERANS|^VAMC\b|^VETERANS? ADM\b|^SECRETARY OF VETERANS|^VETRANS ADMIN"),
       ("Other federal", r"^(THE )?(UNITED STATES?|US) (DEPARTMENT|GOVERNMENT|GOVT|POSTAL|POST OFFICE|POSTMASTER|ARMY|NAVY|AIR FORCE|MARINE CORPS|MARINES?$|DISTRICT COURT|BANKRUPTCY|ATTORNEY|ATTY|MARSHAL|FISH|FOREST|SMALL BUSINESS|PATENT|COPYRIGHT|OFFICE OF|ENVIRONMENTAL|GENERAL SERV|EMBASSY|CONSULATE|PASSPORT|NATIONAL PARK|GEOLOGICAL|BUREAU|NUCLEAR|EPA|FOOD AND DRUG|COURTS?$|TRUSTEE|PROBATION|CENSUS|SECRET SERVICE|SECRETARY|SEC\b)|^UNITED STATES? OF AMERICA$|^USDA\b|^HUD$|^(US )?DEPARTMENT OF (HOUSING (AND|&) U|HUD|DEFENSE|DEFENCE|(THE )?ARMY|(THE )?NAVY|(THE )?AIR FORCE|(THE )?INTERIOR|ENERGY|STATE$|STATE PASS|AGRICULTURE|COMMERCE)|^FDIC$|^USPS\b|^POSTMASTER|^FEDERAL (AVIATION|COMMUNICATIONS|TRADE|HOUSING AD|DEPOSIT|ELECTION|BUREAU|HIGHWAY|ENERGY REG)|^DEFENSE FIN|^DFAS\b|^BUREAU OF (LAND|INDIAN|RECLAM|PRISON|ALCOHOL)|^GENERAL SERVICES ADM|^SMALL BUSINESS ADM|^NATIONAL PARK SERV|^NASA\b|^(CAMP PENDLETON|FORT ORD|EDWARDS AFB|TRAVIS AFB)|^SECRETARY OF HOUSING|^DOI BUREAU")]
CA = r"^(THE )?(STATE OF CALIF\w*|ST OF (CA|CALIF\w*)\b|CALIFORNIA PUBLIC EMPLOYEES RET\w*|(CALIFORNIA|CALIF|CA) DEPARTMENT OF INSURANCE|STATE OF CA\b|CALIFORNIA STATE (CONTROLLER|TREASUR|DISB|LOTTERY|BOARD|PARK|DEPARTMENT|WATER|LIBRARY|COMP|OF)|(CALIFORNIA|CALIF|CA|CAL) (DEPARTMENT|HIGHWAY PATROL|FRANCHISE|STATE CONT|STATE DISB|SECRETARY|BOARD OF|EMPLOYMENT DEV|MEDICAID|MEDI CAL|HEALTH AND|ENVIRONMENTAL PROT|AIR RES|COASTAL|VICTIM|PUBLIC UTIL\w* COMM|PUBLIC EMP|HOUSING FIN|EDD)|FRANCHISE TAX B\w*|EDD$|EMPLOYMENT DEV\w*|STATE (BOARD OF EQ\w*|CONTROLLER\w*|TREASURER\w*|COMPENSATION|WATER RES|DISB\w*)|BOARD OF EQUALIZATION|DEPARTMENT OF (MOTOR|DMV|HEALTH (CARE )?SERV\w*|DEVELOPMENTAL|SOCIAL SERV|CORRECTIONS|INDUSTRIAL REL|CONSUMER AFF|TOXIC|REHABILITATION|TRANSPORTATION|FISH|FORESTRY|PARKS|GENERAL SERV|INSURANCE|REAL EST|HEALTH$|CHILD SUPPORT|TAX (AND|&) FEE)|DMV$|DMV RENEWAL|RENEWAL DMV|CALTRANS|MEDI CAL( \w+)?$|MEDICAID( OF CALIFORNIA| CALIFORNIA)?$|CALPERS|CALSTRS|CALIFORNIA MEDICAID)"
UNI = r"^(THE )?(REGENTS|UC REGENTS|UNIVERSITY OF CALIF\w*|UNIV OF CALIF\w*|UNIV OF CA\b|UC (BERKELEY|DAVIS|IRVINE|LOS|MERCED|RIVERSIDE|SAN|SANTA)|UCLA|UCSF|UCSD|UCI MED|CALIFORNIA STATE UNIV\w*|CAL STATE|CSU\b|CAL POLY|(SAN DIEGO|SAN JOSE|SAN FRANCISCO|FRESNO|SACRAMENTO|CHICO|SONOMA|HUMBOLDT|HAYWARD|LONG BEACH) STATE( UNIV\w*)?$|(UNIVERSITY|UNIV) OF (" + STATES + r")\b|(" + STATES + r") STATE UNIV)|\bCOMMUNITY COLLEGE( DISTRICT| DIST)?\b|\bCOMM COLL DIST"
LOCAL = [("Counties", r"^(THE )?(COUNTY|CNTY|CO) OF \w|^(?!.*\bSTATE FARM)(?!.*\b(OF|FOR|IN|AT)\b.* COUNTY)[\w ]+ COUNTY( OF)?( (TAX|TREASUR\w*|CLERK|RECORDER|ASSESSOR|SHERIFF\w*|DEPARTMENT|HEALTH|SOCIAL|PUBLIC|PROBATION|SUPERINT\w*|OFFICE|WATER|SUPERIOR|COURT\w*|AUDITOR|REGISTRAR|FIRE|LIBRARY|TRANSP\w*|MENTAL|CHILD|DISTRICT ATT|MED\w* CENTER|HOSPITAL|SANIT\w*|FLOOD|PARKS|PLANNING|BUILDING|ANIMAL|WASTE|TTC|EMS|AMBUL\w*|HUMAN|WELFARE|COLLECT\w*|REVENUE|TREAS)\b.*)?$|\b(COUNTY|CTY|CO) TAX COLL\w*|^(SAN FRANCISCO|SBC|SF|LA|LOS ANGELES|CONTRA COSTA) TAX COLL\w*|^\w+( \w+)? PARISH (CLERK|TAX|SHERIFF)"),
         ("Cities and towns", r"^(THE )?(CITY|CTY|TOWN|TOWNSHIP|VILLAGE|BOROUGH)( AND COUNTY| & COUNTY)? OF \w|^[\w ]+,? (CITY|TOWN) OF$|\b(POLICE|FIRE) (DEPARTMENT|DEPT|DISTRICT|DIST|PROTECTION)\b|^[\w ]+ CITY (HALL|TREASURER|CLERK|TAX|WATER|UTIL\w*)\b|^TREASURER CITY OF|^MUNICIPAL (CODE|SERVICES|WATER|UTIL)|\bREDEVELOPMENT AG\w*|^SUCCESSOR AGENCY"),
         ("Schools", r"\b(UNIFIED|ELEMENTARY|HIGH|UNION|JOINT|UNIFIED UNION) SCHOOL DIST\w*|\bSCHOOL DIST\w*|\bUNIFIED SCHOOL\w*|\bUSD$|\bISD$|\bUNIF SCH|\bSCH DIST|\bBOARD OF EDUCATION\b|\bBD OF ED\w*|\bPUBLIC SCHOOLS?$|\bOFFICE OF EDUCATION\b|\bSUPERINTENDENT OF SCHOOLS"),
         ("Water and other districts", r"\b(WATER|IRRIGATION|SANITA\w+|SANITARY|UTILITY|FLOOD CONTROL|TRANSIT|HOSPITAL|HEALTH ?CARE|HEALTH|CEMETERY|RECREATION|PARK|PARKS|AIR QUALITY|LIGHTING|SEWER|SERVICES?|HARBOR|MOSQUITO|ASSESSMENT|AIR POLLUTION|RECLAMATION|MUNICIPAL UTIL\w*|RAPID TRANSIT|OPEN SPACE|PORT|AIRPORT|MANAGEMENT|CONSERVATION|LIBRARY) (DISTRICT|DIST)\b|\bMETROPOLITAN TRANS\w*|\bDEPARTMENT (OF )?WATER ((AND|&) )?P\w*|^LOS ANGELES DEPARTMENT OF WATER|^LADWP$|\bWATER & POWER$|^PORT OF \w+|\bTRANSPORTATION AUTH\w*|\bTRANSIT AUTH\w*|\bAIRPORT AUTH\w*|\bJOINT POWERS|\bPOWER AUTH\w*"),
         ("Housing authorities", r"\bHOUSING AUTH\w*|\bHSG AUTH\w*"),
         ("Courts", r"\b(SUPERIOR|MUNICIPAL|DISTRICT|TRAFFIC|JUSTICE|JUVENILE|FAMILY|PROBATE|CIRCUIT|APPEALS?) COURT\w*\b|^CLERK OF (THE )?(COURT|SUPERIOR|CIRCUIT)|\bCOURT CLERK|^COURTS? OF")]
OTHER = r"^COMMISSIONER OF (REVENUE SERVICES|TAXATION (AND|&) FINANCE)|^(THE )?(TREASURER,? )?(STATE|COMMONWEALTH|ST) OF (" + STATES + r")\b|^(" + STATES + r")( STATE)? (DEPARTMENT|SECRETARY|TREASURER|ATTORNEY GEN\w*|BUREAU|DIVISION|MEDICAID|DMV|LOTTERY|COMPTROLLER|TAX COMM\w*|DISBURS\w*|CHILD SUPPORT|HIGHWAY)\b|^(" + STATES + r") STATE OF|\bSTATE OF (" + STATES + r")$|^SECRETARY OF STATE( OF)? (" + STATES + r")"


def norm(s):
    s = re.sub(r"[.,'#*\-()/]", " ", s.upper()); s = re.sub(r"\s+", " ", s).strip(); s = re.sub(r"\bU S A\b", "USA", s); s = re.sub(r"\bU S\b", "US", s); s = re.sub(r"\bI R S\b", "IRS", s); s = re.sub(r"\bE D D\b", "EDD", s); s = re.sub(r"\bD M V\b", "DMV", s)
    s = re.sub(r"\bUNITED STATE\b", "UNITED STATES", s); return re.sub(r"\b(DEPT|DPT|DEP T|DEPART|DEPARTMNT|DEPARTMEN)\b", "DEPARTMENT", re.sub(r"\bCNTY\b", "COUNTY", s))


R = lambda x: re.compile(x)
RULES = [("Federal", k, R(v)) for k, v in FED] + [("Other states", "Other states", R(OTHER)), ("California state", "California state", R(CA)), ("Universities and colleges", "Public universities and colleges", R(UNI)), ] + [("Local", k, R(v)) for k, v in sorted(LOCAL, key=lambda x: ["Schools", "Housing authorities", "Courts", "Water and other districts", "Counties", "Cities and towns"].index(x[0]))]


def kind(name):
    s = norm(name)
    if re.search(r"VETERANS AFFAIRS ST OF", s): return "Other states", "Other states"
    if re.search(r"^((CALIFORNIA|CALIF|CA) DEPARTMENT OF INSURANCE|CALIFORNIA PUBLIC EMPLOYEES RET)", s): return "California state", "California state"
    if PRIV.search(s): return None, None
    for a, b, r in RULES:
        if r.search(s): return a, b
    return None, None


def classify(src, out):
    d = pd.read_parquet(src); u = pd.DataFrame(dict(OWNER_NAME=d.OWNER_NAME.unique())); u[["who", "kind"]] = [kind(x) for x in u.OWNER_NAME]; d = d.merge(u, on="OWNER_NAME"); d.to_parquet(out); return d


if __name__ == "__main__" and sys.argv[1:2] == ["cut"]: cut(sys.argv[2], sys.argv[3])


# ---- totals only, for the public page: what two independent sets of name rules agree on (properties of $500 and more)
BOUGHT = "CK01 CK02 CK03 CK04 CK05 CK07 CK08 CK09 CK15 CK99 26 28 86 87".split()   # cashier's checks, money orders, drafts and the like
LABEL = dict(federal="Federal agencies", county="Counties", city="Cities and towns", calif="California state agencies", university="Public universities and colleges", school="School districts", otherstate="Other states", court="Courts", district="Water and other districts", housing="Housing authorities")


def agree(ours, second, out, img):
    import json
    a = pd.read_parquet(ours); a = a[a.who.notna()].sort_values("CURRENT_CASH_BALANCE").drop_duplicates("PROPERTY_ID", keep="last"); a.index = a.PROPERTY_ID.astype(str).str.strip()
    h = pd.read_parquet(second).drop_duplicates("PROPERTY_ID"); h.index = h.PROPERTY_ID.astype(str).str.strip(); h["cash"] = pd.to_numeric(h.CURRENT_CASH_BALANCE)
    big = a[a.CURRENT_CASH_BALANCE >= 500]; b = h.loc[big.index.intersection(h.index)]; n = lambda c: pd.to_numeric(b[c], errors="coerce").fillna(0)
    one = (n("NO_OF_OWNERS") == 1) & (n("NUMBER_OF_PENDING_CLAIMS") == 0); bill = one & ~b.PROPERTY_TYPE.astype(str).str.split(":").str[0].str.strip().isin(BOUGHT); s = lambda m: [int(m.sum()), round(float(b.cash[m].sum()), 2)]; ca = b.kind.isin("calif city county court district housing school university".split())
    J = dict(source="California State Controller, all unclaimed property records, copy of December 23, 2026", unit="[properties, dollars]", first_count_all_sizes=[len(a), round(float(a.CURRENT_CASH_BALANCE.sum()), 2)], first_count_500_up=[len(big), round(float(big.CURRENT_CASH_BALANCE.sum()), 2)], second_count_500_up=[len(h), round(float(h.cash.sum()), 2)],
             agreed_500_up=s(one | True), agreed_one_owner_no_pending_claim=s(one), agreed_and_not_a_bought_check=s(bill), local_state_and_university=s(ca), local_state_and_university_one_owner_no_claim=s(ca & one),
             by_kind={LABEL[k]: dict(agreed=s(b.kind == k), one_owner_no_claim=s(one & (b.kind == k)), and_not_a_bought_check=s(bill & (b.kind == k))) for k in LABEL})
    json.dump(J, open(out, "w", encoding="utf-8"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "Segoe UI"; k = sorted(LABEL.values(), key=lambda x: J["by_kind"][x]["agreed"][1]); t = [J["by_kind"][x]["agreed"][1] / 1e6 for x in k]; f = [J["by_kind"][x]["one_owner_no_claim"][1] / 1e6 for x in k]
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=150); ax.barh(k, t, color="#c9d6e2", height=.66); ax.barh(k, f, color="#2f6690", height=.66)
    for i, x in enumerate(t): ax.text(x + .2, i, f"\\${x:.1f} million", va="center", fontsize=12, color="#222")
    ax.set_xlim(0, max(t) * 1.17); ax.xaxis.set_visible(False); ax.tick_params(axis="y", length=0, labelsize=12.5); [ax.spines[z].set_visible(False) for z in ("top", "right", "bottom", "left")]
    fig.text(.02, .955, f"California holds \\${sum(t):.1f} million in the names of governments", fontsize=17, weight="bold"); fig.text(.02, .905, "Unclaimed property of \\$500 or more. Dark part: one owner and no claim pending.", fontsize=12.5, color="#555")
    fig.text(.02, .02, "Source: State Controller, copy of December 23, 2026. Counted only where two separate sets of name rules agree.", fontsize=10, color="#777"); fig.subplots_adjust(left=.27, right=.98, top=.88, bottom=.07); fig.savefig(img); return J


if __name__ == "__main__" and sys.argv[1:2] == ["agree"]: print(agree(*sys.argv[2:6]))
