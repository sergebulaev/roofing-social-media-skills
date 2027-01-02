"""NWS local storm reports from the Iowa Environmental Mesonet (CSV, free, no key).

The same reports the National Weather Service offices send out, archived and
served by Iowa State University. The site is in the public domain and asks for
credit; its robots.txt allows this address. Preliminary and unverified: posts
should say "reported". Times are UTC.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import math

from .. import _http

URL = ("https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py"
       "?sts={start}T12:00Z&ets={end}T12:00Z&fmt=csv")
PAGE = "https://mesonet.agron.iastate.edu/lsr/"
FIXTURE = "storm-reports-2026-04-28.csv"  # the real answer for that report day, hail only
SOURCE = "National Weather Service local storm reports, via the Iowa Environmental Mesonet"
HEADER = ["VALID", "VALID2", "LAT", "LON", "MAG", "WFO", "TYPECODE", "TYPETEXT", "CITY", "COUNTY", "STATE"]
WIND_MPH = 58  # the NWS line for a severe thunderstorm gust


def url(start: str, end: str = "", kind: str = "") -> str:
    """Report days `start` to `end` (ISO, inclusive); a report day runs 12:00 to 11:59 UTC."""
    last = dt.date.fromisoformat(end or start) + dt.timedelta(days=1)
    return URL.format(start=start, end=last.isoformat()) + (f"&type={kind}" if kind else "")


def fetch(start: str, end: str = "", kind: str = "HAIL") -> bytes:
    return _http.get_bytes(url(start, end, kind), timeout=60)


def _rows(raw: bytes) -> list[dict]:
    """Every report once: an office can send the same report again in a later summary."""
    seen, out = set(), []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8", "replace"))):
        key = tuple(r.get(k) for k in ("VALID", "TYPETEXT", "MAG", "CITY", "COUNTY", "STATE"))
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def _report(r: dict) -> dict:
    day = dt.datetime.strptime(r["VALID"], "%Y%m%d%H%M") - dt.timedelta(hours=12)
    return {"time_utc": r["VALID"][8:12], "date": day.date().isoformat(),  # the report day, 12:00 to 11:59 UTC
            "location": r["CITY"], "county": r["COUNTY"], "state": r["STATE"],
            "lat": float(r["LAT"]), "lon": float(r["LON"]), "reported_by": r.get("SOURCE") or "",
            "comments": (r.get("REMARK") or "")[:200]}


def parse(raw: bytes) -> list[dict]:
    """Hail reports with a size."""
    out = []
    for r in _rows(raw):
        try:
            if r["TYPETEXT"] == "HAIL":
                out.append({**_report(r), "size_in": f"{float(r['MAG']):.2f}"})
        except (KeyError, TypeError, ValueError):
            continue
    return out


def severe(raw: bytes) -> list[dict]:
    """Severe reports of every kind: hail of 1 inch and up, thunderstorm wind damage or gusts of 58 mph and up, tornadoes."""
    out = []
    for r in _rows(raw):
        try:
            kind, mag = r["TYPETEXT"], float(r["MAG"]) if r["MAG"] not in ("", "None") else 0.0
            if kind == "HAIL" and mag >= 1:
                out.append({**_report(r), "kind": "hail", "size_in": f"{mag:.2f}"})
            elif kind == "TSTM WND DMG" or (kind == "TSTM WND GST" and mag >= WIND_MPH):
                out.append({**_report(r), "kind": "wind"})
            elif kind == "TORNADO":
                out.append({**_report(r), "kind": "torn"})
        except (KeyError, TypeError, ValueError):
            continue
    return out


def miles(lat1, lon1, lat2, lon2) -> float:
    rlat1, rlat2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((rlat2 - rlat1) / 2) ** 2
         + math.cos(rlat1) * math.cos(rlat2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 3958.8 * 2 * math.asin(math.sqrt(a))


def near(reports: list[dict], lat: float, lon: float, radius_miles: float, min_size_in: float = 1.0) -> list[dict]:
    return [r for r in reports
            if float(r["size_in"]) >= min_size_in and miles(lat, lon, r["lat"], r["lon"]) <= radius_miles]


def check_raw(raw: bytes) -> list[str]:
    first = raw.decode("utf-8", "replace").splitlines()[:1]
    return [] if first and first[0].split(",")[:len(HEADER)] == HEADER else [f"header changed: {first}"]


def check(reports: list[dict]) -> list[str]:
    return []
