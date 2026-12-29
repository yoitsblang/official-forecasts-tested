"""F461: the Corps' own land maps against the 2026 PILT list, by county. python -m augur.piltmaps"""
import json, urllib.parse, urllib.request
from shapely.geometry import shape
from shapely.ops import unary_union
from . import piltdouble as D
CTY = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1/query"
MVS = "https://services6.arcgis.com/27cTpg5KhGu0zyjv/arcgis/rest/services/"      # St. Louis district of the Corps
MAPS = {  # layer, counties that it covers
 "Omaha district tracts (North Dakota's map hub)": ("https://services1.arcgis.com/GOcSXpzwBHyk2nog/ArcGIS/rest/services/NDGISHUB_Army_Corps_Lands/FeatureServer/0",
    [("ND", "38", n) for n in "Sioux Stutsman Emmons Morton Burleigh McLean Mercer Dunn McKenzie Williams Mountrail Barnes Bowman".split()]),
 "Carlyle Lake project boundary": (MVS + "SDSFIE_Carlyle_Lake_QA/FeatureServer/17", [("IL", "17", n) for n in ("Fayette", "Bond", "Clinton")]),
 "Rivers project boundary": (MVS + "USACE_RPO_Boundary_Master/FeatureServer/0", [("IL", "17", n) for n in ("Jersey", "Calhoun", "Greene", "Madison")] + [("MO", "29", "Lincoln"), ("MO", "29", "St. Charles")]),
}

def q(u, **k):
    k = {"f": "geojson", "outSR": 5070, "geometryPrecision": 1, **k}
    return json.load(urllib.request.urlopen(urllib.request.Request(u + "?" + urllib.parse.urlencode(k), headers={"User-Agent": "ResearchClient/1.0"}), timeout=90))

def layer(u):
    R = []
    while True:
        f = q(u + "/query", where="1=1", resultOffset=len(R), resultRecordCount=1000)["features"]; R += f
        if len(f) < 1000: return [shape(x["geometry"]).buffer(0) for x in R if x["geometry"]]

def main():
    w = D.lines().xs("COE", level="ag"); out = []
    for m, (u, C) in MAPS.items():
        G = layer(u); print(m, len(G))
        for st, f, n in C:
            c = shape(q(CTY, where=f"STATE='{f}' AND BASENAME='{n}'", outFields="BASENAME")["features"][0]["geometry"]).buffer(0)
            a = unary_union([g.intersection(c) for g in G if g.intersects(c)]).area / 4046.856
            k = [i for i in w.index if i[0] == st and i[1].replace(".", "").startswith(n.upper().replace(".", "") + " ") and w.loc[i][2026] > 0][0]
            print(f"  {st} {n:12s} map {a:8.0f}  list 2026 {w.loc[k][2026]:8.0f}  ratio {w.loc[k][2026] / a:.2f}"); out.append((st, n, round(a), int(w.loc[k][2026])))
    json.dump(out, open("AUGUR_DATA/pilt/maps.json", "w"))

if __name__ == "__main__": main()
