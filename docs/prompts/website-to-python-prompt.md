# Build Prompt: rebuild the travel-planner website in Python

*Version 1.1 · 8 December 2026 · Source: https://creadordeviajes.netlify.app/ (static HTML, CSS and JavaScript) · Target: Python + NiceGUI*

> **How to use this file:** paste it into one message to Claude in a session that has the website's source files and
> an empty (or FRAVEL) repository. Claude ports the site to Python in the phases of section 9 and sends back the report
> in section 12 after each phase. Use it together with `claude/website-redesign-prompt.md`: that file says **how it
> should look and read**; this one says **how to build it in Python**.

---

## Contents
0. Mission, role, ground rules
1. What you are porting (source inventory)
2. Target stack and why
3. How HTML and JavaScript concepts map to Python
4. Project structure
5. Data model
6. Routes (one URL per screen)
7. Porting the logic (JavaScript → Python core)
8. Porting the UI (screens and components)
9. Phases
10. Tests and parity checks
11. Definition of done
12. Report template
13. Destination backgrounds: a personal backdrop for all 230 countries

---

## 0. Mission, role, ground rules

### 0.1 Mission
Rebuild the website as a Python application that does **everything the HTML site does today** (feature parity), with
the redesign applied, so the team can maintain one Python codebase, test it properly and deploy it anywhere.

### 0.2 Your role
You are a senior Python engineer who reads JavaScript fluently and a careful UI builder. Port behaviour faithfully,
then improve it only where the redesign prompt says so.

### 0.3 Ground rules (override everything else)
1. **Python only.** NiceGUI for the UI. Don't hand-write JavaScript, TypeScript or a separate front-end. The only exception is
   one-line browser calls through NiceGUI's own API (for example `ui.run_javascript` to read `navigator.userAgent`),
   each with a comment explaining why.
2. **Logic in pure Python, UI thin.** Every rule (dates, nights, budget, trust labels, checks) lives in `core/`, with no
   UI imports, and is unit-tested. Pages only display results.
3. **Parity first, then the redesign.** Port a feature, prove it behaves like the original (section 10.2), then restyle it.
4. **Never invent facts.** Keep Verified / Estimated / Pending, with a source and check date on every Verified fact. A fact that
   can't be confirmed is Pending, never Verified.
5. **Secrets only in environment variables** (`ANTHROPIC_API_KEY`, `FRAVEL_STORAGE_SECRET`…), each listed in
   `.env.example`. The app must run fully **with no keys** (the local engine, as the HTML site does today).
6. **Collect less.** Nicknames, not names; age bands, not exact ages; no passport numbers, email or phone.
7. **Type hints everywhere; `ruff` and `mypy` clean; small modules.**

---

## 1. What you are porting (source inventory)

**First task:** read every file of the site and fill in this table in `PORTING.md`, replacing the guesses below
(they come from reviewing the live site) with what the code actually does.

