"""Step 2, find_ids: the BoM product code for each feed item.

Reads:  run.items
Writes: run.product_ids (item -> code, or None when it can't be found)
Cache:  "page_ids": {(link, published): code}, so a summary page is read once
        per issue, not every refresh.
"""

from __future__ import annotations

from ..model import Run
from ..product_id import id_from_text
from ..step_context import FetchError, StepContext


async def run(run: Run, ctx: StepContext) -> None:
    """Take the code from the link, else from the linked page."""
    cached: dict[tuple[str, str], str | None] = ctx.cache.setdefault("page_ids", {})
    seen: dict[tuple[str, str], str | None] = {}
    for item in run.items:
        code = id_from_text(item.link)
        if code is None:
            key = (item.link, item.published)
            if key in cached:
                code = cached[key]
            else:
                try:
                    code = id_from_text(await ctx.fetch(item.link))
                except FetchError as err:
                    run.problems.append(f"page {item.link}: {err}")
                    code = None
                else:
                    cached[key] = code
            seen[key] = code
        run.product_ids[item] = code
    # Forget pages that have left the feed.
    ctx.cache["page_ids"] = {k: v for k, v in cached.items() if k in seen}
