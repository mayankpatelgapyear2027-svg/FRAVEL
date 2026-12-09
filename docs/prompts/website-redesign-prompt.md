# Website Redesign Prompt: from "AI Travel Planner" to a market-ready product

*Version 1.0 · 8 December 2026 · Subject: https://creadordeviajes.netlify.app/ · Written for Claude as a designer and front-end engineer*

> **How to use this file:** paste the whole file into one message to Claude, in a session that has the website's
> source code (the Netlify project) or can open it. Claude should do the work in the phases of section 10 and
> send back the report in section 12 after each phase.
> Everything in section 1 comes from a hands-on review of the live site on 8 Dec 2026 (desktop, a 390 px phone
> frame, and a dark-mode browser).

---

## Contents
0. Mission, role and working method
1. What the site is today: research findings
2. Design principles (carried over from FRAVEL)
3. Visual identity
4. Design system: tokens
5. Components
6. Microcopy rules
7. Key screens: redesign specs
8. Mobile, edge cases and accessibility
9. Trust, privacy and honesty
10. Roadmap: phases, deliverables, exit criteria
11. Testing and quality bar
12. Report template
13. Decisions the team must make first

---

## 0. Mission, role and working method

### 0.1 Mission
Turn the current prototype into a website a first-time traveller can trust and finish without help. They should land, understand
the promise in 5 seconds, answer the questionnaire without feeling scolded, and get a trip in **one language**,
with **readable controls**, in **light or dark mode**, on **any phone**.

> **North-star sentence:** *"I told it how I like to travel, and it gave me a plan I believe, in my language,
> on my phone, without surprises."*

### 0.2 Your role
You are three people at once:
- **Brand and UI designer:** one identity, used with intention, where every colour has a single meaning.
- **UX writer:** one calm voice, plain words, no internal jargon.
- **Front-end engineer:** accessible, fast and responsive markup, with real URLs and tests.

### 0.3 How to work
1. **Read first.** Get the site's source. List the files, the framework or lack of one, how routing works (it uses hash
   routes such as `#dias`), how state is saved (`localStorage`), and where the copy and translations live.
2. **Reproduce** every issue in section 1 before fixing it. If one no longer happens, say so.
3. **Tokens before screens.** Build the design tokens (section 4) and components (section 5) first, then rebuild the
   screens (section 7) only from them. No one-off colours, sizes or spacings.
4. **One phase at a time** (section 10). At the end of each phase, run the checks in section 11, look at the screenshots
   yourself, and report.
5. **Never invent facts.** Prices, visa rules, opening hours and flight data keep their trust labels (Verified /
   Estimated / Pending) and sources. A redesign must not make a guess look like a fact.

---

## 1. What the site is today: research findings

### 1.1 Inventory

| Area | What exists |
|---|---|
| Name and brand | The header says "AI Travel Planner" (red dot plus text). The domain says *creadordeviajes*. The copy mentions "Trip Creator". The team's product is FRAVEL. That's **four names**. |
| Landing | Hero "Your Journey Starts Here"; sub-line "Tell us how you love to travel…"; **Create my trip** (coral button); "See the example: trip to Japan →"; "Carry on where I left off" once a draft exists. Illustration of Mt Fuji, sun and torii. Three step cards: Answer the questionnaire / Review your profile / We generate your trip. A box titled "How it works inside" with developer notes. No footer. |
| Header | My trips · **EUR ▾** · **EN ▾**; "Saved in this browser". |
| Questionnaire | 6 steps: Destination · Dates & route · Travellers · Style & budget · Accommodation & transport · Your profile. A country grid of ~250 flags; popular chips; flight yes/no; departure city, month, days; a city multi-select; free text. |
| Trip workspace | Sidebar: Home, Itinerary, Map & route, Accommodation, Transport, Budget, Food & experiences, Bookings, Practical info, Edit answers and regenerate, Download PDF, Printable version, Export trip file, Share. On phones: a bottom tab bar (Home, Days, Map, Hotels, More). |
| Trip home | Countdown (days, hours, minutes), Up next, Quick access (hotel, route), cities with nights, itinerary summary, travellers table, highlights, "Decisions made for you", "Automatic check" (codes R1, R7, G4, P6, R5). |
| Itinerary | Two month calendars **plus** a day strip **plus** a day card (three ways to pick a day); filter chips (All, Visits, Food, Transport, Logistics); timeline with type and trust chips. |
| Design tokens found | `--bg #FBF9F5/#121212`, `--ink #1A1A1A/#F1EEE8`, `--red #B7282E/#E0565B`, green, ochre, blue; Zen Kaku Gothic New (900) for headings, Noto Sans for body. The `light-dark()` colour pairs are a good base. |

