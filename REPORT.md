# Report

## Result

FRAVEL runs as a single Python app (`python -m fravel.app`), with these results:

- **Unit tests:** 145 pass.
- **End-to-end tests:** 16 pass (8 flows at 1280 and 390 px).
- **Ruff and mypy:** clean.
- **Screenshots:** every screen at both widths, with no console errors and no horizontal overflow (`tools/shots.py`).

## Definition of Done, item by item

| Item | Where |
|---|---|
| Python only, no hand-written JS/TS | NiceGUI pages in `fravel/ui/pages`. The share link uses the request URL; no JS calls are needed. |
| Works without an API key | AI button hidden. `tests/e2e` run with an empty key. |
| No forbidden personal fields | `test_schema_has_no_forbidden_personal_fields`; privacy page; wizard copy. |
| No VERIFIED without a source | Validated at load (`data_loader`), `core/trust.py`, and the tests `test_no_verified_without_source_in_seed_and_demo` and `test_downgrade_unsourced`. |
| Phase home (5.1) | `trip.home`: shaping, booking, ready, on trip, after; countdown; next to-do; budget. |
| My tasks + ICS (5.2) | Papers: mine/all filter, owners, `.ics` for all or only mine, reminder one day before. |
| Today + offline pack (5.3) | `/trip/{id}/today`: now/next, "show to a driver", SOS. Guide: PDF, HTML, ICS and JSON. |
| Plan B (5.4) | Day plan: rain (indoor only), next options if a journey is cancelled, someone unwell plus SOS. |
| Pace check (5.5) | Overlaps, gaps under 30 min, days over 8 h; overlapping items flagged. |
| Votes + decision log (5.6) | Group: deadline, one ballot per traveller, auto-close, result written to the log. |
| Step-free (5.7) | Wizard and trip settings; planner, swaps and Plan B filter on it; legs show "Not step-free". |
| After-trip summary (5.8) | Planned, booked and spent; settle up; 1–5 stars; "plan again?". |
| Metrics (5.9) | `/metrics`: anonymous events, including the activation rate (trips that completed a first to-do). |
| Cuts C1–C10 | Left out as the spec asks. The app has no accounts or passwords, payments, in-app chat, booking engine or invented hotel listings. |
| i18n + RTL | en/es tables (same keys, tested); `dir` follows the locale or the setting. |
| Privacy | Privacy page; delete a trip or everything; exports drop share tokens and device ids. |

## Flows covered by e2e

1. The wizard creates a trip, with no overflow.
2. The wizard blocks a missing passport, with an inline alert.
3. Marking the next to-do done raises readiness.
4. Day switching and Plan B (rain plan plus the 110 emergency number).
5. Logging a cost in yen shows a settle-up transfer.
6. Share link: a second browser joins as "Lu" and gets "Only my to-dos".
7. Booking screen: book a city with a reference; progress goes from 1 to 2 of 3.
8. Change an item's time in place on the day plan.

## Fixed in review

- Stay prices on the Stays screen counted rooms twice.
- Your own edits raised the "someone changed the trip" banner.
- Removing a traveller silently deleted costs they paid; now it asks you to change those costs first.
- A deleted trip opened by share link could crash the join page.

## v1.2 · mobile edge cases (8 Dec 2026)
Ported from the prototype (build prompt v2.1 §15) and tested here:
- **Prices from any keyboard** on Log a cost, Booked a stay, Your limit and Package price: `parse_amount`, live "= 48,000 JPY" preview, errors under the field, confirm for very large amounts.
- **Japanese and romaji names:** AI ideas already in your plan are left out, across 清水寺 / Kiyomizu-dera / きよみずでら spellings.
- **LINE / Instagram:** a notice names the app; the Guide has "Copy as text" for the offline pack.
- **Small screens and big text:** no sideways scroll at 280 px, 320 px, landscape or 200% text.
- **AI ideas:** 20-second timeout with "Try again".
- **Back button:** confirmed working (each screen already has its own address).
- Tests: 71 new unit tests (`tests/unit/test_edge_cases.py`) and 7 new browser tests (`tests/e2e/test_mobile_edges.py`). Fixed a flaky existing test (`test_change_time_in_place` tapped while the row was still opening; it failed 2 of 4 runs before v1.2).

## Known limits

See TODO.md. The main ones:

- Guide content is English only.
- No RTL language table is included.
- Sources must be re-checked by 2027-03-03.
