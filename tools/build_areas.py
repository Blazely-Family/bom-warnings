"""Build custom_components/bom_warnings/areas.json, the catalogue of BoM areas.

Job: list every forecast district ("public-district") and coastal water
("coast") BoM names in its public forecast XML, per state, so the setup
screens can offer them as pick lists.

Input:  BoM's anonymous FTP folder of forecast products
        (ftp://ftp.bom.gov.au/anon/gen/fwo/), read with the standard library.
Output: areas.json, {state: {"districts": {code: name}, "coasts": {code: name}}}

Run it by hand when BoM changes its districts (rare):
    python tools/build_areas.py
"""

from __future__ import annotations

from ftplib import FTP
import io
import json
from pathlib import Path
import re

HOST = "ftp.bom.gov.au"
FOLDER = "/anon/gen/fwo"
OUT = Path(__file__).resolve().parent.parent / "custom_components" / "bom_warnings" / "areas.json"

# Forecast products are ID + state letter + digits + .xml (warnings start ID?2/3).
PRODUCT = re.compile(r"^ID[DNQSTVW]1\d{4}\.xml$")
AREA = re.compile(r'aac="([A-Z]+)_([A-Z]+\d+)" description="([^"]*)" type="(public-district|coast)"')
KIND = {"public-district": "districts", "coast": "coasts"}


def main() -> None:
    """Read every forecast product once and collect its districts and coasts."""
    areas: dict[str, dict[str, dict[str, str]]] = {}
    with FTP(HOST) as ftp:
        ftp.login()
        ftp.cwd(FOLDER)
        for name in sorted(n for n in ftp.nlst() if PRODUCT.match(n)):
            buf = io.BytesIO()
            ftp.retrbinary(f"RETR {name}", buf.write)
            for state, code, desc, kind in AREA.findall(buf.getvalue().decode("utf-8", "replace")):
                table = areas.setdefault(state, {"districts": {}, "coasts": {}})[KIND[kind]]
                table[f"{state}_{code}"] = desc
    for state in areas.values():
        for kind, table in state.items():
            state[kind] = dict(sorted(table.items()))
    OUT.write_text(json.dumps(dict(sorted(areas.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({sum(len(t) for s in areas.values() for t in s.values())} areas)")


if __name__ == "__main__":
    main()