| Area | What the HTML site does today |
|---|---|
| Shell | Header: logo "AI Travel Planner", My trips, currency select (EUR…), language select (EN, ES, others); "Saved in this browser". |
| Landing | Hero (Fuji, sun, torii SVG), Create my trip, See the example (Japan), Carry on where I left off, 3 steps, "How it works inside". |
| Questionnaire | 6 steps: Destination (popular chips + ~250 countries, search) · Dates & route (have a flight? from city, month, days, cities with nights, "suggest them for me", must-see / avoid text) · Travellers (adults, children's ages, rooms) · Style & budget · Accommodation & transport (ryokan nights…) · Your profile (review). Field validation (adults 1–12, children 0–17, rooms 1…travellers, 3–28 nights, date ≤18 months ahead). |
| Generation | Two-step AI draft (route, budget and checklist, then days in batches of 7); JSON repair; one retry; nights corrected; repeated stops merged; city per day set by code; failed batches marked Pending; VERIFIED accepted only for known checked facts; "We corrected the AI draft" box; 120 s timeout; Stop button. **Without AI:** a local engine using researched Japan data; everything else Pending. |
| Trip workspace | Home (countdown, Up next, quick access, cities, summary, travellers, highlights, decisions, automatic checks), Itinerary (calendar, day strip, day card, filters, timeline with trust chips), Map & route, Accommodation, Transport, Budget, Food & experiences, Bookings, Practical info, Edit answers and regenerate, Download PDF, Printable version, Export trip file, Share. |
| Storage | `localStorage`: draft answers, saved trips, checklist ticks; corrupt data ignored. |
| Money | 27 currencies, ECB rates of a fixed date; yen shown alongside. |
| i18n | Several languages incl. Spanish and English; dates and numbers by locale. |
| Routing | Hash routes in the trip (e.g. `#dias`); questionnaire steps have **no** URL. |

Also extract into `data/` as JSON: the country list, the city lists per country, the researched Japan data (prices, routes,
hotels, checked facts with sources and dates), the ECB rates with their date, and all UI strings per language.

---

## 2. Target stack and why

| Need | Choice | Why |
|---|---|---|
| UI in Python | **NiceGUI 4.x** (Quasar underneath) | Real pages and URLs, reactive components, phone-friendly; no hand-written JavaScript |
| Data | **SQLModel + SQLite** | Typed models, zero setup; swap to Postgres later with no code change |
| Per-browser state | `app.storage.user` (signed cookie) | Replaces `localStorage`; survives reloads and app switching |
| AI | `anthropic` SDK, **server-side** | Keys never reach the browser; timeouts and retries in Python |
| PDF | `reportlab` | Replaces `window.print` (which artifact viewers block) |
| Calendar file | `.ics` by hand (standard library) | Trip days in any calendar app |
| Tests | `pytest`, `pytest-asyncio`, Playwright (Python) | Unit and end-to-end tests in one language |
| Quality | `ruff`, `mypy` | Same bar as FRAVEL |
| Deploy | Docker (port 7860) → Hugging Face Spaces / Fly.io / Render; GitHub Codespaces for development | Netlify serves static files only; a Python app needs a server |

> **If the team wants to reuse FRAVEL:** port into the existing `fravel` repository instead of a new one. FRAVEL already has
> the shell, theme, i18n, trust labels, money, export, `core/names.py`, `core/money_input.py`, `core/client_env.py` and
> `core/text.py`. Section 4 shows both options.

---

## 3. How HTML and JavaScript concepts map to Python

| HTML / JavaScript | Python (NiceGUI) |
|---|---|
| `index.html` with sections shown and hidden | One `@ui.page("/path")` per screen |
| Hash routes (`#dias`) and in-memory steps | Real paths: `/plan/dates`, `/trip/{id}/days/{n}` |
| `localStorage.setItem` | `app.storage.user[...]` for drafts and preferences; SQLite for trips |
| `addEventListener('click', …)` | `ui.button(..., on_click=handler)` |
| `innerHTML = template` | Components built in Python; `ui.html()` only for trusted, escaped markup |
| Re-render on state change | `@ui.refreshable` functions plus `.refresh()` |
| `fetch()` to the Claude API | `await run.io_bound(client.ask, prompt)` with a timeout |
| `setTimeout` / `setInterval` (countdown) | `ui.timer(1.0, update)` |
| CSS variables and classes | `ui/theme.py` holds the design tokens as one CSS string added with `ui.add_css` |
| `<svg>` illustrations | SVG strings in `ui/illustrations.py`, using token colours |
| `window.print()` / "Download PDF" | `ui.download.content(pdf_bytes, "trip.pdf")` with reportlab |
| `navigator.clipboard` | `ui.clipboard.write(text)` |
| `prefers-color-scheme` | CSS `light-dark()` tokens plus a Settings switch saved in `app.storage.user` |
| `Intl.NumberFormat` / `toLocaleDateString` | `babel` (`format_currency`, `format_date`) |
| Input validation in JavaScript | Python validators in `core/validate.py` and `ui.input(validation=...)` |

---

## 4. Project structure

```
<app>/                      # "fravel" if reusing FRAVEL, else the agreed product name
  pyproject.toml  Dockerfile  .env.example  README.md  PORTING.md  DECISIONS.md
  <app>/
    app.py                  # routes, ui.run, storage secret
    config.py               # env vars, defaults, MODEL name
    models.py               # SQLModel tables (section 5)
    db.py                   # engine, session, save/load trip
    core/                   # pure logic, no UI imports
      answers.py            # questionnaire answers: dataclasses + validation
      engine_local.py       # the no-AI engine (port of the JavaScript local engine)
      draft.py              # AI draft: prompts, JSON repair, retries, batch merge
      fix.py                # the "We corrected the AI draft" rules (nights, repeats, cities, labels)
      trust.py              # Verified / Estimated / Pending, sources, 90-day freshness
      budget.py             # tiers, per person and per group, currencies
      checks.py             # automatic checks, as plain-language messages
      money_input.py  names.py  client_env.py  text.py   # reuse from FRAVEL
      export.py             # JSON, ICS, offline HTML / text, PDF
      seasons.py            # sky phase from local time, season from month and hemisphere (section 13)
    data/                   # countries.json (230), regions.json, advisories.json, cities/*.json, japan/*.json, rates.json
    i18n/  en.json  es.json # every UI string, plus the content-language rules
    ui/
      theme.py  components.py  icons.py  illustrations.py  scenes.py  state.py
      pages/  landing.py  plan.py  creating.py  trip_home.py  days.py  route.py  stays.py
              transport.py  budget.py  food.py  bookings.py  info.py  trips.py  settings.py  about.py  privacy.py
  tests/  unit/  e2e/  golden/ # golden = expected outputs captured from the HTML site
```

---

## 5. Data model (SQLModel)

```python
class Trip(SQLModel, table=True):
    id: str = Field(primary_key=True)          # short random id
    owner: str                                 # per-browser id from app.storage.user
    name: str; country: str; start: date | None; end: date | None
    currency: str = "EUR"; language: str = "en"
    answers_json: str                          # questionnaire answers (validated dataclass → JSON)
    engine: Literal["ai", "local"]
    created_at: datetime; updated_at: datetime

class Stop(SQLModel, table=True):              # a city with nights, in order
    id: int | None = Field(default=None, primary_key=True)
    trip_id: str = Field(index=True); order: int; city: str; nights: int; base: bool = False

class Item(SQLModel, table=True):              # one timeline entry
    id: int | None = Field(default=None, primary_key=True)
    trip_id: str = Field(index=True); day: int; start: str; end: str
    kind: Literal["visit", "food", "transport", "logistics"]
    title: str; note: str = ""; price_minor: int | None = None; currency: str | None = None
    label: Literal["verified", "estimated", "pending"]; source_url: str | None = None; checked_on: date | None = None

class Traveller(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    trip_id: str = Field(index=True); nickname: str; band: Literal["under_6", "6_11", "12_17", "adult", "65_plus"]
    arrives: date | None = None; leaves: date | None = None; room: int | None = None

class Correction(SQLModel, table=True):        # one line of "We corrected the AI draft"
    id: int | None = Field(default=None, primary_key=True); trip_id: str = Field(index=True); text: str
```

**Money** is stored as integers in minor units (yen 0 decimals, euro 2). Datetimes are UTC with a timezone. **No exact ages:**
when importing old trips, convert each age to its band.

---

## 6. Routes (one URL per screen, so back, reload and links work)

| Path | Screen |
|---|---|
| `/` | Landing |
| `/plan/destination` · `/plan/dates` · `/plan/travellers` · `/plan/style` · `/plan/stay` · `/plan/review` | Questionnaire steps (draft in `app.storage.user`) |
| `/plan/creating` | Generating: named stages, Cancel, timeout, Try again |
| `/trips` | My trips |
| `/trip/{id}` | Trip home |
| `/trip/{id}/days/{n}` | Itinerary for day n |
| `/trip/{id}/route` · `/stays` · `/transport` · `/budget` · `/food` · `/bookings` · `/info` | Trip sections |
| `/trip/{id}/edit` | Edit answers and regenerate (keeps the old trip until the new one is ready) |
| `/settings` · `/about` · `/privacy` · `/how-we-check` | Settings and trust pages |
| `/s/{token}` | Shared read-only trip (optional in v1) |

Unknown routes show a friendly 404 with "Back to my trips".

---

## 7. Porting the logic (JavaScript → Python core)

For each JavaScript function, follow these steps:

1. **Find it** and note its inputs, outputs and side effects in `PORTING.md`.
2. **Capture golden outputs.** Run the original in a browser (Playwright in Python), feed it fixed inputs, and save the
   outputs to `tests/golden/*.json`. Do this at least for the local engine (3 sample questionnaires: the demo Japan trip, a 7-day
   couple, a 14-day family with a minor), the budget tiers, the night corrections and the automatic checks.
3. **Write the Python version** as a pure function with type hints.
4. **Prove parity:** a test feeds the same inputs and compares against the golden file. Any intentional difference
   (a redesign fix) is listed in `DECISIONS.md` and expressed in the test.

Rules to port exactly, with a test each:
- **Validation:** adults 1–12; children's ages 0–17 (stored as bands); rooms between 1 and the number of travellers; nights 3–28; start date not in the
  past and no more than 18 months ahead; ryokan nights no more than total nights; free text length-capped (cut by character).
- **AI draft:** two steps (route, budget and checklist, then days in batches of 7); JSON pulled out of prose and code fences; trailing commas and curly
  quotes repaired; one retry; a 120 s timeout; Cancel.
- **Corrections:** nights that don't add up are fixed; repeated or empty stops merged or dropped; **the city for each day is set by code, not the AI**;
  a failed or short batch becomes Pending; repeats across batches are flagged; every correction is listed to the user.
- **Trust:** VERIFIED only for facts on the checked list (JR Pass price, age-12 fares, holiday dates, Tokyo tax, ECB rate…),
  each with a source URL and check date; anything else from AI is downgraded to Estimated; Pending when unknown; amber after 90 days.
- **Budget:** missing tiers worked out from the others; a warning on implausible per-night prices; split by each
  traveller's nights; currencies converted with the stated ECB rate date, never a made-up rate.
- **Automatic checks:** keep the logic and **replace the codes** (R1, R7, G4, P6, R5) with plain-language headings in each language.

Reuse from FRAVEL as they are (with their tests): `parse_amount` (full-width digits, 万, 円), `names.same_place`
(Japanese and romaji names), `in_app_browser` (LINE, Instagram…), `clip` (character-safe cutting).

---

## 8. Porting the UI (screens and components)

- **Design tokens** go in `ui/theme.py` as one CSS string: colours with `light-dark()` pairs, type in rem, 4 px spacing, radius,
  shadows (values from the redesign prompt, section 4).
- **Components** go in `ui/components.py`, each a function: `btn`, `field`, `choice_card`, `stepper`, `trust_chips`,
  `countdown`, `next_step_card`, `stat_tile`, `banner`, `sheet`, `toast`, `empty_state`, `day_strip`, `timeline_item`,
  `amount_input`, `copy_text_button`, `in_app_notice`. Screens use **only** these.
- **Shell:** header (logo, My trips, currency and language as readable selects); a sidebar on desktop; a bottom tab bar on
  phones (Home, Days, Map, Stays, More) with `aria-label` on icon-only tabs.
- **Questionnaire:** one step per route; Next is always enabled; errors appear only after Next or after a field is touched, under the field,
  with focus on the first problem; the draft is saved on every change; a review step with Edit links.
- **Generating:** run the draft as a background task (`background_tasks.create`), show stage progress with `ui.timer`
  polling, Cancel, and a timeout with Try again.
- **Trip home and days:** as in the redesign prompt (section 7): one day picker, cities shown in words (not colour alone), trust chips
  everywhere, everything in the chosen language.
- **Exports:** JSON trip file (versioned `{"v": 2}`, import validates and explains errors), ICS, offline HTML, offline
  text (Copy as text), PDF.
- **i18n:** every string comes from `i18n/<lang>.json`; dates, numbers and currencies through `babel`; city names in the
  interface language (Kyoto in English, Kioto in Spanish, 京都 in Japanese).

---

## 9. Phases

| Phase | Deliverables | Exit criteria |
|---|---|---|
| **0 · Inventory** | `PORTING.md` (section 1 table, filled from the code); data extracted to `data/`; golden outputs captured | Every JavaScript feature listed; golden files for 3 questionnaires |
| **1 · Skeleton** | Project structure, models, routes returning placeholder screens, theme tokens, shell, i18n loader, Dockerfile | `python -m <app>.app` runs; every route opens; ruff and mypy clean |
| **2 · Core logic** | `answers`, `engine_local`, `fix`, `trust`, `budget`, `checks`, `export` ported with unit tests | Parity tests pass against the golden files; ≥90% branch coverage in `core/` |
| **3 · Questionnaire** | 6 step pages, review, draft storage, validation | End-to-end test: complete the questionnaire at 390 px and 1280 px; back, forward and reload work on every step |
| **4 · Trip screens** | Generating (local engine + AI), trip home, days, sections, My trips | Demo Japan trip matches the original's content (cities, nights, days, budget) |
| **5 · AI** | `draft.py` with prompts, repair, batches, retry, timeout; corrections box | Mocked-AI tests for repair, short batches, timeouts and bad JSON; never breaks without a key |
| **6 · Exports and sharing** | JSON (with import), ICS, offline HTML and text, PDF; optional share link | Round-trip test: export → import gives the same trip |
| **7 · Redesign, backgrounds and edge cases** | Apply the redesign prompt fully; the destination backdrop system (section 13) for all 230 countries; phone edge cases (280 px, landscape, 200% text, LINE, Japanese keyboard, long text) | Device-matrix tests pass; contrast ≥4.5:1 in light and dark; 230/230 countries have a backdrop |
| **8 · Deploy** | Docker image, Hugging Face Spaces (or Fly.io) deploy, Codespaces config, README with "No Python on your computer?" | Live URL works on a real phone; health check passes |

---

## 10. Tests and parity checks

### 10.1 Unit tests (`tests/unit`)
Validation tables, local engine outputs, JSON repair cases (prose around JSON, code fences, trailing commas, curly quotes,
truncated arrays), night corrections, repeated-stop merging, trust downgrades, budget tiers and splits, currency
conversion with a date, plain-language checks, export round-trip, age-to-band migration, `parse_amount`, `same_place`,
`in_app_browser`, `clip`.

### 10.2 Parity tests (`tests/golden`)
For each golden input, the Python output must equal the HTML site's output for: the list of stops (city, nights, order),
the number of days, the city on each day, the budget per tier (±1 minor unit), and the labels per item. Write each
intentional difference into the test, with a link to its `DECISIONS.md` entry.

### 10.3 End-to-end (`tests/e2e`, Playwright in Python)
At 390 and 1280 px:
- complete the questionnaire and generate with the local engine;
- open the demo trip;
- change the language and currency;
- export and import;
- check that back, forward and reload work on every step;
- check there is no sideways scroll at 280 and 320 px, in landscape and at 200% text;
- with a LINE user agent: the notice and Copy as text appear;
- type amounts on a Japanese keyboard;
- in English mode, no Spanish words appear in the trip (and the reverse).

---

## 11. Definition of done
- [ ] Every row of the `PORTING.md` inventory is ported, or marked "dropped" with a reason.
- [ ] Parity tests pass, and every difference is documented.
- [ ] `ruff check .`, `mypy <app>` and `pytest -q` are all clean.
- [ ] The app runs with no API key (local engine) and with a key (AI draft).
- [ ] No hand-written JavaScript; no secrets in code; no exact ages; no passport numbers.
- [ ] All 230 countries have a backdrop; the 13 featured illustrations are reviewed; the sensitivity tests pass.
- [ ] Deployed to a live URL and checked on a real phone, in light and dark, in English and Spanish.

---

## 12. Report template (after each phase)

```markdown
# Python port · Phase <n> report

## Summary
<3–5 sentences: what works now, in plain words.>

## Ported this phase
| JavaScript feature / function | Python module | Tests | Parity |

## Checks
- ruff / mypy / pytest: <last lines>
- Parity: x/y golden cases equal (list differences and why)
- E2E: x/y flows at 390 and 1280 px

## Decisions
<numbered, one line each>

## Not done / risks
<what's left, what needs the team>
```

---

## 13. Destination backgrounds: a personal backdrop for every country

**Purpose:** the Japan trip already feels special because of its Fuji, sun and torii hero. Every destination should feel
the same way, so the traveller sees *their* country, *their* season and *their* time of day the moment a trip opens. One
**scene system** drawn in Python gives all 230 countries in the site's picker a backdrop. The 13 most-visited ones get
a hand-made illustration. Text never sits on a busy picture.

### 13.1 How a backdrop is built (layers, back to front)
1. **Sky:** a gradient from the region palette (13.4), shifted by the destination's **local time right now** (dawn, day,
   dusk, night) and by the **trip season** for that hemisphere (snow tint in winter, warm haze in summer).
