"""Where the downloaded data goes: set AUGUR_DATA, or it is ./data."""
import os
from pathlib import Path

DATA = Path(os.environ.get("AUGUR_DATA", "data")).resolve(); DATA.mkdir(parents=True, exist_ok=True)
[(Path(__file__).resolve().parents[1] / d).mkdir(parents=True, exist_ok=True) for d in ("research/patterns", "research/outage", "research/college", "research/nursing", "research/calm", "research/birthsun", "research/deathsun", "research/crossings", "research/bridges", "research/lateness", "research/plantdates", "research/aftershock", "research/stars", "research/tvshows", "research/filmhome", "research/warnend", "research/fightit", "research/groundstops", "research/cthouse", "ledger/world2027")]      # where results and sealed forecasts go
