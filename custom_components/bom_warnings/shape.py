"""Turn a kept warning into the record the entities publish.

warning_from_hazard(item, product, hazard, areas) -> dict
    Full record from the AMOC XML.
warning_from_title(item, product_id, areas) -> dict
    Title-only record (fallback): no headline text, times or severity.

Every record has the same keys, so cards and automations can rely on them:
    key          stable id: product code + hazard type + start time
    product_id   BoM product code, e.g. IDX21037
    type         BoM warning type code (WST, WFL, ...), "" if unknown
    type_name    the type's name from WARNING_TYPES, or the code
    hazard       BoM hazard code (e.g. MWW), "" in title-only records
    severity     BoM severity code (e.g. GALE, SEV), may be ""
    phase        BoM phase of the hazard: NEW, UPD, REN, ...
    title        the feed title without its leading issue time
    headline     BoM's one-line summary of the hazard ("" in title-only)
    areas        names of the chosen areas it covers
    issued, starts, ends, expires, next_issue   ISO times or None
    link         BoM's page for the warning
    source       "amoc" (full) or "feed" (title-only fallback)
"""

from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from .const import WARNING_TYPES
from .match import title_type
from .model import Area, FeedItem, Hazard, Product

# "10/10:00 EDT Marine Wind Warning ..." -> "Marine Wind Warning ..."
_ISSUE_PREFIX = re.compile(r"^\d{1,2}/\d{1,2}:\d{2}\s+[A-Z]{2,5}\s+")


def clean_title(title: str) -> str:
    """The feed title without BoM's leading day/time stamp."""
    return _ISSUE_PREFIX.sub("", title).strip()


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _type_name(code: str) -> str:
    return WARNING_TYPES.get(code, code)


def warning_from_hazard(item: FeedItem, product: Product, hazard: Hazard, areas: list[Area]) -> dict[str, Any]:
    """The full record for one kept hazard."""
    start = hazard.start or product.issued
    return {
        "key": f"{product.id}:{hazard.type}:{_iso(start) or hazard.index}",
        "product_id": product.id,
        "type": product.sub_service,
        "type_name": _type_name(product.sub_service),
        "hazard": hazard.type,
        "severity": hazard.severity,
        "phase": hazard.phase,
        "title": clean_title(item.title),
        "headline": hazard.headline,
        "areas": [a.name.split(":")[0].strip() for a in areas],
        "issued": _iso(product.issued),
        "starts": _iso(hazard.start),
        "ends": _iso(hazard.end),
        "expires": _iso(product.expires),
        "next_issue": _iso(product.next_issue),
        "link": item.link,
        "source": "amoc",
    }


def warning_from_title(item: FeedItem, product_id: str | None, areas: list[str]) -> dict[str, Any]:
    """The title-only record used when the warning's XML can't be read."""
    code = title_type(item.title)
    return {
        "key": f"{product_id or item.link}:feed",
        "product_id": product_id or "",
        "type": code,
        "type_name": _type_name(code),
        "hazard": "",
        "severity": "",
        "phase": "",
        "title": clean_title(item.title),
        "headline": "",
        "areas": areas,
        "issued": None,
        "starts": None,
        "ends": None,
        "expires": None,
        "next_issue": None,
        "link": item.link,
        "source": "feed",
    }