### 1.2 What already works (keep it)
- **A warm, Japanese-flavoured look** with a strong headline and a memorable hero illustration.
- **A clear 3-step promise** (answer → review → generate) and a **review step before generating**.
- **A trip home that answers "what's next?"**: the countdown, Up next and Quick access are the right idea.
- **Trust labels with a key** (Verified / Estimated / Pending) and a line saying there's no live search.
- **"Carry on where I left off"**, and drafts saved in the browser.
- **A bottom tab bar on phones**, with no sideways scrolling at 390 px.

### 1.3 Issues found (each with severity and evidence)

| # | Issue | Severity | Evidence |
|---|---|---|---|
| I1 | **Currency and language pills are unreadable in dark mode** | High | `EUR ▾` and `EN ▾` are #1A1A1A text on #242321 = **1.11:1** contrast (minimum 4.5:1). These are the two controls an international user needs first. |
| I2 | **Mixed theme in dark mode** | High | The page background switches to #121212, but the hero keeps a hard-coded light illustration and dark text, so a light block floats on a dark page. The rest of the landing is dark. |
| I3 | **The main button fails contrast** | High | White on #E0565B (the dark-mode red, also used in light mode for the button) = **3.72:1**. On every screen, the most important button is the hardest to read. |
| I4 | **Mixed languages** | High | Interface in English, trip content in Spanish: "Viaje a Japón", "Sáb 19 dic", "6 noches", "viajeros", "Kioto", "Tokio", "Llegada a Tokio". The city list in English mode says "Kioto" and "Tokio". Route hashes are Spanish (`#dias`). |
| I5 | **Errors before the user does anything** | High | Step 1 opens with "Needs fixing · Choose which country…" and "Fix 1 thing to continue" in red. Step 2 shows 2–4 red boxes and red-bordered empty fields before any input, including errors for fields that aren't on screen yet. It feels like being scolded. |
| I6 | **Four names, no clear brand** | High | "AI Travel Planner" (generic and unbrandable), *creadordeviajes*, "Trip Creator", FRAVEL. No logo beyond a dot. |
| I7 | **Developer copy shown to users** | Medium | "How it works inside: With Claude connected… local engine… marks everything else as Pending"; "Verified flights will come with the full website"; check codes R1, R7, G4, P6, R5. |
| I8 | **Red means three things** | Medium | Brand, the main action, *and* "Pending" / errors all use the same red, so a pending item looks like an error and the main button looks like a warning. |
| I9 | **The voice switches between "I" and "we"** | Medium | "I'll suggest one", "I don't search flights live" sit next to "We generate your trip" and "Tell us…". |
| I10 | **No page landmarks; headings skip a level** | Medium | No `header`, `main` (on the landing), `nav` or `footer`; the landing goes h1 → h3. Links ("See the example") are built as buttons. |
| I11 | **Questionnaire steps have no URLs** | Medium | The address stays `/` through all 6 steps, so a phone's back button leaves the site instead of going back one step. Reloading the home address jumps straight back into step 2. |
| I12 | **Three ways to pick a day** | Medium | Two month calendars, a day strip and a day card on the same screen. City is shown only by coloured underlines (colour alone). |
| I13 | **Exact ages and placeholder names** | Medium | The travellers table lists ages 15–60 and "Persona 1–6". The exact age of a 15-year-old is shown on screen. |
| I14 | **Heavy country picker** | Low | ~250 flags rendered at once below 12 popular chips; on phones it's a long scroll before "Next". |
| I15 | **Fonts may not load** | Low | Several Noto Sans faces were reported "unloaded"; Google Fonts is a single point of failure, and a privacy issue in the EU. |
| I16 | **Small tap targets on phones** | Low | The trip-title back link is 22 px tall; icon buttons are 38 px (minimum 44 px). |
| I17 | **No footer, legal or trust pages** | Medium (for launch) | No About, Privacy, Terms, contact or "how we check facts" page. A market launch needs them. |

---

## 2. Design principles (carried over from FRAVEL, non-negotiable)

