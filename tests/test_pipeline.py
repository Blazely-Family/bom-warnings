"""The whole pipeline on the made-up state, with a fake web."""

from __future__ import annotations

import pytest

from custom_components.bom_warnings.changes import changes
from custom_components.bom_warnings.const import AMOC_URL
from custom_components.bom_warnings.model import Run
from custom_components.bom_warnings.pipeline import run_pipeline
from custom_components.bom_warnings.settings import build_settings
from custom_components.bom_warnings.step_context import FetchError, StepContext
from custom_components.bom_warnings.steps.read_feeds import FeedsUnavailable

from .conftest import NOW, STATE, bom_urls


def web(urls: dict[str, str], calls: list[str]):
    async def fetch(url: str) -> str:
        calls.append(url)
        if url not in urls:
            raise FetchError("HTTP 404")
        return urls[url]

    return fetch


async def refresh(options: dict, urls: dict[str, str] | None = None, cache: dict | None = None, calls=None) -> Run:
    ctx = StepContext(fetch=web(bom_urls() if urls is None else urls, [] if calls is None else calls), now=NOW, cache={} if cache is None else cache)
    return await run_pipeline(Run(settings=build_settings(STATE, options)), ctx)


async def test_keeps_district_storm_and_chosen_waters() -> None:
    run = await refresh({"districts": ["NSW_PW005"], "coasts": ["NSW_MW009"]})
    assert [(w["product_id"], w["areas"]) for w in run.warnings] == [
        ("IDN21033", ["Sydney Metropolitan"]),
        ("IDN20100", ["Sydney Enclosed Waters"]),
    ]
    storm = run.warnings[0]
    assert storm["type_name"] == "Severe thunderstorm"
    assert storm["title"] == "Severe Thunderstorm Warning for Sydney Metropolitan and Illawarra"
    assert storm["headline"].startswith("Severe thunderstorms likely")
    assert storm["source"] == "amoc"
    # The flood warning's XML is missing and its title names no chosen area.
    assert any("IDN36600" in p for p in run.problems)


async def test_falls_back_to_titles_when_xml_unreadable() -> None:
    urls = {u: t for u, t in bom_urls().items() if not u.endswith(".amoc.xml")}
    run = await refresh({"districts": ["NSW_PW006"]}, urls)
    assert [(w["source"], w["areas"]) for w in run.warnings] == [("feed", ["Illawarra"])]


async def test_no_feeds_stops_the_refresh() -> None:
    with pytest.raises(FeedsUnavailable):
        await refresh({"districts": ["NSW_PW005"]}, {})


async def test_unchanged_warnings_are_not_downloaded_again() -> None:
    cache: dict = {}
    await refresh({"districts": ["NSW_PW005"]}, cache=cache)
    calls: list[str] = []
    await refresh({"districts": ["NSW_PW005"]}, cache=cache, calls=calls)
    assert not [c for c in calls if c.endswith(".amoc.xml") and "IDN36600" not in c]
    assert not [c for c in calls if c.endswith(".shtml")]


async def test_changes_between_refreshes() -> None:
    first = await refresh({"districts": ["NSW_PW005"]})
    urls = bom_urls()
    del urls[AMOC_URL.format(product="IDN21033")]
    urls = {u: t.replace("Sydney Metropolitan and Illawarra", "Illawarra") for u, t in urls.items()}
    second = await refresh({"districts": ["NSW_PW005"]}, urls)
    assert [e for e, _ in changes(first.warnings, second.warnings)] == ["ended"]
    assert [e for e, _ in changes([], first.warnings)] == ["issued"]