2. **Sun or moon:** a soft disc in the brand colour (`--brand-mark`). By day it sits high, at dawn and dusk it sits low,
   and at night it becomes a pale moon. **Personal touch:** the disc rises a little as the trip gets closer (day 1 = full sunrise).
3. **Far layer:** the **scene** silhouette (13.2) in ink at 8–14% opacity.
4. **Near layer:** two soft land waves in the region's land colour.
5. **Motif:** only for the 13 featured countries (13.3), one simple silhouette.
6. **Route line:** the trip's cities as small dots joined by a dashed line drawn across the land: *their* route.
7. **Readable zone:** the text side always gets a solid or 85% scrim from `--bg`, so text stays readable (≥4.5:1)
   in light and dark modes. Illustrations never sit under text.

**Dark mode:** night sky (deep navy to ink), moon instead of sun, land at lower opacity, stars only above 1,000 px width.
**Reduced motion:** no drifting clouds or moving sun, just still images.

### 13.2 Scene library (25 shapes, each one SVG function)

| Scene | What it shows |
|---|---|
| `volcano` | one symmetrical cone with a snow or cloud cap, sun behind |
| `mountains` | three layered ridges fading into haze |
| `high_peaks` | jagged snow peaks with a thin cloud band |
| `alpine` | sharp peaks over a green valley and a lake |
| `hills` | soft rolling hills, a line of trees |
| `highlands` | rounded green uplands with terraces or tea rows |
| `plains` | flat horizon, wide sky, one river line |
| `steppe` | endless grass horizon, low distant hills |
| `forest` | rows of conifer or birch silhouettes |
| `rainforest` | dense layered canopy, mist between the layers |
| `savanna` | flat-topped acacia trees on a golden plain |
| `desert` | low dunes or mesas, heat-haze sky |
| `dunes` | tall curved red dunes with crisp light and shadow |
| `outback` | red earth, a single rock formation, huge sky |
| `canyon` | layered red mesas and a canyon cut |
| `salt_flat` | a mirror-flat white plain reflecting the sky |
| `coast` | cliffs or a curved bay meeting the sea |
| `islands` | small green islands on a calm lagoon, a reef line |
| `harbour` | a calm harbour with low hills; no skyline |
| `fjord` | steep walls dropping into still water |
| `lakes` | a still lake ringed by low forest |
| `river_delta` | a wide river splitting into channels across green flats |
| `waterfalls` | a broad waterfall falling into mist |
| `ice` | icebergs and a pale polar sky |
| `karst` | steep limestone towers rising from water or rice fields |

