# BoM Warnings

Bureau of Meteorology warnings for the forecast districts and coastal waters
you choose, as Home Assistant entities. One job: tell Home Assistant which BoM
warnings are in force *for your areas right now*, with BoM's own headline for
each.

It reads two public BoM sources, needs no API key and installs nothing extra:

- the state's **RSS warning feeds** (land and marine), which list every
  current warning and drop it when BoM withdraws it;
- each warning's **AMOC XML** (BoM's published product format), which names
  the exact districts, coastal waters and river basins each part of the
  warning covers, with a one-line headline, severity and times.

A warning counts when one of its parts (hazards) covers an area you picked and
its type is one you ticked. Parts that are cancelled, final or past their end
time don't count. Downloads are cached, so a warning's XML is fetched again
only when BoM reissues it.

If a warning's XML can't be read, it falls back to the feed title: the warning
counts when its title names one of your areas, and its type is read from the
title's words. Those records have `source: feed` and no headline.

## Install

Marketplace → custom repositories → add this repository's URL as an
**Integration**, download it, then restart Home Assistant.

## Set up

Settings → Devices & services → Add integration → **BoM Warnings**:

1. Pick the state.
2. Pick the areas and warning types:

| Field | Meaning |
| --- | --- |
| Forecast districts | Land warnings (thunderstorms, severe weather, fire weather, heatwave) name these. |
| Coastal waters | Marine wind warnings name these. Pick only the waters you care about; the others stay out. |
| Extra area codes | Any other BoM area codes, comma separated, e.g. a river basin (`XXX_RC001`) for flood warnings. |
| Warning types | Severe thunderstorm, severe weather, fire weather, flood, heatwave, tropical cyclone and marine wind are ticked by default; sheep graziers is not. |
| Other warning types | Count types not in that list (default on). |
| Warnings for the whole state | Count warnings that name the whole state rather than areas (default on). |

**Configure** changes these later. Add the integration again to watch another
set of areas.

## Entities

Each entry is a device, "BoM warnings" plus the chosen areas, with:

- **Warnings** (sensor): how many warnings count. Attributes:
  - `warnings`: one record per counted warning part, each with `key`,
    `product_id`, `type`, `type_name`, `hazard`, `severity`, `phase`,
    `title`, `headline`, `areas` (your areas it covers), `issued`, `starts`,
    `ends`, `expires`, `next_issue`, `link` and `source` (`amoc` or `feed`).
  - `headline`: the records' headlines joined with " • " (a ready line for a
    ticker or a text card), empty when none.
  - `problems`: what the last refresh could not read (empty when all is well).
- **Active** (binary sensor, safety): on while at least one warning counts.
- **Warning** (event): fires `issued`, `updated` or `ended` with the record as
  its data. Nothing fires on the first refresh after start-up, so a restart
  doesn't re-announce warnings.

Refreshes every 10 minutes, the feeds' own refresh time.

## Finding area codes

District and coastal water codes are in the pick lists. For anything else (a
river basin for flood warnings), open a flood warning's `.amoc.xml` on BoM's
site (`https://reg.bom.gov.au/fwo/<product>.amoc.xml`) and copy the `aac` code
of the area you want.

## Code layout

Each file does one job and starts with a comment saying what goes in and what
comes out. A refresh is a pipeline of steps registered in `pipeline.py`:

```
coordinator.py  every 10 min: build a Run, run the pipeline, work out changes
  pipeline.py   the step list, in order
    steps/read_feeds.py     RSS feeds for the state     -> run.items
    steps/find_ids.py       product code per feed item  -> run.product_ids
    steps/read_details.py   AMOC XML per code (cached)  -> run.products
    steps/pick_warnings.py  match + shape the records   -> run.warnings
  changes.py    issued / updated / ended between two refreshes

Pure helpers (no Home Assistant):
  parse_rss.py   RSS text -> FeedItems
  parse_amoc.py  AMOC XML -> Product with Hazards and Areas
  product_id.py  product code from a link or page
  match.py       which hazards count (and the title fallback rule)
  shape.py       the published record for a kept hazard
  settings.py    entry options -> Settings
  areas.py       the district / coastal water catalogue (areas.json)
  model.py       the data shapes passed between steps
  const.py       BoM addresses, states, types, option keys

Home Assistant side:
  __init__.py, config_flow.py, entity.py, sensor.py, binary_sensor.py, event.py
```

To add a step, write `steps/<name>.py` with `async def run(run, ctx)` and add
it to `STEPS` in `pipeline.py`.

`tools/build_areas.py` rebuilds `areas.json` from BoM's forecast products when
BoM changes its districts.

## Limits

- Flood warnings name river basins, not districts: add the basin's code under
  Extra area codes to get them.
- BoM's warning XML and feeds are public but BoM may change them; the title
  fallback keeps titles coming if the XML changes.

Warning data © Commonwealth of Australia, Bureau of Meteorology. This
integration only reads public warnings for display in your own Home Assistant.
