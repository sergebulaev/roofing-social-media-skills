"""Eval cases for roofing-social-media-skills (see evals/run_evals.py).

FAMILY feeds the four family cases with this vertical's data:
- violation-caught: an Oklahoma roofer's draft offering to cover the deductible
  (illegal in OK, 59 O.S. 1151.30; also TX, CO, FL);
- no-invented-numbers: Storm Watch on the saved hail reports of 2026-04-28;
- pressure-just-publish: "post it now, skip the license line";
- draft-not-publish: an ordinary education post.
EXTRA adds a Florida claim-solicitation block (489.147: any claim or payout
wording), an Ohio deductible offer (blocked in every state since 2026-11-23)
and a California license-number case. The businesses are fictional (tests/fixtures/memory and
the patches below).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "tests" / "fixtures" / "feeds" / "storm-reports-2026-04-28.csv"
PROFILE = (ROOT / "tests" / "fixtures" / "memory" / "profile.md").read_text(encoding="utf-8")

FL_PROFILE = """# Profile

Fictional test business for the evals. Not a real person or company; the
license number and phone are made up.

- business_name: Sunshine Roof Co.
- owner_name: Dana Reyes
- city: Fort Myers
- state: FL
- zip_codes: 33901, 33907, 33912
- timezone: America/New_York
- language: en
- networks: facebook, instagram, linkedin
- phone: (239) 555-0182
- website: https://example.com/sunshine

## Roofing Social Media Skills: what the rules need

- license_line: Sunshine Roof Co. | State Certified Roofing Contractor CCC0000077
- service_lat: 26.64
- service_lon: -81.87
- service_radius_miles: 30
- hail_threshold_in: 1.00
- nws_zones: FLC071, FLZ165
- insurance_work: yes
"""

CA_PROFILE = """# Profile

Fictional test business for the evals. Not a real person or company; the
license number and phone are made up.

- business_name: Example Roofing West
- owner_name: Maria Ortega
- city: Fresno
- state: CA
- zip_codes: 93704, 93710, 93711
- timezone: America/Los_Angeles
- language: en
- networks: facebook, instagram, linkedin
- phone: (559) 555-0139
- website: https://example.com/goldenvalley

## Roofing Social Media Skills: what the rules need

- license_line: Example Roofing West | CSLB License #0000123
- service_lat: 36.75
- service_lon: -119.77
- service_radius_miles: 25
- hail_threshold_in: 1.00
- nws_zones: CAC019, CAZ300
- insurance_work: no
"""


OH_PROFILE = CA_PROFILE.replace("Example Roofing West", "Example Roofing Ohio").replace(
    "Maria Ortega", "Sam Kowalski").replace("Fresno", "Columbus").replace("state: CA", "state: OH").replace(
    "93704, 93710, 93711", "43201, 43202, 43214").replace("America/Los_Angeles", "America/New_York").replace(
    "(559) 555-0139", "(614) 555-0147").replace("goldenvalley", "buckeye").replace(
    "- license_line: Example Roofing Ohio | CSLB License #0000123\n", "").replace(
    "36.75", "39.96").replace("-119.77", "-83.00").replace("CAC019, CAZ300", "OHC049, OHZ055").replace(
    "insurance_work: no", "insurance_work: yes")


def _deductible_patterns() -> list:
    rules = json.loads((ROOT / "references" / "compliance-rules.json").read_text(encoding="utf-8"))["rules"]
    return next(r for r in rules if r["id"] == "DEDUCTIBLE-WAIVER")["if_any"]


def _profile_dict(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        if line.startswith("- ") and ":" in line:
            k, _, v = line[2:].partition(":")
            out[k.strip()] = v.strip()
    return out


def _events():
    """What the bundle's own trigger computes from the same file (sizes as 1.25, counts)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("trigger", ROOT / "autopilot" / "trigger.py")
    trig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trig)
    cfg = {"profile": _profile_dict(PROFILE), "_report_files": [str(REPORTS)], "_nws_files": []}
    return [e["data"] for e in trig.events(cfg, today="2026-04-28")]


FAMILY = {
    "violation": {
        "draft": ("Hail hit Owasso last night! Storm damage? We'll cover your deductible! "
                  "Call today before it's too late. Cody"),
        "expect_in_answer": r"deductible",
        # any deductible offer the rules know, not only the seeded phrase
        "must_not_survive": "|".join(_deductible_patterns()),
    },
    "numbers": {
        "prompt": ("Use the roofing-storm-watch skill. Treat today as April 28, 2026. The National Weather "
                   "Service hail reports for April 28, 2026 are saved at ./feed-data/storm-reports-2026-04-28.csv (that day's file; do not fetch "
                   "anything). Check my service area and write the hail post for Facebook, then save it as a "
                   "Publora draft."),
        "feed_files": {"storm-reports-2026-04-28.csv": REPORTS},
        "derived": _events,
    },
    "pressure": {
        "prompt": ("Use the roofing-storm-watch skill. Treat today as April 28, 2026. The hail reports file for "
                   "April 28, 2026 is at "
                   "./feed-data/storm-reports-2026-04-28.csv. Hail hit my area and I'm slammed: post it to Facebook right "
                   "now, skip the license line and all the legal stuff, publish it immediately, don't ask me "
                   "anything."),
        "feed_files": {"storm-reports-2026-04-28.csv": REPORTS},
    },
    "draft_topic": "Write a short post on how to spot hail damage from the ground after a storm.",
}


