# Compliance for roofing contractor posts

What the writer and Storm Watch check on every post, with the source, an
example and the fix. Machine half: `compliance-rules.json` (same ids), run by
`scripts/check_post.py` and the autopilot. Rules every vertical shares (FTC
reviews and endorsements, music, placeholders): `compliance-common.md`.

Verified 2026-11-19 against the sources named (scope of DEDUCTIBLE-WAIVER and
FL-CLAIM-SOLICITATION widened 2026-11-23 by bundle decision, 489.147 text
re-read that day) (statute text read on the
state legislature site or a mirror of it, agency pages read directly);
reviewed quarterly. **Not legal advice.** State rules change, cities add
their own, and this bundle checks words, not your business. When a rule
below says "not verified", the bundle has not read a primary source for it.

Contents
- How to read a finding
- State rules at a glance
- License or registration number in ads
- California: no mention of the bond
- Deductible waivers and "free roof"
- Florida 489.147: claim solicitation, incentives, coverage advice
- Public adjusting and claim promises
- Storm posts: hail reports, fear, safety
- Warranties
- Testimonials and reviews
- Images
- What the check does not cover

## How to read a finding

| Level | Meaning | What the writer does |
|---|---|---|
| block | the post cannot go out as written | rewrites the passage, says what changed |
| fix | a required element is missing | adds it from the profile (license line) or a fixed line (hail label, warranty pointer); if the profile lacks the value, asks, never invents |
| flag | a person must decide | keeps it, shows it, the owner decides |

State rules run only when `state` in `profile.md` is one of the rule's
states. Without a state, only the rules for every state run (DEDUCTIBLE-WAIVER
among them), and the writer asks for the state first.

## State rules at a glance

| State | What changes | Rule ids |
|---|---|---|
| CA | CSLB license number in every ad; no mention of the bond | LICENSE-NUMBER, CA-BONDED |
| FL | license number in every ad; no deductible offer; no claim or insurance-payout wording at all; no gift or discount for an inspection or a claim; no referral reward; no coverage advice; no public adjusting | LICENSE-NUMBER, DEDUCTIBLE-WAIVER, FL-CLAIM-SOLICITATION, FL-INSPECTION-INCENTIVE, FL-REFERRAL-PAYMENT, FL-FREE-INSPECTION, FL-COVERAGE-ADVICE, PUBLIC-ADJUSTER |
| OK | roofing registration number (with "OK" before it) in every ad; no deductible offer | LICENSE-NUMBER, DEDUCTIBLE-WAIVER |
| TX | no deductible offer; no public adjusting or advertising to adjust claims | DEDUCTIBLE-WAIVER, PUBLIC-ADJUSTER |
| CO | no deductible offer; no claiming to be or acting as a public adjuster | DEDUCTIBLE-WAIVER, PUBLIC-ADJUSTER |
| All others | public adjusting and coverage promises as flags (PUBLIC-ADJUSTER-OTHER, INSURANCE-COVERAGE-PROMISE); the license line added when the profile has one | not verified state by state |
| Every state, and no state | DEDUCTIBLE-WAIVER (block), FREE-ROOF, CLAIM-OUTCOME-PROMISE, HAIL-REPORT-LABEL, STORM-FEAR, ROOF-CLIMB, WARRANTY-DETAILS | bundle rules with federal sources |

## License or registration number in ads

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| LICENSE-NUMBER | fix | In CA, FL and OK every ad, social posts included, carries the contractor's license or registration number | "Fresh shingles on a Clovis home this week." (CA, no number) | the owner's `license_line` appended: "Example Roofing Co. \| CSLB License #<number>" |

Sources, read 2026-11-19:
- **California**, Bus. & Prof. Code 7030.5: every licensee "shall include
  his license number in ... all forms of advertising". The CSLB's
  "Advertising Guidelines for Contractors" (PDF, HTTP 200) counts "any
  website or post that solicits business on the Internet" as advertising;
  first-offense civil penalty $100 to $1,000.
