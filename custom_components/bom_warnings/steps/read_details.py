"""Step 3, read_details: each warning's AMOC XML (areas, hazards, headlines).

Reads:  run.items, run.product_ids
Writes: run.products (code -> Product) for every code it could read
Cache:  "amoc": {(code, published): Product}. A warning is downloaded again
        only when its feed item changes (BoM reissues it).
A code that can't be read is noted in run.problems; pick_warnings then falls
back to the feed title for it.
"""

from __future__ import annotations

from ..const import AMOC_URL
from ..model import Product, Run
from ..parse_amoc import parse_amoc
from ..step_context import FetchError, StepContext


async def run(run: Run, ctx: StepContext) -> None:
    """Fetch each code once per issue."""
    cached: dict[tuple[str, str], Product] = ctx.cache.setdefault("amoc", {})
    kept: dict[tuple[str, str], Product] = {}
    for item in run.items:
        code = run.product_ids.get(item)
        if code is None or code in run.products:
            continue
        key = (code, item.published)
        product = cached.get(key)
        if product is None:
            try:
                product = parse_amoc(await ctx.fetch(AMOC_URL.format(product=code)))
            except (FetchError, ValueError) as err:
                run.problems.append(f"{code}: {err}")
                continue
        kept[key] = product
        run.products[code] = product
    # Keep only what the feeds still list.
    ctx.cache["amoc"] = kept
