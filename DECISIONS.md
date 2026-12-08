# Decisions

Each entry gives the choice, why, and what it costs.

1. **NiceGUI 4.1 rather than 2.x.** The spec names 2.x, but 4.1 was the version installed here. The API is the same for everything this app uses, with three differences:
   - `ui.html` sanitizes by default, so trusted markup goes through a `html()` helper with `sanitize=False`, and all user text is escaped with `html.escape`.
   - Buttons are created with `color=None` so the app's theme applies.
   - Under pytest, the app server is started with `PYTEST_*` variables removed, because NiceGUI switches to its own test mode when it sees them.
2. **Quasar class names avoided.** Quasar's `.sm`, `.xs` and `.wrap` hide or reshape elements at breakpoints. The app uses `.fs-s`, `.fs-xs` and `.page` instead.
3. **Expense date is `spent_on`.** A field called `date` would shadow the `date` type in the model.
4. **"Long flight" instead of a departure city.** The only reason to ask where people fly from is the jet-lag rule (a light day 1). A single yes/no gives the same result without collecting a home location.
5. **Extra Trip fields beyond the spec:**
   - `long_flight`;
   - `agency_pp_eur` (compare with a package);
   - `budget_overrides`, `fx_overrides` and `extras` (JSON);
   - `rating` and `would_plan_again` (after-trip summary).

   None of them is personal.
6. **Stays are levels, not hotels.** Each city offers Save, Balanced and Comfort: what to look for, an estimated price for the group, and areas to stay in. The app never names a specific hotel it hasn't checked, because that would be an invented fact. A booked stay keeps what the user typed, labelled **Pending**.
7. **Indoor and step-free flags come from keyword heuristics** in `tools/build_seed.py`, for example "museum" means indoor and "hike" means not step-free. They are labelled Estimate and can be overridden per place in the data files.
8. **Two spare places per city.** The planner holds back two places (indoor first) so that Plan B's rain plan and Swap always have something to offer.
9. **Generated to-dos are derived, not stored.** `timeline()` computes them from the trip. Only their done state and owner are stored, as `Item(kind="todo", option_key=key)`. Changing the passport, dates or cities updates the list automatically.
10. **Whole-trip saves.** `db.save` replaces a trip's rows in one transaction. It is simple and always consistent, and fast enough for trips of a few hundred rows.
11. **Live changes by polling.** Every trip page checks `updated_at` every 8 s and offers "Show the changes". It needs no extra server state and works through proxies.
12. **Who can open a trip.** A browser can open a trip it created, or one it opened through a share link. Trip ids are stored in signed NiceGUI user storage. Share tokens are 128-bit, and a new link makes the old one stop working.
13. **The map is a schematic SVG** drawn from city coordinates. It needs no tile server or API key, works offline, and can't fail behind a firewall.
14. **AI is optional and kept narrow.** Only "Ideas" for a day uses it.
    - The prompt holds the city, the pace and the interests: never nicknames, passports or food needs.
    - The output is parsed defensively and always added as **Estimate**, with "check before you go".
    - Visa, health and price facts never come from the model.
15. **RTL works but has no third language yet.** The `dir` attribute follows the locale (ar, he, fa, ur) or a Settings switch, and the CSS uses logical properties. Shipping an Arabic table would mean machine-made translations, so none is included.
17. **The Booking screen follows the Activity 2 worksheet.** The eye path is: where and when, then the recommended option (the trip's budget level, with a "fits your limit" badge), then one primary button, "I booked it". The deadline, areas and other levels sit in quieter boxes.
18. **mypy runs with `func-returns-value` off.** UI callbacks use `lambda: (a(), b())` to run two steps; the tuple is thrown away on purpose.
16. **Fonts.** Zen Kaku Gothic New and Noto Sans load from Google Fonts. If they are blocked, the system font stack is used and nothing breaks.

## v1.2 · mobile edge cases (build prompt v2.1 §15)
19. **Amounts are typed as text, not number fields.** `core/money_input.parse_amount` reads full-width digits, commas, ¥/円, currency codes and 万 ("4.8万" = ¥48,000), refuses decimals in yen, and asks before saving anything above the sanity limit. Number fields mangled Japanese-keyboard input on iPhones and showed English browser errors.
20. **Place names are compared with `core/names`.** Japanese is compared character by character (hiragana = katakana, small kana, ヴ/ブ, ー, 20 old kanji forms); romaji spellings are folded (Ryōan-ji = Ryoanji). English ↔ Japanese pairs with no shared characters match only through a fixed station alias list, never by guessing. Today it stops AI ideas that are already in the plan; the place checker (build prompt S1) will use it next.
21. **In-app browsers get a notice and "Copy as text".** `core/client_env.in_app_browser` recognises LINE, Instagram, Facebook, Messenger, TikTok, X and WeChat. Downloads still show; copying is the fallback that always works.
22. **Text sizes are in rem.** A phone's or browser's larger-text setting now applies; tested at 200% with no sideways scrolling. Tab labels hide below 300 px and in short landscape (icons keep `aria-label`).
23. **AI ideas time out after 20 seconds** and offer "Try again", so a spinner never runs forever on station Wi-Fi.
24. **Not ported from the prototype, on purpose:** hash routing and on-device saving (the app already has real URLs and server-side storage, so back and reload already work), and the My needs screens (the app collects no needs).

