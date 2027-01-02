"""Autopilot trigger for roofing-social-media-skills: Storm Watch.

Contract (autopilot/watch.py): events(config, fixtures, today) -> list of
{"id", "title", "template", "fields", "data", "angle", "card"}.

Two sources, both free and keyless:

1. National Weather Service local storm reports of hail, from the Iowa
   Environmental Mesonet, for the current report day (12:00 to 11:59 UTC) and
   the one before, in one request: every report at or above the owner's size
   (default 1.00 in) within the service radius becomes part of ONE event per
   report day, id hail-<report day>, so a storm day is drafted once however
   the reports trickle in.
2. National Weather Service active alerts for the owner's county/zone codes
   (UGC): Severe Thunderstorm, Tornado, Hurricane, High Wind and Winter Storm
   Warnings. NWS reissues a warning under a new alert id at every update, so
   the dedup key is the VTEC event (office, phenomenon, significance,
   tracking number, year): nws-KHNX.SV.W.0018-2026. A warning whose newest
   message already says expired or cancelled (or, live, whose end time has
   passed) when first seen is skipped: a "stay inside" post would be stale.

Hail and warnings fail separately: a dead feed is reported in the job
summary and the other feed is still checked. A hail event and a warning on
the same day stay two drafts on purpose: the warning post is about the storm
while it is active (stay inside), the hail post comes after it with the
reported sizes; the daily cap (3) and the dedup keys bound the total.

Settings come from config["storm_watch"] (lat, lon, radius_miles,
min_hail_in, nws_zones, nws_events), else from the profile fields
service_lat, service_lon, service_radius_miles, hail_threshold_in, nws_zones.

With `fixtures`: hail reads every storm-reports*.csv in the folder (the two
report days that end on --today) and NWS every nws-alerts*.json.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib import _http  # noqa: E402
from lib.feeds import nws_alerts, storm_reports  # noqa: E402

DEFAULT_EVENTS = ["Severe Thunderstorm Warning", "Tornado Warning", "Hurricane Warning",
                  "High Wind Warning", "Winter Storm Warning"]
TOP_REPORTS = 5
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


# ------------------------------------------------------------------ hail reports
def _hail(days: list[dt.date], fixtures: Path | None, files: list | None) -> list[dict]:
    if files is not None:  # CLI: --reports-file PATH
        raws = [Path(p).read_bytes() for p in files]
    elif fixtures:
        raws = [p.read_bytes() for p in sorted(Path(fixtures).glob("storm-reports*.csv"))]
    else:
        raws = [storm_reports.fetch(days[-1].isoformat(), days[0].isoformat())]
    for raw in raws:
        problems = storm_reports.check_raw(raw)
        if problems:
            raise RuntimeError("storm reports CSV: " + "; ".join(problems))
    return [r for raw in raws for r in storm_reports.parse(raw)]


def hail_events(s: dict, config: dict, fixtures: Path | None, today: str) -> list[dict]:
    if s["lat"] is None or s["lon"] is None:
        return []
    out = []
    # the report day starts at 12:00 UTC
    last = (dt.date.fromisoformat(today) if today
            else (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=12)).date())
    days = [last, last - dt.timedelta(days=1)]
    nearby = storm_reports.near(_hail(days, fixtures, config.get("_report_files")),
                                s["lat"], s["lon"], s["radius"], s["min_hail"])
    for day in days:
        hits = [r for r in nearby if r["date"] == day.isoformat()]
        if not hits:
            continue
        ranked = sorted(hits, key=lambda r: (-float(r["size_in"]), r["time_utc"]))
        biggest = ranked[0]
        reports = [{"size_in": r["size_in"], "location": r["location"], "county": r["county"],
                    "state": r["state"]} for r in ranked]
        lines = "\n".join(f"- {r['size_in']} inch: {r['location']} ({r['county']} County, {r['state']})"
                          for r in ranked[:TOP_REPORTS])
        more = len(ranked) - TOP_REPORTS
        if more > 0:
            lines += f"\n- and {more} more report{'s' if more > 1 else ''} nearby"
        label = _pretty(day)
        data = {"source": storm_reports.SOURCE, "day": day.isoformat(), "day_label": label,
                "report_count": str(len(ranked)), "more_count": str(max(more, 0)),
                "max_size_in": biggest["size_in"], "max_place": biggest["location"],
                "max_county": biggest["county"], "min_size_in": f"{s['min_hail']:.2f}",
                "radius_miles": f"{s['radius']:g}", "reports": reports, "source_url": storm_reports.PAGE}
        out.append({
            "id": f"hail-{day.isoformat()}",
            "title": f"Hail reported near the service area, {label}",
            "template": "hail_report",
            "fields": {**data, "report_lines": lines, "license_footer": _license_footer(config)},
            "data": data,
            "angle": ("Hail was reported near the owner's service area. Name the places and sizes exactly as "
                      "reported (preliminary National Weather Service reports), say how to check a home safely from the ground, "
                      "warn about storm chasers. No claim or insurance-payout talk, no deductible talk, no fear, "
                      "no 'your roof is damaged', never tell anyone to climb a roof."),
            "card": {"kind": "checklist", "title": "What to check after hail (from the ground)",
                     "items": CHECKLIST, "source": f"Hail reports: NWS, preliminary, {label}"},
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


def _vtec(alert: dict) -> dict:
    """'/O.CON.KHNX.SV.W.0018.000000T0000Z-261119T2230Z/' -> its parts."""
    parts = (alert.get("vtec") or "").strip("/").split(".")
    if len(parts) < 7:
        return {}
    end = parts[6].split("-")[-1]
    return {"action": parts[1], "office": parts[2], "phen": parts[3], "sig": parts[4], "etn": parts[5],
            "year": "20" + end[:2] if end[:2].isdigit() and end[:2] != "00" else ""}


def _key(alert: dict) -> str:
    """One warning = one VTEC event (office, phenomenon, significance, tracking number, year):
    every update of it keeps the key, a new warning gets a new one."""
    v = _vtec(alert)
    if v:
        year = v["year"] or (alert.get("onset") or "")[:4]
        return f"nws-{v['office']}.{v['phen']}.{v['sig']}.{v['etn']}-{year}"
    return f"nws-{alert['id']}"


def _ended(items: list, now: dt.datetime | None) -> bool:
    """The newest message says the warning expired, was cancelled or was replaced by another, or (live) its end time passed."""
    last = items[-1]
    if last.get("message_type") == "Cancel" or _vtec(last).get("action") in ("EXP", "CAN", "UPG"):
        return True
    if now and last.get("ends"):
        try:
            return dt.datetime.fromisoformat(last["ends"]) < now
        except ValueError:
            return False
    return False


def nws_events(s: dict, config: dict, fixtures: Path | None, now: dt.datetime | None = None) -> list[dict]:
    if not s["zones"]:
        return []
    wanted = set(s["zones"])
    groups: dict[str, list] = {}
    seen_ids = set()
    for raw in _nws_raw(s, fixtures, config.get("_nws_files")):
        for a in nws_alerts.parse(raw, events=s["events"]):
            if not wanted & set(a["zones"]) or a["id"] in seen_ids:
                continue
            seen_ids.add(a["id"])
            groups.setdefault(_key(a), []).append(a)
    out = []
    for key, items in sorted(groups.items()):
        items.sort(key=lambda x: dt.datetime.fromisoformat(x["sent"]))  # NWS puts `sent` on every message
        if _ended(items, now):
            continue  # first seen after it ended: a warning post would be stale
        a = items[0]
        hails = sorted({x["max_hail_size"] for x in items if x.get("max_hail_size")}, key=float)
        winds = sorted({x["max_wind_gust"] for x in items if x.get("max_wind_gust")})
        onset = (a.get("onset") or "")[:10]
        label = _pretty(dt.date.fromisoformat(onset)) if onset else ""
        office = _vtec(a).get("office", "")
        url = f"https://www.weather.gov/{office[1:].lower()}" if len(office) == 4 else "https://www.weather.gov/"
        data = {"source": nws_alerts.SOURCE, "event": a["event"], "area": a["area"], "sender": a["sender"] or "",
                "day": onset, "day_label": label, "max_hail_in": hails[-1] if hails else "",
                "max_wind_gust": winds[-1] if winds else "", "alert_ids": [i["id"] for i in items],
                "vtec": items[-1].get("vtec", ""), "headline": items[-1].get("headline") or "", "source_url": url}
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
                      "after it passes check from the ground; warn about storm chasers. No claim or "
                      "insurance-payout talk, no deductible talk, no fear, never tell anyone to climb a roof."),
            "card": {"kind": "checklist", "title": "After the storm: check from the ground",
                     "items": CHECKLIST, "source": f"{a['event']}, {a['sender'] or 'NWS'}, {label}"},
        })
    return out


def _note(line: str) -> None:
    """A dead feed is reported, never silent (stdout and the GitHub job summary)."""
    print(line)
    path = os.getenv("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def events(config: dict, fixtures: Path | None = None, today: str = "") -> list[dict]:
    """Hail and warnings fail separately: one dead feed must not hide the other.
    Only when every feed that should run failed does this raise (watch.py then
    exits 3 with the reason)."""
    s = settings(config)
    live = fixtures is None and config.get("_report_files") is None and config.get("_nws_files") is None
    now = dt.datetime.now(dt.timezone.utc) if live else None
    out, errors, tried = [], [], 0
    for name, run in (("hail reports", lambda: hail_events(s, config, fixtures, today)),
                      ("NWS warnings", lambda: nws_events(s, config, fixtures, now))):
        tried += 1
        try:
            out += run()
        except Exception as exc:  # noqa: BLE001 - reported, and the other feed still runs
            errors.append(f"{name}: {exc}")
            _note(f"Source check failed for {name}: {exc}. The other feed was still checked; "
                  "manual path in references/sources.md.")
    if errors and len(errors) == tried:
        raise RuntimeError("; ".join(errors))
    return out


def extra_check(event: dict, text: str) -> list[str]:
    """Autopilot hook (watch.py): a storm text must name the day and say the size was reported."""
    problems = []
    data = event.get("data", {})
    if data.get("day"):
        d = dt.date.fromisoformat(data["day"])
        if not re.search(rf"\b{d.strftime('%b')}[a-z]*\.? {d.day}\b", text, re.I):
            problems.append(f"the post does not name the day ({data.get('day_label')})")
    if event.get("template") == "hail_report" and not re.search(r"\b(reported|preliminary)\b", text, re.I):
        problems.append("hail sizes are not labeled as reported")
    return problems


# ------------------------------------------------------------------ CLI for the skill
def main(argv=None) -> int:
    """What roofing-storm-watch runs:

        python3 <bundle>/autopilot/trigger.py --memory ./roofing-memory
        python3 <bundle>/autopilot/trigger.py --memory ./roofing-memory \\
            --reports-file ./feed-data/storm-reports-2026-04-28.csv --today 2026-04-28 [--nws-file alerts.json]

    Prints the events as JSON: every number a post may use is in "data".
    Without files it fetches the hail reports (this report day and the one
    before) and the NWS alerts (the profile's zones) live.
    """
    import argparse
    from lib import memory as mem

    ap = argparse.ArgumentParser(description=main.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--memory", type=Path, required=True)
    ap.add_argument("--reports-file", type=Path, help="a saved storm reports CSV; needs --today")
    ap.add_argument("--nws-file", type=Path, action="append", help="a saved api.weather.gov alerts JSON")
    ap.add_argument("--today", default="", help="YYYY-MM-DD, the report day (it and the day before are read); default: now")
    args = ap.parse_args(argv)
    profile = mem.load_profile(args.memory)
    config = {"profile": profile}
    if args.reports_file or args.nws_file:
        if args.reports_file and not args.today:
            ap.error("--reports-file needs --today (the report day the file covers)")
        config["_report_files"] = [str(args.reports_file)] if args.reports_file else []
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
