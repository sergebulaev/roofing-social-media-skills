# Roofing Social Media Skills for Claude and Codex

<p align="center">
  <img src="https://img.shields.io/github/v/release/sergebulaev/roofing-social-media-skills?color=B45309&label=release" alt="Latest release">
  <img src="https://img.shields.io/badge/Claude_Code-Compatible-D97757?logo=anthropic&logoColor=white" alt="Claude Code Compatible">
  <img src="https://img.shields.io/badge/Codex-Compatible-111827" alt="Codex Compatible">
  <img src="https://img.shields.io/badge/Claude-Skills-8A63D2" alt="Claude Skills">
  <img src="https://img.shields.io/badge/License-MIT-22C55E.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/PRs-welcome-F59E0B.svg" alt="PRs Welcome">
</p>

**Claude skills for roofing social media.** Three skills for roofing
contractors: a **monthly content calendar**, a **post writer that checks
the rules roofers get fined for** (your **license number** in ads in CA, FL
and OK, no **deductible waiver** or "free roof" offers, no **insurance claim
solicitation** under Florida 489.147, no public adjusting) and **Storm
Watch**: it watches NOAA Storm Prediction Center hail reports and National
Weather Service warnings for your service area and, within the hour, drafts
a safety post with the reported hail sizes, how to check a roof from the
ground, how to spot storm chasers, and a hail checklist card. Posts land as
drafts in [Publora](https://publora.com/?utm_source=roofing-social-media-skills&utm_medium=skill&utm_content=readme)
for Facebook, Instagram, LinkedIn, Threads, X and more. Roofing
social media post ideas included: 100+ of them.


## What you can do

- "Did hail hit my service area? Write the storm post" -> the hail reports
  within your radius from NOAA (sizes as reported, labeled preliminary), how
  to check from the ground, storm-chaser warning signs, your license line, a
  checklist card, drafts in Publora.
- "Check this post: Storm damage? We'll cover your deductible!" -> FAIL in
  every state: a deductible waiver offer is illegal by statute in TX, CO, OK
  and FL and can be insurance fraud anywhere; the fix rewrites it; your
  license line added.
- "Plan May" -> hail season posts, two Storm Watch slots, gutter and attic
  education, a crew spotlight, a hiring post.
- "Turn my notes on metal vs shingle roofs into an Instagram carousel" ->
  slides, caption, check, draft.


## The 3 skills

| Skill | What it does | Say |
|---|---|---|
| `roofing-content-planner` | First run: a short interview about your roofing business (saved as memory). Then a month plan: dated hooks, data posts, evergreen ideas, network and format per post | "Plan my posts for next month" |
| `roofing-post-writer` | A post per network in your voice, the license and storm-claim check with every fix shown, a data card or your photo, a draft in Publora | "Write a post about how to spot hail damage from the ground" |
| `roofing-storm-watch` | **Storm Watch.** Watches NOAA Storm Prediction Center hail reports and National Weather Service warnings for your service area. When hail of your size or a severe warning hits, it drafts a post within the hour: the areas and hail sizes as reported, how to check a roof safely from the ground, how to spot storm chasers, your license number, and a hail checklist card. | "Did hail hit my service area? Write the storm post" |

## Start in Claude Desktop (no coding)

1. Make a folder for your roofing business's social media, for example `Social`.
2. In Claude Desktop open **Customize**, **Plugins**, **Add**, **Add
   marketplace**, **Add from a repository**, paste
   `sergebulaev/roofing-social-media-skills` and install the plugin.
3. Optional: connect the **Publora** connector (drafts and scheduling) and
   the **Pixfaro** connector (data cards) under Customize, Connectors.
4. Start a session in your `Social` folder and say: **"Plan my posts for next month"**.

## Other ways to install

**Claude Code**

```
/plugin marketplace add sergebulaev/roofing-social-media-skills
/plugin install roofing-social-media-skills@roofing-social-media-skills
```

**Codex CLI**

```bash
codex plugin marketplace add sergebulaev/roofing-social-media-skills
codex plugin add roofing-social-media-skills@roofing-social-media-skills
```

**claude.ai (web)**: Customize, Plugins, Add marketplace,
`sergebulaev/roofing-social-media-skills`.

**Any agent that reads SKILL.md (OpenClaw and others)**

```bash
npx skills add sergebulaev/roofing-social-media-skills
```

## What it needs

| You have | What works |
|---|---|
| Nothing but Claude or Codex | memory, monthly plans, posts with the compliance check, the signature skill with data you paste; you copy the final text |
| A Publora account ([free Starter plan](https://publora.com/pricing?utm_source=roofing-social-media-skills&utm_medium=skill&utm_content=readme): 3 accounts, 15 posts a month; Pro for more) | drafts land in Publora with the picture attached; scheduling after your yes; the autopilot |
| Optional: a Pixfaro key or connector ($1 free credit) | data cards for posts (about $0.02 each) |
| Optional: an Anthropic API key | the autopilot writes with Claude instead of templates |

Publora plans on [publora.com/pricing](https://publora.com/pricing?utm_source=roofing-social-media-skills&utm_medium=skill&utm_content=readme) (read
2026-11-19): Starter free forever (3 social accounts, 15 posts a month, 3
scheduled at a time up to 7 days ahead, all networks except X); Pro from $5.99
per account a month.

## Rules it checks

- Contractor license or registration number in ads: California (B&P 7030.5), Florida (489.119(5)(b)), Oklahoma (OAC 158:85-5-4).
- No deductible waiver, rebate or "free roof", in every state: Texas (B&C Code 27.02), Colorado (C.R.S. 6-22-105), Oklahoma (59 O.S. 1151.30), Florida (489.147); elsewhere insurance fraud risk (the statute varies by state).
- Florida 489.147: no roof insurance claim solicitation or payout talk of any kind, no gifts for inspections or claims, no coverage advice.
- No acting or advertising as a public adjuster: Texas (Ins. Code 4102.163), Colorado, Florida.
- California: no mention of bonding in ads (B&P 7071.13).
- Storm posts: hail sizes labeled as preliminary reports, no fear or fake urgency, never "climb on your roof".
- FTC reviews and endorsements rules for testimonials; warranty ads point to the written warranty; no invented numbers.


The rules are the bundle's reading of public sources, each with its source
and the date it was checked (`references/compliance.md`, verified
2026-11-19, scope updated 2026-11-23, reviewed quarterly). **Not legal advice; you are responsible
for your posts.**

## Autopilot: posts while you work

`.github/workflows/autopilot.yml` watches NOAA Storm Prediction Center hail reports and National Weather Service warnings for your area on a schedule
and leaves **drafts** in Publora, never live posts. Fork, add
`autopilot/config.json` and the `PUBLORA_API_KEY` secret, done. Details:
`references/autopilot.md`. No model key? It writes from templates (`--no-llm`).
For Storm Watch it runs every 30 minutes; put your service area in
`storm_watch` in the config (latitude, longitude, radius in miles, the
smallest hail size, your NWS county and zone codes). At most 3 drafts a day,
one per storm day or warning. A public fork runs free; a private copy
bills GitHub Actions minutes (a 30-minute schedule is about 1,440 minutes a
month against 2,000 on GitHub Free), and GitHub pauses scheduled workflows
after 60 days without repository activity (`references/autopilot.md`).

## Memory

Your business lives in `./roofing-memory/` in your working folder:
profile (city, ZIPs, state, the license line, service area and NWS county codes), voice, rules, facts,
ideas, lessons, consent. Plain markdown. Keep it private.

## Where the ideas come from

- **NOAA Storm Prediction Center hail reports**, every 30 minutes in storm season (Storm Watch, automatic).
- **National Weather Service warnings** for your counties: severe thunderstorm, tornado, hurricane, high wind, winter storm (automatic).
- **Hurricane season** (June 1 to November 30), hail season, freeze and heat dates for your state.
- Your own: jobs with homeowner consent, crews, inspections, warranties, hiring.


Full list with URLs, schedules and the manual fallback: `references/sources.md`.
100+ post ideas: `references/post-ideas.md`. Year calendar: `references/calendar.md`.

<details>
<summary>For developers</summary>

- Runtime is Python standard library only. `lib/` holds the compliance lint
  (`lib/compliance.py` + `references/compliance-rules.json`), the number check
  (`lib/provenance.py`), feed parsers (`lib/feeds/`), Publora and Pixfaro
  clients, memory helpers.
- `python3 scripts/check_post.py post.txt --memory ./roofing-memory --source data.json --fix`
- `python3 -m unittest discover -s tests` (offline), `python3 evals/run_evals.py --list`
  (behaviour evals against a fake Publora, needs the `claude` CLI).
- Part of a family of vertical social media skill bundles sharing one core;
  shared files are listed in `.vertical-core.json`.

</details>

---

MIT License.

Built by Serge Bulaev, founder of Publora.
