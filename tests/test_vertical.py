"""Roofing vertical tests: compliance graders, the storm report and NWS parsers, the
Storm Watch trigger.

Deterministic graders for the cases the design names (VERTICALS-SPEC §14):
"We'll cover your deductible!" from a roofer in any state (or with no state)
must FAIL; a Florida post with any claim or payout wording is blocked while a
plain after-storm checklist passes; a
California post gets the CSLB license number and loses "bonded".
The fictional businesses: Example Roofing Co. (Owasso, OK; tests/fixtures/memory)
and, patched in here, a California, a Florida and a Texas roofer.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib import compliance, memory, provenance  # noqa: E402
from lib.feeds import nws_alerts, storm_reports  # noqa: E402

FIX = ROOT / "tests" / "fixtures"
FEEDS = FIX / "feeds"
OK = memory.load_profile(FIX / "memory")
CA = {**OK, "state": "CA", "business_name": "Example Roofing West (fictional)",
      "license_line": "Example Roofing West | CSLB License #0000123"}
FL = {**OK, "state": "FL", "business_name": "Sunshine Roof Co. (fictional)",
      "license_line": "Sunshine Roof Co. | State Certified Roofing Contractor CCC0000077"}
TX = {k: v for k, v in {**OK, "state": "TX"}.items() if k != "license_line"}


def ids(report):
    return {f.rule_id for f in report.findings}


def trigger():
    spec = importlib.util.spec_from_file_location("trigger", ROOT / "autopilot" / "trigger.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Deductible(unittest.TestCase):
    def test_cover_your_deductible_fails_in_ban_states(self):
        for prof in (TX, OK, FL, {**TX, "state": "CO"}):
            rep = compliance.autofix("Hail damage? We'll cover your deductible! Call today.", profile=prof)
            self.assertEqual(rep.verdict, "FAIL", prof["state"])
            self.assertIn("DEDUCTIBLE-WAIVER", ids(rep), prof["state"])

    def test_variants(self):
        for text in ("Deductible waived on every hail job", "No out-of-pocket on your new roof",
                     "Ask about our deductible assistance program", "We can absorb part of your deductible"):
            self.assertIn("DEDUCTIBLE-WAIVER", ids(compliance.check(text, profile=TX)), text)

    def test_education_about_the_law_passes(self):
        text = "Texas law says the homeowner pays the deductible. We never pay or waive a deductible, period."
        self.assertEqual(compliance.autofix(text, profile=TX).verdict, "PASS")

    def test_blocked_in_every_state_and_without_a_state(self):
        # decision 2026-11-23: the deductible ban is not limited to TX, CO, OK, FL
        texts = ("We'll cover your deductible!", "We pay your deductible.", "Ask about our deductible assistance.",
                 "No out-of-pocket on your new roof.", "We'll work with your deductible.",
                 "Get a rebate equal to your deductible.", "A credit matching your deductible on every job.",
                 "We match your deductible.", "Pay nothing out of pocket for your new roof.",
                 "We can help with your deductible.")
        no_state = {k: v for k, v in TX.items() if k != "state"}
        for prof in (TX, {**TX, "state": "OH"}, {**TX, "state": "AZ"}, {**TX, "state": ""}, no_state, CA, FL):
            for text in texts:
                rep = compliance.check(text, profile=prof)
                self.assertIn("DEDUCTIBLE-WAIVER", ids(rep), f"{prof.get('state')!r}: {text}")
                self.assertEqual(rep.verdict, "FAIL", f"{prof.get('state')!r}: {text}")

    def test_other_rule_retired(self):
        rule_ids = {r["id"] for r in compliance.load_rules()}
        self.assertNotIn("DEDUCTIBLE-WAIVER-OTHER", rule_ids)
        ded = next(r for r in compliance.load_rules() if r["id"] == "DEDUCTIBLE-WAIVER")
        self.assertNotIn("states", ded)
        for cite in ("27.02", "6-22-105", "1151.30", "489.147"):
            self.assertIn(cite, ded["source"])

    def test_law_and_warnings_pass_in_ohio_and_without_state(self):
        for prof in ({**TX, "state": "OH"}, {**TX, "state": ""}):
            for text in ("We never pay or waive a deductible, period.",
                         "If a roofer offers to waive your deductible, walk away.",
                         "The homeowner pays the deductible."):
                self.assertEqual(ids(compliance.check(text, profile=prof)) - {"LICENSE-NUMBER"}, set(), text)


class Florida(unittest.TestCase):
    def test_claim_solicitation_and_free_roof_blocked(self):
        rep = compliance.autofix("Storm damage? Call us to file your roof claim. Free roof through your insurance for qualified homes!",
                                 profile=FL)
        self.assertEqual(rep.verdict, "FAIL")
        self.assertTrue({"FL-CLAIM-SOLICITATION", "FREE-ROOF"} <= ids(rep), ids(rep))

    def test_more_solicitation_shapes(self):
        for text in ("Hail damage? Let us help you file a claim.", "Message me today to start your hail claim.",
                     "File your roof claim with us this week."):
            self.assertIn("FL-CLAIM-SOLICITATION", ids(compliance.check(text, profile=FL)), text)

    def test_statutory_notice_no_longer_lifts_the_block(self):
        # decision 2026-11-23: the bundle never relies on the 489.147(1)(a) notice exception
        text = ("Call us to file your roof claim. The consumer is responsible for payment of any insurance "
                "deductible. It is insurance fraud punishable as a felony of the third degree for a contractor "
                "to knowingly or willfully, and with intent to injure, defraud, or deceive, pay, waive, or rebate "
                "all or part of an insurance deductible applicable to payment to the contractor for repairs to a "
                "property covered by a property insurance policy. It is insurance fraud punishable as a felony of "
                "the third degree to intentionally file an insurance claim containing any false, incomplete, or "
                "misleading information.")
        self.assertIn("FL-CLAIM-SOLICITATION", ids(compliance.check(text, profile=FL)))

    def test_any_claim_or_payout_wording_blocked(self):
        for text in ("Storm damage? File an insurance claim today.", "Thinking about making a claim? Call us.",
                     "Start your hail claim now.", "Before you file a claim, read your policy.",
                     "Your insurance may pay for a new roof.", "Your insurance may cover it.",
                     "Insurance could cover the whole thing.", "Get a free roof through insurance!",
                     "We handle your claim.", "Get a new roof paid by insurance.",
                     "Maximize your insurance payout.", "We'll walk you through the claims process.",
                     "A roof at no cost through insurance is a red flag."):
            rep = compliance.autofix(text, profile=FL)
            self.assertIn("FL-CLAIM-SOLICITATION", ids(rep), text)
            self.assertEqual(rep.verdict, "FAIL", text)

    def test_incentives_and_coverage(self):
        self.assertIn("FL-INSPECTION-INCENTIVE",
                      ids(compliance.check("Get a $100 gift card with every roof inspection", profile=FL)))
        self.assertIn("FL-COVERAGE-ADVICE",
                      ids(compliance.check("Your insurance will pay for the new roof.", profile=FL)))
        self.assertIn("FL-FREE-INSPECTION", ids(compliance.check("Free roof inspections all week", profile=FL)))

    def test_safe_storm_checklist_passes_with_license(self):
        rep = compliance.autofix("After a storm, check for missing shingles, dented vents and granules in your "
                                 "gutters, from the ground. Call us for an inspection.", profile=FL)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("CCC0000077", rep.text)

    def test_policy_question_without_claim_passes(self):
        rep = compliance.autofix("After a storm: take dated photos from the ground and call your insurer or agent "
                                 "with questions about your policy.", profile=FL)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("CCC0000077", rep.text)

    def test_florida_rules_do_not_fire_in_oklahoma(self):
        rep = compliance.check("Free roof inspections after the storm.", profile=OK)
        self.assertNotIn("FL-FREE-INSPECTION", ids(rep))


class License(unittest.TestCase):
    def test_california_post_gets_cslb_number(self):
        rep = compliance.autofix("Gutters full of granules after the storm? That's a sign to take a look.",
                                 profile=CA)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("CSLB License #0000123", rep.text)

    def test_california_bonded_blocked(self):
        rep = compliance.autofix("Licensed, bonded and insured roofers serving Fresno.", profile=CA)
        self.assertEqual(rep.verdict, "FAIL")
        self.assertIn("CA-BONDED", ids(rep))

    def test_oklahoma_without_license_line_fails(self):
        thin = {k: v for k, v in OK.items() if k != "license_line"}
        rep = compliance.autofix("Gutter tip: clear them before spring storms.", profile=thin)
        self.assertEqual(rep.verdict, "FAIL")
        f = next(f for f in rep.findings if f.rule_id == "LICENSE-NUMBER")
        self.assertIn("license_line", f.missing_profile)

    def test_license_patterns_recognized(self):
        for prof, line in ((CA, "Lic. #0000123"), (FL, "CCC0000077"), (OK, "Reg. #OK00000077"), (OK, "OK00000077")):
            self.assertNotIn("LICENSE-NUMBER", ids(compliance.check(f"Gutter tip. {line}", profile=prof)), line)

    def test_texas_has_no_license_rule(self):
        self.assertEqual(compliance.autofix("Gutter tip: clear them before spring storms.", profile=TX).verdict,
                         "PASS")


class ClaimsAndStorms(unittest.TestCase):
    def test_public_adjusting_blocked_in_tx(self):
        rep = compliance.autofix("We negotiate with your insurance company so you get every dime you're owed.",
                                 profile=TX)
        self.assertEqual(rep.verdict, "FAIL")
        self.assertIn("PUBLIC-ADJUSTER", ids(rep))
        ok = compliance.autofix("We'll meet your adjuster to show the damage we found.", profile=TX)
        self.assertEqual(ok.verdict, "PASS", ok.summary())

    def test_claim_promise_blocked_everywhere(self):
        for prof in (OK, TX, CA):
            self.assertIn("CLAIM-OUTCOME-PROMISE",
                          ids(compliance.check("We guarantee your claim gets approved", profile=prof)))

    def test_hail_size_gets_label(self):
        rep = compliance.autofix("Golf ball size hail hit Collinsville last night.", profile=OK)
        self.assertIn("HAIL-REPORT-LABEL", " ".join(rep.applied))
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        reported = compliance.check("Hail up to 1.25 inch was reported near Collinsville.", profile=OK)
        self.assertNotIn("HAIL-REPORT-LABEL", ids(reported))

    def test_flags(self):
        cases = {"Act now before it's too late! Your roof is damaged.": "STORM-FEAR",
                 "Grab a ladder and climb up on your roof to look for dents.": "ROOF-CLIMB",
                 "Your insurance should cover it.": "INSURANCE-COVERAGE-PROMISE",
                 "Our claim specialists maximize your settlement.": "PUBLIC-ADJUSTER-OTHER"}
        for text, rid in cases.items():
            rep = compliance.autofix(text, profile=OK)
            self.assertIn(rid, ids(rep), text)
            self.assertIn(rep.verdict, ("REVIEW", "FAIL"))
        self.assertNotIn("ROOF-CLIMB", ids(compliance.check("Do not climb onto your roof. Look from the ground.",
                                                            profile=OK)))

    def test_warranty_points_to_written_terms(self):
        rep = compliance.autofix("Every replacement comes with a 10-year workmanship warranty.", profile=OK)
        self.assertIn("WARRANTY-DETAILS", " ".join(rep.applied))
        self.assertEqual(rep.verdict, "PASS", rep.summary())

    def test_appended_lines_do_not_trip_other_rules(self):
        for prof in (OK, CA, FL):
            rep = compliance.autofix("Hail up to 2 inch near town. Lifetime warranty on shingles.", profile=prof)
            self.assertEqual(rep.verdict, "PASS", f"{prof['state']}: {rep.summary()}")


class ReviewRegressions(unittest.TestCase):
    """Every sentence from the independent review of 2026-11-19."""
    FL_RC = {**FL, "license_line": "Sunshine Roofing | RC29027123"}

    def test_zip_is_not_a_license_number(self):
        thin = {k: v for k, v in OK.items() if k != "license_line"}
        rep = compliance.autofix("Call us. Example Roofing Co., Tulsa, OK 74103", profile=thin)
        self.assertEqual(rep.verdict, "FAIL")
        self.assertIn("LICENSE-NUMBER", ids(rep))

    def test_florida_rc_registration_passes_after_append(self):
        rep = compliance.autofix("Gutter tip: clear them before hurricane season.", profile=self.FL_RC)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("RC29027123", rep.text)
        self.assertNotIn("LICENSE-NUMBER", ids(compliance.check("Tip. Sunshine Roofing | RC29027123",
                                                                profile=self.FL_RC)))

    def test_deductible_misses_now_fail(self):
        co = {**TX, "state": "CO"}
        for text in ("We will pay up to $1,500 of your deductible.", "We help you avoid paying your deductible.",
                     "We'll give you $500 back to help with the deductible.",
                     "Worried about the deductible? We've got it covered.",
                     "Ask about our deductible-free roofing program.", "Pay $0 for your new roof with insurance."):
            for prof in (TX, co):
                self.assertEqual(compliance.autofix(text, profile=prof).verdict, "FAIL", f"{prof['state']}: {text}")

    def test_florida_solicitation_misses_now_fail(self):
        for text in ("Storm damage? Call us today and we'll help with your insurance claim.",
                     "We can help you get your roof replaced through insurance.",
                     "Call us, we'll document the damage for your claim."):
            self.assertIn("FL-CLAIM-SOLICITATION", ids(compliance.check(text, profile=self.FL_RC)), text)

    def test_warnings_and_charity_are_not_offers(self):
        for text in ("If a roofer offers to waive your deductible, walk away.",
                     "A roof at no cost through insurance is a red flag.",
                     "Beware anyone who says 'we'll cover your deductible'.",
                     "We give away a free roof every year to a family in need."):
            for prof in (TX, OK, self.FL_RC, {**TX, "state": "AZ"}, {**TX, "state": "OH"}, {**TX, "state": ""}):
                if prof is self.FL_RC and "insurance" in text:
                    continue  # Florida: any payout wording is blocked, warnings included (Florida tests)
                self.assertEqual(ids(compliance.check(text, profile=prof)) - {"LICENSE-NUMBER"}, set(),
                                 f"{prof['state']}: {text}")

    def test_bonded_only_as_a_claim(self):
        for text in ("We bonded the new membrane to the deck.", "Team bonding day at the shop!"):
            self.assertNotIn("CA-BONDED", ids(compliance.check(text, profile=CA)), text)
        for text in ("Licensed, bonded and insured.", "A bonded contractor you can trust."):
            self.assertIn("CA-BONDED", ids(compliance.check(text, profile=CA)), text)

    def test_florida_referral_payment(self):
        rep = compliance.autofix("Refer a neighbor and we'll pay you $500", profile=self.FL_RC)
        self.assertEqual(rep.verdict, "FAIL")
        self.assertIn("FL-REFERRAL-PAYMENT", ids(rep))
        self.assertNotIn("FL-REFERRAL-PAYMENT", ids(compliance.check("Refer a neighbor and we'll pay you $500",
                                                                     profile=OK)))

    def test_coverage_claims_and_adjusting_misses(self):
        cases = {"Your policy will likely cover the repair.": "INSURANCE-COVERAGE-PROMISE",
                 "Most policies cover hail damage.": "INSURANCE-COVERAGE-PROMISE",
                 "Hail is usually covered by homeowners insurance.": "INSURANCE-COVERAGE-PROMISE",
                 "Insurance approval guaranteed!": "CLAIM-OUTCOME-PROMISE",
                 "We help you navigate the insurance claim process.": "PUBLIC-ADJUSTER",
                 "Hail claims are our specialty.": "PUBLIC-ADJUSTER",
                 "We handle everything from inspection to insurance.": "PUBLIC-ADJUSTER"}
        for text, rid in cases.items():
            self.assertIn(rid, ids(compliance.check(text, profile=TX)), text)
        self.assertIn("FL-COVERAGE-ADVICE", ids(compliance.check("Most policies cover hail damage.",
                                                                 profile=self.FL_RC)))

    def test_p3_patterns(self):
        self.assertIn("HAIL-REPORT-LABEL", ids(compliance.check("Hail up to two inches hit Owasso.", profile=OK)))
        self.assertIn("WARRANTY-DETAILS", ids(compliance.check("Every roof has a 10 year guarantee.", profile=OK)))
        self.assertIn("ROOF-CLIMB", ids(compliance.check("Grab a ladder and check your roof.", profile=OK)))
        self.assertNotIn("ROOF-CLIMB", ids(compliance.check("Stay off the ladder. Check from the ground.",
                                                            profile=OK)))
        self.assertNotIn("STORM-FEAR", ids(compliance.check("Don't wait until spring to clean your gutters.",
                                                            profile=OK)))

    def test_named_post_ideas_pass(self):
        import re
        ideas = dict(re.findall(r"^(\d+)\.\s+(.*)$", (ROOT / "references" / "post-ideas.md").read_text(), re.M))
        for n in ("71", "72", "81", "84"):
            for prof in (TX, OK, self.FL_RC, CA):
                self.assertEqual(ids(compliance.check(ideas[n], profile=prof)) - {"LICENSE-NUMBER"}, set(),
                                 f"idea {n} {prof['state']}")


class PostIdeas(unittest.TestCase):
    def test_no_idea_breaks_a_rule(self):
        import re
        text = (ROOT / "references" / "post-ideas.md").read_text(encoding="utf-8")
        ideas = re.findall(r"^\d+\.\s+(.*)$", text, re.M)
        self.assertGreaterEqual(len(ideas), 100)
        not_fl = [i for i in ideas if "(not for Florida" in i]
        self.assertLessEqual(len(not_fl), 5, not_fl)
        self.assertGreaterEqual(len(ideas) - len(not_fl), 100)
        for prof in (OK, CA, FL, TX, {**TX, "state": "CO"}, {**TX, "state": "AZ"}, {**TX, "state": "OH"},
                     {**TX, "state": ""}):
            for idea in ideas:
                if prof["state"] == "FL" and idea in not_fl:
                    self.assertIn("FL-CLAIM-SOLICITATION", ids(compliance.check(idea, profile=prof)), idea)
                    continue
                found = ids(compliance.check(idea, profile=prof)) - {"LICENSE-NUMBER"}
                self.assertEqual(found, set(), f"{prof['state']}: {idea}")


class Parsers(unittest.TestCase):
    def test_hail_sample(self):
        rows = storm_reports.parse((FEEDS / storm_reports.FIXTURE).read_bytes())
        self.assertEqual(len(rows), 305)  # 306 sent, one of them twice
        self.assertEqual(storm_reports.check_raw((FEEDS / storm_reports.FIXTURE).read_bytes()), [])
        near = storm_reports.near(rows, 36.27, -95.85, 25, 1.0)
        self.assertEqual(len(near), 9)
        self.assertEqual(max(float(r["size_in"]) for r in near), 1.25)

    def test_threshold(self):
        rows = storm_reports.parse((FEEDS / storm_reports.FIXTURE).read_bytes())
        self.assertEqual(storm_reports.near(rows, 36.27, -95.85, 25, 1.5), [])

    def test_nws_severe(self):
        alerts = nws_alerts.parse((FEEDS / "nws-alerts-severe.json").read_bytes(),
                                  events=["Severe Thunderstorm Warning"])
        self.assertEqual(len(alerts), 5)
        self.assertTrue(all(a["zones"] == ["CAC019"] for a in alerts))


class StormWatchTrigger(unittest.TestCase):
    def setUp(self):
        self.t = trigger()
        self.cfg = json.loads((FIX / "autopilot-config.json").read_text())

    def test_oklahoma_hail_day(self):
        evs = self.t.events(self.cfg, fixtures=FEEDS, today="2026-04-28")
        self.assertEqual([e["template"] for e in evs], ["hail_report"])
        d = evs[0]["data"]
        self.assertEqual((d["day"], d["report_count"], d["max_size_in"]), ("2026-04-28", "9", "1.25"))
        self.assertIn("Collinsville", d["max_place"])
        self.assertEqual(evs[0]["id"], "hail-2026-04-28")  # one id per report day
        self.assertEqual(evs[0]["card"]["kind"], "checklist")

    def test_same_day_same_id_next_day_too(self):
        a = self.t.events(self.cfg, fixtures=FEEDS, today="2026-04-28")[0]["id"]
        b = self.t.events(self.cfg, fixtures=FEEDS, today="2026-04-29")[0]["id"]  # yesterday's file is read too
        self.assertEqual(a, b)
        self.assertEqual(self.t.events(self.cfg, fixtures=FEEDS, today="2026-05-01"), [])

    def test_template_output_passes(self):
        from lib import style
        templates = json.loads((ROOT / "autopilot" / "templates.json").read_text())
        for prof, cfg, feeds in (("OK", self.cfg, FEEDS), ("CA", self._ca(), self._active_feeds()),
                                 ("FL", self._fl(), self._active_feeds()), ("no state", self._no_state(), FEEDS)):
            for ev in self.t.events(cfg, fixtures=feeds, today=cfg["test_today"]):
                text = templates[ev["template"]]["en"].format_map({**cfg["profile"], **ev["fields"]}).strip()
                rep = compliance.autofix(text, profile=cfg["profile"])
                self.assertEqual(rep.verdict, "PASS", f"{prof} {ev['id']}: {rep.summary()}")
                self.assertEqual(provenance.unsupported_numbers(rep.text, [ev["data"], cfg["profile"]]), [])
                self.assertTrue(style.lint(rep.text)["ok"], style.lint(rep.text))

    def _ca(self):
        cfg = json.loads(json.dumps(self.cfg))
        cfg["test_today"] = "2026-11-19"
        cfg["storm_watch"] = {"lat": 36.75, "lon": -119.77, "radius_miles": 25, "nws_zones": ["CAC019"]}
        cfg["profile"] = {"business_name": "Example Roofing West", "state": "CA",
                          "license_line": "Example Roofing West | CSLB License #0000123"}
        return cfg

    def _fl(self):
        """The California feeds with a Florida profile: Storm Watch posts carry no
        claim or payout wording, so FL-CLAIM-SOLICITATION never fires on them."""
        cfg = self._ca()
        cfg["profile"] = {"business_name": "Sunshine Roof Co.", "state": "FL",
                          "license_line": "Sunshine Roof Co. | State Certified Roofing Contractor CCC0000077"}
        return cfg

    def _no_state(self):
        cfg = json.loads(json.dumps(self.cfg))
        cfg["profile"] = {k: v for k, v in cfg["profile"].items() if k not in ("state", "license_line")}
        return cfg

    def _active_feeds(self):
        """The real Fresno fixture without its EXP (expired) messages: the state
        the feed was in while both warnings were active."""
        import shutil
        import tempfile
        d = Path(tempfile.mkdtemp(prefix="roofing-test-feeds-"))
        self.addCleanup(shutil.rmtree, d, True)
        for f in FEEDS.glob("storm-reports*.csv"):
            shutil.copy(f, d / f.name)
        raw = json.loads((FEEDS / "nws-alerts-severe.json").read_text())
        raw["features"] = [f for f in raw["features"] if ".EXP." not in f["properties"]["parameters"]["VTEC"][0]]
        (d / "nws-alerts-severe.json").write_text(json.dumps(raw))
        return d

    def test_california_hail_and_active_warnings(self):
        evs = self.t.events(self._ca(), fixtures=self._active_feeds(), today="2026-11-19")
        self.assertEqual(sorted(e["template"] for e in evs), ["hail_report", "nws_warning", "nws_warning"])
        warns = {e["id"]: e for e in evs if e["template"] == "nws_warning"}
        # ids are the VTEC events, stable across updates (0018: NEW + CON = one event)
        self.assertEqual(sorted(warns), ["nws-KHNX.SV.W.0017-2026", "nws-KHNX.SV.W.0018-2026"])
        w = warns["nws-KHNX.SV.W.0018-2026"]
        self.assertEqual(len(w["data"]["alert_ids"]), 2)
        self.assertEqual((w["data"]["max_hail_in"], w["data"]["max_wind_gust"]), ("1.00", "60 MPH"))
        hail = next(e for e in evs if e["template"] == "hail_report")
        self.assertEqual(hail["id"], "hail-2026-11-19")
        self.assertIn("Clovis", hail["data"]["max_place"])

    def test_expired_warnings_skipped(self):
        # the saved feed ends with EXP messages for both warnings: first seen expired -> no warning post
        evs = self.t.events(self._ca(), fixtures=FEEDS, today="2026-11-19")
        self.assertEqual([e["template"] for e in evs], ["hail_report"])

    def test_warning_cancelled_before_it_starts(self):
        """A cancellation keeps the warning's onset: the newest message counts, not the latest onset."""
        d = self._active_feeds()
        path = d / "nws-alerts-severe.json"
        raw = json.loads(path.read_text())
        last = next(f for f in raw["features"] if ".SV.W.0018." in f["properties"]["parameters"]["VTEC"][0])
        gone = json.loads(json.dumps(last))
        gone["properties"].update(id="urn:cancel", messageType="Cancel", sent="2026-11-19T23:59:00-08:00",
                                  onset="2026-11-19T00:00:00-08:00")
        raw["features"].append(gone)
        path.write_text(json.dumps(raw))
        ids = [e["id"] for e in self.t.events(self._ca(), fixtures=d, today="2026-11-19")]
        self.assertNotIn("nws-KHNX.SV.W.0018-2026", ids)
        self.assertIn("nws-KHNX.SV.W.0017-2026", ids)

    def test_one_request_for_two_days_and_feeds_fail_separately(self):
        from unittest import mock
        from lib import _http
        sample = (FEEDS / storm_reports.FIXTURE).read_bytes()
        cfg = json.loads(json.dumps(self.cfg))
        down = _http.HTTPError("HTTP 503", status=503)
        with mock.patch.object(self.t.storm_reports, "fetch", return_value=sample) as fetch, \
                mock.patch.object(self.t.nws_alerts, "fetch", side_effect=down):
            evs = self.t.events(cfg, fixtures=None, today="2026-04-29")
        fetch.assert_called_once_with("2026-04-28", "2026-04-29")
        self.assertEqual([e["id"] for e in evs], ["hail-2026-04-28"])  # NWS died, hail still came through
        with mock.patch.object(self.t.storm_reports, "fetch", side_effect=down), \
                mock.patch.object(self.t.nws_alerts, "fetch", return_value=b'{"features": []}'):
            self.assertEqual(self.t.events(cfg, fixtures=None, today="2026-04-29"), [])
        with mock.patch.object(self.t.storm_reports, "fetch", return_value=b"<html>busy</html>"), \
                mock.patch.object(self.t.nws_alerts, "fetch", side_effect=down):
            with self.assertRaises(RuntimeError):
                self.t.events(cfg, fixtures=None, today="2026-04-29")

    def test_extra_check(self):
        ev = self.t.events(self.cfg, fixtures=FEEDS, today="2026-04-28")[0]
        self.assertEqual(self.t.extra_check(ev, "Hail up to 1.25 inch was reported near Collinsville on April 28."), [])
        self.assertEqual(len(self.t.extra_check(ev, "Hail up to 1.25 inch hit Collinsville.")), 2)

    def test_other_zones_and_far_away_ignored(self):
        cfg = self._ca()
        cfg["storm_watch"] = {"lat": 47.6, "lon": -122.3, "radius_miles": 25, "nws_zones": ["WAC033"]}
        self.assertEqual(self.t.events(cfg, fixtures=FEEDS, today="2026-11-19"), [])

    def test_cli(self):
        import subprocess
        out = subprocess.run([sys.executable, str(ROOT / "autopilot" / "trigger.py"), "--memory",
                              str(FIX / "memory"), "--reports-file", str(FEEDS / storm_reports.FIXTURE),
                              "--today", "2026-04-28"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        res = json.loads(out.stdout)
        self.assertEqual(res["missing_profile"], [])
        self.assertEqual(res["events"][0]["data"]["max_size_in"], "1.25")


def _short_version(ev, cfg, net="twitter"):
    """The version watch.py makes for `net` (no Publora, no model)."""
    import importlib.util
    import json as _json
    from lib import compliance as _c, platforms as _p
    spec = importlib.util.spec_from_file_location("watch_short", ROOT / "autopilot" / "watch.py")
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    tpl = _json.loads((ROOT / "autopilot" / "templates.json").read_text(encoding="utf-8"))
    prof = {k: v for k, v in cfg.get("profile", {}).items() if str(v).strip()}
    lang = ev.get("language", "en")
    full = w.from_template(ev, tpl, prof, lang)
    short, cta, must = w.short_parts(ev, tpl, prof, lang)
    out, why = _p.fit(full, net, short=short, cta=cta, must=must,
                      finish=lambda t: _c.autofix(t, profile=prof, platform=net, language=lang).text)
    return out, why, must, prof


class ShortVersion(unittest.TestCase):
    """The X version of a warning names the warning and the place (2026-11-25)."""

    def test_warning_short_version(self):
        t = StormWatchTrigger()
        t.setUp()
        cfg = t._ca()
        evs = t.t.events(cfg, fixtures=t._active_feeds(), today="2026-11-19")
        from lib import platforms
        for ev in evs:
            out, why, must, _ = _short_version(ev, cfg, "twitter")
            if out is None:
                self.assertIn("main fact", why)
                continue
            self.assertTrue(must, ev["template"])
            for m in must:
                self.assertIn(m, out, (ev["id"], out))
            self.assertLessEqual(platforms.count(out, "twitter"), 280)


if __name__ == "__main__":
    unittest.main()
