# Sources of roofing post ideas

Where posts come from, how often, in what format, and what to do when a
site refuses a script. Checked 2026-11-19 from a US server; the HTTP status
is what that check returned.

Contents
- National Weather Service hail reports (automatic, Storm Watch)
- National Weather Service alerts (automatic, Storm Watch)
- Finding your NWS codes
- National Hurricane Center (seasonal)
- NOAA Storm Events Database (history)
- License lookups you can point people to
- Your own sources
- Manual fallback for any source

## National Weather Service hail reports (automatic, Storm Watch)

Checked 2027-01-02.

- **What:** preliminary local storm reports of hail, sent out by the NWS
  offices through the day and served by the Iowa Environmental Mesonet (IEM)
  at Iowa State University. They are unverified: a post says the hail was
  **reported**, never that it damaged a given roof.
- **URL** (free, no key, HTTP 200):
  `https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?sts=2026-04-28T12:00Z&ets=2026-04-29T12:00Z&fmt=csv&type=HAIL`.
  The site's robots.txt allows this address; its disclaimer page puts the
  materials in the public domain and welcomes credit, so a hail post carries
  the link below.
- **Human page** for a post's source link: `https://mesonet.agron.iastate.edu/lsr/`
  (a map and table; choose the day and the state).
- **Day:** a report day runs 12:00 UTC to 11:59 UTC the next day, so one
  evening of storms stays one day. Storm Watch reads the current day and the
  one before, in one request.
- **Format:** CSV: `VALID` (UTC), `LAT`, `LON`, `MAG` (inches), `TYPETEXT`,
  `CITY`, `COUNTY`, `STATE`, `SOURCE`, `REMARK` and more. Fixtures:
  `tests/fixtures/feeds/storm-reports-2026-04-28.csv` and
  `storm-reports-2026-11-19.csv`, real answers for those days.
- **Parser:** `lib/feeds/storm_reports.py`: `parse(raw)` (size as "1.25"; a
  report sent twice counts once), `near(reports, lat, lon, radius_miles,
  min_size_in)`, `check_raw(raw)` (the header). `autopilot/trigger.py` adds
  the dedup id (`hail-<report day>`, one per day) and the post data.
- **Cadence:** reports arrive within minutes to hours of a storm; the
  autopilot checks every 30 minutes (`*/30 * * * *`), so a draft is usually waiting
  within the hour of the report (GitHub's scheduled runs can be delayed or,
  under load, skipped).
- **Used by:** `roofing-storm-watch` and the autopilot.
- **Say it right:** "Hail up to 1.25 inch was reported near 1 WNW
  Collinsville (Tulsa County) on Apr 28, 2026, according to preliminary
  National Weather Service reports." Not "1.25 inch hail destroyed roofs in
  Collinsville".

## National Weather Service alerts (automatic, Storm Watch)

- **What:** active watches, warnings and advisories. Storm Watch uses
  warnings only: Severe Thunderstorm, Tornado, Hurricane, High Wind, Winter
  Storm. A watch is a forecast; it is not a storm post.
- **URL:** `https://api.weather.gov/alerts/active?zone=OKC143,OKZ060` (GeoJSON,
  free, no key, a User-Agent header is required; HTTP 200 with an empty
  `features` list on 2026-11-19 for Tulsa County). Also `?area=OK` (HTTP 200).
  A malformed code returns HTTP 400 naming the bad parameter.
- **Format:** each feature's `properties`: `id`, `event`, `areaDesc`,
  `geocode.UGC`, `onset`, `ends`, `senderName`, `headline`, `messageType`,
  and `parameters` with `VTEC`, `maxHailSize`, `maxWindGust`. The NWS
  reissues a warning under a new `id` at every update; the VTEC code
  (`/O.CON.KHNX.SV.W.0018.../`) stays with the warning.
- **Fixture:** `tests/fixtures/feeds/nws-alerts-severe.json`: five real
  Severe Thunderstorm Warning messages for Fresno County, CA (CAC019) on
  2026-11-19, two warnings (KHNX SV.W 0017 and 0018) with updates, hail up to
  1.00 in and gusts up to 60 MPH listed.
- **Parser:** `lib/feeds/nws_alerts.py` (`parse(raw, events=[...])`,
  `check_raw`); `autopilot/trigger.py` reads `parameters` from the same JSON
  and groups updates into one event per VTEC warning
  (`nws-KHNX.SV.W.0018-2026`); a warning already expired or cancelled when
  first seen is skipped (the saved fixture ends with EXP messages).
- **Source link in a post:** the issuing office's page,
  `https://www.weather.gov/<office>` (for example `https://www.weather.gov/hnx`,
  `https://www.weather.gov/tsa`, HTTP 200).

## Finding your NWS codes

- `https://api.weather.gov/points/<lat>,<lon>` (HTTP 200) returns `county`
  and `forecastZone` for a point: for Owasso, OK (36.27, -95.85) they end in
  `OKC143` and `OKZ060`, office `TSA`.
- Thunderstorm and tornado warnings are issued for counties (`..C...`
  codes); winter storm, high wind and hurricane warnings for forecast zones
  (`..Z...` codes). Put both in `nws_zones`.
- List of a state's counties: `https://api.weather.gov/zones?type=county&area=OK`
  (HTTP 200).

## National Hurricane Center (seasonal)

- Atlantic hurricane season runs June 1 to November 30 (NHC).
- RSS: `https://www.nhc.noaa.gov/index-at.xml` (HTTP 200) and the tropical
  weather outlook `https://www.nhc.noaa.gov/gtwo.xml` (HTTP 200). Not parsed
  by this bundle; the Hurricane Warning itself reaches Storm Watch through
  the NWS alerts. Use NHC for a "season starts" or "get ready" post: what to
  do before a storm, never a forecast of your own.

## NOAA Storm Events Database (history)

- `https://www.ncei.noaa.gov/stormevents/` (HTTP 200) and bulk CSV files at
  `https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/` (HTTP 200).
- For "one year ago today" or "biggest hail in our county" education posts.
  Quote the database entry exactly with its date; not parsed by this bundle.

## License lookups you can point people to

- California: CSLB "Check a License",
  `https://www.cslb.ca.gov/OnlineServices/CheckLicenseII/CheckLicense.aspx`
  (HTTP 200). The storm-chaser part of a post can link it.
- Florida: DBPR license search at myfloridalicense.com (no answer to our
  script on 2026-11-19; check it in a browser before linking).
- Oklahoma: Construction Industries Board roofing registration
  (oklahoma.gov/cib; the search URL not verified by script).

## Your own sources

- Jobs: before and after photos, crews at work, only with a `consent.md`
  entry and no house number or street sign in the frame.
- Inspections: what you found most often this month (no address, no names).
- Questions homeowners asked this week: the best education posts.
- Your facts in `facts.md` (years in business, crew size, manufacturer
  certifications you actually hold, warranty terms you can hand over in
  writing).

## Manual fallback for any source

If a site refuses scripts or the feed changes shape:
1. Open `https://mesonet.agron.iastate.edu/lsr/` in
   a browser, or the warnings map at `https://www.weather.gov`.
2. Copy the rows for your area (time, size, location, county, state) or the
   warning headline, and paste them into the chat, or save the CSV and give
   the path (`--reports-file <csv> --today <YYYY-MM-DD>`).
3. The skill quotes what you pasted exactly, with the day you say it is from.
   Nothing is filled in from memory or from a news story.
