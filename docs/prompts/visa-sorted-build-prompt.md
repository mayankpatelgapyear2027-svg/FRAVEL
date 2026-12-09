# FRAVEL — "Get your visa sorted" · Build prompt for Claude Code

> Paste this whole file into Claude Code at the root of the FRAVEL repository.
> Research snapshot: 8 December 2026. Every fact below carries its source and a trust label. Re-verify the official ones before you ship (section 10).

---

## 0. Your role and the mission

You are a senior Python engineer, a UX writer and a careful researcher working on **FRAVEL**, the trip planner already in this repository (Python 3.12+, NiceGUI, SQLModel + SQLite, pytest, Playwright for Python).

Build one new feature: a **"Get your visa sorted" page**. It should take a traveller from "do I even need a visa?" to "approved, and I know what to show at the airport", without them having to read twelve embassy PDFs, three forum threads and a scam website.

The feature is for travellers whose passports are **weak but who travel in large numbers**: Indians, Filipinos, Vietnamese, Chinese, Indonesians, and nationals of Pakistan, Bangladesh, Nigeria, Nepal, Sri Lanka, Egypt, Russia and the CIS countries. For them, the visa is the hardest part of the trip, decides whether the trip happens at all, and is where most money and time is lost.

The destinations are FRAVEL's two researched countries: **Japan** (the hard case: paper or agency applications, money proofs, a six-month lock after a refusal) and **Vietnam** (the easy case with sharp edges: an e-visa for everyone, but a port-of-entry lock, photo face-matching and scam copies of the official site).

The page must explain **all the small bits**, and say for each one where it comes from:

- which office or agency receives the application;
- the photo size;
- how many months of bank statements;
- whether to buy the ticket before the visa;
- what to do after a refusal;
- what to show on your phone at check-in.

---

## 1. Hard rules (non-negotiable, same as the rest of FRAVEL)

1. **Python only.** No hand-written JavaScript, TypeScript or JSX. The NiceGUI defaults are fine.
2. **Never invent a fact.**
   - Every rule, fee, size, deadline or URL shown to the user comes from `fravel/data/visa/*.json`.
   - Every entry has a `source` id and a `checked` date.
   - Use the trust labels already in the app:
     - `VERIFIED`: an official government page or official visa-centre page, with a date.
     - `ESTIMATED`: third-party or derived.
     - `PENDING`: the user's own, not yet confirmed.
     - `CHECK`: unknown, or depends on the mission; the app says so plainly and links the official page.
   - The existing validator must reject a VERIFIED fact without a known source. Extend it to the new files.
3. **A new label, `COMMUNITY`**, for tips from Reddit, forums and blogs.
   - Shown only in a separate, visibly different "What travellers say" panel.
   - Each tip has a link and the date it was read.
   - Never used by the rules engine. Never shown as a requirement.
4. **Privacy stays strict.** The visa page must never ask for, store or export:
   - passport numbers, full legal names, dates of birth, addresses, emails or phone numbers;
   - bank balances, salaries or tax amounts.

   The app tells the user *what the form will ask* and *what document proves it*. The user ticks "ready". The only new stored fields are the coarse categories in §4. Each new field needs a one-line "why we ask" on the privacy page.
5. **No form-filling on government sites, and no auto-submission.** FRAVEL prepares, explains, generates documents the user owns (cover letter, schedule of stay) and links the official portal. Applying is the user's action.
6. **Never recommend a paid intermediary over the official route.** Where an accredited agency is *mandatory* (China, package-tour eVISA, some missions), say so and link the official list of accredited agencies. Never link a specific commercial agency.
7. **Secrets** only in environment variables. The feature must work fully without an Anthropic key.
8. Keep all existing tests green. Add the new tests in §9.

---

## 2. Who this is for: the target countries, with the evidence

### 2.1 Why these countries

Passport strength:

- The Henley Passport Index 2026 puts Afghanistan last with about 22–23 destinations without a prior visa, followed by Syria, Iraq, Pakistan and Yemen. Source: Henley & Partners, reported by Aviation A2Z, Nov 2026, and BusinessDay, Sept 2026. `ESTIMATED` (secondary reports).
- The average passport reaches 108 destinations. India, Philippines, Vietnam, Indonesia, China, Nigeria, Bangladesh, Nepal, Sri Lanka and Egypt all sit well below the top and need a prior visa for Japan.

Visitor volumes:

- **Japan arrivals, 2025 full year** (JNTO, preliminary, published Jan 2026), visa-required or registration-required nationalities:
  - China 9,096,300
  - Philippines 885,100
  - Vietnam 678,500
  - Indonesia 640,600
  - India 315,100
  - Source: JNTO, "Number of visitor arrivals to Japan in December 2025". `VERIFIED` (official statistics).
- **Japan, 2026 so far** (JNTO, Jan–Jul 2026): China −56.3% year on year (2,486,500). India +21.7% (230,600). Philippines +4.8% (519,500). Vietnam +7.3% (448,700). Indonesia +12.1% (418,700).
- **Vietnam arrivals, 2025 full year** (General Statistics Office, via VnExpress / Vietnamnet, Jan 2026):
  - China 5.28 million
  - India 746,480
  - Russia 689,714
  - Cambodia 687,132
  - `ESTIMATED` (news reports of official data).

### 2.2 Coverage tiers (build them in this order)

**Tier A: full guide.** These have the largest visa-required volumes.

| Origin (passport) | Japan | Vietnam |
|---|---|---|
| India | Visa via JVAC/VFS. eVISA issued through VFS since 1 Apr 2024. Full checklist. | E-visa ($25 single / $50 multiple) |
| Philippines | Visa via JVAC (VFS) since 7 Apr 2025. eVISA only for designated package tours (since 15 May 2026). Full checklist. | Visa-exempt, 21 days (bilateral). Over 21 days: e-visa. Source: Vietnam National Authority of Tourism, vietnam.travel visa page ("Last updated 2026"). `VERIFIED`, re-check. |
| Vietnam (national) | Visa via JVAC/VFS or the mission for your province. eVISA only for designated package tours (15 days). | Home country |
| China (mainland resident) | Only through approved Chinese travel agencies. eVISA 15 or 30 days. Plus a current political-context notice. | E-visa |
| Indonesia | E-passport visa-waiver registration: 15 days per visit, valid 3 years, free. Otherwise visa or eVISA through the accredited route. | Visa-exempt, 14 days (bilateral). Over 14 days: e-visa. Source: vietnam.travel (VNAT). `VERIFIED`, re-check. Fix FRAVEL's existing Indonesia rule if it differs. |

**Tier B: route plus the standard checklist plus "check your mission" links.** Every other passport that needs a Japan visa. The full list, grouped by burden level, is in **Appendix A**. FRAVEL must cover all of them: no visa-required passport may fall through to "no guide".

**Tier C: passports that need no Japan visa, or only a registration.** Show "No visa needed" with any condition (ePassport, MRP, registration). Use Appendix A, group J0.

> Every passport in the world must resolve to a group in Appendix A. Add a unit test that loads `fravel/data/visa/countries.json` and fails if any ISO 3166-1 country, plus Taiwan, Hong Kong, Macao, Kosovo and Palestine, has no Japan group and no Vietnam group.

> **Residence decides the route, nationality decides the need.** For example, an Indian living in the UAE applies on Japan's eVISA site as a UAE resident, not through VFS India. The route finder must ask both.

---

## 3. What to build: the feature, screen by screen

New route: `/trip/{tid}/visa`. Add it to the sidebar as "Visa" and to the phone "More" menu. When at least one traveller needs a visa, show it as the first card on trip home during the `shaping` and `booking` phases. Also link to it from Papers & to-dos.