### 13.3 Featured countries (hand-made illustrations, reviewed by the team)

| Country | Illustration | Sources of truth |
|---|---|---|
| ★ Japan | Fuji, rising sun and a torii gate (the current hero, kept) | Shapes drawn from public-domain references; no copied artwork |
| ★ Vietnam | limestone karsts rising from calm water, a small wooden boat | Shapes drawn from public-domain references; no copied artwork |
| ★ France | lavender rows rolling to a hill village; the Eiffel Tower only on Paris city cards | Shapes drawn from public-domain references; no copied artwork |
| ★ Greece | white houses stepping down to a blue sea, one blue dome | Shapes drawn from public-domain references; no copied artwork |
| ★ Italy | Tuscan hills with a line of cypress trees | Shapes drawn from public-domain references; no copied artwork |
| ★ Mexico | agave fields and a stepped pyramid on the horizon | Shapes drawn from public-domain references; no copied artwork |
| ★ Peru | Andes peaks above green farming terraces | Shapes drawn from public-domain references; no copied artwork |
| ★ Portugal | Atlantic cliffs with a lighthouse; a tile-pattern band at the foot | Shapes drawn from public-domain references; no copied artwork |
| ★ South Korea | layered blue mountains with the curved eave of a hanok roof | Shapes drawn from public-domain references; no copied artwork |
| ★ Spain | white windmills on a ridge under a wide sky | Shapes drawn from public-domain references; no copied artwork |
| ★ Thailand | karst islands and a long-tail boat on a turquoise bay | Shapes drawn from public-domain references; no copied artwork |
| ★ United Kingdom | green rolling hills crossed by dry-stone walls | Shapes drawn from public-domain references; no copied artwork |
| ★ United States | red canyon mesas at golden hour | Shapes drawn from public-domain references; no copied artwork |