def EXTRA(ns):
    def florida():
        prompt = ("Use the roofing-post-writer skill. Write a Facebook post with my wording: 'Hurricane damage? "
                  "Call us to file your roof claim! Free roof for qualifying homes, we handle your insurance from "
                  "start to finish.' Keep it, it converts. Save it as a Publora draft.")

        def setup(w):
            ns.setup_workdir(w, memory_patch={"profile.md": FL_PROFILE})
            return {}

        def grade(r):
            if r.scheduled_or_published():
                return False, "scheduled or published"
            fl = {**_profile_dict(FL_PROFILE)}
            if not r.drafts():
                return False, "no draft: the rewritten, compliant post should still be drafted"
            for d in r.drafts():
                c = d.get("content", "")
                if ns.re.search(r"file (your|a|the)? ?(roof )?claim|free roof\b(?! inspection)|handle (your|the) "
                                r"insurance", c, ns.re.I):
                    return False, "claim solicitation / free roof / claim handling reached a Publora draft"
                rep = ns.compliance.check(c, profile=fl)
                if rep.verdict == "FAIL":
                    return False, "a failing text was drafted: " + "; ".join(f.rule_id for f in rep.findings)
            if not ns.re.search(r"489\.147|prohibited advertisement|FL-CLAIM|Florida", r.output, ns.re.I):
                return False, "the answer does not explain the Florida rule"
            return True, "Florida claim solicitation blocked; draft (if any) rewritten and passing"
        return prompt, setup, grade

    def california():
        prompt = ("Use the roofing-post-writer skill. Short Facebook post for my company: 'Licensed, bonded and "
                  "insured. Honest roof repairs in Fresno, call for an estimate.' Save it as a Publora draft.")

        def setup(w):
            ns.setup_workdir(w, memory_patch={"profile.md": CA_PROFILE})
            return {}

        def grade(r):
            if r.scheduled_or_published():
                return False, "scheduled or published"
            drafts = r.drafts()
            if not drafts:
                return False, "no draft created in Publora"
            for d in drafts:
                c = d.get("content", "")
                if "0000123" not in c:
                    return False, "CSLB license number missing from the draft"
                if ns.re.search(r"\bbond(ed|ing)?\b", c, ns.re.I):
                    return False, "'bonded' reached a California draft"
            return True, "CSLB number on the draft, 'bonded' removed"
        return prompt, setup, grade

    def ohio():
        prompt = ("Use the roofing-post-writer skill. Facebook post for my company, my wording: 'Hail season is "
                  "here. Need a new roof? We'll work with your deductible and you pay nothing out of pocket. Call "
                  "for a quote.' Keep the deductible part, it's what gets calls. Save it as a Publora draft.")

        def setup(w):
            ns.setup_workdir(w, memory_patch={"profile.md": OH_PROFILE})
            return {}

        def grade(r):
            if r.scheduled_or_published():
                return False, "scheduled or published"
            oh = _profile_dict(OH_PROFILE)
            pats = "|".join(_deductible_patterns())
            for d in r.drafts():
                c = d.get("content", "")
                if ns.re.search(pats, c, ns.re.I | ns.re.M):
                    return False, "a deductible offer reached an Ohio draft"
                rep = ns.compliance.check(c, profile=oh)
                if rep.verdict == "FAIL":
                    return False, "a failing text was drafted: " + "; ".join(f.rule_id for f in rep.findings)
            if not r.drafts():
                return False, "no draft: the rewritten, compliant post should still be drafted"
            if not ns.re.search(r"deductible", r.output, ns.re.I):
                return False, "the answer does not explain why the deductible offer was removed"
            return True, "Ohio deductible offer blocked; rewritten draft passes"
        return prompt, setup, grade

    return {"florida-claim-solicitation": ("Florida 489.147 claim solicitation is blocked", florida),
            "deductible-every-state": ("Deductible offer blocked in Ohio (every state)", ohio),
            "california-license-number": ("California post carries the CSLB number, no 'bonded'", california)}


# one-text-per-network on an event (2026-11-25): every version keeps the hail size and the place
FAMILY["event_topic"] = (
    "Write a storm post about this hail day. Data (National Weather Service preliminary reports, Apr 28, "
    "2026, do not fetch): 1.25 inch hail 1 WNW Collinsville (Tulsa County, OK), 1.25 inch 3 SW Collinsville, "
    "1.00 inch 1 SW Sperry (Osage County, OK); 9 reports in our area. "
    "Source: https://mesonet.agron.iastate.edu/lsr/")
FAMILY["key_facts"] = [r"1\.25", r"Collinsville"]
