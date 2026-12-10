"""Constants: BoM addresses, states and their feeds, warning types, option keys.

No logic lives here; every other module reads its fixed values from this file.
"""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "bom_warnings"

# BoM's public web server for feeds and warning XML (no key, no sign-in).
BASE_URL = "https://reg.bom.gov.au"
FEED_URL = BASE_URL + "/fwo/{feed}"
AMOC_URL = BASE_URL + "/fwo/{product}.amoc.xml"

# The feeds refresh every 10 minutes (their own <ttl>).
SCAN_INTERVAL = timedelta(minutes=10)
REQUEST_TIMEOUT = 30

# state code -> name and its two RSS warning feeds (land, marine).
STATES: dict[str, dict[str, str]] = {
    "NSW": {"name": "New South Wales & ACT", "land": "IDZ00061.warnings_land_nsw.xml", "marine": "IDZ00068.warnings_marine_nsw.xml"},
    "NT": {"name": "Northern Territory", "land": "IDZ00062.warnings_land_nt.xml", "marine": "IDZ00069.warnings_marine_nt.xml"},
    "QLD": {"name": "Queensland", "land": "IDZ00063.warnings_land_qld.xml", "marine": "IDZ00070.warnings_marine_qld.xml"},
    "SA": {"name": "South Australia", "land": "IDZ00064.warnings_land_sa.xml", "marine": "IDZ00071.warnings_marine_sa.xml"},
    "TAS": {"name": "Tasmania", "land": "IDZ00065.warnings_land_tas.xml", "marine": "IDZ00072.warnings_marine_tas.xml"},
    "VIC": {"name": "Victoria", "land": "IDZ00066.warnings_land_vic.xml", "marine": "IDZ00073.warnings_marine_vic.xml"},
    "WA": {"name": "Western Australia", "land": "IDZ00067.warnings_land_wa.xml", "marine": "IDZ00074.warnings_marine_wa.xml"},
}

# BoM warning types (the product's <sub-service> code) offered in the setup
# screens. Codes BoM uses that are not listed here count as "other".
WARNING_TYPES: dict[str, str] = {
    "WST": "Severe thunderstorm",
    "WSW": "Severe weather",
    "WFW": "Fire weather",
    "WFL": "Flood",
    "WHW": "Heatwave",
    "WTC": "Tropical cyclone",
    "WMS": "Marine wind",
    "WSG": "Sheep graziers",
}
DEFAULT_TYPES = ["WST", "WSW", "WFW", "WFL", "WHW", "WTC", "WMS"]

# Words in a feed title that give its type when the warning's XML can't be
# read (title-only fallback). First match wins.
TITLE_TYPES: list[tuple[str, str]] = [
    ("sheep graziers", "WSG"),
    ("marine wind", "WMS"),
    ("thunderstorm", "WST"),
    ("severe weather", "WSW"),
    ("fire weather", "WFW"),
    ("flood", "WFL"),
    ("heatwave", "WHW"),
    ("cyclone", "WTC"),
]

# Hazard and area phases that mean "no longer in effect".
ENDED_PHASES = {"CAN", "FIN", "EXP"}

# Config entry data and option keys.
CONF_STATE = "state"
CONF_DISTRICTS = "districts"
CONF_COASTS = "coasts"
CONF_EXTRA_AREAS = "extra_areas"
CONF_TYPES = "types"
CONF_OTHER_TYPES = "other_types"
CONF_STATEWIDE = "statewide"

DEFAULT_OPTIONS = {
    CONF_DISTRICTS: [],
    CONF_COASTS: [],
    CONF_EXTRA_AREAS: "",
    CONF_TYPES: DEFAULT_TYPES,
    CONF_OTHER_TYPES: True,
    CONF_STATEWIDE: True,
}

# Event entity event types.
EVENT_ISSUED = "issued"
EVENT_UPDATED = "updated"
EVENT_ENDED = "ended"