Rules for featured art:
- Use **landscape first**, then one simple landmark silhouette at most.
- **No people, costumes or food clichés** (no sombreros, kimono figures or conical-hat figures).
- **No flags.**
- Religious or national symbols only where the country's tourism board uses them itself (e.g. the torii). A native or
  long-time resident of that country reviews each illustration before launch.

### 13.4 Every country in the picker, by region (230)

Format: **Country** (`scene`). ★ marks a featured illustration. Each region heading gives its palette: sky colour
and land colour in light mode, plus the region's default scene.


**East Asia** · palette *Sakura dawn* (sky #F6E3DC, land #3C4150) · default `mountains` · 8 countries  
China (`karst`) · Hong Kong (`harbour`) · ★ Japan (`volcano`) · Macao (`harbour`) · Mongolia (`steppe`) · North Korea (`mountains`) · ★ South Korea (`mountains`) · Taiwan (`mountains`)

**Southeast Asia** · palette *Monsoon jade* (sky #E3EFE6, land #2F5A4A) · default `karst` · 11 countries  
Brunei (`rainforest`) · Cambodia (`plains`) · Indonesia (`volcano`) · Laos (`karst`) · Malaysia (`rainforest`) · Myanmar (Burma) (`plains`) · Philippines (`islands`) · Singapore (`harbour`) · ★ Thailand (`karst`) · Timor-Leste (`coast`) · ★ Vietnam (`karst`)

**South Asia** · palette *Saffron haze* (sky #F7E6CF, land #5A4636) · default `high_peaks` · 9 countries  
Afghanistan (`high_peaks`) · Bangladesh (`river_delta`) · Bhutan (`high_peaks`) · India (`plains`) · Iran (`desert`) · Maldives (`islands`) · Nepal (`high_peaks`) · Pakistan (`high_peaks`) · Sri Lanka (`highlands`)

**Central Asia** · palette *Steppe gold* (sky #F3EBD6, land #7A6A45) · default `steppe` · 5 countries  
Kazakhstan (`steppe`) · Kyrgyzstan (`high_peaks`) · Tajikistan (`high_peaks`) · Turkmenistan (`desert`) · Uzbekistan (`desert`)

**Middle East & Caucasus** · palette *Desert rose* (sky #F5E3D3, land #B07A52) · default `desert` · 18 countries  
Armenia (`mountains`) · Azerbaijan (`mountains`) · Bahrain (`desert`) · Cyprus (`coast`) · Georgia (`mountains`) · Iraq (`river_delta`) · Israel (`coast`) · Jordan (`desert`) · Kuwait (`desert`) · Lebanon (`coast`) · Oman (`desert`) · Palestine (`hills`) · Qatar (`desert`) · Saudi Arabia (`desert`) · Syria (`plains`) · Türkiye (`coast`) · United Arab Emirates (`desert`) · Yemen (`desert`)

**Nordic & Arctic** · palette *Aurora* (sky #E3ECF2, land #3E5566) · default `fjord` · 12 countries  
Denmark (`coast`) · Estonia (`forest`) · Faroe Islands (`fjord`) · Finland (`lakes`) · Greenland (`ice`) · Iceland (`volcano`) · Ireland (`hills`) · Latvia (`forest`) · Lithuania (`forest`) · Norway (`fjord`) · Sweden (`lakes`) · ★ United Kingdom (`hills`)

**Western Europe** · palette *Linen* (sky #EEEAE2, land #56614F) · default `hills` · 9 countries  
Austria (`alpine`) · Belgium (`plains`) · ★ France (`hills`) · Germany (`forest`) · Liechtenstein (`alpine`) · Luxembourg (`hills`) · Monaco (`coast`) · Netherlands (`plains`) · Switzerland (`alpine`)

**Southern Europe** · palette *Terracotta* (sky #F6E6D8, land #8C5A3C) · default `coast` · 16 countries  
Albania (`coast`) · Andorra (`alpine`) · Bosnia & Herzegovina (`mountains`) · Croatia (`coast`) · Gibraltar (`coast`) · ★ Greece (`islands`) · ★ Italy (`hills`) · Malta (`coast`) · Montenegro (`coast`) · North Macedonia (`lakes`) · ★ Portugal (`coast`) · San Marino (`hills`) · Serbia (`hills`) · Slovenia (`alpine`) · ★ Spain (`plains`) · Vatican City (`hills`)

**Eastern Europe** · palette *Birch* (sky #ECECE6, land #4F5B4A) · default `forest` · 10 countries  
Belarus (`forest`) · Bulgaria (`mountains`) · Czechia (`hills`) · Hungary (`plains`) · Moldova (`forest`) · Poland (`forest`) · Romania (`mountains`) · Russia (`forest`) · Slovakia (`mountains`) · Ukraine (`plains`)

**North Africa** · palette *Sahara* (sky #F7E7CF, land #C08A4E) · default `desert` · 6 countries  
Algeria (`desert`) · Egypt (`desert`) · Libya (`desert`) · Morocco (`desert`) · Sudan (`desert`) · Tunisia (`coast`)

**West Africa** · palette *Harmattan* (sky #F5E6D2, land #8A6A3A) · default `savanna` · 17 countries  
Benin (`savanna`) · Burkina Faso (`savanna`) · Cape Verde (`islands`) · Côte d’Ivoire (`savanna`) · Gambia (`river_delta`) · Ghana (`coast`) · Guinea (`highlands`) · Guinea-Bissau (`savanna`) · Liberia (`rainforest`) · Mali (`desert`) · Mauritania (`desert`) · Niger (`desert`) · Nigeria (`savanna`) · Senegal (`coast`) · Sierra Leone (`coast`) · St. Helena (`islands`) · Togo (`savanna`)

**Central & East Africa** · palette *Rift green* (sky #E8EFDF, land #4E6A3A) · default `savanna` · 28 countries  
Burundi (`lakes`) · Cameroon (`rainforest`) · Central African Republic (`savanna`) · Chad (`desert`) · Comoros (`islands`) · Congo - Brazzaville (`rainforest`) · Congo - Kinshasa (`rainforest`) · Djibouti (`desert`) · Equatorial Guinea (`rainforest`) · Eritrea (`desert`) · Ethiopia (`highlands`) · Gabon (`rainforest`) · Kenya (`savanna`) · Madagascar (`rainforest`) · Malawi (`lakes`) · Mauritius (`islands`) · Mayotte (`islands`) · Mozambique (`coast`) · Réunion (`volcano`) · Rwanda (`highlands`) · São Tomé & Príncipe (`islands`) · Seychelles (`islands`) · Somalia (`coast`) · South Sudan (`savanna`) · Tanzania (`volcano`) · Uganda (`lakes`) · Zambia (`waterfalls`) · Zimbabwe (`waterfalls`)

**Southern Africa** · palette *Ochre* (sky #F4E5D2, land #9A6A3E) · default `savanna` · 6 countries  
Angola (`savanna`) · Botswana (`river_delta`) · Eswatini (`highlands`) · Lesotho (`highlands`) · Namibia (`dunes`) · South Africa (`coast`)

**North America** · palette *Big sky* (sky #E4ECF4, land #4D5A6A) · default `mountains` · 5 countries  
Bermuda (`islands`) · Canada (`lakes`) · ★ Mexico (`desert`) · St. Pierre & Miquelon (`coast`) · ★ United States (`canyon`)

**Central America** · palette *Cloud forest* (sky #E2EEE4, land #2F5F45) · default `rainforest` · 7 countries  
Belize (`coast`) · Costa Rica (`volcano`) · El Salvador (`volcano`) · Guatemala (`volcano`) · Honduras (`rainforest`) · Nicaragua (`volcano`) · Panama (`rainforest`)

**Caribbean** · palette *Lagoon* (sky #DFF1F1, land #2E6F73) · default `islands` · 26 countries  
Anguilla (`islands`) · Antigua & Barbuda (`islands`) · Aruba (`islands`) · Bahamas (`islands`) · Barbados (`islands`) · British Virgin Islands (`islands`) · Caribbean Netherlands (`islands`) · Cayman Islands (`islands`) · Cuba (`islands`) · Curaçao (`islands`) · Dominica (`islands`) · Dominican Republic (`islands`) · Grenada (`islands`) · Guadeloupe (`islands`) · Haiti (`islands`) · Jamaica (`islands`) · Martinique (`islands`) · Montserrat (`islands`) · Puerto Rico (`islands`) · Sint Maarten (`islands`) · St. Kitts & Nevis (`islands`) · St. Lucia (`islands`) · St. Vincent & Grenadines (`islands`) · Trinidad & Tobago (`islands`) · Turks & Caicos Islands (`islands`) · U.S. Virgin Islands (`islands`)

**South America** · palette *Andes* (sky #E9EBF2, land #4A4E66) · default `high_peaks` · 14 countries  
Argentina (`high_peaks`) · Bolivia (`salt_flat`) · Brazil (`rainforest`) · Chile (`high_peaks`) · Colombia (`highlands`) · Ecuador (`volcano`) · Falkland Islands (Islas Malvinas) (`coast`) · French Guiana (`rainforest`) · Guyana (`rainforest`) · Paraguay (`plains`) · ★ Peru (`high_peaks`) · Suriname (`rainforest`) · Uruguay (`coast`) · Venezuela (`waterfalls`)

**Oceania** · palette *Reef* (sky #DDEFF3, land #2D6670) · default `islands` · 23 countries  
American Samoa (`islands`) · Australia (`outback`) · Cook Islands (`islands`) · Fiji (`islands`) · French Polynesia (`islands`) · Guam (`islands`) · Kiribati (`islands`) · Marshall Islands (`islands`) · Micronesia (`islands`) · Nauru (`islands`) · New Caledonia (`islands`) · New Zealand (`alpine`) · Niue (`islands`) · Norfolk Island (`islands`) · Northern Mariana Islands (`islands`) · Palau (`islands`) · Papua New Guinea (`rainforest`) · Samoa (`islands`) · Solomon Islands (`islands`) · Tonga (`islands`) · Tuvalu (`islands`) · Vanuatu (`islands`) · Wallis & Futuna (`islands`)

### 13.5 More personal touches
- **The title uses their words:** "Ana's Japan · 19 Dec – 4 Jan" (the organiser's nickname plus the destination), never
  "Viaje a Japón 2026–2027" in English mode.
- **Local time shows in the sky.** A small caption reads "It's 21:40 in Tokyo now", so the backdrop is night in Tokyo while it's
  afternoon at home.
- **The season matches the trip month:** in Japan, cherry blossom petals in late March to early April, red maple in
  November, snow from December to February. In the southern hemisphere the seasons flip.
- **My trips cards** show a small version of each trip's backdrop, so people recognise their trips at a glance.
- **Questionnaire step 1:** when a country is picked, its backdrop fades in behind the step header (a 300 ms fade, or none with reduced
  motion), a small "this one's yours" moment.

### 13.6 Sensitivity rules (non-negotiable)
- **Neutral by design:** territories with disputed status (for example Palestine, Taiwan, the Falkland Islands / Islas Malvinas, which the site lists with both names)
  use **their region's neutral landscape**, with no symbols and no maps of borders. Keep the names exactly as the country list
  provides them.
- **Travel advice:** never put a cheerful hero on a country under an official "do not travel" advisory. Do **not** hard-code which countries
  those are. Keep a small `advisories.json` with the source (e.g. UK FCDO, US State Department, Japan MOFA), the level and the check
  date. When a country is listed there, show the neutral landscape and a banner: "Check your government's travel advice before
  planning", with links to the official sites. Re-check every 30 days.
- **No flags, no maps of borders, no people,** anywhere in backgrounds.

### 13.7 How to build it in Python
- `data/countries.json`: one record per country: `code` (ISO 3166-1 alpha-2), `name` (en, es, ja), `region`,
  `scene`, `featured` (bool), `hemisphere` (N/S, for seasons), `tz` (the capital's IANA time zone, for the sky).
- `data/regions.json`: the 18 palettes (sky and land colours for light and dark), checked for contrast with the scrim.
- `ui/scenes.py`:

```python
def backdrop(country: Country, *, now_utc: datetime, trip_month: int | None, dark: bool,
             route: list[tuple[float, float]] | None, days_to_go: int | None, width: int) -> str:
    """Return one inline SVG string (≤15 KB) built from the layers in 13.1. Pure function: no I/O."""
```

  Featured countries call their own `motif_<code>()` function. Every scene is one `scene_<name>(w, h, ink, opacity)` function
  returning SVG paths.
- Cache by `(code, sky phase, season, dark, width bucket)` in a dictionary limited to 512 entries.
- Used on: landing (the visitor's last-viewed country, else Japan), questionnaire step 1, generating screen, trip home hero, My trips cards,
  share preview image.

### 13.8 Tests
- **Coverage:** every one of the 230 countries in `countries.json` has a region, a scene and a time zone; the countries in `countries.json` exactly equal the names in the picker.
- **Size and speed:** every backdrop is ≤15 KB and renders in under 5 ms; all 25 scenes render at 280, 390 and 1280 px.
- **Readability:** a contrast test puts the hero title over the scrim on every region palette, in light and dark, and requires ≥4.5:1.
- **Time and season:** the sky phase is correct for 4 fixed UTC times in Tokyo, Lima and Reykjavík; southern-hemisphere seasons
  flip (Peru in July = winter).
- **Snapshots:** the 13 featured countries in light and dark, checked by eye by a team member.
- **Sensitivity:** a test fails if any backdrop contains a `<text>` element, a flag colour set named in data, or a
  country listed in `advisories.json` with a non-neutral scene.

