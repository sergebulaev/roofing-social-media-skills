"""Autopilot trigger for roofing-social-media-skills: Storm Watch.

Contract (autopilot/watch.py): events(config, fixtures, today) -> list of
{"id", "title", "template", "fields", "data", "angle", "card"}.

Two sources, both free and keyless:

1. NOAA Storm Prediction Center preliminary hail reports for the convective
   day (12Z to 12Z) and the one before it: every report at or above the
   owner's size (default 1.00 in) within the service radius becomes part of
   ONE event per SPC day. Event id: spc-<day>-<cell>, the cell being the
   half-degree grid square of the earliest qualifying report, which does not
   change as later reports come in, so a storm day is drafted once.
2. National Weather Service active alerts for the owner's county/zone codes
   (UGC): Severe Thunderstorm, Tornado, Hurricane, High Wind and Winter Storm
   Warnings. NWS reissues a warning under a new alert id at every update, so
   the dedup key is the VTEC office + phenomenon + local date of onset
   (nws-KHNX-SV.W-2026-11-19), falling back to the alert id.

Settings come from config["storm_watch"] (lat, lon, radius_miles,
min_hail_in, nws_zones, nws_events), else from the profile fields
service_lat, service_lon, service_radius_miles, hail_threshold_in, nws_zones.

With `fixtures`: SPC reads tests/fixtures/feeds/spc-hail-<YYYY-MM-DD>.csv for
the day asked, and spc-hail-sample.csv as 2026-04-28 (it is byte-identical to
https://www.spc.noaa.gov/climo/reports/260428_rpts_hail.csv); NWS reads every
nws-alerts*.json in the folder.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.feeds import nws_alerts, spc_hail  # noqa: E402

SAMPLE_DAY = "2026-04-28"
DEFAULT_EVENTS = ["Severe Thunderstorm Warning", "Tornado Warning", "Hurricane Warning",
                  "High Wind Warning", "Winter Storm Warning"]
SPC_PAGE = "https://www.spc.noaa.gov/climo/reports/{yymmdd}_rpts.html"
TOP_REPORTS = 5
COMPASS = {"N", "S", "E", "W", "NE", "NW", "SE", "SW", "NNE", "NNW", "SSE", "SSW", "ENE", "ESE", "WNW", "WSW"}
CHECKLIST = [
    "Dents on gutters, downspouts, vents and the AC unit",
    "Shingle granules piled at the bottom of downspouts",
    "Cracked window screens, siding or fence boards",
    "Water stains on ceilings or in the attic",
    "Dated photos of anything you find",
]


def _pretty(d: dt.date) -> str:
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def settings(config: dict) -> dict:
    sw = dict(config.get("storm_watch") or {})
    prof = config.get("profile") or {}

    def pick(key, pkey, default=None):
        val = sw.get(key, prof.get(pkey, default))
        return default if val in (None, "") else val

    zones = pick("nws_zones", "nws_zones", [])
    if isinstance(zones, str):
        zones = [z.strip().upper() for z in zones.replace(";", ",").split(",") if z.strip()]
    lat, lon = pick("lat", "service_lat"), pick("lon", "service_lon")
    return {"lat": float(lat) if lat is not None else None, "lon": float(lon) if lon is not None else None,
            "radius": float(pick("radius_miles", "service_radius_miles", 25)),
            "min_hail": float(pick("min_hail_in", "hail_threshold_in", 1.0)),
            "zones": [z.upper() for z in zones],
            "events": pick("nws_events", "nws_events", DEFAULT_EVENTS)}


def _license_footer(config: dict) -> str:
    line = str((config.get("profile") or {}).get("license_line", "")).strip()
    return f"\n\n{line}" if line else ""


# ------------------------------------------------------------------ SPC hail
def _spc_days(today: str, live: bool) -> list[dt.date]:
    if today:
        d = dt.date.fromisoformat(today)
    elif live:  # SPC's convective day starts at 12:00 UTC
        d = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=12)).date()
    else:
        d = dt.date.today()
    return [d, d - dt.timedelta(days=1)]


def _spc_raw(day: dt.date, fixtures: Path | None, files: dict | None = None) -> bytes | None:
    if files is not None:  # CLI: --spc-file PATH for the day given
        path = files.get(day.isoformat())
        return Path(path).read_bytes() if path else None
    if fixtures:
        named = Path(fixtures) / f"spc-hail-{day.isoformat()}.csv"
        if named.is_file():
            return named.read_bytes()
        if day.isoformat() == SAMPLE_DAY and (Path(fixtures) / spc_hail.FIXTURE).is_file():
            return (Path(fixtures) / spc_hail.FIXTURE).read_bytes()
        return None
    raw = spc_hail.fetch(f"{day.strftime('%y%m%d')}_rpts")
    problems = spc_hail.check_raw(raw)
    if problems:
        raise RuntimeError("SPC hail CSV: " + "; ".join(problems))
    return raw


def _place(location: str) -> str:
    """'1 Wnw Collinsville' (the parser title-cases) -> '1 WNW Collinsville'."""
    return " ".join(w.upper() if w.upper().strip(".") in COMPASS else w for w in location.split())


def _cell(lat: float, lon: float) -> str:
    return f"{math.floor(lat * 2) / 2:+.1f}{math.floor(lon * 2) / 2:+.1f}"


def spc_events(s: dict, config: dict, fixtures: Path | None, today: str) -> list[dict]:
    if s["lat"] is None or s["lon"] is None:
        return []
    out = []
    files = config.get("_spc_files")
    for day in _spc_days(today, live=fixtures is None and files is None):
        raw = _spc_raw(day, fixtures, files)
        if raw is None:
            continue
        hits = spc_hail.near(spc_hail.parse(raw), s["lat"], s["lon"], s["radius"], s["min_hail"])
        if not hits:
            continue
        first = min(hits, key=lambda r: r["time_utc"] if r["time_utc"] >= "1200" else str(2400 + int(r["time_utc"])))
        ranked = sorted(hits, key=lambda r: (-float(r["size_in"]), r["time_utc"]))
        biggest = ranked[0]
        for r in ranked:
            r["location"] = _place(r["location"])
        reports = [{"size_in": r["size_in"], "location": r["location"], "county": r["county"],
                    "state": r["state"]} for r in ranked]
        lines = "\n".join(f"- {r['size_in']} inch: {r['location']} ({r['county']} County, {r['state']})"
                          for r in ranked[:TOP_REPORTS])
        more = len(ranked) - TOP_REPORTS
        if more > 0:
            lines += f"\n- and {more} more report{'s' if more > 1 else ''} nearby"
        label = _pretty(day)
        url = SPC_PAGE.format(yymmdd=day.strftime("%y%m%d"))
        data = {"source": spc_hail.SOURCE, "day": day.isoformat(), "day_label": label,
                "report_count": str(len(ranked)), "more_count": str(max(more, 0)),
                "max_size_in": biggest["size_in"], "max_place": biggest["location"],
                "max_county": biggest["county"], "min_size_in": f"{s['min_hail']:.2f}",
                "radius_miles": f"{s['radius']:g}", "reports": reports, "source_url": url}
        out.append({
            "id": f"spc-{day.isoformat()}-{_cell(first['lat'], first['lon'])}",
            "title": f"Hail reported near the service area, {label}",
            "template": "hail_report",
            "fields": {**data, "report_lines": lines, "license_footer": _license_footer(config)},
            "data": data,
            "angle": ("Hail was reported near the owner's service area. Name the places and sizes exactly as "
                      "reported (preliminary NOAA SPC reports), say how to check a home safely from the ground, "
                      "warn about storm chasers. No claim talk, no deductible talk, no fear, no 'your roof is "
                      "damaged', never tell anyone to climb a roof."),
            "card": {"kind": "checklist", "title": "What to check after hail (from the ground)",
                     "items": CHECKLIST, "source": f"Hail reports: NOAA SPC, preliminary, {label}"},
        })
    return out


# ------------------------------------------------------------------ NWS warnings
def _nws_raw(s: dict, fixtures: Path | None, files: list | None = None) -> list[bytes]:
    if files is not None:  # CLI: --nws-file PATH (repeatable)
        return [Path(p).read_bytes() for p in files]
    if fixtures:
        return [p.read_bytes() for p in sorted(Path(fixtures).glob("nws-alerts*.json"))]
    raw = nws_alerts.fetch(zone=",".join(s["zones"]))
    problems = nws_alerts.check_raw(raw)
    if problems:
        raise RuntimeError("NWS alerts: " + "; ".join(problems))
    return [raw]


def _params(raw: bytes) -> dict:
    """Alert id -> the VTEC string and hazard parameters the parser does not keep."""
    out = {}
    for f in json.loads(raw).get("features", []):
        p = f.get("properties", {})
        par = p.get("parameters") or {}
        out[p.get("id")] = {"vtec": (par.get("VTEC") or [""])[0], "hail": (par.get("maxHailSize") or [""])[0],
                            "wind": (par.get("maxWindGust") or [""])[0], "sent": p.get("sent") or "",
                            "type": p.get("messageType") or ""}
    return out


def _key(alert: dict, extra: dict) -> str:
    onset = (alert.get("onset") or extra.get("sent") or "")[:10]
    parts = extra.get("vtec", "").strip("/").split(".")
    if len(parts) >= 5:  # /O.NEW.KHNX.SV.W.0018.../
        return f"nws-{parts[2]}-{parts[3]}.{parts[4]}-{onset}"
    return f"nws-{alert['id']}"


def nws_events(s: dict, config: dict, fixtures: Path | None) -> list[dict]:
    if not s["zones"]:
        return []
    wanted = set(s["zones"])
    groups: dict[str, list] = {}
    for raw in _nws_raw(s, fixtures, config.get("_nws_files")):
        extra = _params(raw)
        for a in nws_alerts.parse(raw, events=s["events"]):
            if not wanted & set(a["zones"]):
                continue
            ex = extra.get(a["id"], {})
            if ex.get("type") == "Cancel":
                continue
            groups.setdefault(_key(a, ex), []).append((a, ex))
    out = []
    for key, items in sorted(groups.items()):
        items.sort(key=lambda t: t[1].get("sent", ""))
        a, ex = items[0]
        hails = sorted({e["hail"] for _, e in items if e.get("hail")}, key=float)
        winds = sorted({e["wind"] for _, e in items if e.get("wind")})
        onset = (a.get("onset") or ex.get("sent") or "")[:10]
        label = _pretty(dt.date.fromisoformat(onset)) if onset else ""
        parts = ex.get("vtec", "").strip("/").split(".")
        office = parts[2][1:].lower() if len(parts) >= 3 and len(parts[2]) == 4 else ""
        url = f"https://www.weather.gov/{office}" if office else "https://www.weather.gov/"
        data = {"source": nws_alerts.SOURCE, "event": a["event"], "area": a["area"], "sender": a["sender"] or "",
                "day": onset, "day_label": label, "max_hail_in": hails[-1] if hails else "",
                "max_wind_gust": winds[-1] if winds else "", "alert_ids": [i["id"] for i, _ in items],
                "headline": a["headline"] or "", "source_url": url}
        hazard = ""
        if hails and winds:
            hazard = f" The warning listed hail up to {hails[-1]} inch and wind gusts up to {winds[-1]}."
        elif hails:
            hazard = f" The warning listed hail up to {hails[-1]} inch."
        elif winds:
            hazard = f" The warning listed wind gusts up to {winds[-1]}."
        out.append({
            "id": key,
            "title": f"{a['event']} for {a['area']}, {label}",
            "template": "nws_warning",
            "fields": {**data, "hazard_line": hazard, "license_footer": _license_footer(config)},
            "data": data,
            "angle": ("The National Weather Service issued a warning for the owner's counties. Say what was "
                      "issued, for where and when, and what the warning listed; stay inside while it is active; "
                      "after it passes check from the ground; warn about storm chasers. No claim talk, no "
                      "deductible talk, no fear, never tell anyone to climb a roof."),
            "card": {"kind": "checklist", "title": "After the storm: check from the ground",
                     "items": CHECKLIST, "source": f"{a['event']}, {a['sender'] or 'NWS'}, {label}"},
        })
    return out


def events(config: dict, fixtures: Path | None = None, today: str = "") -> list[dict]:
    s = settings(config)
    return spc_events(s, config, fixtures, today) + nws_events(s, config, fixtures)


# ------------------------------------------------------------------ CLI for the skill
def main(argv=None) -> int:
    """What roofing-storm-watch runs:

        python3 <bundle>/autopilot/trigger.py --memory ./roofing-memory
        python3 <bundle>/autopilot/trigger.py --memory ./roofing-memory \\
            --spc-file ./feed-data/spc-hail-sample.csv --today 2026-04-28 [--nws-file alerts.json]

    Prints the events as JSON: every number a post may use is in "data".
    Without files it fetches SPC (today's and yesterday's convective day) and
    NWS (the profile's zones) live.
    """
    import argparse
    from lib import memory as mem

    ap = argparse.ArgumentParser(description=main.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--memory", type=Path, required=True)
    ap.add_argument("--spc-file", type=Path, help="a saved SPC hail CSV; it is read as the --today day")
    ap.add_argument("--nws-file", type=Path, action="append", help="a saved api.weather.gov alerts JSON")
    ap.add_argument("--today", default="", help="YYYY-MM-DD (SPC convective day); default: now")
    args = ap.parse_args(argv)
    profile = mem.load_profile(args.memory)
    config = {"profile": profile}
    if args.spc_file or args.nws_file:
        if args.spc_file and not args.today:
            ap.error("--spc-file needs --today (the SPC day the file covers)")
        config["_spc_files"] = {args.today: str(args.spc_file)} if args.spc_file else {}
        config["_nws_files"] = [str(p) for p in (args.nws_file or [])]
    s = settings(config)
    missing = [k for k, v in (("service_lat", s["lat"]), ("service_lon", s["lon"])) if v is None]
    out = {"settings": {**s, "state": profile.get("state", ""), "license_line": profile.get("license_line", "")},
           "missing_profile": missing + ([] if s["zones"] else ["nws_zones"]),
           "events": events(config, today=args.today)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
