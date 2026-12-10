"""Parse a BoM warning's AMOC XML (the product's .amoc.xml file).

AMOC is BoM's published product format (schema at bom.gov.au/schema). Each
warning lists hazards; each hazard has a type, phase, severity, a one-line
headline, a time window and the area codes it covers.

Input:  the .amoc.xml text.
Output: a Product with its Hazards and Areas.
Raises: ValueError when the text is not AMOC XML or has no identifier.
"""

from __future__ import annotations

from datetime import datetime
import xml.etree.ElementTree as ET

from .model import Area, Hazard, Product


def _time(text: str | None) -> datetime | None:
    """A UTC ISO time such as 2026-01-02T03:04:05Z, or None."""
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def _hazard(node: ET.Element) -> Hazard:
    areas = tuple(
        Area(
            code=a.get("aac", ""),
            name=a.get("description", ""),
            type=a.get("type", ""),
            phase=a.get("phase", node.get("phase", "")),
        )
        for a in node.iter("area")
    )
    return Hazard(
        index=int(node.get("index", "0") or 0),
        type=node.get("type", ""),
        phase=node.get("phase", ""),
        severity=node.get("severity", ""),
        headline=" ".join((node.findtext("headline") or "").split()),
        start=_time(node.get("start-time-utc")),
        end=_time(node.get("end-time-utc")),
        areas=areas,
    )


def parse_amoc(text: str) -> Product:
    """Read the product header and every hazard."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise ValueError(f"not XML: {err}") from err
    if root.tag != "amoc":
        raise ValueError("not an AMOC document")
    product_id = (root.findtext("identifier") or "").strip()
    if not product_id:
        raise ValueError("AMOC document has no identifier")
    return Product(
        id=product_id,
        sub_service=(root.findtext("sub-service") or "").strip(),
        product_type=(root.findtext("product-type") or "").strip(),
        phase=(root.findtext("phase") or "").strip(),
        issued=_time(root.findtext("issue-time-utc")),
        expires=_time(root.findtext("expiry-time")),
        next_issue=_time(root.findtext("next-routine-issue-time-utc")),
        hazards=tuple(_hazard(h) for h in root.findall("hazard")),
    )
