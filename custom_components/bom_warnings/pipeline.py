"""The refresh pipeline: the steps one refresh runs, in order.

Each step is its own module with one job and the same signature:

    async def run(run: Run, ctx: StepContext) -> None

It reads what earlier steps put in `run` and adds its own part. A step that
can't do its job notes it in `run.problems` and leaves the rest to the
fallbacks; only read_feeds may stop the refresh (no feeds = no news at all).

    read_feeds     both RSS feeds for the state     -> run.items
    find_ids       product code per feed item       -> run.product_ids
    read_details   AMOC XML per product (cached)    -> run.products
    pick_warnings  match areas + types, shape them  -> run.warnings
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from .model import Run
from .step_context import StepContext
from .steps import find_ids, pick_warnings, read_details, read_feeds

Step = Callable[[Run, StepContext], Awaitable[None]]

STEPS: list[Step] = [
    read_feeds.run,
    find_ids.run,
    read_details.run,
    pick_warnings.run,
]


async def run_pipeline(run: Run, ctx: StepContext) -> Run:
    """Run every step in order and return the filled-in Run."""
    for step in STEPS:
        await step(run, ctx)
    return run
