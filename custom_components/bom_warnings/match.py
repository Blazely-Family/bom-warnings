"""Decide which warnings count for the user's areas and warning types.

Two rules, one per source of truth:

match_hazard(product, hazard, settings, now) -> list[Area]
    Full rule, from a warning's AMOC XML. A hazard counts when the product is
    a warning, its type is wanted, neither it nor the area has ended, and it
    covers a chosen area (or the whole state, if statewide counts). Returns
    the chosen areas it covers; an empty list means "does not count".

match_title(item, settings) -> list[str]
    Fallback when the XML can't be read: the feed title must name a chosen
    area, and the type is guessed from words in the title. Returns the area
    names found; an empty list means "does not count".
"""

from __future__ import annotations

from datetime import datetime

from .const import ENDED_PHASES, TITLE_TYPES
from .model import Area, FeedItem, Hazard, Product, Settings


def type_wanted(code: str, settings: Settings) -> bool:
    """A listed type the user ticked, or an unlisted one while "other" is on."""
    if code in settings.known_types:
        return code in settings.types
    return settings.other_types


def match_hazard(product: Product, hazard: Hazard, settings: Settings, now: datetime) -> list[Area]:
    """The chosen areas this hazard covers right now."""
    if product.product_type and product.product_type != "W":
        return []
    if not type_wanted(product.sub_service, settings):
        return []
    if hazard.phase in ENDED_PHASES or (hazard.end is not None and hazard.end <= now):
        return []
    if product.expires is not None and product.expires <= now:
        return []
    return [
        a
        for a in hazard.areas
        if a.phase not in ENDED_PHASES
        and (a.code in settings.areas or (settings.statewide and a.type == "region"))
    ]


def title_type(title: str) -> str:
    """The warning type a feed title names, or "" when it names none we know."""
    lower = title.lower()
    return next((code for words, code in TITLE_TYPES if words in lower), "")


def match_title(item: FeedItem, settings: Settings) -> list[str]:
    """Chosen area names that appear in the feed title (fallback rule)."""
    lower = item.title.lower()
    if lower.startswith(("final", "cancellation")) or " cancel" in lower:
        return []
    if not type_wanted(title_type(item.title), settings):
        return []
    names = {settings.area_names.get(code, "") for code in settings.areas}
    # "South East Coast: Tasman Island to ..." is matched on its part before ":".
    short = {n.split(":")[0].strip() for n in names if n}
    return sorted(n for n in short if n.lower() in lower)
