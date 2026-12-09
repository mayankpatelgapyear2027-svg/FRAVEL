# FRAVEL v1.1 Build Prompt: Trust, Money at Risk, Privacy

*Version 2.1 · 8 December 2026 · Written for Claude working as a coding agent inside the `fravel` repository*

> **What changed in 2.1:** building the browser prototype exposed three errors in this prompt, which are now fixed
> (sections 6.4, 6.5, 6.9, 10.2), and added Japanese name matching and 8 mobile edge cases (new section 15).

> **How to use this file:** paste the whole file into one message to Claude in a session where the
> FRAVEL repository is checked out. You don't need to add anything. Everything Claude needs is in here:
> why the work matters, who it's for, what to build, the code to aim for, the edge cases, the tests,
> how to check its own work, and the exact report to send back.

---

## Contents

0. Mission, role and working method
1. Background: why these three segments exist (the evidence)
2. Who this is for: four travellers to design around
3. Ground rules (these override everything else)
4. Milestones and checkpoints
5. Foundations: trust labels and provenance
6. Segment S1: checking that AI-suggested places exist
7. Segment S2: money at risk and visa-aware bookings
8. Segment S3: privacy by default
9. Cross-cutting: the AI contract, i18n, accessibility, events
10. Test plan: fixtures, unit, property, e2e, evaluation set
11. What good and bad output look like
12. Self-review checklist (run before you report)
13. Final report template, with a filled-in example
14. Appendix: copy deck, environment variables, glossary
15. Addendum 2.1: Japanese names and the 8 mobile edge cases (from the prototype)

---

## 0. Mission, role and working method

### 0.1 Mission
FRAVEL helps groups of friends and families plan trips, especially travellers whose passports need visas
for common destinations like Japan. In one sentence, this release must make sure that:

> **No traveller is sent to a place that doesn't exist, loses money because they paid before their visa
> came through, or has their health or family details exposed without saying yes.**

Every line of code you write in this task should serve that sentence. If a feature doesn't, leave it out.

### 0.2 Your role
You are a **senior Python engineer** who also thinks like a **product designer** and a
**careful reviewer**. That means:

- As the engineer, you write small, typed, tested, readable code that fits the existing repo.
- As the designer, you put yourself in the traveller's place, write screen text in plain words, and
  make the safe choice the easy one.
- As the reviewer, you assume your first version has a bug, look for it, and are honest about what is
  unfinished.

### 0.3 How to work: think, then build, then prove
For **each** segment, follow this loop and do not skip steps:

1. **Understand.** Read the files listed in section 4. Write down the real names of the classes, fields
   and functions you will change. Note anything in the repo that conflicts with this prompt.
2. **Design.** Before writing code, write a short design note (5–15 lines) in `PLAN.md` under the
   segment's heading. It covers: the data change, the pure functions, the UI change, the tests, and the
   risks.
3. **Test first where you can.** For pure functions (`judge`, `freshness`, `at_risk`, `outbound`,
   `purge_expired`), write the tests before the code.
4. **Build** the smallest working version that passes the tests.
5. **Prove** it: run `ruff check .`, `mypy fravel` and `pytest -q`. Then run the e2e flow for the
   segment and look at the screenshots at 390 px and 1280 px wide.
6. **Review** your own diff against section 12, the self-review checklist, and fix anything that fails.
7. **Record** the decisions you made in `DECISIONS.md`, and anything left over in `TODO.md`.

**When this prompt and the repo disagree,** the repo's existing names and patterns win for *naming and
structure*. This prompt wins for *behaviour, rules and tests*. Write down every such mapping in the
"Name mapping" part of your report.

**When something is unclear,** choose the safer and more honest option, write it down as a decision,
and carry on. Don't stop to ask unless the choice can't be undone, such as deleting user data that
isn't covered by this prompt.

---

## 1. Background: why these three segments exist

A research review of AI trip planners, including a reference "AI Travel Planner" site, found three
failures that keep coming back. Use this evidence to understand **why** each rule exists. Don't
copy it into the app as fact: the app only shows facts that have sources.

### 1.1 AI invents or outdates places (→ Segment S1)
- In a Greetwell survey, about **1 in 6** travellers who used AI planning were sent to a place, tour or
  activity that didn't exist.
- In Peru, tourists set out for a "Sacred Canyon of Humantay", a name an AI stitched together from two
  unrelated places. They had paid about **$160** for the trip.
- An AI sent a family to Laurel Falls in the Smoky Mountains. The trail had been **closed for 18 months**.
- Research on how language models report their own confidence (arXiv 2306.13063) found they are
  **overconfident**. So asking the AI "are you sure?" is **not** a check.
- The reference planner lets the same AI write the plan *and* its labels, and its "checking" step checks
  the **format** of the answer, not whether the places are real.

### 1.2 Paying before the visa is approved (→ Segment S2)
- India's Schengen visa refusal rate was about **15.8% in 2025**, up from about 15% in 2024 (European
  Commission statistics).
- Indian applicants lost over **₹136 crore** in fees on more than **1.65 lakh** refused Schengen applications
  in 2024. That doesn't count prepaid flights and hotels.
- African applicants forfeited about **€60 million** in Schengen visa fees in 2024 (LAGO Collective).
- After a refusal, Japan makes people wait **six months** before applying again for the same purpose
  (Ministry of Foreign Affairs of Japan).
- People often reapply quickly and lose more money, or buy fake "dummy tickets". Fake or edited documents
  can turn a refusal into a **ban**.
- The reference planner tells **everyone** to book the flight first. It never asks about nationality.

### 1.3 Health and family data collected and leaked (→ Segment S3)
- Food allergies and mobility needs count as **health data** under GDPR Article 9, so they need explicit
  consent (ICO guidance). Japan's APPI calls this "special care-required" information and also requires
  consent.
- India's DPDP rules require **verifiable parental consent for under-18s**, and that part takes effect on
  **13 May 2027**.
- OWASP and CWE-598 say data put in a URL ends up in browser history and server logs, and leaks to other
  sites through the `Referer` header. HTTPS doesn't stop this.
- The reference planner asks for free-text health notes. One person types in everyone's details.
  Booking links carry children's ages, and there's no privacy page.

### 1.4 What FRAVEL already does (don't rebuild these)
- Trust labels exist (`VERIFIED`, `ESTIMATED`, `PENDING`, `CHECK`), code sets them, and AI ideas are
  always added as `ESTIMATED`.
- Facts go stale after 90 days (check how it is built before you change it).
- Travellers are nicknames only. There are no ages, no email and no passport numbers. Exports remove
  share links.

**This release closes the gaps:** map-checking AI places, refundability and money at risk, per-person
consent for sensitive fields, safe outbound links with a strict referrer policy, and a privacy page that
names every outside service, Google Maps included.

---

## 2. Who this is for: four travellers to design around

Test every screen against these four people. Each one has a matching e2e scenario in section 10.

