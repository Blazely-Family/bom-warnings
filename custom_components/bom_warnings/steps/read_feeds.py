"""Step 1, read_feeds: read the state's land and marine RSS warning feeds.

Reads:  run.settings.state
Writes: run.items (every item of both feeds, land first)
Fails:  raises FeedsUnavailable when neither feed can be read; one failed
        feed is noted in run.problems and the other is still used.
"""

from __future__ import annotations

from ..const import FEED_URL, STATES
from ..model import Run
from ..parse_rss import parse_rss
from ..step_context import FetchError, StepContext


class FeedsUnavailable(Exception):
    """Neither of the state's warning feeds could be read."""


async def run(run: Run, ctx: StepContext) -> None:
    """Fetch and parse both feeds."""
    feeds = STATES[run.settings.state]
    read = 0
    for kind in ("land", "marine"):
        url = FEED_URL.format(feed=feeds[kind])
        try:
            run.items.extend(parse_rss(await ctx.fetch(url), kind))
            read += 1
        except (FetchError, ValueError) as err:
            run.problems.append(f"{kind} feed: {err}")
    if not read:
        raise FeedsUnavailable("; ".join(run.problems))
