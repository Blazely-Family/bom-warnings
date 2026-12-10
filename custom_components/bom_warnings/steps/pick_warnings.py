"""Step 4, pick_warnings: keep the warnings that count and shape their records.

Reads:  run.items, run.product_ids, run.products, run.settings, ctx.now
Writes: run.warnings, one record per kept hazard (see shape.py), feed order,
        no duplicates.
Rule:   with the warning's XML, match.match_hazard per hazard; without it,
        match.match_title on the feed title (fallback).
"""

from __future__ import annotations

from ..match import match_hazard, match_title
from ..model import Run
from ..shape import warning_from_hazard, warning_from_title
from ..step_context import StepContext


async def run(run: Run, ctx: StepContext) -> None:
    """Match every feed item and collect the kept records."""
    keys: set[str] = set()
    for item in run.items:
        code = run.product_ids.get(item)
        product = run.products.get(code) if code else None
        if product is not None:
            records = [
                warning_from_hazard(item, product, hazard, areas)
                for hazard in product.hazards
                if (areas := match_hazard(product, hazard, run.settings, ctx.now))
            ]
        else:
            names = match_title(item, run.settings)
            records = [warning_from_title(item, code, names)] if names else []
        for record in records:
            if record["key"] not in keys:
                keys.add(record["key"])
                run.warnings.append(record)