| Persona | Situation | What can go wrong today | What "good" looks like for them |
|---|---|---|---|
| **Ravi** (organiser, 24, Indian passport, lives in India) | Planning 8 days in Japan for 4 friends | Pays a ¥48,000 non-refundable flight, then his visa takes 3 weeks and he can't cancel | The booking order tells him to book cancellable stays first. The meter shows ¥48,000 at risk. A warning stops him at the moment he marks the flight as paid. |
| **Ana** (friend, 26, Philippine passport, lives in Singapore) | Joining Ravi's trip | Residence changes where she applies; group plans assume everyone is approved | Her visa status is shown by her nickname only. The group gate shows she's still waiting. |
| **Mia** (13, Ravi's cousin, travelling with a parent) | Has a nut allergy | Organiser types "Mia – 13 – severe nut allergy" into a free-text box that gets exported and sent on | Her age is stored as the 12–17 band. Her parent adds "nut-free" through her own link after giving guardian consent. The organiser sees "1 person: nut-free", not her name. The value is deleted 30 days after the trip. |
| **Ken** (60, Japanese passport, uses a walking stick) | Joining a Vietnam leg | AI suggests a "riverside viewpoint" that doesn't exist; route has stairs | The invented place is hidden with "We couldn't find this on the map". He turns on "Needs step-free routes" for himself. |

---

## 3. Ground rules (these override everything else)

**Stack and code**
1. **Python only.** Use NiceGUI for the UI, SQLModel for data, and pytest for tests. Don't hand-write
   JavaScript, TypeScript or JSX, and don't create a separate front-end project. If you need an HTML head
   tag, use `ui.add_head_html` with a static string.
2. **Typed and small.** Every new function has type hints and a docstring of three lines or fewer. Pure
   logic goes in `fravel/core/`, and UI code doesn't do calculations.
3. **No new heavy dependencies.** Use the standard library (`difflib`, `urllib.parse`, `datetime`,
   `decimal` where needed) and what is already installed (`httpx` if present). If you truly need a new
   package, justify it in `DECISIONS.md`.
4. **Reimplement, don't copy** code from other apps or the reference site.

**Data**

5. **Never collect** passport numbers, real names, birth dates, email, phone numbers or home addresses.
   Store age as a **band**, never a number. Store money as an **integer in minor units**, never a float.
6. **Store datetimes in UTC with a timezone**, using the repo's existing `now()`. Store plain calendar
   dates as `date`.

**Truth**

7. **Never invent facts.** Nothing is `VERIFIED` without a `source_url` and a `checked_on` date. **The AI
   never sets a label**: code does.
8. **Never convert currencies** with a rate you made up. Show each currency on its own line.

**Secrets and degradation**

9. API keys come only from environment variables, and each one is documented in `.env.example`.
10. **The app runs fully with no keys at all.** Every feature that needs a key has an honest "off" state,
    and the screen says so.

**Language and access**

11. Every new string goes in `fravel/i18n/en.json` **and** `es.json`. Write plain English at about a
    12-year-old's reading level.
12. Every new control can be reached by keyboard, has a visible label, and has colour contrast of at
    least 4.5:1 in both the light and dark themes.

**Change hygiene**

13. Keep the existing tests green. If you must change one, explain why in the report.
14. **Never say the app is legally "compliant."** Say it is "designed to follow" GDPR, APPI and DPDP
    principles, and note in `DECISIONS.md` that a legal review is needed.

---

## 4. Milestones and checkpoints

Work through these in order. **Don't start the next milestone until the current checkpoint passes.**

| # | Milestone | Read first | Checkpoint (all must be true) |
|---|---|---|---|
| M0 | Orientation | `README.md`, `DECISIONS.md`, `PLAN.md`, `TODO.md`, `fravel/models.py`, `fravel/db.py`, `fravel/core/plan.py`, `fravel/core/budget.py` | Name-mapping table written in `PLAN.md`; baseline `pytest -q` passes and the count is noted |
| M1 | Foundations (trust labels and provenance) | `fravel/ui/components.py` (`trust_chip`, `fact_html`) | `test_trust.py` green; every item renders an origin and a label; migration test green |
| M2 | S1: place checking | `fravel/ai/client.py`, `fravel/ai/ideas.py`, `fravel/ui/pages/trip.py` (`route_page`, `route_svg`) | Evaluation set: **0 invented places shown as real**, at least 90% of real places found; route guard test green |
| M3 | S2: money at risk | `fravel/ui/pages/trip.py` (`stays_page`), `fravel/ui/pages/trip2.py` (`money_page`, `group_page`, `papers_page`) | Risk tests green (including the property tests); e2e "Ravi" flow green at both widths |
| M4 | S3: privacy | `fravel/ui/pages/start.py` (wizard, `join_page`), `fravel/ui/pages/other.py` (`privacy`), `fravel/app.py`, export code | Privacy-guard tests green; e2e "Mia" flow green; `Referrer-Policy` header present |
| M5 | Polish and proof | `tools/shots.py` | ruff, mypy and all tests clean; 100% branch coverage on the new pure functions; no overflow at 390 px; report written |

After each milestone, make **one git commit** with a clear message, for example
`feat(trust): provenance model, freshness and origin chip`. End every commit message with the
co-author trailer that the session's instructions specify.

---

## 5. Foundations: trust labels and provenance

### 5.1 Purpose
Give one place in the code the job of deciding **what a fact is, where it came from, and how sure we
are.** Without that, each screen invents its own rules and the labels drift apart. Everything in S1 and
S2 builds on this.

### 5.2 Model: `fravel/core/trust.py`

```python
"""Trust labels, provenance and freshness. Code sets these; the AI never does."""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from enum import StrEnum

FRESH_DAYS = 90


class Label(StrEnum):
    VERIFIED = "verified"    # on our checked list, source + date, checked within FRESH_DAYS
    STALE = "stale"          # was VERIFIED, check older than FRESH_DAYS
    FOUND = "found"          # a map service found it open; not on our list
    ESTIMATED = "estimated"  # reasonable guess (time, price) without a source
    PENDING = "pending"      # waiting on something outside our control
    CHECK = "check"          # couldn't confirm; the traveller must check
    NOT_FOUND = "not_found"  # map service couldn't find it; blocked from route/map
    CLOSED = "closed"        # map service says permanently closed; blocked


class Origin(StrEnum):
    LIST = "list"  # FRAVEL's own checked data
    AI = "ai"      # suggested by the model
    USER = "user"  # typed by a traveller


_AI_ALLOWED = {Label.FOUND, Label.CHECK, Label.NOT_FOUND, Label.CLOSED, Label.ESTIMATED}
_BLOCKED = {Label.NOT_FOUND, Label.CLOSED}


@dataclass(frozen=True, slots=True)
class Provenance:
    origin: Origin
    label: Label
    source_url: str | None = None
    checked_on: date | None = None
    note: str | None = None  # i18n key, not raw text

    def __post_init__(self) -> None:
        if self.label in (Label.VERIFIED, Label.STALE, Label.FOUND):
            if not self.source_url or not self.checked_on:
                raise ValueError(f"{self.label} needs a source_url and checked_on date")
        if self.origin is Origin.AI and self.label not in _AI_ALLOWED:
            raise ValueError(f"AI-origin items cannot be {self.label}")


def freshness(p: Provenance, today: date) -> Provenance:
    """VERIFIED older than FRESH_DAYS becomes STALE. Pure."""
    if p.label is Label.VERIFIED and p.checked_on and today - p.checked_on > timedelta(days=FRESH_DAYS):
        return replace(p, label=Label.STALE, note="label.stale")
    return p


def can_route(p: Provenance) -> bool:
    """False for NOT_FOUND and CLOSED; everything else may go on route/map."""
    return p.label not in _BLOCKED
```

Design notes you must respect:
- `note` holds an **i18n key**, not English text, so labels translate.
- `Provenance` is **frozen**. To change a label, build a new object. This makes accidental upgrades,
  such as AI to VERIFIED, impossible to do quietly.
- The check `Origin.AI` → never `VERIFIED` lives in `__post_init__`, so **no** code path can get around it.

### 5.3 Storage and migration
- Add these to the item table (or a side table, if that is the repo's pattern): `origin` (str),
  `label` (str), `source_url` (str | None), `checked_on` (date | None), `note` (str | None) and
  `last_recheck` (date | None).
- Migration for existing rows:
  - Items that came from the seed or checked dataset → `Origin.LIST`, keeping their existing label,
    source and date.
  - Items that came from AI ideas → `Origin.AI`, `Label.CHECK`, note `label.check_old_ai`.
  - Everything else → `Origin.USER`, `Label.ESTIMATED`.
- Write `test_migration_assigns_origin` using a database fixture that holds one of each kind of row.

### 5.4 UI: the provenance chip
Extend `trust_chip` (or add `provenance_chip`) in `fravel/ui/components.py`. Every item shows two parts
in the **same position** on every screen:

```
┌─────────────────────────────────────────────────────────────┐
│ 10:00  Fushimi Inari Taisha                                 │
│        [● From our checked list]  [✓ Verified · 2 Nov]      │
├─────────────────────────────────────────────────────────────┤
│ 13:00  Nishiki Market lunch                                 │
│        [✦ Suggested by AI]        [◎ Found on the map]      │
├─────────────────────────────────────────────────────────────┤
│ 15:30  Tea with Ana's cousin                                │
│        [✎ You added this]         [~ Estimate]              │
└─────────────────────────────────────────────────────────────┘
```

- Origin chips use different **icons and shapes**, not just colours, so people with colour blindness
  can tell them apart.
- Tapping the label chip opens a small panel with the note, the source link (opened with `outbound()`
  from S3) and "Checked on {date}".
- STALE shows in amber, with "Checked over 90 days ago. Look again before you book."

### 5.5 Foundation tests (`tests/unit/test_trust.py`)
| Test | Proves |
|---|---|
| `test_verified_needs_source_and_date` | VERIFIED without a source or date raises an error |
| `test_ai_never_verified` | `Provenance(Origin.AI, Label.VERIFIED, ...)` raises an error |
| `test_freshness_boundary` | Day 90 stays VERIFIED; day 91 becomes STALE |
| `test_freshness_ignores_other_labels` | ESTIMATED, FOUND and others come back unchanged |
| `test_can_route` | False only for NOT_FOUND and CLOSED |
| `test_migration_assigns_origin` | Old rows get the right origin and label |

---

## 6. Segment S1: checking that AI-suggested places exist

### 6.1 Purpose
Stop invented, misplaced or closed places from entering a group's plan looking as trustworthy as checked
facts. **The rule:** a place the AI suggests can be *found* by an independent check, but it can never be
*verified* just because the AI says so.

### 6.2 User stories
- *As Ken,* when the AI suggests a place that doesn't exist, I don't see it as a normal idea, so I don't
  waste a morning looking for it.
- *As Ravi,* when an AI idea is real and open, I can add it in one tap, and it stays marked as
  "Suggested by AI" so my friends know where it came from.
- *As anyone,* when place checking is off because there's no key, the app says so plainly instead of
  pretending.

### 6.3 Acceptance scenarios (Given / When / Then)

1. **An invented place is hidden.**
   *Given* the AI suggests "Shinjuku Floating Garden Deck" and the checker returns no hits,
   *When* the ideas dialog opens,
   *Then* the idea is inside a collapsed row "1 idea hidden: we couldn't find it on the map", and
   if it is expanded, its **Add** button is disabled with that reason.
2. **A far-away match doesn't count.**
   *Given* the checker returns a hit with a similar name 300 km from Kyoto,
   *When* `judge()` runs,
   *Then* the result is NOT_FOUND.
3. **A closed place is blocked.**
   *Given* the best hit is `CLOSED_PERMANENTLY`, *Then* the label is CLOSED and the place can't reach the
   route or map.
4. **A temporarily closed place is flagged, not blocked.**
   *Given* `CLOSED_TEMPORARILY`, *Then* the label is CHECK with the note "The map says this is closed for now".
5. **Our list wins.**
   *Given* the name matches an item in our checked list, *Then* the list's provenance is used, passed
   through `freshness()`, even if the checker would say FOUND.
6. **No key means CHECK.**
   *Given* `FRAVEL_PLACES_KEY` is unset, *Then* every AI idea is CHECK with "We couldn't check this place.
   Look it up before you go." Nothing is hidden, and Settings shows "Place checking is off."
7. **AI-supplied labels are ignored.**
   *Given* the AI's JSON contains `"verified": true` or `"confidence": 0.99`, *Then* those fields are
   dropped, an `ai_label_ignored` event is logged, and the label comes only from `judge()`.

### 6.4 The checker interface: `fravel/core/places.py`

```python
from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from math import asin, cos, radians, sin, sqrt
from typing import Protocol

MAX_KM = 50.0
MIN_SIMILARITY = 0.6
MIN_COVERAGE = 0.75   # share of the suggested name's words that must appear in the map's name (see 6.5)
TIMEOUT_S = 5.0


@dataclass(frozen=True, slots=True)
class PlaceHit:
    name: str
    lat: float
    lng: float
    business_status: str  # OPERATIONAL | CLOSED_TEMPORARILY | CLOSED_PERMANENTLY | UNKNOWN
    maps_url: str


class PlaceChecker(Protocol):
    available: bool
    def lookup(self, name: str, city: str) -> list[PlaceHit]: ...


class NoKeyChecker:
    available = False
    def lookup(self, name: str, city: str) -> list[PlaceHit]:
        return []


class FakeChecker:
    """Offline test double: {(normalise(name), normalise(city)): [PlaceHit, ...]}."""
    available = True
    def __init__(self, table: dict[tuple[str, str], list[PlaceHit]]) -> None:
        self._t = table
    def lookup(self, name: str, city: str) -> list[PlaceHit]:
        return self._t.get((normalise(name), normalise(city)), [])


class GooglePlacesChecker:
    """Real lookup. Sends ONLY the text '<name>, <city>'. 5 s timeout. Any error -> [] and
    available stays True, so judge() returns CHECK-with-error note rather than NOT_FOUND."""
    available = True
    ...


def get_checker() -> PlaceChecker:
    key = os.environ.get("FRAVEL_PLACES_KEY", "").strip()
    return GooglePlacesChecker(key) if key else NoKeyChecker()


def normalise(s: str) -> str:
    """NFKC, lowercase, drop punctuation and the words 'the', 'temple', 'shrine', 'jinja', 'dera'."""
    ...


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, normalise(a), normalise(b)).ratio()


def km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Haversine distance in kilometres."""
    ...
```

**An important detail about network errors:** a timeout or an HTTP error is **not** evidence that a place
doesn't exist. `GooglePlacesChecker.lookup` must signal the error separately, for example by returning
`None` or raising a `CheckerError` that the caller catches, so that `judge()` returns **CHECK** with the
note `label.check_error` ("We couldn't reach the map service. Try again later."), and **not**
NOT_FOUND. Write `test_network_error_is_check_not_not_found`.

### 6.5 The decision function (the heart of S1)

```python
def judge(*, name: str, city: str, city_centre: tuple[float, float],
          hits: list[PlaceHit] | None, checker_available: bool,
          on_our_list: Provenance | None, today: date) -> Provenance:
    """hits=None means the lookup errored. Order matters; see table."""
```

| Step | Condition | Result | Note key |
|---|---|---|---|
| 1 | `on_our_list` is not None | `freshness(on_our_list, today)` | (keeps its own) |
| 2 | `not checker_available` | AI · CHECK | `label.check_nokey` |
| 3 | `hits is None` (error) | AI · CHECK | `label.check_error` |
| 4 | No hit with `similarity ≥ 0.6` **and** `coverage ≥ 0.75` **and** `km ≤ 50`, and no partial Japanese match (section 15.1) | AI · NOT_FOUND | `label.not_found` |
| 4b | Only a partial Japanese match (the map's whole name sits inside a longer suggested name, e.g. 清水寺の舞台 vs 清水寺) | AI · CHECK, with `match = {name, km}` | `label.check_partial` |
| 5 | Best hit is CLOSED_PERMANENTLY | AI · CLOSED (source = maps_url, checked today) | `label.closed` |
| 6 | Best hit is CLOSED_TEMPORARILY | AI · CHECK (source = maps_url) | `label.closed_temp` |
| 7 | Otherwise | AI · FOUND (source = maps_url, checked_on = today) | `label.found` |

> **Why step 4 needs the coverage rule (found in 2.1):** with similarity alone, 3 of the 10 invented places passed as real,
> for example "Hoan Kiem Jade Sky Pagoda" scored 0.62 against "Hoan Kiem Lake". Coverage means: at least 75% of the
> suggested name's words (after stop words) must appear, fuzzily, in the map's name. Every result also stores
> `match = {name, km}` so the detail panel can say "Matched: 清水寺, 1.2 km away".

"Best hit" means the qualifying hit with the highest similarity, with ties broken by the shortest
distance. CLOSED and CHECK need a source too, so give them the map URL when there is one. This means
updating `Provenance.__post_init__` so that CLOSED **may** carry a source but doesn't have to.

### 6.6 Wiring into the AI ideas flow (`fravel/ai/ideas.py`)

```
AI JSON ──► parse_ideas() ──► strip_forbidden_fields() ──► for each idea:
                                       │                    hits = checker.lookup(name, city)
                                       ▼                    prov = judge(...)
                               log ai_label_ignored         ▼
                                                    group into shown / hidden
                                                            ▼
                                                    render dialog
```

- **Concurrency:** check ideas in parallel with `asyncio.gather` and a semaphore of 4. If the dialog
  closes, cancel the checks. While checking, show a skeleton row per idea that says "Checking the
  map…".
- **Cache:** keep a per-process LRU cache (`functools.lru_cache(maxsize=512)`) on `(normalise(name),
  normalise(city))`. Results are cached for that process only; nothing new is written to disk.
- **The dialog layout:**

```
┌ Ideas for Day 2 · Kyoto ───────────────────────────────┐
│ ✦ Suggested by AI. We checked each one on the map.     │
│                                                        │
│ Nishiki Market          ◎ Found on the map    [ Add ]  │
│ Philosopher's Path      ◎ Found on the map    [ Add ]  │
│ Kyoto Railway Museum    ! Closed for now      [ Add ]  │
│                                                        │
│ ▸ 2 ideas hidden: we couldn't find them on the map     │
└────────────────────────────────────────────────────────┘
```

### 6.7 Route and map guard
Wherever the route, the route SVG, the map links or the "Today" next-stop are built, filter items with
`can_route()`. Do this in **one** helper, `routable(items)`, and call that helper everywhere, so that
`grep -n "routable(" fravel` shows every use. Write `test_not_found_never_on_route`, which builds a day with
one NOT_FOUND item and checks that it is absent from the route, the SVG markup and the map URL.

### 6.8 Re-check
Each item's detail panel has a **Check again** button. It runs `judge()` again, saves the result and
shows the new chip. Limit it to once per item per day using `last_recheck`. If the button is pressed
again too soon, it is disabled and says "Checked today. Try again tomorrow."

### 6.9 Edge cases you must handle
| Case | Expected |
|---|---|
| Same name in a far city (e.g. 金閣寺 suggested for Ho Chi Minh City) | NOT_FOUND because of distance, even though the name matches. Note: Kyoto is only ~44 km from Osaka, inside `MAX_KM`, so a Kyoto place suggested for Osaka **is** accepted; don't use that as the test case |
| Japanese and English names ("Kiyomizu-dera" vs "清水寺") | NFKC normalisation; add an `aliases` field on list items and match against it too |
| AI returns 0 ideas or invalid JSON | Show "No ideas this time. Try different interests." Never crash |
| AI returns 30 ideas | Take the first 10; log `ai_ideas_truncated` |
| Very long or HTML-looking names | Escape with the existing `e()`; cut to 80 characters |
| Checker returns a hit with no `business_status` | Treat it as UNKNOWN, which counts as open, so FOUND |

### 6.10 Done when
- [ ] `grep -rn "Label.VERIFIED" fravel/ai` returns nothing; include the output in the report.
- [ ] The evaluation set (section 10.4) shows **0 invented places as FOUND or VERIFIED**, and at least 90%
  of real places as FOUND.
- [ ] A network error gives CHECK, never NOT_FOUND.
- [ ] The route, SVG, map links and Today screen all go through `routable()`.
- [ ] Every item shows its origin and label, at both screen widths.

---

## 7. Segment S2: money at risk and visa-aware bookings

### 7.1 Purpose
Stop travellers losing money on non-refundable bookings made before their visa is approved, and make the
risk **visible as a number** while it is still avoidable.

### 7.2 User stories
- *As Ravi,* because I need a visa for Japan, the app tells me to book things I can cancel first, and
  explains why.
- *As Ravi,* I can see one number, "Money at risk", that shows how much I would lose if my visa were
  refused today.
- *As Ana,* when a hotel's free cancellation ends before I'm likely to hear about my visa, I'm warned
  with the number of days.
- *As the group,* we can see whether everyone's visa is approved before anyone pays for something we
  can't cancel.

### 7.3 Acceptance scenarios
1. **The order switches.**
   *Given* nobody needs a visa, *Then* the booking order is Flights → Stays → Activities.
   *Given* at least one traveller needs a visa that isn't approved, *Then* it is: free-cancellation stays →
   hold the flight or buy a refundable fare → apply for the visa → pay for non-refundable things after
   approval, with "{name} needs a visa for {country}, so book things you can cancel first."
2. **The meter counts only real risk.**
   *Given* a paid ¥48,000 NONE flight covering Ravi (visa applied) and a paid ¥30,000 FREE_UNTIL stay whose
   deadline is in the future,
   *Then* the meter shows **¥48,000**.
3. **Unknown counts as non-refundable.**
   *Given* a paid booking with refund UNKNOWN, *Then* its full amount counts, and the meter shows "We count
   'not sure' bookings as non-refundable…".
4. **Mixed currencies stay separate.**
   *Given* ¥48,000 and ₫2,500,000 at risk, *Then* there are two lines and no total.
5. **Everything approved means zero.**
   *Given* every covered traveller is approved or doesn't need a visa, *Then* the meter shows ¥0 in green.
6. **Deadline clash.**
   *Given* a stay that is free until 10 Jan and Ana's expected decision on 14 Jan, *Then* the warning reads
   "Free cancellation ends 4 days before Ana hears about the visa."
7. **Confirm at the moment of choice.**
   *Given* Ravi's visa isn't approved, *When* he marks a NONE booking as paid, *Then* a dialog shows the
   amount at stake, with **Wait** (the default focus) and **Pay anyway**. Either way the payment can be
   recorded, because the app warns and never blocks.

### 7.4 Model: `fravel/core/risk.py`

```python
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import Literal

VisaStatus = Literal["not_needed", "not_started", "applied", "approved", "refused"]


class Refund(StrEnum):
    FREE_UNTIL = "free_until"
    PARTIAL = "partial"
    NONE = "none"
    UNKNOWN = "unknown"


@dataclass(slots=True)
class BookingMoney:
    booking_id: str
    label: str                      # "Flight DEL–NRT", never a booking reference
    amount: int                     # minor units (yen have 0 decimals, INR paise, VND 0)
    currency: str                   # ISO 4217, e.g. "JPY"
    traveller_ids: list[str] = field(default_factory=list)
    refund: Refund = Refund.UNKNOWN
    refund_deadline: date | None = None
    refund_amount: int | None = None
    paid: bool = False

    def __post_init__(self) -> None:
        if self.amount < 0: raise ValueError("Amount can't be negative.")
        if len(self.currency) != 3 or not self.currency.isupper():
            raise ValueError("Use a three-letter currency code like JPY.")
        if self.refund is Refund.FREE_UNTIL and self.refund_deadline is None:
            raise ValueError("Add the last day you can cancel for free.")
        if self.refund is Refund.PARTIAL and not (
            self.refund_amount is not None and 0 <= self.refund_amount <= self.amount):
            raise ValueError("The refund must be between 0 and the price.")


@dataclass(frozen=True, slots=True)
class TravellerVisa:
    traveller_id: str
    nickname: str
    destination: str                # ISO country code of the destination
    status: VisaStatus
    expected_decision: date | None = None

    @property
    def unresolved(self) -> bool:
        return self.status in ("not_started", "applied")


@dataclass(frozen=True, slots=True)
class Clash:
    booking_id: str
    nickname: str
    refund_deadline: date
    expected_decision: date
    days_short: int


def at_risk(b: BookingMoney, today: date) -> int:
    """Money lost if cancelled today. Unpaid -> 0. NONE/UNKNOWN -> amount.
    PARTIAL -> amount - refund_amount. FREE_UNTIL -> 0 if today <= deadline else amount."""


def exposed(b: BookingMoney, visas: dict[str, TravellerVisa]) -> bool:
    """True if any covered traveller has an unresolved visa. A REFUSED visa is not 'exposed'
    any more: the loss has happened; show it under 'Lost or to claim' instead."""


def money_at_risk(bookings: list[BookingMoney], visas: dict[str, TravellerVisa],
                  today: date) -> dict[str, int]:
    """Per currency, sum at_risk() over exposed bookings. Omit currencies at 0 unless all are 0."""


def deadline_clashes(bookings: list[BookingMoney], visas: dict[str, TravellerVisa]) -> list[Clash]:
    """FREE_UNTIL bookings whose deadline < a covered unresolved traveller's expected_decision."""


def booking_order(visas: dict[str, TravellerVisa]) -> tuple[list[str], TravellerVisa | None]:
    """Return i18n keys for the steps and the first traveller who triggers visa mode (or None)."""
```

### 7.5 Where visa data comes from
- If the visa module from the "Get your visa sorted" prompt already exists, **reuse it** and adapt its
  status names to `VisaStatus`.
- If it doesn't exist yet, add only what you need to the traveller model: `passport_country`,
  `residence_country` (both ISO codes), `visa_status` and `expected_decision`. Whether a visa is needed is
  **entered by the traveller** ("Do you need a visa for Japan? Yes / No / Not sure"). "Not sure" counts as
  `not_started`. **Don't** build a visa-rules table here; that is the job of the visa prompt.
- **No passport numbers, ever.**

### 7.6 The screens

**Booking screen (`stays_page`): the order card**
```
┌ What to book first ────────────────────────────────────┐
│ Ravi needs a visa for Japan, so book things you can    │
│ cancel first.                                          │
│  1  Stays with free cancellation                       │
│  2  Hold the flight, or buy a refundable fare          │
│  3  Apply for the visa                                 │
│  4  Pay for things you can't cancel after approval     │
└────────────────────────────────────────────────────────┘
```

**Each booking row gets refundability**, which is set in the add/edit dialog:
`Can you cancel for a refund?` → *Free until [date]* / *Part refund [amount]* / *No* / *Not sure* (the
default).

**Money screen (`money_page`) and trip home: the meter**
```
┌ Money at risk ─────────────────────────── ▲ amber ─────┐
│ ¥48,000                                                │
│ Goal: ¥0 until every visa is approved                  │
│ • Flight DEL–NRT · can't cancel · Ravi (applied)       │
│ ⚠ Free cancellation for "Kyoto stay" ends 4 days       │
│   before Ana hears about the visa.                     │
└────────────────────────────────────────────────────────┘
```

**Group screen (`group_page`): the gate**
```
Everyone's visa approved?   2 of 3
  ✓ Ken   not needed
  ✓ Ravi  approved
  … Ana   applied · decision ~14 Jan
[ Vote to wait ]   Waiting: Ravi, Ken
```

**Papers or visa screen: honest alternatives to "dummy tickets"**
- Free-cancellation stays, plus an airline hold or a refundable fare.
- **Download planned itinerary**: reuses the existing export, marked "Planned itinerary – not a booking".
- "Don't submit fake tickets or edited bookings. A refusal for false documents can lead to a ban."
- **Never** link to dummy-ticket or "visa guarantee" sellers.

### 7.7 Edge cases
| Case | Expected |
|---|---|
| A booking covers nobody (no `traveller_ids`) | Treat it as covering the whole group |
| Visa REFUSED | Not counted in "at risk". Show it under "Lost or to claim" with the amount you can no longer cancel for free |
| Deadline is today | Still free, so at risk is 0 |
| No `expected_decision` | No clash, and show "Add when you expect to hear, so we can warn you about deadlines" |
| PARTIAL with refund equal to the amount | At risk is 0 |
| Currencies with different decimals (JPY 0, INR 2) | Format with the existing `money()`. Never divide by 100 by assumption; use a small `MINOR_UNITS` table (JPY 0, VND 0, INR 2, USD 2, EUR 2, PHP 2, IDR 2, SGD 2) and default to 2 |

### 7.8 Done when
- [ ] Every booking has refundability, and UNKNOWN counts as non-refundable.
- [ ] The meter is correct for each currency, and is 0 when everyone is approved or doesn't need a visa.
- [ ] Deadline clashes show the number of days.
- [ ] The confirm dialog appears at the moment someone pays and never blocks.
- [ ] `grep -rni "passport_no\|passport_number\|dummy" fravel` returns nothing unsafe; include the output
  in the report.

---

## 8. Segment S3: privacy by default

### 8.1 Purpose
Collect less. Ask clearly before using anything sensitive. Let each person control their own details.
Make sure nothing private leaves FRAVEL in a link, a log or an export.

### 8.2 User stories
- *As Mia's parent,* I add her food needs myself, after saying I'm her guardian, and they are deleted after
  the trip.
- *As Ravi (organiser),* I see "1 person: nut-free" so I can choose restaurants, without seeing private
  details I don't need.
- *As anyone,* when I tap a hotel link I'm told exactly what is sent, and I can search without my details.
- *As anyone,* the privacy page tells me every outside service and what it gets.

### 8.3 Acceptance scenarios
1. **Age bands only.** *Given* an existing traveller with age 13, *When* the migration runs, *Then* their band is
   `12_17` and no numeric age is left anywhere in the database.
2. **No consent means nothing saved.** *Given* Ana ticks "nut-free" but not the consent box, *When* she saves,
   *Then* nothing sensitive is stored, and the screen says "Tick the box above to save food needs."
3. **Guardian for minors.** *Given* Mia's band is `12_17`, *Then* the consent text is the guardian version, and
   `Consent.by == "guardian"`.
4. **The organiser can't see others' sensitive fields.** *Given* Ravi opens the group list, *Then* he
   sees no food-needs or step-free inputs for other travellers. He sees only the group summary.
5. **Summary without names.** *Given* Mia has chosen nut-free and not opted to show her name, *Then* the
   restaurant panel shows "1 person: nut-free".
6. **Withdrawing consent deletes.** *When* Ana unticks consent, *Then* her values are deleted at once, and
   `consent_withdrawn` is logged with no values.
7. **Auto-delete.** *Given* the trip ended 31 days ago, *When* `purge_expired` runs, *Then* the sensitive values
   and their consent records are gone. At 30 days they are kept.
8. **Safe links.** *When* Ravi taps "Find stays in Kyoto", *Then* the URL contains only the check-in and
   check-out dates and the number of adults, and the page shows "Opens Booking.com with your dates".
9. **Referrer header.** *Then* every FRAVEL response has
   `Referrer-Policy: strict-origin-when-cross-origin`, and `/s/{token}` responses have `no-referrer`.
10. **Export strips.** *When* any trip is exported, *Then* food needs, step-free flags, private notes,
    booking references, share tokens and consent records are absent.

### 8.4 Models

```python
AgeBand = Literal["under_6", "6_11", "12_17", "adult", "65_plus"]
FoodNeed = Literal["vegetarian", "vegan", "halal", "kosher", "no_pork", "no_beef", "no_alcohol",
                   "nut_free", "gluten_free", "dairy_free", "shellfish_free", "other"]
Purpose = Literal["food_needs", "step_free"]


@dataclass(slots=True)
class Consent:
    traveller_id: str
    purpose: Purpose
    given_on: datetime             # UTC-aware, from models.now()
    by: Literal["self", "guardian"]
    delete_after: date             # trip end date + 30 days


@dataclass(slots=True)
class Sensitive:
    traveller_id: str
    food_needs: list[FoodNeed] = field(default_factory=list)
    food_other: str | None = None  # max 40 chars, hint: "Don't type medical details here."
    step_free: bool = False
    show_name: bool = False        # opt-in to attach nickname to the summary


def band_from_age(age: int) -> AgeBand: ...
def needs_guardian(band: AgeBand) -> bool: return band in ("under_6", "6_11", "12_17")
def save_sensitive(db, s: Sensitive, consents: list[Consent]) -> None:
    """Saves only fields whose purpose has a consent; raises PermissionError otherwise."""
def withdraw(db, traveller_id: str, purpose: Purpose) -> None: ...
def purge_expired(db, today: date) -> int:
    """Delete Sensitive fields + Consent rows with delete_after < today. Returns count."""
def group_summary(rows: list[tuple[str, Sensitive]]) -> list[str]:
    """['1 person: nut-free', 'Ken: step-free'] — names only when show_name."""
```

Store `Sensitive` in its **own table**, so that the export code physically can't join it by accident.

### 8.5 Where each person enters their own details
- **The wizard (organiser):** nicknames and age bands only.
- **The join page `/s/{token}`:** after choosing "I'm Ana", show "Your needs (only you can change these)":
  the food choices, the "other" field, the step-free switch, the consent box, and "Show my name with my
  needs".
- **Settings → My data:** see, change or delete your own sensitive details; withdraw consent.

```
┌ Your needs · only you can change these ─────────────────┐
│ Food:  [ ] Vegetarian [ ] Halal [x] Nut-free [ ] Other  │
│ [ ] Needs step-free routes                              │
│                                                         │
│ [ ] Use my food needs to choose restaurants. This is    │
│     health information. We keep it only for this trip   │
│     and delete it 30 days after.                        │
│ [ ] Show my name with my needs                          │
│                                  [ Save ]               │
└─────────────────────────────────────────────────────────┘
```

**Under-18s:** the consent text becomes "I'm this traveller's parent or guardian, and I agree…". Record
in `DECISIONS.md` that this is a **self-declaration**, not verified identity. India's DPDP
verifiable-consent rule (from 13 May 2027) will need a stronger method before launch there, so add that to
`TODO.md` as a launch blocker for India.

### 8.6 Safe outbound links: `fravel/core/links.py`

```python
from urllib.parse import urlencode

ALLOWED: dict[str, set[str]] = {
    "stay_search": {"ss", "checkin", "checkout", "group_adults", "no_rooms", "group_children", "age"},
    "map": {"api", "query"},
    "official": set(),
}
BASES = {
    "stay_search": "https://www.booking.com/searchresults.html",
    "map": "https://www.google.com/maps/search/",
}


def outbound(kind: str, *, include_child_ages: bool = False, **params: str | int | list[int]) -> str:
    """Build the URL at tap time. Drops any key not in ALLOWED[kind]. Child 'age' params only when
    include_child_ages. 'official' must be a URL from our checked list, passed unchanged."""
```

- Build links **in the click handler** (`on_click=lambda: ui.navigate.to(outbound(...), new_tab=True)`),
  never into the page HTML ahead of time.
- Next to every stay link, put **Search without my details**, which sends only `ss` (the city).
- Show exactly what is sent: "Opens Booking.com with your dates and 3 adults."
- **The referrer policy:** add a middleware on NiceGUI's FastAPI `app`:

```python
from nicegui import app
from starlette.middleware.base import BaseHTTPMiddleware

class ReferrerPolicy(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        resp = await call_next(request)
        strict = request.url.path.startswith("/s/")
        resp.headers["Referrer-Policy"] = "no-referrer" if strict else "strict-origin-when-cross-origin"
        return resp

app.add_middleware(ReferrerPolicy)
```

  As a backup, add `ui.add_head_html('<meta name="referrer" content="strict-origin-when-cross-origin">')`.

### 8.7 Location only on tap
Any use of GPS sits behind a **Use my location** button. Never ask for location when a page loads.

### 8.8 The privacy page (`/privacy`), generated from one list

```python
@dataclass(frozen=True)
class Service:
    name: str; host: str; why: str; gets: str

OUTSIDE_SERVICES: list[Service] = [
    Service("Anthropic (Claude)", "api.anthropic.com", "AI ideas",
            "Destination, dates, group size and interests. Never nicknames or needs."),
    Service("Google Maps / Places", "maps.googleapis.com", "Checking AI ideas and map links",
            "A place name and city only."),
    Service("Google Maps (links)", "www.google.com", "Opening a map when you tap",
            "The place name you tapped."),
    Service("Booking.com", "www.booking.com", "Stay search when you tap",
            "City, dates and number of adults; children's ages only if you tick the box."),
]
```

The page also explains, in plain words, what FRAVEL stores, for how long, how to delete your data, and
that sensitive details are deleted 30 days after the trip. **Remove any email field that doesn't do
anything yet.**

### 8.9 Exports
One function, `export_trip(trip, *, include_my_notes_for: str | None = None)`, uses an **allow-list** of
fields, not a block-list, so a new private field can never leak by default. Write
`test_export_uses_allow_list`: add a dummy private field to the model in the test, and check that the
export doesn't contain it.

### 8.10 Edge cases
| Case | Expected |
|---|---|
| A traveller leaves the group | Their sensitive data and consents are deleted with them |
| The trip has no end date | `delete_after` = start date + 60 days; note it on the privacy page |
| "Other" food text contains a medical word ("insulin", "epipen", "allergy") | Save it, since the user chose to, but show the hint again; never log it |
| Organiser tries to open another person's needs by URL | 403-style "Only Ana can change these" view |
| Two browsers claim the same nickname | The existing `who` logic applies; sensitive edits need the device that claimed the nickname |

### 8.11 Done when
- [ ] No sensitive value is stored without a matching consent; this is enforced in `save_sensitive`.
- [ ] Sensitive values delete themselves after `delete_after`.
- [ ] No outbound link carries private data, and the referrer headers are set.
- [ ] The privacy page lists every outside host, and a test enforces it.
- [ ] Exports use an allow-list.

---

## 9. Cross-cutting rules

### 9.1 The AI contract (`fravel/ai/client.py`)
Tighten `build_prompt` and `parse_ideas` so the AI can only do what it is good at:

- **Input to the model:** destination city, day number, rough time windows, interests, group size and
  whether the plan should be step-free. **No** nicknames, food needs, ages or notes. Add a test that
  builds a prompt from a trip full of private data and checks none of it appears.
- **Output schema** (in the system prompt, and enforced on parsing):

```json
{"ideas": [{"name": "string, ≤80 chars", "why": "string, ≤140 chars",
            "minutes": "integer 15–480", "area": "string, ≤60 chars, optional"}]}
```

- Drop any other field and log `ai_label_ignored` if a dropped field looks like
  `label|verified|confidence|source|rating`.
- If no API key is set, the ideas button shows "AI ideas are off" and explains how to turn them on.

### 9.2 Internationalisation
Every key in the appendix goes into both `en.json` and `es.json`. Write
`test_i18n_keys_match` so that the two files have the same set of keys.

### 9.3 Accessibility
- Chips have `aria-label`, for example "Suggested by AI, found on the map".
- In dialogs, the safer choice gets focus first (**Wait**, not **Pay anyway**).
- The meter's colour always comes with words ("At risk", "All clear").

### 9.4 Events (for the existing `/metrics` page)
Log only these, and never with personal values: `ai_label_ignored`, `ai_ideas_truncated`,
`place_hidden`, `place_recheck`, `risk_confirm_wait`, `risk_confirm_pay`, `consent_given`,
`consent_withdrawn`, `sensitive_purged`, `outbound_tap{kind}`. Add them to the metrics page as counts.

---

## 10. Test plan

### 10.1 Fixtures (`tests/conftest.py`)
- `today` → `date(2026, 12, 8)`. **Never** call `date.today()` in tests.
- `fake_checker` → a `FakeChecker` loaded from `tests/data/places_eval.json`.
- `ravi_trip` → 3 travellers (Ravi: IN passport, applied, decision 14 days out; Ana: PH, applied, no date;
  Ken: JP, not needed), one ¥48,000 NONE paid flight, one ¥30,000 FREE_UNTIL stay with a deadline 10 days
  out.
- `mia_trip` → Ravi (adult) and Mia (`12_17`), trip ending 2027-01-10.

### 10.2 Unit tests (minimum list)
| File | Tests |
|---|---|
| `test_trust.py` | the 6 in section 5.5 |
| `test_places.py` | `test_normalise_nfkc_and_stopwords`, `test_km_known_distance` (Tokyo Station↔Kyoto Station ≈ 372 km in a straight line, ±5), `test_judge_*` for each of the 7 steps, `test_network_error_is_check_not_not_found`, `test_ai_label_field_ignored`, `test_ideas_truncated_to_10`, `test_not_found_never_on_route`, `test_recheck_rate_limited` |
| `test_risk.py` | `test_booking_validation_messages`, `test_at_risk_each_refund_type`, `test_free_until_deadline_day_is_free`, `test_unpaid_not_at_risk`, `test_refused_moves_to_lost`, `test_unknown_counts_as_none`, `test_currencies_never_mixed`, `test_all_approved_is_zero`, `test_clash_days_short`, `test_no_clash_without_date`, `test_booking_order_switches`, `test_empty_traveller_ids_means_group` |
| `test_privacy.py` | `test_band_from_age_edges` (5, 6, 11, 12, 17, 18, 64, 65), `test_no_age_numbers_after_migration`, `test_sensitive_not_saved_without_consent`, `test_guardian_needed_for_minor`, `test_withdraw_deletes`, `test_purge_boundary_30_vs_31`, `test_group_summary_hides_names`, `test_export_uses_allow_list`, `test_leaver_data_deleted` |
| `test_links.py` | `test_outbound_drops_unknown_params`, `test_outbound_never_contains_private_terms`, `test_child_ages_only_when_opted_in`, `test_search_without_details_city_only`, `test_every_outbound_host_on_privacy_page`, `test_referrer_policy_headers` (use `httpx`/the NiceGUI test client) |
| `test_ai_contract.py` | `test_prompt_has_no_private_data`, `test_schema_rejects_extra_fields`, `test_no_key_ai_off` |
| `test_i18n.py` | `test_i18n_keys_match`, `test_all_new_keys_present` |

### 10.3 Property tests (if `hypothesis` is installed; otherwise a table of 15 or more cases)
- `0 <= at_risk(b, d) <= b.amount` for every valid booking and date.
- `money_at_risk` is 0 for every currency when no traveller is unresolved.
- `outbound(...)` never contains any string from a generated set of nicknames and notes.

### 10.4 The evaluation set (`tests/data/places_eval.json`)
**At least 40 entries.** The research suggests 200, so note the gap in `TODO.md`.
- **30 real places**, 6 in each of Tokyo, Kyoto, Osaka, Hanoi and Ho Chi Minh City, using well-known
  landmarks. Each one's `fake_hits` contains one plausible hit close to the city centre.
- **10 invented places** that sound real. Include, among others:
  "Sacred Canyon of Humantay" (Cusco), "Shinjuku Floating Garden Deck" (Tokyo),
  "Kyoto Silver Lantern Shrine Night Market" (Kyoto), "Hoan Kiem Jade Sky Pagoda" (Hanoi),
  "Osaka Bay Crystal Tea Pavilion" (Osaka). Give some of them **decoy hits**: a similar name in another
  city, or a real place nearby with a low-similarity name, to test the distance and similarity rules.
- **4 edge entries:** a permanently closed place, a temporarily closed place, a Japanese-script name and a
  network-error case. These are in addition to the 40.
- `tests/unit/test_places_eval.py` prints a result table and fails if **any** invented place is FOUND or
  VERIFIED, or if fewer than 90% of real places are FOUND.

### 10.5 E2E (`tests/e2e/test_flows.py`, each at 390 px and 1280 px)
| Flow | Steps | Must see |
|---|---|---|
| `ravi_money` | demo trip → Ravi needs a visa, applied, decision +14 days → add NONE flight ¥48,000 paid, FREE_UNTIL stay +10 days → mark a second NONE booking as paid | visa booking order; meter ¥48,000; clash "4 days"; confirm dialog with Wait focused |
| `ken_ideas` | open Ideas for Day 2 (FakeChecker injected via env `FRAVEL_TEST_CHECKER=1`) | hidden row with a count; the Add button is disabled for a hidden idea; the route has no NOT_FOUND item |
| `mia_privacy` | organiser adds Mia (12–17) → open Mia's join link → guardian consent → nut-free → back as organiser → tap stay link | "1 person: nut-free"; the captured URL contains only dates and adults |
| `no_keys` | start with no environment keys | "AI ideas are off"; "Place checking is off"; the app works end to end |

### 10.6 Coverage
Run `pytest --cov=fravel.core --cov-branch`. The new modules `trust`, `places` (except
`GooglePlacesChecker`), `risk`, `links` and the privacy core must reach **100% branch coverage**.
Report the numbers.

---

## 11. What good and bad output look like

### 11.1 Code
**Bad:** the label is decided inside the UI and trusted from the AI.
```python
chip = "Verified" if idea.get("verified") else "Estimate"   # ✗ AI decides; UI decides
```
**Good:** the label comes from one pure function, and the UI only displays it.
```python
prov = judge(name=idea.name, city=city, city_centre=centre, hits=hits,
             checker_available=checker.available, on_our_list=match, today=today)
provenance_chip(prov)                                        # ✓
```

**Bad:** a float for money, and currencies added together.
```python
total = sum(b.price for b in bookings)                       # ✗ 48000.0 + 2500000.0
```
**Good:** integer minor units, kept separate per currency.
```python
money_at_risk(bookings, visas, today)  # {"JPY": 48000, "VND": 2500000}   ✓
```

### 11.2 Screen text
| Bad | Good |
|---|---|
| "Geocoding returned 0 candidates." | "We couldn't find this place on the map." |
| "Non-refundable exposure: ¥48,000" | "Money at risk: ¥48,000" |
| "Consent to Article 9 processing" | "Use my food needs to choose restaurants. This is health information…" |
| "GDPR compliant" | (say nothing; the privacy page explains what happens) |

### 11.3 The report
**Bad:** "Implemented all features. Tests pass." (no numbers, no evidence, no gaps)
**Good:** see the filled-in example in section 13.2: counts, command output, an evaluation table, grep
proof, screenshots and honest gaps.

---

## 12. Self-review checklist (run before you report)

Go through every line, and write "✓" or the fix in your notes.

**Truth**
- [ ] No path from AI output reaches `Label.VERIFIED` (grep plus `test_ai_never_verified`).
- [ ] A network error gives CHECK, never NOT_FOUND.
- [ ] Every VERIFIED, FOUND and STALE fact has a source and a date.

**Money**
- [ ] No floats for money (`grep -rn "float" fravel/core/risk.py` is empty).
- [ ] No currency conversion anywhere.
- [ ] Warnings never block a payment from being recorded.

**Privacy**
- [ ] No numeric age, passport number, real name, email or phone anywhere in the models.
- [ ] Sensitive fields live in their own table and need consent.
- [ ] `outbound()` is the only way to make external links (`grep -rn "http" fravel/ui` shows only
  `outbound(` calls or static asset paths).
- [ ] The referrer header test passes; the privacy-page host test passes.
- [ ] Exports use an allow-list.

**Quality**
- [ ] `ruff`, `mypy` and `pytest` are clean, with coverage targets met.
- [ ] Both language files have the same keys.
- [ ] No horizontal overflow at 390 px. I looked at every new or changed screenshot myself.
- [ ] Keyboard-only run of each e2e flow is possible (tab order is sensible).
- [ ] `DECISIONS.md`, `TODO.md`, `PLAN.md` and `README.md` (the env variables section) are updated.

---

## 13. Final report

### 13.1 Template (use exactly this structure)

```markdown
# FRAVEL v1.1: Trust, Money at Risk, Privacy

## Summary
<3–5 plain sentences: what changed for a traveller.>

## Segment results
| Segment | Purpose (one line) | Status | Key files | Tests added | Passing |
|---|---|---|---|---|---|

## Evidence
### Commands
<last 15 lines each of: ruff check . · mypy fravel · pytest -q · pytest --cov=fravel.core --cov-branch>
### Place-check evaluation
<table: real found x/30 · invented shown as real 0/10 · edge cases 4/4>
### Grep proofs
<commands and output for: VERIFIED in fravel/ai · passport/real-name fields · dummy · http in fravel/ui>
### Screens
<list of new/changed files in docs/screens/, both widths, with one line on what each shows>

## Persona walk-throughs
<Ravi, Ana, Mia, Ken: 2–3 lines each on what they now see, matching section 2.>

## Name mapping
| In this prompt | In the repo | Why |

## Decisions added
<numbered, one line each, matching DECISIONS.md>

## Not done, risks and human follow-ups
<every partial item, every TODO added, and the items needing a human: legal review, DPDP
verifiable consent before an India launch, growing the evaluation set to 200, Spanish review,
real Places API key and quota.>
```

### 13.2 A filled-in example (to show the level of detail expected; your numbers will differ)

```markdown
## Segment results
| Segment | Purpose | Status | Key files | Tests added | Passing |
|---|---|---|---|---|---|
| Foundations | One source of truth for labels and origin | Done | core/trust.py, ui/components.py | 6 | 6/6 |
| S1 Places | Hide invented/closed AI places | Done | core/places.py, ai/ideas.py, ui/pages/trip.py | 17 + eval | 17/17 |
| S2 Money | Show and reduce money at risk before visas | Done | core/risk.py, ui/pages/trip.py, trip2.py | 14 | 14/14 |
| S3 Privacy | Consent, own-data, safe links, strip exports | Partial | core/privacy.py, core/links.py, app.py | 15 | 15/15 |

### Place-check evaluation
| Group | Expected | Got |
|---|---|---|
| Real (30) | FOUND | 29 FOUND, 1 CHECK (temporarily closed in fixture) |
| Invented (10) | NOT_FOUND | 10 NOT_FOUND, 0 shown as real |
| Edge (4) | mixed | 4/4 as expected |

## Not done, risks and human follow-ups
- S3 partial: the "Settings → My data" delete-all button works, but the confirmation is plain text; a
  styled dialog is in TODO.md.
- Guardian consent is self-declared; India DPDP (from 13 May 2027) needs verifiable consent before an
  India launch.
```

**Be honest.** A smaller build that fully works, with its gaps stated, is better than a bigger one with
quiet gaps. If a checkpoint fails and you can't fix it, stop at that milestone, finish the report for
what is done, and explain what is blocking you.

---

## 14. Appendix

### 14.1 Copy deck (add to en.json, then translate into es.json)

| Key | English |
|---|---|
| `origin.list` | From our checked list |
| `origin.ai` | Suggested by AI |
| `origin.user` | You added this |
| `label.verified` | Checked {date} |
| `label.stale` | Checked over 90 days ago. Look again before you book. |
| `label.found` | Found on the map |
| `label.not_found` | We couldn't find this place on the map. |
| `label.closed` | The map says this place has closed. |
| `label.closed_temp` | The map says this is closed for now. |
| `label.check_nokey` | We couldn't check this place. Look it up before you go. |
| `label.check_error` | We couldn't reach the map service. Try again later. |
| `label.check_old_ai` | Added by AI before we checked places. Check it before you go. |
| `ideas.checking` | Checking the map… |
| `ideas.hidden` | {n} ideas hidden: we couldn't find them on the map. |
| `ideas.none` | No ideas this time. Try different interests. |
| `ideas.off` | AI ideas are off. |
| `places.off` | Place checking is off. AI ideas are not checked. |
| `recheck.button` | Check again |
| `recheck.limit` | Checked today. Try again tomorrow. |
| `order.title` | What to book first |
| `order.why_visa` | {name} needs a visa for {country}, so book things you can cancel first. |
| `order.v1` | Stays with free cancellation |
| `order.v2` | Hold the flight, or buy a refundable fare |
| `order.v3` | Apply for the visa |
| `order.v4` | Pay for things you can't cancel after approval |
| `refund.q` | Can you cancel for a refund? |
| `refund.free_until` | Free until {date} |
| `refund.partial` | Part refund |
| `refund.none` | No |
| `refund.unknown` | Not sure |
| `risk.title` | Money at risk |
| `risk.goal` | Goal: {zero} until every visa is approved |
| `risk.clear` | All clear |
| `risk.unknown` | We count "not sure" bookings as non-refundable. Add the cancellation terms to fix this. |
| `risk.confirm` | {name}'s visa isn't approved yet. If it's refused, you lose {amount}. |
| `risk.wait` | Wait |
| `risk.pay` | Pay anyway |
| `risk.clash` | Free cancellation for "{booking}" ends {days} days before {name} hears about the visa. |
| `risk.add_date` | Add when you expect to hear, so we can warn you about deadlines. |
| `risk.lost` | Lost or to claim |
| `gate.title` | Everyone's visa approved? |
| `gate.vote` | Vote to wait |
| `fake.warn` | Don't submit fake tickets or edited bookings. A refusal for false documents can lead to a ban. |
| `fake.itinerary` | Download planned itinerary |
| `fake.itinerary_mark` | Planned itinerary – not a booking |
| `needs.title` | Your needs · only you can change these |
| `needs.other_hint` | Don't type medical details here. |
| `needs.step_free` | Needs step-free routes |
| `needs.show_name` | Show my name with my needs |
| `needs.need_consent` | Tick the box above to save food needs. |
| `needs.only_owner` | Only {name} can change these. |
| `consent.food` | Use my food needs to choose restaurants. This is health information. We keep it only for this trip and delete it 30 days after. |
| `consent.guardian` | I'm this traveller's parent or guardian, and I agree. |
| `summary.count` | {n} person: {need} |
| `link.what_sent` | Opens {site} with your dates and {adults} adults |
| `link.no_details` | Search without my details |
| `location.use` | Use my location |

### 14.2 Environment variables (`.env.example`)

```dotenv
# Claude API key for AI ideas. Leave empty: AI ideas are off, the app still works.
ANTHROPIC_API_KEY=
# Google Places API key for checking AI-suggested places. Leave empty: ideas are marked "not checked".
FRAVEL_PLACES_KEY=
# Secret for NiceGUI per-browser storage. Required in production; any long random string.
FRAVEL_STORAGE_SECRET=
# Tests only: use the offline FakeChecker built from tests/data/places_eval.json.
FRAVEL_TEST_CHECKER=
```

### 14.3 Glossary
- **Provenance:** where a fact came from (our list, the AI or a traveller) and how sure we are.
- **Minor units:** the smallest unit of a currency, such as paise for INR. JPY and VND have none.
- **Exposed booking:** a paid booking that covers at least one traveller whose visa is still pending.
- **Deadline clash:** free cancellation ends before a traveller expects to hear about their visa.
- **Allow-list:** only named fields are included; anything new is excluded by default.
- **Referrer policy:** a header telling the browser how much of FRAVEL's address to share with other
  sites when a link is followed.


---

## 15. Addendum 2.1: Japanese names and the 8 mobile edge cases

These come from building and testing the browser prototype (shared artifact "FRAVEL · Travel made easy, honestly").
Each rule below already works there, with tests; port it to Python with the **same test cases**.

### 15.1 Japanese and romaji name matching (extends S1)
Japanese has no spaces, so the word rule alone hides real places. Compare two keys per name:

| Key | Built by | Examples that must match |
|---|---|---|
| `cjk_key(name)` | NFKC → katakana to hiragana → small kana to large (ゃ→や), ヴ→ブ, drop ー → old kanji to new (20-entry table: 髙→高, 﨑→崎, 邉→辺, 澤→沢, 櫻→桜…) → split on の and ・ → drop a trailing 寺, 神社 or 駅 | きよみずでら = キヨミズデラ = ｷﾖﾐｽﾞﾃﾞﾗ · 伏見稲荷神社 = 伏見稲荷大社 · 髙島屋 = 高島屋 |
| `latin_key(name)` | NFKC → strip accents → remove Japanese characters → lower case → ou/oo→o, uu→u → normalise (stop words incl. *ji*, *dera*); a no-spaces version drops a trailing *ji* / *dera* | Ryōan-ji = Ryoan-ji = Ryouanji = Ryoanji · "Kiyomizu-dera (清水寺)" = "Kiyomizu-dera" |

- **Full match:** either key passes similarity ≥ 0.6 and coverage ≥ 0.75 (character coverage for Japanese).
- **Partial match** (Japanese only): the map's whole name is inside a longer suggestion → **CHECK**, never FOUND.
- **English ↔ Japanese with no shared characters** (Kyoto Station ↔ 京都駅): match **only** through a fixed alias list
  (10 major stations plus aliases on checked-list items). Never guess.
- **Test set:** 30 Japanese names (15 real, 10 invented next to real places, 5 tricky: far city, closed, half-width kana,
  full-width space, old kanji). Rule: 0 invented names shown as FOUND; prototype result 30/30.

### 15.2 The 8 mobile edge cases a first-time user in Tokyo hits

| # | Edge case | Severity | Required behaviour in the Python app | Tests to port |
|---|---|---|---|---|
| 1 | Back button / swipe-back | High | Every screen has its own URL (already true: `/trip/{id}/plan`). Back closes an open dialog first and keeps the safe choice; scroll position is restored; deep links open the right screen. | back_steps_through_screens, back_closes_sheet_first, deep_link_opens_screen |
| 2 | Weak signal, reloads, switching apps | High | Save on every change (NiceGUI user storage). Version saved data and recover from corrupt data. If storage is blocked, keep working and warn once. Offline banner; AI ideas say they need a connection; 10 s timeout with Cancel / Try again. An idle tab must never overwrite a newer save. Auto-delete also clears stored copies; "Delete my data on this phone". | test_state_roundtrip, test_state_migrates_v1, test_corrupt_state_ignored, test_purge_also_clears_saved_copy, two_tabs_sync |
| 3 | Small screens, landscape, large text | Medium | No sideways scroll at 280–390 px, in landscape and at 200% text. Text sizes in rem. Icon-only tabs keep `aria-label`. Hide the bottom bar while typing. Safe-area padding. | no_overflow_matrix, landscape_bars_compact, text_200_no_clip, keyboard_hides_tabbar |
| 4 | Japanese place names | Medium | Section 15.1. | test_romaji_macrons, test_kana_variants, test_itaiji_map, test_station_alias_only, test_places_eval_japanese_30 |
| 5 | Prices from a Japanese keyboard | Medium | One `parse_amount(text, currency)`: full-width digits, commas, ¥/￥/円, currency codes, 万 ("4.8万" = 48000); no decimals in JPY/VND; > ¥10,000,000 asks to confirm; Enter ignored while the keyboard is converting; live "= ¥48,000" preview; errors under each field, input kept. | test_parse_amount_table (25 cases), ime_enter_does_not_submit, field_level_errors_keep_input |
| 6 | Links and downloads inside LINE / Instagram | Medium | `in_app_browser(user_agent)` → {in_app, name} for LINE, Instagram, Facebook, Messenger, TikTok, X, WeChat. Name the app in a notice; replace downloads with "Copy as text" / Share; copy fallback when the clipboard is blocked. | test_in_app_detection (11 user agents) |
| 7 | Empty Save on My needs, consent errors | Low–Medium | "Unsaved changes" tag and a Save / Discard prompt on return; consent errors under the checkbox, focused; preview of what will be saved; confirm before turning consent off; guardian wording for 12–17. | dirty_state_tag_and_return_prompt, consent_error_under_checkbox_focused, withdraw_consent_confirms |
| 8 | Long text | Low | Long names clamp to 2 lines with tap to expand; character counters; cut text by code point, never inside an emoji; every list wraps long words. | test_truncate_by_code_point, paste_2000_chars_no_overflow |

### 15.3 Bugs the prototype found (don't repeat them)
- An idle second tab saved its older copy and **erased the newest change**. Save only when this session changed something.
- Text sizes in pixels ignored the phone's larger-text setting.
- Pressing Enter while converting Japanese text submitted a half-typed form.
- One long name with no spaces in the route list made every page scroll sideways at 280 px.

### 15.4 Prototype evidence (8 Dec 2026)
76/76 unit tests · 31/31 browser tests across 8 setups (280 px to desktop, landscape, 200% text, LINE, offline,
storage blocked) · real places 30/30 · invented shown as real 0/10 · Japanese 30/30 · render under 3 ms per screen.
Still untested: real iPhone / Android hardware, the real LINE app, VoiceOver / TalkBack, a real Japanese keyboard.
