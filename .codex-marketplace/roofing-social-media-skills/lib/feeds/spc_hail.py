"""NOAA Storm Prediction Center preliminary hail reports (CSV, free).

today_hail.csv / yesterday_hail.csv. Columns: Time (HHMM UTC), Size (1/100
inch), Location, County, State, Lat, Lon, Comments. Preliminary: reports are
unverified local storm reports, and posts should say "reported".
"""
from __future__ import annotations

import csv
import io
import math

from .. import _http

URL = "https://www.spc.noaa.gov/climo/reports/{day}_hail.csv"
DAY_URL = "https://www.spc.noaa.gov/climo/reports/{yymmdd}_rpts_hail.csv"  # a past day, e.g. 260428
FIXTURE = "spc-hail-sample.csv"  # the real 260428_rpts_hail.csv (2026-04-28)
SOURCE = "NOAA Storm Prediction Center, preliminary storm reports"
HEADER = ["Time", "Size", "Location", "County", "State", "Lat", "Lon", "Comments"]


def fetch(day: str = "yesterday") -> bytes:
    return _http.get_bytes(URL.format(day=day))


def fetch_day(date_iso: str) -> bytes:
    """Reports of a given convective day (12Z to 12Z), e.g. "2026-04-28"."""
    return _http.get_bytes(DAY_URL.format(yymmdd=date_iso[2:4] + date_iso[5:7] + date_iso[8:10]))


def parse(raw: bytes) -> list[dict]:
    text = raw.decode("utf-8", "replace")
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        try:
            size = int(r["Size"])
            lat, lon = float(r["Lat"]), float(r["Lon"])
        except (KeyError, TypeError, ValueError):
            continue
        out.append({"time_utc": r["Time"], "size_in": f"{size / 100:.2f}", "location": r["Location"].title(),
                    "county": r["County"].title(), "state": r["State"], "lat": lat, "lon": lon,
                    "comments": (r.get("Comments") or "")[:200]})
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
    return [] if first and first[0].split(",")[:8] == HEADER else [f"header changed: {first}"]


def check(reports: list[dict]) -> list[str]:
    return []
