"""parse_rss, parse_amoc and product_id on made-up BoM files."""

from __future__ import annotations

import pytest

from custom_components.bom_warnings.parse_amoc import parse_amoc
from custom_components.bom_warnings.parse_rss import parse_rss
from custom_components.bom_warnings.product_id import id_from_text

from .conftest import fixture


def test_rss_items() -> None:
    items = parse_rss(fixture("land.xml"), "land")
    assert [i.link.rsplit("?", 1)[1] for i in items] == ["IDN21033.html", "IDN29000.html", "IDN36600.html"]
    assert items[0].feed == "land"
    assert items[0].published == "Tue, 05 Jan 2099 03:20:00 GMT"


@pytest.mark.parametrize("text", ["not xml", "<html><body/></html>"])
def test_rss_rejects_other_text(text: str) -> None:
    with pytest.raises(ValueError):
        parse_rss(text, "land")


def test_amoc_hazards_and_areas() -> None:
    product = parse_amoc(fixture("IDN20100.amoc.xml"))
    assert (product.id, product.sub_service, product.product_type) == ("IDN20100", "WMS", "W")
    assert [h.phase for h in product.hazards] == ["REN", "UPD", "CAN"]
    strong = product.hazards[1]
    assert strong.severity == "STR"
    assert [a.code for a in strong.areas] == ["NSW_MW004", "NSW_MW009"]
    assert strong.headline.startswith("Strong Wind Warning")
    assert product.next_issue is not None and product.next_issue.isoformat() == "2099-01-05T05:05:00+00:00"


def test_amoc_rejects_other_xml() -> None:
    with pytest.raises(ValueError):
        parse_amoc("<rss/>")
    with pytest.raises(ValueError):
        parse_amoc("<amoc></amoc>")


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("https://reg.bom.gov.au/cgi-bin/wrap_fwo.pl?IDN21033.html", "IDN21033"),
        ("http://reg.bom.gov.au/nsw/warnings/marinewind.shtml", None),
        ("<p>Feed IDZ00068</p><p>Product IDN20100</p>", "IDN20100"),
    ],
)
def test_product_id(text: str, code: str | None) -> None:
    assert id_from_text(text) == code
