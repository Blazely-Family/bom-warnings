"""Parse a BoM RSS warnings feed.

Input:  the feed's XML text, and which feed it is ("land" or "marine").
Output: a list of FeedItem, in feed order. An item with no title or link is skipped.
Raises: ValueError when the text is not an RSS feed.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from .model import FeedItem


def parse_rss(text: str, feed: str) -> list[FeedItem]:
    """Read every <item> of the channel."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise ValueError(f"not XML: {err}") from err
    channel = root.find("channel")
    if root.tag != "rss" or channel is None:
        raise ValueError("not an RSS feed")
    items = []
    for item in channel.findall("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if title and link:
            items.append(FeedItem(title=title, link=link, published=(item.findtext("pubDate") or "").strip(), feed=feed))
    return items