The page is one long, calm scroll in five numbered parts, matching the five steps the user actually lives through. Each part collapses to a one-line summary once it's done.

### Part 1: "Do you need a visa?" (the route finder)

For each traveller (the per-traveller tabs reuse the existing group model), ask in plain words. These are coarse categories, never documents:

1. **Passport country.** Already stored.
2. **Country you live in now.** New, coarse: a country name only.
3. **Purpose.** Tourism / visiting family or friends / business. Default: tourism.
4. **Is it a package tour by a travel agency?** Yes / no / not sure. This matters for the Philippines and Vietnam eVISA and for China.
5. **Who pays for the trip?** Me / a family member at home / a host or company in the destination country.
6. **Your situation.** Employed / self-employed or business owner / student / dependent on a spouse or parent / retired / not working now. Used only to pick documents.
7. **Japan only.**
   - Have you had a Japan visa and visited in the last 3 years? (This affects multiple-entry eligibility.)
   - Does your passport have the chip symbol on the cover? (Indonesia's waiver, eVISA rules.)

Output: one **Route card** per traveller. It contains:

- **Headline**, for example "You need a visa. Apply through the Japan Visa Application Centre (VFS Global) for your state."
- **Route type**, one of: `visa_free`, `waiver_registration`, `evisa_direct`, `evisa_agency`, `paper_jvac`, `paper_mission`, `paper_agency`, `evisa_vietnam`.
- **Stay allowed** (for example "up to 90 days", "15 days").
- **Entries** (single or multiple).
- **Where to apply**, with the official link.
- **Fee**, with its source, or "Fee: check with your centre" as `CHECK`.
- **Typical processing time** (labelled).
- **Apply from / apply by / latest safe** dates, computed from the trip dates (§6.3).
- **Trust chips** on every line.

If the answer is "not sure", the card shows the two possible routes side by side and the one question that decides between them.

### Part 2: "Your document checklist" (personal, generated)

Generate the list from route × situation × who pays. Every item has:

- the name the embassy uses, for example "Bank certificate (average daily balance, last 6 months)";
- what it is, in one plain sentence;
- where to get it (your bank / your employer / the tax portal / the civil registry);
- how long it usually takes to get (labelled);
- the small rules: "original, with bank stamp and signature", "issued within the last 3 months", "Form 2316 signed by employer and employee";
- a status tick (not started / getting it / ready);
- for each tick, an optional private note field (stored, max 120 characters, never exported);
- sources.

Show the **document-age clock**. Several missions say documents must be issued within 3 months of submission (MOFA checklist PDFs). When the user ticks "ready" and enters the issue *month* (a month, not a day), the item turns amber when it will be older than 3 months on the planned submission date.

### Part 3: "Your timeline" (backward from the flight)

A vertical timeline counted backward from the arrival date:

1. Start gathering documents (route-specific lead time).
2. Book the appointment. The Philippines VFS policy is that the travel date must fall within 90 days of the appointment; booking outside that window means a new appointment and a new fee (VFS Philippines, `VERIFIED`, re-check).
3. Submit.
4. Typical processing time.
5. Buffer.
6. "Latest safe" date.
7. Flight.

It uses the existing ICS export: "Add visa dates to my calendar" with a reminder one day before each.

It also shows the **booking-order guard**, a red/amber banner until the visa is approved:

> "Don't buy non-refundable flights or hotels yet. Reservations are accepted for the application."

This is backed by the VFS India Chennai checklists: "It's highly recommended not to buy a confirmed flight ticket and hotel accommodation before the visa is granted. Reservation/booking is acceptable." `VERIFIED`. It is also backed by the Nigeria embassy guidance: "You are not required to book accommodation at the time of visa application." `VERIFIED`.

Important: some checklists (VFS Mumbai, older) say "Confirmed travel booking". The rule engine must show the mission's own wording and never generalise. When sources conflict, show both and say "Ask your centre which it accepts". This conflict-rendering is a real requirement.

### Part 4: "Your application" (tracker)

A per-traveller state machine with these states:

```
not_started → preparing → appointment_booked → submitted → (more_documents_requested ↺ submitted)
          → approved → [collected / e-notice received] → travelled
          → refused → cooldown(6 months, same purpose) → can_reapply
          → withdrawn
```

Rules:

- **Japan refusal.**
  - Set `refused_on`. Compute `reapply_from = refused_on + 6 months` for the *same purpose*.
  - Show: "Japan doesn't give reasons for refusals and won't accept a new application for the same purpose within six months, except for serious humanitarian reasons" (MOFA FAQ, `VERIFIED`).
  - Then show "What usually helps next time". These are COMMUNITY/ESTIMATED tips: a stronger financial history, a clearer itinerary, an explanation letter for gaps, honesty about the previous refusal.
  - Then the trip-level consequences: cancel or hold bookings; the group can decide (link to the existing votes feature).
- **More documents requested.** Prompt: add the requested item as a custom checklist row.
- **Approved.**
  - Ask: sticker in passport, or e-notice?
  - For an e-notice: "At the airport you must show the visa issuance notice live on the internet. PDFs, screenshots and printed copies are not accepted." (MOFA eVISA page, `VERIFIED`.) Add a to-do: "Make sure you'll have mobile data or Wi-Fi at the check-in counter."
  - Remind the user: a visa doesn't guarantee entry; landing permission is decided at the port of entry (MOFA visa page, `VERIFIED`).
  - Note validity: a single-entry visa is generally valid for about 3 months from issue (`ESTIMATED`, re-check on MOFA). Warn if the trip starts after expiry.
- **Group view.** A row per traveller with the state, plus "The slowest visa sets the date: book non-refundable items only after everyone is approved."

### Part 5: "Before you fly" (day-of-travel pack)

Route-specific last checks:

- **Japan:**
  - Visit Japan Web (link to the official site; `CHECK` for whether it is required versus recommended).
  - The e-notice live-display rule.
  - The passport-validity check (existing).
  - The JESTA banner when the trip date is on or after the start date, once one is set.
- **Vietnam:**
  - E-visa printed or saved, as the traveller prefers. (Verify the official wording before stating that printing is required.)
  - **Port of entry must match the one on the e-visa.** Entering through a different port means applying again; exit can be through any designated port. (Third-party guides agree; mark `ESTIMATED` until confirmed on evisa.gov.vn.)
- **Both:** what to carry in hand luggage (copies of bookings, return ticket, proof of funds summary) as `COMMUNITY` guidance.

### Cross-cutting helpers (on the same page)

**A. Official-site guard.**

- One component that renders an official link and, next to it, the warning: "Only this address is official. Copies charge more and some steal data."
- The Vietnam list: `evisa.gov.vn` and `thithucdientu.gov.vn` (official). `evisa.xuatnhapcanh.gov.vn` is the old domain and now shows a notice. Verify all three at build time.
- A domain allowlist lives in `fravel/data/visa/official_domains.json`. Any link rendered by the visa page must come from the allowlist or from the `sources` table. Add a unit test that scans all visa JSON for URLs outside the allowlist.
- The fee test for Vietnam: "The official fee is US$25 single entry, US$50 multiple. If a site asks for more, it's not the government." Mark `ESTIMATED` until verified on evisa.gov.vn.

**B. Generated documents.** These are user-owned and downloadable. They use the trip that's already planned, so this is close to free.

1. **Schedule of stay / itinerary in Japan**, in the MOFA column layout: date, plan, contact, accommodation. Build it from the day plan and stays. Booked stays show the name the user typed. Unbooked stays show "to be confirmed" plus the area. Export as PDF (reportlab) and DOCX if `python-docx` is available; otherwise PDF only.
2. **Cover letter**, a fill-in template with placeholders the user completes outside FRAVEL. It covers: purpose, dates, cities, who pays, ties to home (job/studies/family), return date. **The app never fills in the real name or passport number.** It leaves `[Full name as in passport]` and `[Passport number]` placeholders and tells the user why.
3. **Letter of explanation**, a template for gaps (not working now, homemaker, no tax return, a previous refusal).
4. **List of visa applicants**, for groups. Nicknames and placeholders only, with the same rule as above.

**C. Photo checker.** Uses Pillow and the user's own photo, which is processed in memory and never stored.

- Checks size ratio and pixel size against the route's spec:
  - Japan application form: 45 mm high × 35 mm wide, head (top of head to jaw) 34 ± 2 mm, plain light background, taken within 6 months. Source: Embassy of Japan in Nigeria photo PDF, `VERIFIED`; same size on VFS Singapore, `VERIFIED`.
  - Some Indian centres publish 2 × 2 inch or 45 × 45 mm (VFS Mumbai, Chennai). Always show "Print the size your centre publishes" and the centre's own spec when known.
  - Vietnam e-visa portrait: 4 × 6 cm (2:3), JPG under 2 MB, and the portal runs face-match and "captured from another source" checks (third-party guides, `ESTIMATED`).
- Gives pass/warn per rule. Background check: mean brightness of the border band ≥ threshold, plus low variance. Face detection is out of scope; say "we can't check your face position, only the shape and background".

**D. "What travellers say" panel (COMMUNITY).**

- Short tips, each with a link and a read date. Never mixed into requirements.
- Visually distinct: dashed border and a "From travellers, not official" heading.
- Seed tips are in §5.6. Section 10 explains how to refresh them from Reddit.

**E. JESTA watch.** A small card on Japan routes for visa-exempt passports. Not relevant to most Tier A users, but correct for a mixed group.

- Japan's JESTA law was signed on 5 June 2026 (Law No. 32 of 2026). It starts on a date set by decree, no later than 31 March 2029. Authorization is needed for every entry. Without it, airlines will refuse boarding.
- Fee reported at about ¥3,000. Not final: `CHECK`.
- Sources: Legit.ng / ISA, and VisaVerge (reviewed 10 Nov 2026), both `ESTIMATED` until confirmed on the ISA site.
- Show the card only when the trip is after the start date. Until a start date is announced, show a "coming by 2029" note.

---

## 4. Data model (SQLModel), privacy first

Add to `fravel/models.py`:

```python
class VisaProfile(SQLModel, table=True):          # one per traveller per trip
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(index=True)
    traveller_id: str = Field(index=True)
    residence_country: str | None = None          # coarse; decides the route
    purpose: str = "tourism"                      # tourism | relatives | business
    package_tour: str = "no"                      # yes | no | unsure
    who_pays: str = "self"                        # self | family_home | host_destination
    situation: str = "employed"                   # employed | self_employed | student | dependent | retired | not_working
    prior_japan_visa_3y: bool = False
    has_epassport: bool | None = None

class VisaApplication(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(index=True)
    traveller_id: str = Field(index=True)
    destination: str
    route_id: str
    state: str = "not_started"                   # see §3 Part 4
    appointment_on: date | None = None
    submitted_on: date | None = None
    decided_on: date | None = None
    refused_on: date | None = None
    issue_form: str | None = None                # sticker | e_notice
    reference: str | None = None                 # optional, max 40 chars, user-typed, never exported in share files

class VisaDocStatus(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(index=True)
    traveller_id: str = Field(index=True)
    doc_id: str                                   # from the catalog, or "custom:<slug>"
    status: str = "todo"                          # todo | getting | ready | not_applicable
    issued_month: str | None = None               # "2027-02"; month only, for the 3-month clock
    note: str | None = None                       # ≤120 chars, private, never exported
```

- Extend `TripBundle`, `db.save/load`, cascade delete, `export.to_dict` and `from_dict`. Export **drops** `note` and `reference`.
- Extend `PERSONAL_FIELDS` and the privacy page.
- Extend the schema test that forbids personal fields, adding `balance`, `salary`, `income`, `passport_number`, `dob`.

---

## 5. Reference data (`fravel/data/visa/`): schema plus seed content

### 5.1 Files

```
sources.json            # merge into the existing sources table: id, label, url, checked, kind: official|secondary|community
official_domains.json   # allowlist
routes.json             # route definitions per (destination, nationality, residence, conditions)
documents.json          # document catalog (id → name, what, where, lead_days, rules[], sources[])
checklists.json         # (route_id, situation, who_pays) → [doc_id…]; with per-mission overrides
photo_specs.json        # per route or mission
community_tips.json     # COMMUNITY only
```

Write a pydantic model for each file. Validate:

- every `source` exists;
- `VERIFIED` only with `kind == official`;
- every URL's host is in the allowlist or the sources table;
- every route has at least one checklist;
- no orphan document ids.

### 5.2 Japan: system-wide facts (seed these)

| id | Fact | Trust | Source |
|---|---|---|---|
| jp_evisa_direct | As of 15 May 2026, residents of Australia, Brazil, Cambodia, Canada, Saudi Arabia, South Africa, Taiwan, the UK and the USA can apply for the JAPAN eVISA directly online (all residents who need a short-term visa). | VERIFIED | MOFA "Online application", mofa.go.jp/j_info/visit/visa/visaonline.html |
| jp_evisa_agency | Must apply through an accredited agency: China (nationals residing in China); Philippines and Viet Nam (nationals residing there who join a packaged tour by a designated travel agency); Hong Kong, India, Indonesia, Macau, Mongolia, South Korea (except the Jeju consulate's jurisdiction), Singapore, UAE (all residents who need a visa). | VERIFIED | same page |
| jp_evisa_type | Single-entry short-term tourism visa up to 90 days. Residents of China in China get 15 or 30 days; Viet Nam and Philippines package-tour applicants get 15 days. | VERIFIED | same page |
| jp_evisa_notice | The "Visa issuance notice" must be displayed at the airport while connected to the internet. PDF, screenshot and printed copy are not accepted. | VERIFIED | same page |
| jp_evisa_conditions | Air or sea arrival (sea limited to scheduled ferries from Busan or Shanghai); ordinary passports only; an interview may be requested; incomplete applications are cancelled without processing. | VERIFIED | same page |
| jp_refusal_6m | A new application for the same purpose within six months of a refusal is not accepted. | VERIFIED | MOFA visa FAQ, mofa.go.jp/j_info/visit/visa/faq.html; Embassy of Japan in the Philippines FAQ (A13) |
| jp_refusal_humanitarian | Exceptionally, re-application within six months may be accepted if circumstances changed significantly and travel is needed for humanitarian reasons. | VERIFIED | Embassy of Japan in Nepal visa page |
| jp_refusal_reason | Reasons for refusal are not disclosed. | VERIFIED | MOFA FAQ (re-verify the exact wording) |
| jp_visa_not_entry | A visa does not guarantee entry; landing permission is decided at the port of entry. | VERIFIED | MOFA visa top page |
| jp_doc_age | Documents prepared in Japan by an inviter or guarantor must be issued within three months of submission. | VERIFIED | MOFA single-entry checklists (e.g. files/000433641.pdf, Botswana embassy PDF) |
| jp_photo | Application-form photo 45 mm × 35 mm, head 34 ± 2 mm, no frame, plain light background, taken within 6 months. | VERIFIED | Embassy of Japan in Nigeria, ng.emb-japan.go.jp/files/100315650.pdf; VFS Singapore photo spec |
| jp_single_validity | A single-entry visa is generally valid for about three months from issue. | ESTIMATED | secondary (gyanmirai.com, citing MOFA). Promote to VERIFIED only after finding it on MOFA. |
| jp_cis_two_forms | Nationals of Russia, CIS countries and Georgia submit two application forms. | VERIFIED | MOFA checklist for CIS/Ukraine/Georgia, files/000433641.pdf |
| jp_jesta | JESTA travel authorization law signed 5 June 2026; in force on a date set by decree, no later than 31 March 2029; required for every entry by visa-exempt visitors; boarding refused without it. Fee reported ~¥3,000. | ESTIMATED (date/law), CHECK (fee) | Legit.ng (citing ISA), VisaVerge (reviewed 10 Nov 2026), Time Out Tokyo. Replace with the ISA page when found. |

### 5.3 Japan: per-origin routes (seed content)

**India (nationals residing in India): route `paper_jvac` plus `evisa_agency`.**

- Apply at the Japan Visa Application Centre (VFS Global) for your jurisdiction. The embassy and consulates don't take walk-in applications. The eVISA (single entry, tourism, up to 90 days) has been issued through VFS since 1 April 2024.
  - Embassy of Japan in India, eVISA notice (in.emb-japan.go.jp, Bengaluru and Kolkata consulate pages). `VERIFIED`.
  - Note the nuance: Indian residents do not self-apply on the eVISA website; the application goes through VFS and the visa is issued electronically. (Zurich Kotak guide citing MOFA, accessed 17 Sep 2026: `ESTIMATED`. Cross-check against the MOFA eVISA page, where India is in the agency list: `VERIFIED`.)
- **Checklists differ by centre.** Model them as mission overrides, not one list:
  - **Kolkata:** personal ITR for 3 years (or an explanation letter); personal 6-month bank statement or deposit balance certificate with original stamp and sign; hotel reservation "booking only, not confirmed"; day-to-day itinerary in the published format; flight/ship numbers and dates. VFS Kolkata checklist PDF. `VERIFIED`.
  - **Chennai:** "highly recommended not to buy a confirmed flight ticket and hotel accommodation before the visa is granted. Reservation/booking is acceptable"; last 3 years ITR; for dependants, the sponsor's ITR (or 6-month statement) plus proof of relationship. VFS Chennai checklists. `VERIFIED`.
  - **Mumbai:** cover letter stating the purpose; detailed itinerary; confirmed travel booking (older form, 2019); latest ITR plus 3-month personal bank statement; photo 2 × 2 in, 70% face, white background. VFS Mumbai CL-01, CL-02. `VERIFIED`, with a flag that the form date is old.
  - **Bengaluru:** 3-month salary bank statement for employees; a third-country visa copy if travelling on after Japan. VFS Bengaluru checklist July 2025. `VERIFIED`.
  - **Delhi:** flight schedule; itinerary with hotel and contact; latest ITR (if none, a 6-month bank statement); for students and dependants, consent plus the sponsor's ITR. VFS Delhi Tourism-Visa PDF. `VERIFIED`.
- **Fee.** Sources disagree (₹400–₹500 visa fee in secondary sources; VFS service fee separate). Store as `CHECK` with the link "Fee shown at your centre."
- **Multiple-entry (5 years, 90 days)** is possible for eligible Indians (MOFA "Application Procedures for Multiple Visa for Nationals of India"). `CHECK` the eligibility categories, then model them.

**Philippines (nationals residing in the Philippines): route `paper_jvac`, plus `evisa_agency` for designated package tours.**

- Since 7 April 2025, applications go to the Japan Visa Application Centres (VFS), replacing the accredited-travel-agency system.
  - Gulf News, May 2026, `ESTIMATED`. Confirm on the MOFA Philippines page (dated 7 Apr 2025) and the embassy page → `VERIFIED`.
  - **Make sure old "use an accredited travel agency" advice is NOT shown for individual applicants.**
- **Package-tour eVISA from 15 May 2026:** ordinary passport, resident in the Philippines, tourism only, joining a package tour by a designated agency; 15-day stay. MOFA eVISA page (`VERIFIED`) and Gulf News (`ESTIMATED`).
- **Fees** (VFS Philippines page): visa fee for Philippine nationals is gratis; VFS service fee PHP 520 per application. Book within the 90-day policy, or you'll need a new appointment and fee. `VERIFIED` (VFS official page). Re-check.
- **Documents** (embassy and VFS checklists, April 2025):
  - passport;
  - application form with photo;
  - PSA birth certificate (and marriage certificate or CENOMAR as applicable; embassy PDF mentions a Negative Certificate);
  - itinerary in Japan;
  - **bank certificate showing the average daily balance (ADB) for the last six months** (if the ADB isn't shown, a bank statement proving transactions over six months);
  - **ITR Form 2316 signed by employer and employee**;
  - certificate of employment;
  - if a guarantor in the Philippines pays: guarantee letter, proof of relationship, the guarantor's bank certificate;
  - homemakers or people not working who can't give a bank certificate or ITR: a **letter of explanation**.
  - Sources: ph.emb-japan.go.jp/files/100508281.pdf; VFS Tourism checklists, April 2025. `VERIFIED`.
- **Processing.** The embassy said it aims for 5 working days (Philstar, `ESTIMATED`).

**Viet Nam (nationals residing in Viet Nam): route `paper_jvac` or `paper_mission`, plus `evisa_agency` for package tours.**

- Individual applications go to VFS/JVAC or the Japanese mission for your province:
  - the Embassy in Hanoi covers the north, down to Gia Lai / Binh Dinh;
  - the Consulates-General in Ho Chi Minh City and Da Nang cover the rest.
  - MOFA Viet Nam page, 7 Apr 2025, `VERIFIED`. Jurisdiction table from secondary sources: `ESTIMATED`. Verify on the embassy site.
- The **registered-agency list** for package-tour eVISA is the embassy PDF (Nov 2025). Link the PDF; don't copy agency names into the app.
- Multiple-entry for nationals of Indonesia, the Philippines and Viet Nam: up to 30 days per stay, with eligibility categories (MOFA PDF files/000433548.pdf). Model eligibility as `CHECK` until it's parsed.

**China (nationals residing in mainland China): route `paper_agency` or `evisa_agency`.**

- Only through approved Chinese travel agencies. Individual tourists prepare their own itinerary and lodge it through the agency. For multiple-entry, the agency must arrange the first visit's itinerary and accommodation. MOFA China page, `VERIFIED`.
- eVISA: 15 or 30 days. `VERIFIED` (MOFA eVISA page).
- **Context card** (news, not a rule):
  - Since November 2025, China's government has advised citizens to avoid travel to Japan and reportedly told agencies to cut Japan visa applications. JNTO shows Chinese arrivals down ~56% in Jan–Jul 2026.
  - Show it as neutral, dated news, link two sources (SCMP, VnExpress or The Star), label `ESTIMATED`.
  - Tell the user: "Your agency can tell you current processing; FRAVEL can't."

**Indonesia: route `waiver_registration` for e-passports; otherwise the accredited route.**

- E-passport holders (ICAO chip symbol) register their passport with a Japanese mission. The details:
  - stay up to 15 days per visit;
  - registration valid 3 years or until the passport expires, whichever is sooner;
  - free;
  - about 2 working days at the embassy, 5 at the JVAC;
  - an online registration option exists.
  - Sources: MOFA press release press4e_000498; VFS Indonesia pre-registration PDF; Embassy of Japan in Indonesia (Denpasar JVAC notice). `VERIFIED`.
- Over 15 days, or no e-passport: a visa or eVISA via the accredited route (MOFA agency list). `VERIFIED`.
- **UX:** the e-passport question decides this. Show a picture description: "Look for a small camera-like chip symbol on the front cover."

**Tier B origins (Pakistan, Bangladesh, Nigeria, Nepal, Sri Lanka, Egypt and others): route `paper_jvac` or `paper_mission`.**

- Use the MOFA "Outline of Application Procedures" for "Foreign nationals except nationals of China, Russia, the CIS Countries, Ukraine, Georgia, the Philippines and Viet Nam" (MOFA other_visa page, Feb 2026). `VERIFIED`.
- **Standard documents:**
  - passport;
  - application form;
  - photo;
  - flight reservation (two-way, per the Bangladesh embassy);
  - itinerary in Japan;
  - proof of funds (bank statement, tax or income certificate);
  - employment proof.
- **Guarantor documents** when a person or company in Japan pays:
  - invitation letter (or letter of reason for invitation);
  - letter of guarantee;
  - the guarantor's proof of funds (one of: tax certificate, income certificate, deposit balance);
  - certificate of residence (juminhyo) where applicable;
  - list of applicants for groups;
  - documents issued within 3 months.
  - Sources: Embassy of Japan in Bangladesh additional-documents page; VFS Nigeria guidance PDFs; Embassy of Japan in Pakistan visa information page; Kenya embassy guideline. `VERIFIED`.
- **Nigeria-specific line:** "You are not required to book accommodation at the time of visa application" (VFS Nigeria guidance). `VERIFIED`.
- **Fees:** `CHECK`, per mission. VFS Philippines lists non-Philippine, non-Indian nationals applying in Manila at PHP 1,150 single plus PHP 520 VFS. Use that only as an example for the Manila centre, never generalised.

### 5.4 Vietnam: e-visa route (`evisa_vietnam`) for India, China, Pakistan, Bangladesh, Nigeria, Nepal, Sri Lanka, Egypt and others

| id | Fact | Trust | Source |
|---|---|---|---|
| vn_evisa_all | E-visas are granted to citizens of all countries and territories since 15 Aug 2023 (Resolution 127/NQ-CP). | VERIFIED once linked to an official .gov.vn or embassy page (e.g. the Vietnam embassy in Japan notice); otherwise ESTIMATED | vnembassy-jp.org notice; EY, KPMG alerts |
| vn_evisa_validity | Up to 90 days, single or multiple entry. | VERIFIED (embassy) | Vietnam Embassy in Singapore (mofa.gov.vn) |
| vn_evisa_fee | US$25 single, US$50 multiple; non-refundable. | ESTIMATED until read on evisa.gov.vn (a secondary source cites Circular 28/2026/TT-BTC effective 1 Apr 2026) | vietnamtourism.com; Vietcetera |
| vn_evisa_time | About 3 working days after full payment, excluding weekends and Vietnamese public holidays; slower around Tết. | ESTIMATED | vietnamtourism.com; airtraveler.club |
| vn_official_sites | Official portals: evisa.gov.vn and thithucdientu.gov.vn. Old domain evisa.xuatnhapcanh.gov.vn now redirects or shows a notice. Many copies rank high in search results. | ESTIMATED → VERIFIED after Claude Code loads both domains and confirms | VOV (state media) on fake sites; vietnamtourism.com |
| vn_port_lock | You must enter through the port of entry selected on the e-visa. Changing the entry port means applying again. There are 83 designated ports (after 41 were added in Dec 2025). | ESTIMATED | VnExpress (83 ports), vietnamtourism.com, HDFC Ergo guide |
| vn_photo | Portrait 4 × 6 cm (2:3), JPG under 2 MB, plus a passport data-page scan. The portal flags low face-match or "captured from another source". | ESTIMATED | vietnamtourism.com; myvietnamvisa.com; vietnamspot.ru |
| vn_details_exact | Name, passport number, date of birth and nationality must match the passport exactly. A visa issued with wrong details is invalid at the border. | ESTIMATED | localvietnam.com; trip.com guide |
| vn_apply_lead | Apply 14 days or more before departure (allows for an amendment request or resubmission). | ESTIMATED (guidance) | vietnamtourism.com |

UX for this route is a guided "pre-flight check" *before* the user goes to the official site:

1. **Passport.** Valid long enough? Use the existing rule (6 months for Vietnam). Enough blank pages? (Community: 2.)
2. **Name exactly as in the passport's machine-readable zone.** Explain with a diagram drawn in SVG from Python: the two lines at the bottom of the photo page.
3. **Pick the entry port to match the first flight in FRAVEL's route.** Pre-fill the suggestion from the trip's first city and airport (Hanoi → Noi Bai, Ho Chi Minh City → Tan Son Nhat, Da Nang → Da Nang). Warn when the planned flight lands elsewhere.
4. **Entry date and visa validity window.** Make sure they cover the whole trip, including the last day.
5. **Photo.** Run the photo checker in Vietnam mode.
6. **Address in Vietnam.** Use the first booked stay's area and name. If not booked yet, say "the hotel you plan to book"; never invent an address.
7. **Open the official site** (the guard component).

### 5.5 Document catalog (`documents.json`), the minimum set

Each entry has these fields: `id`, `name`, `what`, `where`, `lead_days_est`, `rules[]`, `sources[]`, `applies_if`.

Seed these ids:

- `passport` (validity + blank pages)
- `application_form`
- `photo`
- `itinerary_schedule_of_stay` (generated)
- `cover_letter` (template)
- `flight_reservation`
- `hotel_reservation`
- `bank_certificate_adb_6m` (PH)
- `bank_statement_3m`
- `bank_statement_6m`
- `itr_3y` (IN)
- `itr_latest`
- `itr_form_2316` (PH)
- `employment_certificate`
- `leave_noc` (IN)
- `business_registration` (self-employed)
- `school_certificate` (students)
- `sponsor_letter`, `sponsor_financials`, `proof_of_relationship` (dependants)
- `psa_birth_certificate`, `cenomar_or_marriage_cert` (PH)
- `letter_of_explanation`
- `invitation_letter`, `letter_of_guarantee`, `guarantor_financials`, `juminhyo` (guarantor in Japan)
- `list_of_applicants` (groups)
- `third_country_visa` (onward travel)
- `vn_portrait_4x6`, `vn_passport_scan`

### 5.6 Community tips (seed, `COMMUNITY` only; always linked and dated)

Reddit could not be reached from the research environment. These seed tips come from forums, blogs and news; each is dated 8 Dec 2026. Claude Code must add Reddit-sourced tips in §10, with links.

- "Don't book non-refundable flights or hotels before the visa is granted." (mileasia.com, Japan refusal guide) *(Also official for VFS Chennai; see §3.)*
- "Don't submit 'improved' or fake documents; forgery turns a refusal into a ban." (mileasia.com)
- "Be honest about previous refusals; hiding one is itself a reason to refuse." (useteleport.com)
- "For the Vietnam e-visa, type the .gov.vn address yourself; sponsored search results are the usual trap." (airtraveler.club)
- "A Vietnam e-visa portrait that's a photo of a photo triggers 'captured from another source'; take a fresh one." (myvietnamvisa.com user reports)
- "Filipino applicants: a bank certificate with a six-month average daily balance and an employment certificate were the two things that mattered most." (Substack travel essay, makeshiftbeds)
- "Agencies that promise 'express' Vietnam e-visas have no special access; standard processing applies." (airtraveler.club)

Never show a COMMUNITY tip in Part 2 (checklist) or Part 3 (timeline). Only in panel D.

---

## 6. Rules engine (`fravel/core/visa.py`): pure functions, fully tested

```python
@dataclass
class Route: id, destination, kind, stay_days, entries, where_label, where_url, fee: Fact|None,
             processing: Fact|None, lead_days_min, lead_days_recommended, facts: list[Fact], notes: list[str]

def route_for(dest: str, nationality: str, residence: str|None, profile: VisaProfile, stay_days: int) -> list[Route]
    # returns 1 route, or 2 when profile.package_tour == "unsure" (or when a waiver vs visa depends on has_epassport is None)
def checklist(route: Route, profile: VisaProfile, mission: str|None) -> list[DocRequirement]
    # merges base list + situation + who_pays + mission overrides; keeps conflicting rules side by side
def timeline(route: Route, arrival: date, today: date) -> list[Milestone]
    # apply_from (respects 90-day appointment windows where defined), submit_by, latest_safe, decision_expected
def booking_guard(apps: list[VisaApplication]) -> GuardState     # none | amber (pending) | red (refused)
def cooldown(app: VisaApplication) -> date|None                  # Japan: refused_on + 6 months (same purpose)
def doc_age_warnings(docs, submit_on: date) -> list[str]         # 3-month rule where the route defines it
def vn_port_check(route_cities: list[str], chosen_port: str|None) -> PortCheck
def photo_check(image_bytes: bytes, spec: PhotoSpec) -> list[CheckResult]   # Pillow, in-memory only
def group_ready_date(apps) -> date|None                          # slowest expected decision
```

- Wire everything into the existing `tasks.timeline()`. Visa milestones become dated to-dos with `critical=True` for "submit by" and "latest safe".
- Wire into `phase.today_view` for the e-notice reminder on departure day.

---

## 7. UI and UX details

**Layout:**

- Five numbered parts. A progress chip at the top: "Visa: 3 of 5 steps done".
- One primary button per part. Everything else is secondary or a link.
- Mobile first. Readable at 390 px. No horizontal scroll.

**Copy:**

- Plain words. Short sentences. Active voice.
- Explain every acronym on first use: ADB, ITR, PSA, CENOMAR, JVAC, VFS.
- No "please", no exclamation marks, no blame.
- Refusal copy is kind and practical. Example: "This happens to many careful applicants. Here's what's within your control next time."

**Trust:**

- Every fact line ends with its chip.
- `VERIFIED` chips link the source and its checked date.
- A banner when any shown source is older than 90 days: "Some official pages were last checked on {date}. Open them before you rely on them."

**Conflicts:**

- When two official sources disagree (Mumbai "confirmed booking" against Chennai "reservation is acceptable"), render a **Conflict box** with both quotes and their sources, plus "Ask your centre which it accepts."

**Accessibility:**

- Labels on all inputs. Visible focus. Status changes announced via `role=status`.
- Colour is never the only signal.

**i18n:**

- Add every new UI string to `en.json` and `es.json`.
- Document names stay in English with the local term in brackets where official (for example "Certificate of residence (住民票, juminhyo)").

**Group mode:**

- Traveller tabs.
- The "slowest visa" banner.
- In the votes feature, one-tap "Start a vote: wait for everyone's visa before booking?"

**Empty and edge states:**

- Visa not needed: show "No visa needed for this trip" plus passport checks and arrival forms. No checklist.
- Destination not researched (Tier C): CHECK card with the MOFA link, and nothing invented.
- Trip dates missing: the timeline asks for dates first.

---

## 8. Integration points (existing code to touch)

- `entry.py`: keep `entry_rule()` as the yes/no source. `route_for()` builds on it. Fix the India fee fact (it currently says Rs. 500 VERIFIED; downgrade to CHECK unless re-verified at the embassy page).
- `tasks.py`: add visa milestones; mark the old generic "visa" task done when `VisaApplication.state == approved`.
- `export.py`: offline pack gets a "Visa" section (route, state, what to show at the airport, official links). JSON export drops private fields. ICS gets visa milestones.
- `budget.py`: optional "Visa and service fees" extra. When the fee is CHECK, show "unknown, see your centre", not 0.
- Privacy page: list the new coarse fields and why.

---

## 9. Tests (at least 45 new unit tests, 4 new e2e flows at 1280 and 390 px)

**Unit tests:**

- **Route finder:**
  - India resident in India → `paper_jvac` plus the eVISA note.
  - Indian resident in the UAE → agency route under UAE (eVISA list).
  - Indian resident in Canada → `evisa_direct`.
  - Filipino individual → JVAC.
  - Filipino package tour → `evisa_agency`, 15 days.
  - Filipino "unsure" → two routes.
  - Vietnamese individual versus package.
  - Chinese resident → agency only, 15/30 days.
  - Indonesian with e-passport → waiver, 15 days, 3-year validity.
  - Indonesian, no e-passport → visa route.
  - Indonesian, e-passport, 20 days → visa (waiver is too short).
  - Pakistani → Tier B paper route plus guarantor docs only when `who_pays == host_destination`.
  - Russian → two application forms.
  - Unknown passport → CHECK, never `visa_free`.
- **Checklist:**
  - PH employed has `bank_certificate_adb_6m` and `itr_form_2316`.
  - PH not working has `letter_of_explanation`.
  - IN Kolkata has `itr_3y` and the stamped 6-month statement.
  - IN Chennai has the "reservation acceptable" rule.
  - Mumbai versus Chennai produces a conflict box.
  - Dependant has sponsor docs.
  - A guarantor in Japan adds the invitation, guarantee and guarantor-funds docs.
- **Timeline:**
  - The Philippines 90-day appointment window (apply_from = arrival − 90 days).
  - latest_safe is before arrival.
  - A past date produces an "overdue" state.
  - Weekends are skipped for Vietnam working days.
- **Refusal:** the cooldown is exactly +6 months; a different purpose has no cooldown; the booking guard turns red.
- **Document age:** an item issued 4 months before submission triggers a warning on Japan guarantor routes.
- **Vietnam port:** the trip starts in Hanoi with port Tan Son Nhat → warning; no port chosen → prompt.
- **Photo checker:** a 450×350 px light background passes the Japan ratio; a square 600×600 warns for the Japan form but passes the Mumbai 2×2 spec; a 400×600 passes Vietnam; a dark background warns.
- **Data validation:**
  - every VERIFIED fact has `kind == official`;
  - every URL is allowlisted;
  - no COMMUNITY fact is reachable from `checklist()` or `timeline()`;
  - stale sources (>90 days) are flagged.
- **Privacy:**
  - the schema has none of the forbidden fields;
  - the JSON export drops `note` and `reference`;
  - generated cover letters contain the placeholder text and no traveller nickname in the name slot.
- **Generated documents:** the schedule-of-stay PDF has one row per day, with booked stays named and unbooked ones marked "to be confirmed".

**E2E flows** (Playwright, both widths):

1. Filipino solo traveller to Japan → route card shows JVAC → tick 5 docs → timeline shows the 90-day window → mark refused → cooldown date shown and the booking guard is red.
2. Indian group of 3 (one resident in Canada) → two different routes → slowest-visa banner → download the schedule of stay.
3. Indian traveller to Vietnam → pre-flight check → port mismatch warning → official-site guard visible with only .gov.vn links.
4. Indonesian e-passport → waiver route → no checklist beyond passport and registration form → "before you fly" pack.

Screenshots of each part at 1280 and 390 px go to `docs/screens/visa-*.png`.

---

## 10. Research protocol for Claude Code (do this before coding the data)

1. **Re-verify every row marked VERIFIED** by opening its URL. If the page moved or changed:
   - update the fact and the `checked` date;
   - if you can't confirm it, downgrade to ESTIMATED or CHECK, never the other way.
2. **Promote ESTIMATED to VERIFIED** only when you find the same fact on an official page: mofa.go.jp, *.emb-japan.go.jp, vfsglobal.com Japan pages, isa.go.jp, evisa.gov.vn, *.gov.vn, mofa.gov.vn.
3. **Reddit and forums.**
   - Read recent threads (the last 12 months) in r/JapanTravel, r/Philippines, r/phtravel, r/IndiaTravel, r/india, r/VietNam, r/VietnamTravel and r/travel.
   - Use searches like: "Japan visa approved VFS", "Japan visa denied", "JVAC Manila", "Vietnam evisa port of entry", "Vietnam evisa fake site".
   - Extract only practical, repeatable tips: timing, what the counter asked for, common mistakes.
   - Store each as COMMUNITY with the thread URL and date. Never store usernames or personal details. Never turn a tip into a rule.
   - Prefer tips reported by several people.
4. **Never invent fees.** Where you can't find an official fee for a mission, store `fee: null` with trust CHECK and the centre link.
5. **Write `docs/VISA_SOURCES.md`.** List every source, what was taken from it, the date checked, and what is still CHECK.
6. **Add `tools/check_visa_sources.py`.** It lists sources older than 90 days and URLs that don't respond. Network calls are allowed in the tool, not in tests.

---

## 11. Definition of done

- [ ] `/trip/{id}/visa` exists, with its sidebar and "More" entries, and the home card when needed.
- [ ] Route finder, checklist, timeline, tracker, before-you-fly: all five parts work for every Tier A origin to Japan and to Vietnam.
- [ ] Generated schedule of stay (PDF), cover letter template, explanation letter template, list of applicants.
- [ ] Photo checker (Japan form, Indian centre variants, Vietnam portrait).
- [ ] Official-site guard and domain allowlist, with a test.
- [ ] Booking-order guard; group slowest-visa banner; refusal cooldown.
- [ ] Conflict boxes where official sources disagree.
- [ ] COMMUNITY panel separate and labelled; never used by the rules.
- [ ] No new personal fields beyond §4; the privacy page is updated; exports drop private notes.
- [ ] 45+ new unit tests and 4 e2e flows at 1280 and 390 px, all green. Ruff and mypy clean.
- [ ] `docs/VISA_SOURCES.md`, plus updates to `DECISIONS.md` (new COMMUNITY label, residence-decides-route, conflict rendering) and `REPORT.md`.

## 12. Out of scope

- Submitting applications or paying fees.
- Storing passport numbers, names or documents.
- Live status checks on government sites.
- Legal advice for work, study or long-stay visas.
- Destinations other than Japan and Vietnam. The data structure must allow adding them later.

---

## Appendix A: Every passport, grouped by visa burden (Japan and Vietnam)

**How the groups were built.** Japan publishes a closed list of the **74 countries and regions whose nationals are exempt** from short-term visas.

- Source: MOFA "Exemption of Visa", mofa.go.jp/j_info/visit/visa/short/novisa.html, page dated 1 Sept 2025. `VERIFIED`, re-check.
- Every passport *not* on that list needs a visa. That is a logical consequence of an official list, so treat it as `VERIFIED` (derived) and keep the derivation in code. Don't hand-type a second list.
- MOFA also publishes **separate procedures** for some nationalities (China, the Philippines, Viet Nam, Russia, the CIS countries, Ukraine and Georgia), and separate outlines for India, Indonesia, Mongolia, Laos, Colombia, Ecuador, Saint Vincent and the Grenadines, and Pacific Islanders. Source: MOFA "other_visa" page, Feb 2026. `VERIFIED`.

For Vietnam, everyone not exempt needs the e-visa, which is open to all nationalities. The exempt list is:

- **45 days, unilateral:**
  - Until 14 Mar 2028: Germany, France, Italy, Spain, UK, Russia, Japan, South Korea, Denmark, Sweden, Norway, Finland, Belarus.
  - Until 14 Aug 2028: Belgium, Bulgaria, Croatia, Czech Republic, Hungary, Luxembourg, Netherlands, Poland, Romania, Slovakia, Slovenia, Switzerland.
- **90 days:** Chile, Panama.
- **30 days:** Cambodia, Laos, Malaysia, Myanmar, Singapore, Thailand.
- **21 days:** Philippines.
- **14 days:** Brunei, Indonesia.
- **Phu Quoc only:** 30 days for direct arrivals.
- Source: Vietnam National Authority of Tourism, vietnam.travel visa page. `VERIFIED`, re-check, because the 45-day lists have end dates. Store `valid_until` and expire them automatically.

### Burden levels used by the app

| Level | Meaning | App behaviour |
|---|---|---|
| **J3: highest** | Japan visa required, **and** a special MOFA procedure or mandatory agency or registered-agency route; or extra forms (two application forms for Russia, CIS and Georgia). | Full guide (Tier A) or full special-procedure checklist. The longest lead times. Booking guard on by default. |
| **J2: high** | Japan visa required under the standard MOFA outline (proof of funds, itinerary, employment proof; guarantor documents when a host pays). | Standard checklist plus the mission's own checklist link. Booking guard on. |
| **J2-X: high, mission access issue** | Visa required, and the Japanese embassy in the home country may be **closed, relocated or operating remotely** for security reasons. | Show "Apply at the Japanese mission that covers the country you live in. Check whether your home-country embassy is accepting applications." Always `CHECK`, with the MOFA list of missions. Never assume. |
| **J1: conditional** | Exempt only with a particular passport type (ePassport/MRP) or a pre-registration. | Ask the passport-type question. If it doesn't qualify, move to J2. |
| **J0: none** | Visa-exempt for short stays. | "No visa needed", plus passport validity and arrival forms. |
| **V1** | Vietnam: e-visa needed. | E-visa pre-flight check (§5.4). |
| **V0** | Vietnam: exempt for N days. | "No visa needed for up to N days". Over N days: V1. |

### A.1 Japan J3: highest burden (special procedures)

| Passport | Japan route | Vietnam |
|---|---|---|
| China (mainland) | Approved Chinese travel agencies only; eVISA 15/30 days via agency | V1 e-visa |
| Philippines | JVAC (VFS) since 7 Apr 2025; package-tour eVISA 15 days | V0 21 days |
| Viet Nam | JVAC or the mission for your province; package-tour eVISA 15 days | Home |
| Russia | Special procedure; **2 application forms** | V0 45 days (until 14 Mar 2028) |
| Belarus (CIS) | Special procedure; 2 forms | V0 45 days (until 14 Mar 2028) |
| Armenia, Azerbaijan, Kazakhstan, Kyrgyzstan, Moldova, Tajikistan, Turkmenistan, Uzbekistan (CIS) | Special procedure; 2 forms | V1 e-visa (CHECK for bilateral exemptions on an official Vietnamese page) |
| Ukraine | Special procedure; 2 forms | V1 e-visa |
| Georgia | Special procedure; 2 forms | V1 e-visa |

> CIS membership changes over time (Georgia left, Ukraine stopped participating). Use **MOFA's own grouping on its checklist pages**, not a CIS membership list.

### A.2 Japan J2: high burden (standard outline), by region

**South Asia:**

| Passport | Notes | Vietnam |
|---|---|---|
| India | Tier A guide; own MOFA outline; VFS; eVISA via VFS | V1 |
| Pakistan | Embassy in Islamabad publishes its own document codes (J-01 guarantee etc.) | V1 |
| Bangladesh | Embassy page asks for a two-way airline booking slip and a hotel booking | V1 |
| Nepal | Large student and work flows to Japan: make sure tourism ≠ study routes | V1 |
| Sri Lanka | | V1 |
| Bhutan | | V1 |
| Maldives | | V1 |
| Afghanistan | **J2-X** | V1 |

**Southeast and East Asia:**

| Passport | Notes | Vietnam |
|---|---|---|
| Indonesia (no ePassport, or staying over 15 days) | Own MOFA outline; JVAC; eVISA via accredited agency | V0 14 days |
| Malaysia (no ePassport) | MOFA advises a visa without an ePassport | V0 30 days |
| Thailand (no ePassport, or over 15 days) | | V0 30 days |
| Cambodia | Residents can use the direct eVISA | V0 30 days |
| Laos | Own MOFA outline | V0 30 days |
| Myanmar | **J2-X** (security situation: CHECK the mission status) | V0 30 days |
| Timor-Leste | | V1 |
| Mongolia | Own MOFA outline; eVISA via agency | V1 |
| North Korea | **J2-X** | V1 |

**Middle East and North Africa:**

| Passport | Notes | Vietnam |
|---|---|---|
| Saudi Arabia | Residents can use the direct eVISA | V1 |
| Kuwait, Bahrain, Oman | | V1 |
| Jordan, Lebanon | | V1 |
| Egypt, Morocco, Algeria | | V1 |
| Iran | | V1 |
| Iraq | **J2-X** | V1 |
| Syria | **J2-X** | V1 |
| Yemen | **J2-X** | V1 |
| Libya | **J2-X** | V1 |
| Palestine | **J2-X** | V1 |
| Qatar (unregistered passport) | Becomes J1 once registered | V1 |
| UAE (no ePassport) | | V1 |

**Sub-Saharan Africa: all need a Japan visa except Lesotho (MRP), Mauritius and Tunisia.**

| Passport | Notes | Vietnam |
|---|---|---|
| Nigeria | VFS Nigeria guidance: accommodation booking not required at application | V1 |
| Ghana, Kenya, Ethiopia, Tanzania, Uganda, Rwanda | | V1 |
| South Africa | Residents can use the direct eVISA | V1 |
| Zimbabwe, Zambia, Malawi, Mozambique, Namibia, Botswana, Eswatini, Angola | | V1 |
| Madagascar, Comoros, Seychelles | | V1 |
| Senegal, Côte d'Ivoire, Cameroon, Benin, Togo, Burkina Faso, Guinea, Guinea-Bissau, Gambia, Liberia, Cabo Verde | | V1 |
| Gabon, Republic of the Congo, DR Congo, Equatorial Guinea, São Tomé and Príncipe | | V1 |
| Djibouti, Eritrea, Burundi | | V1 |
| Mali, Niger, Chad, Central African Republic, Sudan, South Sudan, Somalia, Sierra Leone, Mauritania | **J2-X** for those with a closed or relocated Japanese mission (CHECK each) | V1 |

**Europe (outside the exemption list):**

| Passport | Notes | Vietnam |
|---|---|---|
| Albania, Bosnia and Herzegovina, Kosovo | | V1 |
| Montenegro, Serbia (no ePassport) | J1 with an ePassport | V1 |

**Americas:**

| Passport | Notes | Vietnam |
|---|---|---|
| Colombia | Own MOFA outline | V1 |
| Ecuador | Own MOFA outline | V1 |
| Bolivia, Venezuela, Cuba, Haiti, Nicaragua, Guyana, Belize, Jamaica, Trinidad and Tobago | | V1 |
| Antigua and Barbuda, Dominica, Grenada, Saint Kitts and Nevis, Saint Lucia | | V1 |
| Saint Vincent and the Grenadines | Own MOFA outline | V1 |
| Brazil, Panama, Paraguay, Peru (no ePassport) | J1 with an ePassport | Brazil, Paraguay, Peru: V1. Panama: V0 90 days. |
| Uruguay (new passport issued from 16 Apr 2025, no place of birth) | Not accepted for exemption: visa needed | V1 |

**Oceania:**

| Passport | Notes | Vietnam |
|---|---|---|
| Fiji, Papua New Guinea, Samoa, Tonga, Vanuatu, Solomon Islands, Kiribati, Tuvalu, Nauru, Marshall Islands, Micronesia, Palau | Own MOFA outline for Pacific Islanders | V1 |

### A.3 Japan J1: conditional (passport type or registration decides)

| Passport | Condition for exemption | Stay | Vietnam |
|---|---|---|---|
| Indonesia | ePassport **registered** with a Japanese mission (valid 3 years or until expiry) | 15 days | V0 14 days |
| Qatar | ePassport **registered** with a Japanese mission | 30 days | V1 |
| Thailand | ePassport | 15 days | V0 30 days |
| Malaysia | ePassport | 90 days | V0 30 days |
| Brunei | — | 30 days | V0 14 days |
| UAE | ePassport | 90 days | V1 |
| Brazil, Panama, Paraguay, Peru, Montenegro, Serbia | ePassport | 90 days | Panama V0 90; others V1 |
| Barbados, Türkiye, Lesotho | Machine-readable passport (MRP) | 90 days | V1 |
| Uruguay | Old passport version only | 90 days | V1 |
| Taiwan | Passport with a personal ID number | 90 days | V1 |
| Hong Kong | SAR passport, or BNO with right of residence | 90 days | V1 (CHECK) |
| Macao | SAR passport | 90 days | V1 (CHECK) |

### A.4 Japan J0: no visa for short stays (90 days unless shown)

- **Asia:** South Korea, Singapore.
- **North America:** USA, Canada.
- **Latin America:** Argentina, Bahamas, Chile, Costa Rica, Dominican Republic, El Salvador, Guatemala, Honduras, Mexico, Suriname.
- **Oceania:** Australia, New Zealand.
- **Middle East:** Israel.
- **Africa:** Mauritius, Tunisia.
- **Europe:** Andorra, Austria, Belgium, Bulgaria, Croatia, Cyprus, Czech Republic, Denmark, Estonia, Finland, France, Germany, Greece, Hungary, Iceland, Ireland, Italy, Latvia, Liechtenstein, Lithuania, Luxembourg, Malta, Monaco, Netherlands, North Macedonia, Norway, Poland, Portugal, Romania, San Marino, Slovakia, Slovenia, Spain, Sweden, Switzerland, United Kingdom.
- Some of these require an extension application for stays over 90 days (Austria, Germany, Ireland, Liechtenstein, Mexico, Switzerland, UK).
- **JESTA** (§3, card E) will apply to this group once it starts.

### A.5 Weakest-passport flag (shown as context, never as a rule)

Henley Passport Index 2026 (secondary reports): Afghanistan is lowest (≈22–23 destinations), then Syria, Iraq, Pakistan and Yemen, with Somalia the only African country in the bottom five. `ESTIMATED`.

- Show a small neutral note on the route card for these passports: "Applications from this passport often need more supporting evidence. Give yourself extra time."
- **Never imply an outcome** and never show refusal statistics unless an official source publishes them.

### A.6 Build instructions for this appendix

1. Create `fravel/data/visa/countries.json` with one row per passport: ISO alpha-2, English name, `japan_group` (J0/J1/J2/J2-X/J3), `japan_condition`, `japan_stay_days`, `japan_route_ids[]`, `vietnam_group` (V0/V1), `vietnam_days`, `vietnam_valid_until`, `sources[]`, `checked`.
2. Generate J0/J1 from the MOFA exemption page, J3 from the MOFA special-procedure pages, and J2 as "everything else". Write `tools/build_visa_countries.py` to do this from a saved, dated copy of each page, so the derivation can be re-run when MOFA updates.
3. **J2-X needs a human-checked list.** For each country, record whether Japan's embassy in that country currently accepts visa applications, with the MOFA "Japanese Embassies and Consulates" page as the source and a `checked` date. If unknown, store `CHECK`. Never assume it is open or closed.
4. Expire Vietnam's 45-day exemptions automatically after `valid_until`, and show "This exemption ended on …; check vietnam.travel" until the data is refreshed.
5. Add tests:
   - every country resolves to a group;
   - the J0 + J1 count equals 74;
   - Russia and Belarus are V0 until 14 Mar 2028 and V1 after;
   - Indonesia is J1 with registration and J2 without;
   - Uruguay's new passport is J2;
   - no J2-X row is VERIFIED without a mission-status source.