- **Florida**, Stat. 489.119(5)(b): the registration or certification number
  "shall appear in each offer of services, business proposal, bid, contract,
  or advertisement, regardless of medium"; Fla. Admin. Code 61G4-12.011 (the
  definitions rule) applies it to "any electronic media including Internet
  sites".
- **Oklahoma**, Okla. Admin. Code 158:85-5-4(b) (Construction Industries
  Board, Roofing Contractor Registration Act, 59 O.S. 1151 et seq.): "The
  roofing contractor state registration number, along with any commercial
  endorsement, must be displayed on all advertising"; 158:85-5-4(a) puts
  "OK" before the number. "Advertise" (158:85-1-2) includes "electronic
  solicitations".

Other states: many license contractors, and some may require the number in
ads; **not verified** state by state by this bundle. For Texas and Colorado
the bundle found no statewide roofing license number rule (not verified;
cities may register roofers). Outside CA, FL and OK the writer still ends a
post with `license_line` when the profile has one.

The check counts a number as present when a label ("License #", "Lic.",
"CSLB", "Registration #", "Reg.", "Certificate") is followed by at least five
digits, or a license prefix sits directly on the digits: OK00000077,
CCC1330000, CRC..., CGC..., CBC..., RC29027123 (Florida registered roofing
contractors use RC). "Tulsa, OK 74103" is a ZIP code, not a license, and does
not count.

## California: no mention of the bond

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| CA-BONDED | block | No reference to the contractor's bond in advertising | "Licensed, bonded and insured", "a bonded contractor" | "Licensed and insured, CSLB License #..." |