1. **Calm, honest, precise.** Warm paper, soft depth, one loud colour per screen. Real numbers, real dates.
2. **One colour, one meaning.** Brand vermilion is for the main action and the brand mark only. Status colours are
   separate and always come with an icon and words.
3. **Trust is visible.** Every fact shows where it came from (our checked list / suggested by AI / you added this) and how
   sure we are (Verified / Estimated / Pending / Check it yourself).
4. **The safe choice is the default.** Confirmations focus the safe button first; nothing is paid or deleted by accident.
5. **Never scold.** Show errors after the user acts, next to the field, in plain words that say what to do.
6. **One language at a time.** The interface *and* the trip content follow the chosen language.
7. **Phones first.** Design for a 390 px phone on station Wi-Fi, often inside LINE or Instagram; then scale up.
8. **Collect less.** Nicknames, not names; age bands, not ages; data on the device unless the user chooses to share.

---

## 3. Visual identity

### 3.1 Name
Pick **one** name before any design work (see section 13). The recommendation is:
- **FRAVEL** as the product brand: short, ownable, works in every language, and is already used by the team.
- **"Travel made easy, honestly"** as the English tagline, and **"Viajar fácil, con honestidad"** in Spanish.
- Retire "AI Travel Planner" (generic, can't be trademarked, and leads with the technology instead of the benefit) and "Trip
  Creator". If the team keeps *Creador de Viajes*, use it everywhere, including the header and `<title>`.

### 3.2 Personality
- **Calm:** the plan is handled, so you can breathe.
- **Honest:** we tell you what we checked and what we didn't.
- **Precise:** times, prices and distances you can act on.

### 3.3 Logo
A rising sun over a horizon line, set on an ink tile (as in the FRAVEL prototype). It reads as "Japan", "a new day"
and "a plan", and still works at 16 px. Supply: a 32 px mark, a horizontal lockup (mark plus wordmark), a favicon, an
apple-touch-icon and a monochrome version. Never put the mark on red.

### 3.4 Illustration
- Keep the Fuji, sun and torii hero as the signature, rebuilt as **one SVG with token colours**, so it has real **light and
  dark versions** (sun in brand vermilion; mountains in ink at low opacity; dark mode with a night sky and a soft sun).
- On phones, the illustration sits **behind and below** the headline, never under the text. Crop it from the right; keep
  the sun and torii visible.
- Use the same line weight and corner radius for spot illustrations in empty states (no trips yet, offline, error).
- **No stock photos** of people. Use photos of places only with credit and a licence.

---

## 4. Design system: tokens

Use CSS custom properties with `light-dark()` (the site already uses it). Every pair below must pass WCAG AA (4.5:1 for text,
3:1 for large text and UI). These values were measured in the FRAVEL prototype.

### 4.1 Colour

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | #FAF7F2 | #111214 | Page (washi paper / night) |
| `--surface` | #FFFFFF | #1A1B1F | Cards |
| `--surface-2` | #F3EEE6 | #23252A | Inputs, panels, chips |
| `--line` / `--line-2` | #E6E0D6 / #D6CEC1 | #2E3036 / #3C3F46 | Borders |
| `--ink` / `--ink-2` | #16181D / #5C5F66 | #F2EFE9 / #A9ACB3 | Text / secondary text |
| `--brand` / `--on-brand` | **#C0391B** / #FFFFFF (5.47:1) | **#F08A6C** / #1A0D08 | Main action, brand mark only |
| `--brand-strong` / `--brand-soft` | #9E2E14 / #FBE9E3 | #F5A68E / #33201A | Hover, selected backgrounds |
| `--ok` / `--ok-bg` | #24643F / #E4F1E8 | #86D0A2 / #16271C | Verified, approved, all clear |
| `--info` / `--info-bg` | #2346A0 / #E6ECFA | #9DB6F5 / #172036 | Estimated, tips, links |
| `--warn` / `--warn-bg` | #7A4E00 / #FBEFD6 | #EDC062 / #2E2413 | **Pending**, money at risk, old checks |
| `--danger` / `--danger-bg` | #A1173A / #FBE5EA | #F590A8 / #3A1820 | Real errors, closed, refused. A cooler raspberry, never the brand red. |

Rules:
- **Pending is amber (warn), not red.** Red is reserved for errors and for things that are blocked.
- At most **one** brand-coloured element on a screen.
- Status always pairs **icon + words + colour**.
- A **dark mode where everything is dark**, hero included. No hard-coded colours anywhere outside the tokens.

### 4.2 Typography (rem, so phone text-size settings work)

| Style | Font | Size / line-height | Use |
|---|---|---|---|
| Display | Zen Kaku Gothic New 900 | 2.5rem/1.1 (clamp 2–3.5rem) | Landing hero only |
| H1 | Zen Kaku Gothic New 900 | 1.875rem/1.2 | One per page |
| H2 | Zen Kaku Gothic New 700 | 1.25rem/1.3 | Card and section titles |
| H3 | Zen Kaku Gothic New 700 | 1rem/1.35 | Sub-sections |
| Body | Noto Sans 400 | 1rem/1.5 | Everything else |
| Small | Noto Sans 400 | 0.875rem/1.45 | Secondary text |
| Caption | Noto Sans 500 | 0.8125rem/1.4 | Sources, "checked on" |
| Overline | Noto Sans 700, +8% tracking, uppercase | 0.75rem | Labels above titles |
| Numerals | tabular figures | n/a | Money, times, countdown |

Self-host both fonts (subset Latin, Japanese and Spanish), use `font-display: swap`, and give system fallbacks. Headings never go below
Body size.

### 4.3 Spacing, shape, depth, motion
- **Spacing:** a 4 px base: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64. Card padding 16 on phones and 24 on desktop; 16 between cards; page edges 16 on phones and 32 on desktop.
- **Radius:** 8 for chips, 12 for buttons and inputs, 20 for cards, 28 for the hero, and full rounding for pills.
- **Depth:** 1 px line + soft shadow `e1`; dialogs `e2`. Never more than two depth levels on a screen.
- **Motion:** 150–250 ms, ease-out; sheets slide up on phones. Under `prefers-reduced-motion: reduce`, no motion.
- **Touch targets:** at least 44 × 44 px; a 3 px visible focus ring in brand colour.

---

## 5. Components (build each once, with every state)

For every component: default, hover, active, focus-visible, disabled, loading and error states; light and dark;
English and Spanish; 280 px and desktop.

| Component | Spec |
|---|---|
| **Button** | Primary (brand, one per screen), Secondary (outline), Tertiary (text link), Danger (raspberry, for delete only). Height 44 (sm 38). Label = a verb that says the result ("Create my trip", "Book this", "Save"). |
| **App header** | Logo lockup · My trips · **Currency** and **Language** as readable selects with a visible label or `aria-label` and ≥4.5:1 contrast. On phones these move into a "Settings" sheet. |
| **Footer** | About · How we check facts · Privacy · Terms · Contact · language and currency · © year. |
| **Stepper** | Six steps, each with its own URL (`/plan/destination`, `/plan/dates`…). Shows the current step, the done steps (tick) and the remaining ones; tapping a done step goes back to it. On phones: "Step 2 of 6 · Dates & route", with a thin progress bar. |
| **Choice card** | A big tappable card with a title and a one-line hint (flight yes/no, travel style). It acts as a radio button. |
| **Field** | Label above, hint below, error below the hint **only after the field is touched or the step is submitted**. `aria-invalid` and `aria-describedby`. Inputs at 16 px so iPhones don't zoom in. |
| **Country picker** | A search box first; 12 popular choices as chips; the full list grouped A–Z and **virtualised or loaded on demand**; type-ahead in any language (Japón, Japan, 日本). |
| **City picker** | Chips you can add or remove, plus "Add a city". Names in the interface language (Kyoto, not Kioto, in English). |
| **Trust chip pair** | Origin (checked list / suggested by AI / you added this) + certainty (Verified ✓ green · Estimated ~ blue · Pending ⏳ amber · Check it yourself ! amber). Tapping one shows the source and the check date. |
| **Countdown** | Days, hours, minutes in tabular numbers, with one plain sentence below ("Until Ana lands in Narita, Sat 19 Dec, 12:00 Japan time"). |
| **Next-step card** | Exactly one recommended next action, with a reason and one button. |
| **Day picker** | **One** control: a scrollable day strip (date, day name, city label **in text**). The month view is optional, behind a "Calendar" button. |
| **Timeline item** | Time, title, duration, type chip, trust chip, a price if any, and a "Map" link. Long names clamp to 2 lines with tap to expand. |
| **Stat tile** | Icon tile + label + value + one-line footnote. Swipeable row on phones. |
| **Banner** | Info / success / warning / danger, always with an icon, never colour alone. |
| **Bottom sheet / dialog** | A sheet on phones, a centred dialog on desktop; the safe button focused first; the back button closes it. |
| **Toast** | Short confirmations ("Saved", "Link copied"), with an action when useful ("Undo", "Copy link"). |
| **Empty state** | An illustration, one sentence and one button ("No trips yet. Create your first trip."). |
| **Skeleton / progress** | Generating a trip shows named stages ("Choosing cities… Planning days 1–7… Checking prices"), **Cancel**, and a timeout with Try again. |

---

## 6. Microcopy rules

**Voice:** a calm friend who has done this trip before. Always **"we"**, never "I" (I9). Plain words, at about a
12-year-old's reading level.

| Rule | Do | Don't |
|---|---|---|
| Say what happened, then what to do | "Choose a country to continue." (shown after tapping Next) | "Needs fixing · Fix 1 thing to continue" (shown on arrival) |
| No internal jargon | "We'll mark prices as estimates until you book." | "With Claude connected… local engine… Pending" · "R7" · "G4" |
| Name things for the user | "Japanese New Year: many museums close from 29 Dec to 3 Jan." | "R7 Japanese New Year…" |
| Numbers first, in their currency | "¥442,447 per person (≈ €2,520)" | "per person, estimated (balanced)" |
| Buttons say the result | "Create my trip" · "See day 1" · "Book on Booking.com" | "Submit" · "OK" · "Click here" |
| Be honest about limits | "We don't search live prices yet. Prices are estimates." | "Verified flights will come with the full website." |
| One language at a time | Every string, date, city and month in the chosen language | "Day 1 · Sáb 19 dic · Llegada a Tokio" in English mode |
| Never colour alone | "Pending ⏳" on amber | A red label with no icon |
| Safe default | "Keep it" focused; "Delete trip" secondary | A red "Delete" that has focus |

Rewrite these now:
- the landing's "How it works inside" box becomes **"How we plan your trip"**, written as user benefits;
- the "Automatic check" codes become **plain-language headings**;
- "Decisions made for you" becomes **"Things we decided, and you can change"**, with an **Edit** link on each.

---

## 7. Key screens: redesign specs

For each screen, deliver phone (390) and desktop (1280) designs in light and dark, plus the coded screen.

### 7.1 Landing (`/`)
- **Order:** header → hero (headline, one-line promise, **Create my trip** as primary, **See an example trip** as secondary)
  → 3 steps → **why you can trust it** (checked facts with dates, AI ideas checked on a map, your data stays on your
  device) → example trip preview (a real screenshot of the trip home) → FAQ (cost, accounts, languages, what's checked)
  → footer.
- **Headline options to test:** "Your Japan trip, planned in minutes, and honest about what's checked." Keep
  "Your Journey Starts Here" only if testing says so; it's generic.
- **Acceptance:**
  - Fully dark in dark mode.
  - The main button passes 4.5:1.
  - The hero text never overlaps the illustration at 280–1440 px.
  - Largest content loads in under 2.5 s on 4G.

### 7.2 Questionnaire (`/plan/…`, 6 steps)
- One question group per screen. **Next** is always enabled. Tapping it with something missing scrolls to the first
  problem, focuses it and shows the message there. There is no error summary on arrival.
- **Step 1 Destination:** search first, then popular chips; the full list collapsed under "All countries".
- **Step 2 Dates & route:** flight yes/no choice cards. Show the "No, find me one" fields only after that choice. Month
  picker; "How many days" with a stepper (−/+); cities as chips; "Suggest them for me" as a toggle.
- **Steps 3–5:** travellers by nickname and age band; style and budget as visual cards with example prices
  in the chosen currency; accommodation and transport as cards.
- **Step 6 Your profile:** a readable summary with **Edit** links back to each step, and a single **Create my trip**.
- Each step's URL works with back, forward and reload; the draft is saved after every change.
- **Acceptance:**
  - No red appears before the user acts.
  - Back goes one step back.
  - It reads correctly in English and Spanish, with no mixed words.

### 7.3 Generating (`/plan/creating`)
- Named stages with progress, an honest time estimate, **Cancel**, and a 120-second timeout with **Try again**.
- If generation fails part-way, show what's ready and mark the rest **Pending**. Never show a blank screen.

### 7.4 Trip home (`/trip/:id`)
- **Order:** hero (title, dates, cities, countdown + one sentence) → **one Next-step card** → stat tiles (budget per
  person, days and nights, things to check) → quick access (tonight's hotel, today's route) → cities → "Things we
  decided, and you can change" → "Good to know" (former Automatic check, in plain words) → travellers by nickname and
  age band.
- **Acceptance:** everything in the chosen language; no internal codes; no exact ages.

### 7.5 Itinerary (`/trip/:id/days/:n`)
- One day picker (strip); each day card has its city in words, cost, distance on foot, time in transit and tonight's stay;
  filter chips; timeline items with trust chips.
- Swipe left and right between days on phones; each day has its own URL.

### 7.6 Budget, Bookings, Accommodation, Transport
- Budget: per person and per group, by category, in the chosen currency (yen shown alongside when the destination is Japan).
  An Estimated badge on everything not booked.
- Bookings: what's booked versus to book, a deadline per item, links built only on tap, "Copy link" as fallback.

### 7.7 My trips (`/trips`)
- Cards: name, dates, countdown, a small thumbnail of the route. Empty state with an illustration and **Create my trip**.
  "Saved on this device. Export a trip file to move it."

### 7.8 Trust pages
- **How we check facts:** what Verified, Estimated and Pending mean, the sources we use, the 90-day re-check rule, and how AI ideas are
  checked on a map.
- **Privacy:** what's stored (on this device), what each outside service receives, how to delete everything.
- **About, Terms, Contact.**

---

## 8. Mobile, edge cases and accessibility

Apply the 8 edge cases resolved in the FRAVEL prototype (see `claude/edge-cases-report.md`):

1. **Back button:** real URLs for steps, trip sections and days. Back closes an open sheet first; scroll position is restored.
2. **Reloads and weak signal:** the draft and trips are saved after every change, in a versioned format, recoverable if corrupt.
   Show an offline banner. Generating times out with Try again.
3. **Small screens and big text:** no sideways scroll at 280 / 320 / 390 px, in landscape or at 200% text. Text in rem.
   Hide the tab bar while the keyboard is open.
4. **Japanese names:** city and place names in the interface language. Matching treats 京都 = Kyoto = Kioto = きょうと as one
   place.
5. **Japanese keyboards:** amounts accept full-width digits, commas, ¥, 円 and 万. Enter doesn't submit while kanji is
   still being converted.
6. **LINE and Instagram in-app browsers:** a notice naming the app, and "Copy as text" or Share where downloads and PDFs fail.
7. **No silent deletes:** "Edit answers and regenerate" warns what will change and keeps the old trip until the new one is
   ready.
8. **Long text:** wraps everywhere, clamps to 2 lines, and is cut by character, never inside an emoji or kanji.

**Accessibility (WCAG 2.2 AA):**
- Use `header`, `nav`, `main` and `footer` landmarks, and headings in order (h1 → h2 → h3). Links are `<a>` elements, buttons are `<button>` elements.
- Every icon-only control has a name. Status messages are in live regions. Sheets trap focus and return it to the control that opened them.
- Colour contrast is measured in both themes, and the page is usable by keyboard alone.

**Performance budget:**
- Largest content under 2.5 s and layout shift under 0.1 on a mid-range phone over 4G.
- JavaScript under 150 KB compressed on the landing.
- Fonts self-hosted and subset.

---

## 9. Trust, privacy and honesty
- **Travellers:** nicknames ("Ana", "Dad") instead of "Persona 1". Age bands (under 6 / 6–11 / 12–17 / adult / 65+) instead of exact ages.
- **Sensitive details:** food needs, mobility and anything health-related only with an explicit yes, and deleted 30 days after the trip.
- **Plain honesty:** say that trips are saved on this device only, how to move them (export), and how to delete them.
- **Facts:** every Verified fact links to its source and check date, and anything older than 90 days shows "Checked over 90 days ago".
- **Outside links:** built only on tap, with the minimum data, and a strict referrer policy.
- **Legal wording:** never write "GDPR compliant". Write "designed to follow GDPR, APPI and DPDP principles" until a legal review is done.

---

## 10. Roadmap: phases, deliverables, exit criteria

| Phase | Time | Deliverables | Exit criteria (all must be true) |
|---|---|---|---|
| **0 · Decide** | 2–3 days | Name and tagline (§13); primary market and language order; colour scheme (Shu recommended); scope of v1 | The decisions are written in a `DECISIONS.md` |
| **1 · Fix the blockers** | Week 1 | I1, I2, I3 (contrast and dark mode), I4 (one language), I5 (no early errors), I7 (remove developer copy), I8 (Pending → amber), I11 (step URLs) | Contrast ≥4.5:1 everywhere; a full English pass with no Spanish; no red before user action; back works through all steps |
| **2 · Design system** | Week 2 | Tokens (§4), components with all states (§5), the logo set, light and dark hero SVG, microcopy guide (§6), plus a live **Design system** page in the site | Every screen uses only tokens; the component page shows every state in both themes |
| **3 · Key screens** | Weeks 3–4 | Landing, Questionnaire, Generating, Trip home, Itinerary, Budget, Bookings, My trips (§7) rebuilt from components | Each screen passes its acceptance list, at 390 and 1280 px, in light and dark |
| **4 · Mobile, edge cases, accessibility** | Week 5 | §8 in full; device matrix tests; screen-reader pass | 0 sideways scroll in the matrix; WCAG AA checks pass; 8/8 edge cases tested |
| **5 · Trust and launch readiness** | Week 6 | Trust pages (§7.8), footer, SEO (titles, descriptions, Open Graph image, `hreflang` en/es, sitemap), privacy-friendly analytics (no cookies, no personal data), error monitoring, a 404 page, favicon set | Lighthouse ≥90 for Performance, Accessibility, Best practices and SEO on landing and trip home; legal pages reviewed |
| **6 · Test with people** | Week 7 | 5–8 moderated sessions (Tokyo-bound first-timers, at least 2 in Spanish, 1 screen-reader user, 2 on a phone inside LINE); fixes | ≥80% complete "plan a 7-day Japan trip" without help, in under 10 minutes; SUS ≥ 75; no High issues open |
| **7 · Launch** | Week 8 | Release notes, monitoring, feedback link on every page, rollback plan | Error rate <1% of sessions in the first week; feedback triaged daily |

**Measures of success after launch:**
- Questionnaire completion rate.
- Time to first trip.
- The share of trips that are opened again within 7 days.
- Trust score, from a one-question survey on the trip home: "How much do you trust this plan?" (1–5).

---

## 11. Testing and quality bar
- **Device matrix:** 280 px (folded phone), 320 (iPhone SE), 375 (notch, plus the **LINE** in-app browser), 390, landscape
  (844 × 390), 200% text, offline, storage blocked, desktop 1280, all in **light and dark** and **English and Spanish**.
- **Automated tests:** no sideways scroll on any screen; contrast of every token pair; no strings left untranslated
  (a script that flags Spanish words in English mode and the reverse); no internal codes such as `/\b[RGP]\d\b/` visible; back
  and forward through the questionnaire; reload keeps the draft; Japanese and full-width input in number fields.
- **Manual checks:** keyboard only; VoiceOver on iPhone; TalkBack on Android; a real Japanese keyboard; inside the real LINE app.
- **Look at the screenshots yourself** for every key screen in both themes before you report.

---

## 12. Report template (send after every phase)

```markdown
# Redesign · Phase <n> report

## Summary
<3–5 plain sentences: what a first-time traveller now experiences.>

## Issues closed
| # | Issue | Before | After | Evidence (test, screenshot) |

## Screens
| Screen | Phone light | Phone dark | Desktop light | Desktop dark | Notes |

## Checks
- Contrast: x/y pairs ≥ 4.5:1 (list failures)
- No sideways scroll: matrix table
- Language: 0 mixed strings in en / es
- Lighthouse (landing, trip home): P / A / BP / SEO
- Automated tests: x/y

## Decisions made
<numbered, one line each>

## Open questions and risks
<what needs the team, users or a lawyer>
```

---

## 13. Decisions the team must make first

1. **Name:** FRAVEL (recommended) or Creador de Viajes. Not "AI Travel Planner".
2. **Primary market and first language:** English-first for international students in Tokyo, or Spanish-first for
   Spanish-speaking travellers to Japan? This decides the default language, the tone and the example trip.
3. **Colour scheme:** Shu vermilion (recommended), Ai indigo or Sumi ink and gold.
4. **Scope of v1:** Japan only, done properly, or Japan plus Vietnam (both already have checked data)? The recommendation is
   Japan first.
5. **Accounts:** stay account-free with device storage and export (recommended for v1), or add sign-in to sync
   between devices?

Be honest in every report. Fewer screens finished properly beat many screens with quiet gaps.
