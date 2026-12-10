"""Data shapes passed between the pipeline steps.

FeedItem  one line of a BoM RSS warnings feed (input to the pipeline)
Area      one place a hazard covers (district, coast, river basin, region)
Hazard    one section of a warning: one phenomenon for some areas and times
Product   one BoM warning product (an IDx2xxxx code) with its hazards
Settings  what the user chose in the setup screens
Run       everything one refresh knows; each step reads it and adds to it
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class FeedItem:
    """An RSS item: BoM's title, the link to its page, when it was published."""

    title: str
    link: str
    published: str
    feed: str  # "land" or "marine"


@dataclass(frozen=True)
class Area:
    """A BoM area code (e.g. XXX_PW001), its name, type and phase in this hazard."""

    code: str
    name: str
    type: str
    phase: str


@dataclass(frozen=True)
class Hazard:
    """One section of a warning, as BoM's AMOC XML gives it."""

    index: int
    type: str
    phase: str
    severity: str
    headline: str
    start: datetime | None
    end: datetime | None
    areas: tuple[Area, ...]


@dataclass(frozen=True)
class Product:
    """One warning product from its .amoc.xml file."""

    id: str
    sub_service: str
    product_type: str
    phase: str
    issued: datetime | None
    expires: datetime | None
    next_issue: datetime | None
    hazards: tuple[Hazard, ...]


@dataclass(frozen=True)
class Settings:
    """The user's choices: which areas and warning types count."""

    state: str
    areas: frozenset[str]
    statewide: bool
    types: frozenset[str]
    other_types: bool
    known_types: frozenset[str]
    area_names: dict[str, str] = field(default_factory=dict)


@dataclass
class Run:
    """One refresh. Steps fill it in order; `problems` notes what went wrong."""

    settings: Settings
    items: list[FeedItem] = field(default_factory=list)
    product_ids: dict[FeedItem, str | None] = field(default_factory=dict)
    products: dict[str, Product] = field(default_factory=dict)
    warnings: list[dict[str, Any]] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
