"""
Refreshes the Eurostat snapshots in data/public/eurostat. Optional: the pipeline reads the snapshots and never calls
the API, so a rebuild does not depend on the API being up or unchanged. After a refresh, update PUBLIC_SHA256 in
config.py (the run refuses snapshots it does not know) and rebuild.

    python src/fetch_eurostat.py

Uses curl, which carries the system's certificates on macOS.
"""
import hashlib
import subprocess
from datetime import date

import config as C

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
GEO = "&".join(f"geo={g}" for g in [*C.ENTITIES, "EU27_2020"])
QUERIES = {
    # hourly labour cost, wages and salaries, non-wage costs and their share; business economy excluding public admin
    "lc_lci_lev": f"format=JSON&lang=EN&{GEO}&nace_r2=B-S_X_O&unit=EUR",
    # wages and salaries index, % change on the same quarter of the previous year, not seasonally adjusted
    "lc_lci_r2_q": f"format=JSON&lang=EN&{GEO}&nace_r2=B-S&lcstruct=D11&unit=PCH_SM&s_adj=NSA",
    # consumer prices (HICP, all items), annual average rate of change
    "prc_hicp_aind": f"format=JSON&lang=EN&{GEO}&coicop=CP00&unit=RCH_A_AVG",
}


def main() -> None:
    C.EUROSTAT.mkdir(parents=True, exist_ok=True)
    lines = ["file\turl\tretrieved"]
    for name, query in QUERIES.items():
        url = f"{API}/{name}?{query}"
        path = C.EUROSTAT / f"{name}.json"
        subprocess.run(["curl", "-sf", "--max-time", "120", "-o", str(path), url], check=True)
        lines.append(f"{name}\t{url}\t{date.today().isoformat()}")
        print(f"{name} saved, sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    (C.EUROSTAT / "SOURCES.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