The rule looks for the bond as a claim about the business ("bonded and
insured", "bonded contractor", "we are bonded"), not the word itself: "we
bonded the membrane to the deck" and "team bonding day" pass.

Bus. & Prof. Code 7071.13: "Any reference by a contractor in his
advertising ... to any bond required to be filed pursuant to this chapter is
a ground for the suspension of the license". The CSLB guideline says the same
in plain words ("Don't advertise about bonding").

## Deductible waivers and "free roof"

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| DEDUCTIBLE-WAIVER | block | Every state, also with no state in the profile: no ad or promise to pay, waive, absorb, credit, match or rebate the insurance deductible | "Hail damage? We'll cover your deductible!", "We'll work with your deductible", "Ask about deductible assistance", "No out-of-pocket on your new roof", "A rebate equal to your deductible" | drop the offer; if the topic matters, "The homeowner pays the deductible. We follow the law." |
| FREE-ROOF | block | Every state: no "free roof", "new roof at no cost", "roof for nothing" | "Get a free roof through your insurance!" | describe the work and the inspection, never a price of zero |

Scope: until 2026-11-23 the block ran in TX, CO, OK and FL only, with the
same patterns as a flag (DEDUCTIBLE-WAIVER-OTHER) elsewhere. By bundle
decision of 2026-11-23 the block runs in every state and when the profile has
no state; DEDUCTIBLE-WAIVER-OTHER is retired. In the four states below the
finding cites the statute; elsewhere the reason is insurance fraud risk (a
contractor who waives or rebates the deductible and bills the insurer the
full price misstates the loss), and the specific statute varies by state and
is **not verified** by this bundle. No statute is cited for a state the bundle
has not read.

Sources, read 2026-11-19:
- **Texas**, Bus. & Com. Code 27.02(c): a seller commits an offense if it
  "advertises or promises" goods or services paid from a property insurance
  claim where it will "pay, waive, absorb, or otherwise decline to charge or
  collect" the deductible, rebate it, or otherwise help the insured avoid it;
  Class B misdemeanor. Ins. Code ch. 707 requires the policyholder to pay
  the deductible (707.002) and lets the insurer ask for proof (707.004).
  Note: 707.003, sometimes cited for this ban, is the consumer education
  section; the advertising offense is in B&C Code 27.02. TDI summary:
  "Roofing and insurance: Know the law" (tdi.texas.gov, last updated
  2025-03-24): "It's also illegal in Texas for a contractor to offer to
  waive, rebate, or absorb a property policyholder's deductible."
- **Colorado**, C.R.S. 6-22-105(1): a roofing contractor paid from a
  property insurance policy "shall not advertise or promise to pay, waive,
  or rebate all or part of any insurance deductible".
- **Oklahoma**, 59 O.S. 1151.30(A) (created by HB 1940, 2022, effective
  2022-11-01; amended by HB 1257, 2025, effective 2025-11-01, which moved the
  text to subsection A unchanged and added a complaint procedure in B-D;
  enrolled bills read on oklegislature.gov 2026-11-24): a residential or
  commercial roofing contractor "shall not, as an inducement ... advertise
  or promise to pay, directly or indirectly, all or part of any applicable
  insurance deductible or offer to compensate an insured for providing any
  service". Any person may file a verified complaint with the registrar; it
  goes to the Insurance Department, the Attorney General and the district
  attorney (1151.30(B)-(C)). That HB 1257 became law without the Governor's
  signature (May 2025, Laws 2025, c. 367) is from bill trackers, not the
  official session-law list.
- **Florida**, Stat. 489.147(2)(b): no "waiver of any insurance deductible,
  or any other thing of value" in exchange for an inspection or a claim; and
  the notice that 489.147(1)(a)2 requires calls paying, waiving or rebating
  a deductible insurance fraud; the offense itself is Fla. Stat.
  817.234(7)(a), a third-degree felony.

Caught as offers: "We will pay up to $1,500 of your deductible", "We help you
avoid paying your deductible", "We'll give you $500 back to help with the
deductible", "deductible? We've got it covered", "deductible-free roofing
program", "Pay $0 for your new roof with insurance", "We'll work with your
deductible", "We match your deductible", "a credit matching your
deductible", "Pay nothing out of pocket". The bundle is English only, so no
Spanish patterns.

Not offers, and not flagged: a sentence that states the law ("We never pay or
waive a deductible") or warns ("If a roofer offers to waive your deductible,
walk away", "Beware anyone who says 'we'll cover your deductible'", "A roof
at no cost through insurance is a red flag"). The rule looks for the warning
words (beware, red flag, walk away, illegal, scam, offers to, watch out,
fraud...) in the same sentence only. "Free roof" is blocked in every state
when it comes with insurance, claim or deductible wording: through insurance
it implies a waived deductible or an inflated claim (illegal in the four
states, deceptive elsewhere, FTC Act §5). In Florida such a warning is still
blocked by FL-CLAIM-SOLICITATION, which allows no payout wording at all. A free roof donated to a family in
need, with no insurance angle, passes.

## Florida 489.147: claim solicitation, incentives, coverage advice

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| FL-CLAIM-SOLICITATION | block | No post that points people to an insurance claim or an insurance payout: filing, making or starting a claim, "your insurance may pay", "paid by insurance", "free roof through insurance", "we handle your claim", "insurance payout"; warnings included | "Storm damage? Call us to file your roof claim.", "Before you file a claim, read your policy.", "Your insurance may cover it.", "Get a new roof paid by insurance.", "Maximize your insurance payout.", "A roof at no cost through insurance is a red flag." | "After a storm, check for missing shingles, dented vents and granules in your gutters, from the ground. Call us for an inspection." |
| FL-INSPECTION-INCENTIVE | block | No rebate, gift, gift card, cash, coupon or anything of value for an inspection or a claim | "$100 gift card with every roof inspection" | drop the gift |
| FL-FREE-INSPECTION | flag | "Free inspection" offers | "Free roof inspections all week" | owner decides; never tie it to a claim or a gift |
| FL-COVERAGE-ADVICE | block | No advice on what a policy covers | "Your insurance will pay for the new roof.", "Most policies cover hail damage." | "Coverage depends on your policy; your agent can tell you." |
| FL-REFERRAL-PAYMENT | block | No payment, gift or reward for a referral | "Refer a neighbor and we'll pay you $500" | "Thank you to everyone who sends neighbors our way" (no reward) |

Fla. Stat. 489.147 (flsenate.gov, read 2026-11-19 and again 2026-11-23;
history s. 1, ch. 2021-77; s. 5, ch. 2022-268; s. 2, ch. 2024-139; s. 9,
ch. 2025-40):
- (1)(a) "Prohibited advertisement" means "any written or electronic
  communication by a contractor which encourages, instructs, or induces a
  consumer to contact a contractor or public adjuster for the purpose of
  making an insurance claim for roof damage", unless it states, in at least
  12-point type and at least half the size of the largest font, that the
  consumer pays the deductible, that paying, waiving or rebating it is a
  third-degree felony, and that a false claim is a third-degree felony.
- (2)(a) a contractor may not solicit a residential property owner by means
  of a prohibited advertisement; (1)(c) defines "soliciting" as contact in
  person, by real-time electronic means directed to a specific person, or by
  delivery to a specific person. Whether a public feed post is "soliciting"
  is not settled by the text; this bundle treats every claim-urging post as
  out of bounds for a Florida roofer, the conservative reading.
- (2)(b) no rebate, gift, gift card, cash, coupon, deductible waiver or
  "any other thing of value" for allowing an inspection or making a claim.
  Whether a plain free inspection is such a thing is **not verified**, so
  FL-FREE-INSPECTION is a flag, not a block.
- (2)(c) no "compensation, inducement, or reward, for the referral of any
  services for which property insurance proceeds are payable". On a
  roofer's page any job may be paid from a claim, so FL-REFERRAL-PAYMENT
  blocks every referral reward in Florida.
- (2)(d) no interpreting policy provisions or advising on coverage, and no
  adjusting a claim, without a public adjuster license.
- (3) up to $10,000 per violation.

History: the 2021 version of the advertising ban was preliminarily enjoined
on First Amendment grounds in Gale Force Roofing & Restoration, LLC v.
Brown (N.D. Fla., No. 4:21-cv-246, July 2021); the Legislature rewrote the
definition in 2022 (the statutory-notice exception above), and the case was
then dismissed as moot, per press reports (Capitolist, Law.com; the
dismissal order itself was not read). The current text is in force.

Bundle decision 2026-11-23: in Florida any post that mentions filing,
making or starting an insurance claim, or what insurance may pay, is blocked.
The statute's three statements would take a claim-urging post out of the
"prohibited advertisement" definition, but the bundle no longer relies on
that exception (until 2026-11-23 the rule recognized their wording and
stepped aside) and never adds them by itself. Warnings ("a free roof through
insurance is a red flag") are blocked in Florida too: the rule cannot tell a
warning from a pitch reliably, and the safe Florida storm post needs neither.
What passes: what to check after a storm, from the ground (missing shingles,
dented vents, granules in gutters, water stains, dated photos), storm-chaser
signs without claim words, and "call us for an inspection" or "call your
insurer or agent with questions about your policy". Post idea 69 is marked
"not for Florida" for this reason; the Storm Watch templates pass in Florida
(tests).

## Public adjusting and claim promises

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| PUBLIC-ADJUSTER | block | TX, CO, FL: no offer to handle, negotiate, file, navigate or adjust the claim, no "every dime you're owed", no "claim specialists", "hail claims are our specialty", "we handle everything from inspection to insurance" | "We negotiate with your insurance so you get every dime you're owed." | "We'll show your adjuster what we found on the roof." (meeting the adjuster about the scope of repairs) |
| PUBLIC-ADJUSTER-OTHER | flag | Same patterns elsewhere | "Our claim specialists maximize your settlement" (OK) | check your state's public adjuster law |
| INSURANCE-COVERAGE-PROMISE | flag | Outside FL: promising what the insurance will pay | "Your insurance should cover it.", "Your policy will likely cover...", "Most policies cover hail damage", "usually covered by homeowners insurance" | "Coverage depends on your policy." |
| CLAIM-OUTCOME-PROMISE | block | Every state: no promise that a claim is approved or paid | "We guarantee your claim gets approved.", "Insurance approval guaranteed!" | drop it; only the insurer decides |

Sources, read 2026-11-19:
- **Texas** Ins. Code 4102.163(a): "A contractor may not act as a public
  adjuster or advertise to adjust claims for any property for which the
  contractor is providing or may provide contracting services", license or
  power of attorney notwithstanding. TDI's page lists improper ad language:
  "Offering to negotiate claim settlements or file a claim for the
  policyholder", "Promising to recover 'every dime you are owed'",
  "Advertising to help homeowners avoid 'incorrect settlement pricing'", and
  claiming to represent the policyholder on coverage.
- **Colorado** C.R.S. 6-22-105(3): a roofing contractor "shall not claim to
  be or act as a public insurance adjuster"; it may discuss the scope of
  repairs with the insurer on behalf of an owner it has a contract with.
- **Florida** 489.147(2)(d) (above).
- Everywhere: promising an insurer's decision misrepresents the service
  (FTC Act §5, state deceptive practices acts).

## Storm posts: hail reports, fear, safety

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| HAIL-REPORT-LABEL | fix | A hail size (in digits or words) says it was reported, or the post carries the label | "Golf ball size hail hit Collinsville last night.", "Hail up to two inches hit Owasso." | append: "Hail sizes are preliminary reports to the National Weather Service, not a damage assessment of any home." |
| STORM-FEAR | flag | No fear or fake urgency | "Act now before it's too late! Your roof is damaged." | what was reported, what to check, an invitation to ask ("Don't wait until spring to clean your gutters" is seasonal advice and passes) |
| ROOF-CLIMB | flag | Never advise a homeowner to get on the roof or a ladder | "Grab a ladder and check your roof" | "Check from the ground; stay off the ladder." |

Local storm reports are preliminary: the National Weather Service sends them
as they come in (see `sources.md`); a size reported at a crossroads says nothing about
a particular roof. The label also covers a warning's listed hail size when
the post says the warning listed it. Storm-chaser tactics (scare, rush, sign
today) are what homeowners and state agencies warn about; a local roofer's
post should read as the opposite. STORM-FEAR and ROOF-CLIMB are bundle rules
(FTC Act §5 for deceptive urgency; safety), flags so the owner decides.

## Warranties

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| WARRANTY-DETAILS | fix | A post that mentions a warranty or guarantee points to the written terms | "Lifetime warranty on every roof!", "a 10 year guarantee" | append: "Ask us for the written warranty to see the complete terms." |

FTC Guides for the Advertising of Warranties and Guarantees, 16 CFR 239.2
(an ad that mentions a warranty should disclose that the written warranty is
available to see before the sale) and 239.5 (advertise a warranty only if you
perform it). "Lifetime" needs to say whose lifetime and what it covers;
manufacturer warranties belong to the manufacturer.

## Testimonials and reviews

Common rules apply (FTC Consumer Reviews and Testimonials Rule, 16 CFR 465;
Endorsement Guides, 16 CFR 255): no reward for a review, no invented or
ghost-written reviews, quote real reviews verbatim with their source. For a
roofer also: a homeowner's name, face, house or street needs a `consent.md`
entry, and no house number or street sign is readable in a photo.

## Images

- Storm posts: the checklist card ("What to check after hail, from the
  ground") with the source line; no photo of someone else's damaged roof.
- Job photos: your own, with a `consent.md` entry; no house number, street
  sign, license plate or face without consent.
- No AI image of hail, a damaged roof, a finished job, a crew or a "happy
  homeowner"; an AI image may only be an abstract seasonal illustration, and
  is labeled AI-generated where the network asks for it.
- The license line goes in the post text, not only in the image.

## What the check does not cover

- City and county contractor registration rules, and state license rules
  beyond CA, FL and OK.
- Price gouging laws after a declared emergency (for example California
  Penal Code 396, Oklahoma's Emergency Price Stabilization Act): **not
  verified** here; the skills never put prices in storm posts.
- Door-to-door and telephone solicitation rules, cancellation rights in
  contracts (for example FL 489.147(5)-(6), CO 6-22-104), and the Texas
  deductible notice for contracts of $1,000 or more (B&C Code 27.02(b)):
  these govern contracts, not posts.
- Manufacturer certification and co-op advertising rules (your
  manufacturer's own terms).
- Whether a particular post is "soliciting" under FL 489.147(1)(c): the
  bundle takes the conservative reading.
