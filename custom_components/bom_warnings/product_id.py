"""Find a warning's BoM product code (e.g. IDX20100) for a feed item.

Most feed links carry the code (".../wrap_fwo.pl?IDX20616.html"). Summary
warnings link to a web page instead (".../warnings/marinewind.shtml"); that
page names the code, so it is read once.

id_from_text(text) -> str | None
    The first warning product code in a link or page. Feed codes (IDZ...)
    are not warnings and are ignored.
"""

from __future__ import annotations

import re

# ID + state letter (not Z, which BoM uses for feeds and national lists) + 5 digits.
PRODUCT_CODE = re.compile(r"\bID([A-Y])(\d{5})\b")


def id_from_text(text: str) -> str | None:
    """The first warning product code in the text, or None."""
    match = PRODUCT_CODE.search(text)
    return f"ID{match.group(1)}{match.group(2)}" if match else None
