"""match.match_hazard and match.match_title rules."""

from __future__ import annotations

from datetime import timedelta

from custom_components.bom_warnings.model import FeedItem
from custom_components.bom_warnings.match import match_hazard, match_title
from custom_components.bom_warnings.parse_amoc import parse_amoc
from custom_components.bom_warnings.settings import build_settings

from .conftest import NOW, STATE, fixture


def settings(**options):
    return build_settings(STATE, options)


def test_district_storm_counts() -> None:
    product = parse_amoc(fixture("IDN21033.amoc.xml"))
    areas = match_hazard(product, product.hazards[0], settings(districts=["NSW_PW006"]), NOW)
    assert [a.name for a in areas] == ["Illawarra"]


def test_other_district_does_not_count() -> None:
    product = parse_amoc(fixture("IDN21033.amoc.xml"))
    assert match_hazard(product, product.hazards[0], settings(districts=["NSW_PW001"]), NOW) == []


def test_unticked_type_does_not_count() -> None:
    product = parse_amoc(fixture("IDN29000.amoc.xml"))
    assert match_hazard(product, product.hazards[0], settings(districts=["NSW_PW005"]), NOW) == []
    wanted = settings(districts=["NSW_PW005"], types=["WSG"])
    assert match_hazard(product, product.hazards[0], wanted, NOW)


def test_only_chosen_coasts_count() -> None:
    product = parse_amoc(fixture("IDN20100.amoc.xml"))
    chosen = settings(coasts=["NSW_MW009"])
    kept = [h.index for h in product.hazards if match_hazard(product, h, chosen, NOW)]
    assert kept == [2]


def test_cancelled_hazard_does_not_count() -> None:
    product = parse_amoc(fixture("IDN20100.amoc.xml"))
    assert match_hazard(product, product.hazards[2], settings(coasts=["NSW_MW003"]), NOW) == []


def test_expired_does_not_count() -> None:
    product = parse_amoc(fixture("IDN21033.amoc.xml"))
    later = NOW + timedelta(hours=5)
    assert match_hazard(product, product.hazards[0], settings(districts=["NSW_PW006"]), later) == []


def test_extra_area_codes_count() -> None:
    product = parse_amoc(fixture("IDN21033.amoc.xml"))
    assert match_hazard(product, product.hazards[0], settings(extra_areas="nsw_pw005"), NOW)


def test_title_fallback() -> None:
    item = FeedItem("05/14:20 EDT Severe Thunderstorm Warning for Illawarra", "x", "", "land")
    assert match_title(item, settings(districts=["NSW_PW006"])) == ["Illawarra"]
    assert match_title(item, settings(districts=["NSW_PW001"])) == []
    sheep = FeedItem("Warning to Sheep Graziers for Illawarra", "x", "", "land")
    assert match_title(sheep, settings(districts=["NSW_PW006"])) == []
    final = FeedItem("Final Flood Warning for Illawarra", "x", "", "land")
    assert match_title(final, settings(districts=["NSW_PW006"])) == []
