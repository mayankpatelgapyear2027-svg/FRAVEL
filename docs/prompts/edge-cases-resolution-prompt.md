# FRAVEL Prototype: Resolve the 8 Mobile Edge Cases, Deeply

*Version 1.0 · 8 December 2026 · Written for Claude working on the FRAVEL v1.1 prototype artifact*

> **How to use this file:** paste it into one message to Claude in a session that has the prototype's
> source files (`core.js`, `part1.js`–`part4.js`, `build.py`) or the published artifact. Claude should
> finish the whole job and send back the report in section 9.

---

## 0. Mission and context

### 0.1 Mission
A first-time traveller in Tokyo, on a phone, often on station Wi-Fi and often inside the LINE app,
must be able to finish the happy path, **Overview → AI ideas → Add to Plan → Money**, without
losing their work, without being misled and without anything on screen breaking.

A UX review found 8 edge cases. A first fix pass already shipped (see "Already done" under each case).
Your job is to **resolve each one at the root**: close the remaining gaps, handle the variations, and
prove it with tests.

### 0.2 What the artifact is
- One self-contained HTML page, built by `python3 build.py`, which inlines `core.js` (pure logic and
  tests), `part1.js` (data, i18n, state), `part2.js` (components and screens), `part3.js` (actions)
  and `part4.js` (mobile layer: storage, hash routing, toast, confirm sheet).
- It is published as an artifact shared with the user's organisation. When republishing, pass
  `shared_live: "org"` and the latest `base_version`. It declares the `downloads` capability, so save
  files through `claude.use("downloads")`.
- The in-page **Checks** screen runs `runTests()` and `runEval()`. Today: **63/63 tests, 30/30 real
  places found, 0/10 invented places shown as real, 4/4 edge cases, 9/9 Japanese names.**

### 0.3 Your role
You are a senior mobile web engineer and a UX writer. Fix the root cause, not the symptom. Write
plain, calm copy. Assume your first version has a bug, and test until you find it.

### 0.4 How to work
1. **Read** every source file before you change anything. Write down the real function names you
   will touch.
2. **Reproduce** each edge case first, at the device sizes in section 2, and write down what actually
   happens. If something already works, say so and move on.
3. **Fix** one edge case at a time. Put pure logic in `core.js` with unit tests. Put UI behaviour in
   the part files with Playwright checks.
4. **Prove** each fix: unit tests, a Playwright run across the device matrix, and screenshots you
   have looked at yourself.
5. **Report** in the format in section 9.

---

## 1. Ground rules (these override everything else)

1. **Keep everything that passes today.** All 63 unit tests, the evaluation results, the no-overflow
   checks and the privacy rules must still pass. If you change a test, explain why.
2. **No new libraries and no network calls.** The page stays self-contained. The only allowed outside
   request is the font stylesheet, and the page must look right without it.
3. **Storage is best-effort.** Wrap every `localStorage` call in try/catch. The app must work fully
   when storage is blocked (Safari private mode, in-app browsers).
4. **Privacy holds.** No real names, ages, passport numbers or contact details. Sensitive needs are
   saved only with consent and are deleted on the auto-delete date, **including from on-device
   storage**.
5. **Never use colour alone.** Every state uses an icon, words and a colour. Touch targets are at
   least 44 px. The safe choice gets focus first.
6. **Copy rules:** say what happened, then what to do. Use numbers first and plain words. Buttons are
   verbs. Every new string goes in both `I18N.en` and `I18N.es`.
7. **Small, readable diffs.** Add helpers instead of rewriting screens.

---

## 2. Device and condition matrix (test everything here)

| ID | Viewport | Condition |
|---|---|---|
| D1 | 280 × 653 | Folded phone (narrowest) |
| D2 | 320 × 568 | iPhone SE (1st gen) |
| D3 | 375 × 812 | iPhone with notch; also run with a **LINE user agent** |
| D4 | 390 × 844 | Typical phone; main test device |
| D5 | 844 × 390 | Phone in landscape |
| D6 | 390 × 844 | **200% text** (set `html{font-size:200%}`, or zoom the page to 200%) |
| D7 | 390 × 844 | **Offline** (`context.set_offline(True)`) and **storage blocked** (stub `localStorage` to throw) |
| D8 | 1280 × 900 | Desktop, to check for regressions |

The pass bar for every screen on every device: no horizontal scroll (`scrollWidth <= viewport width`),
no console errors, nothing important hidden under fixed bars, and every action reachable.

---

## 3. The 8 edge cases

Each case lists the **root cause**, what's **already done**, the **gaps** to close, the **required
behaviour** and the **tests** that prove it.

### EC1 · Back button or swipe-back (High)

**Root cause:** screens were in-memory state with no browser history, so back left the app.

**Already done:** each screen has its own hash address (`#plan`, `#money`), `go()` pushes it, and
`hashchange` re-renders.

**Gaps to close:**
1. **Back while a sheet is open** should close the sheet, not change screen. When a dialog opens,
   push a history entry (`#money?sheet`) and let back close it. When it closes any other way, remove
   that entry with `history.back()`, guarding against loops.
2. **Restore scroll position.** Back to the Plan should return to where you were, not the top.
   Store `scrollY` for each screen before leaving it.
3. **Tapping the current tab again** scrolls to the top (the common mobile convention) and does not
   add a history entry.
4. **Deep links** like `…#money` open straight onto that screen on first load. An unknown hash falls
   back to Overview without an error.
5. **The root:** back from Overview may leave the app; never trap the user in a loop.
6. **Open disclosures** (for example "2 ideas hidden") don't need to survive back. Write that down as
   a decision.

**Required behaviour (Given / When / Then):**
- *Given* Overview → Plan → Money, *when* the user presses back twice, *then* they see Plan and then
  Overview, each at the scroll position they left.
- *Given* the "Pay anyway?" sheet is open on Money, *when* they press back, *then* the sheet closes,
  "Wait" is applied, and they stay on Money.

**Tests:** Playwright tests `back_steps_through_screens`, `back_closes_sheet_first`,
`back_restores_scroll`, `retap_tab_scrolls_top_no_history`, `deep_link_opens_screen`.

### EC2 · Weak signal, reloads and switching apps (High)

**Root cause:** all state was in memory, so iOS reloading the tab erased the trip.

**Already done:** `saveState()` runs after every render (fields in `PERSIST`), `loadState()` runs at
start, and "Reset demo" clears it.

**Gaps to close:**
1. **Versioned storage.** Save `{v: 2, savedAt, data}`. On load, migrate older versions. If the data
   is corrupt or the wrong shape, discard it, start fresh and show the toast "We couldn't restore
   your last session, so we started fresh." Never crash.
2. **Storage blocked or full.** If `setItem` throws, keep working and show this once per session:
   "This browser isn't saving your trip. Open it in Safari or Chrome to keep your changes." Handle
   `QuotaExceededError` the same way.
3. **Save on `visibilitychange` and `pagehide`** as well as after render, so leaving for LINE saves
   immediately.
4. **Unsaved form input.** The add-booking form and the "Anything else?" field should survive a
   reload. Save draft values on `input` (debounced, ~300 ms) as well as on `change`.
5. **Two tabs open.** Listen for the `storage` event and reload state from the other tab, with the
   toast "Updated from another tab."
6. **Offline indicator.** Use `navigator.onLine` with `online`/`offline` events to show a slim banner:
   "You're offline. Your plan is saved on this phone. Links and AI ideas need a connection." While
   offline, **Get ideas** shows "AI ideas need a connection. Try again when you're back online."
   instead of starting a check.
7. **Slow checks.** Wrap place checking in a cancellable task with a 10-second timeout. Show
   "Checking the map…" for each idea, a **Cancel** button, and after a timeout "The map is slow right
   now. Try again", with a **Try again** button. Never leave a spinner running forever.
8. **Privacy on the device.** `purgeExpired` must also remove sensitive values from saved storage.
   Add a **"Delete my data on this phone"** action to My data, which removes only the current
   viewer's sensitive fields and consents.

**Required behaviour:**
- *Given* a booking added on Money, *when* the page reloads, *then* the booking and the Money screen
  are back.
- *Given* storage throws, *when* the user adds a booking, *then* it works and the "isn't saving"
  notice appears once.
- *Given* offline, *when* they tap Get ideas, *then* they see the offline message and no spinner.

**Tests:**
- Unit: `test_state_roundtrip`, `test_state_migrates_v1`, `test_corrupt_state_ignored`,
  `test_purge_also_clears_saved_copy`.
- Playwright: `reload_keeps_trip`, `storage_blocked_still_works`, `offline_banner_and_ideas_message`,
  `ideas_timeout_then_retry`, `form_draft_survives_reload`, `two_tabs_sync`.

### EC3 · Small screens, landscape, large text (Medium)

**Root cause:** fixed-width parts (the logo plus the risk pill, a grid column without `min-width: 0`)
forced the page wider than the phone.

**Already done:** no overflow at 320, 375 and 390 px; a short risk pill below 420 px; the wordmark
hidden below 360 px; swipeable stats; a bottom-sheet dialog.

**Gaps to close:**
1. **280 px (folded phones).** Fit the top bar, the bottom tab labels (shorten them or show icons
   only, keeping each label as `aria-label`) and the segmented controls (let them wrap).
2. **Landscape (D5).** With only ~390 px of height, the fixed bottom bar plus the sticky top bar eat
   the screen. In landscape, drop the tab labels and the bar's padding, and make the top bar
   non-sticky.
3. **200% text (D6).** Nothing may overlap or clip. Buttons grow; chips wrap; stat values shrink with
   `clamp()`. Check the hero, the stats, the booking rows and the sheet.
4. **On-screen keyboard.** When a text field has focus on a phone, hide the bottom tab bar
   (`visualViewport` resize, or `focusin`/`focusout`) so it doesn't cover the field or the submit
   button. Scroll the focused field into view.
5. **Safe areas.** Respect notches and home indicators (`env(safe-area-inset-*)`) on the top bar,
   the tab bar, the toast and the sheet.

**Tests:** Playwright `no_overflow_matrix` (all screens × D1–D8), `landscape_bars_compact`,
`text_200_no_clip` (checks that no element's right edge is past the viewport and that button text
isn't clipped), `keyboard_hides_tabbar`.

### EC4 · Japanese place names (Medium)

**Root cause:** the word-coverage rule split names on spaces, and Japanese has none.

**Already done:**
- `cjkKey` (NFKC, katakana treated as hiragana, splitting on の and ・, ignoring 寺/神社/駅 endings).
- `latinKey`, and `nameMatch` returning full or partial.
- A partial match becomes **Check it yourself**.
- `sameName` for checked-list lookups, Japanese aliases, and a 9-name Japanese test set (9/9).

**Gaps to close:**
1. **Romaji variants.** Ryōan-ji, Ryoan-ji, Ryouanji and Ryoanji should all match. Strip diacritics
   (NFD, then remove combining marks), treat `ou`/`oo`/`ō` alike, and add `ji` and `dera` as ignored
   endings in Latin text.
2. **Kana variants.** Treat ヴ/ブ, small and large kana (ャ/ヤ) and the long-vowel mark ー
   consistently. Add a test for each.
3. **Old and new kanji forms.** Add a small mapping table (髙→高, 﨑→崎, 德→徳, 邊/邉→辺, 澤→沢).
   Keep it to 20 entries or fewer and document it.
4. **English–Japanese pairs with no shared characters.** "Kyoto Station" against 京都駅 can't be
   matched by characters. Solve it only through **aliases on checked-list items**, never by guessing.
   Add aliases for the 4 checked places and for 10 major stations used in the demo cities.
5. **Grow the Japanese test set to at least 30 names:**
   - 15 real places, in kanji, kana, romaji and mixed forms;
   - 10 invented places, each sitting next to a real one (清水寺ナイトマーケット-style);
   - 5 tricky cases: the same name in another city, a closed place, half-width kana, a full-width
     space, and an old kanji form.

   The rule to hold: **0 invented places shown as Found**. At least 90% of the real ones must be
   Found or, for partial matches, Check.
6. **Explain partial matches.** In the detail panel, show which map place matched ("Matched: 清水寺,
   1.2 km away") so the user can judge it.

**Tests:** unit `test_romaji_macrons`, `test_kana_variants`, `test_itaiji_map`,
`test_station_alias_only`, and `test_places_eval_japanese_30`.

### EC5 · Prices and numbers from a Japanese keyboard (Medium)

**Root cause:** `type=number` fields reject or mangle full-width input on iOS, and the browser's own
English error bubbles replaced ours.

**Already done:** text fields with `inputmode="decimal"`; `normNum()` (full-width digits and commas,
¥ ￥ $ 円, spaces); a price of 0 is rejected with our own message.

**Gaps to close:**
1. **Typing in Japanese.** While the keyboard is still converting (`compositionstart` to
   `compositionend`, or `e.isComposing`), pressing Enter must **not** submit the form.
2. **The 万 unit.** Parse "4.8万", "4万8000" and "48,000円" as 48000. Reject anything ambiguous with
   "Enter a price, like 48000."
3. **Decimals in currencies that have none.** "480.5" in JPY or VND gives "Yen has no decimals.
   Enter a whole number, like 480."
4. **Sanity limit.** More than 10,000,000 in JPY, or the equivalent elsewhere, asks for
   confirmation: "That's ¥120,000,000. Is that right?"
5. **Live preview.** Under the field, show the parsed value with `aria-live`, e.g. "= ¥48,000".
6. **Errors on the field itself.** Show each error under its own field, set `aria-invalid="true"`,
   move focus to the first invalid field, and keep **everything** the user typed, including the
   deadline, refund amount and who-it's-for.
7. **Every number field** gets the same rules (price, refund amount, child age). Expose one tested
   function: `parseAmount(text, currency) -> {ok, minor, error}`.

**Tests:** unit `test_parse_amount_table` with 25 or more cases (full-width, 万, 円, decimals, empty,
letters, negative, huge). Playwright `ime_enter_does_not_submit` (simulate the composition events),
`field_level_errors_keep_input`.

### EC6 · Links and downloads inside LINE and Instagram (Medium)

**Root cause:** in-app browsers block pop-ups and downloads without telling anyone.

**Already done:** links open through a real link element with `noopener noreferrer`, a toast offers
**Copy link**, and the Overview shows an in-app browser notice.

**Gaps to close:**
1. **Use the phone's share sheet.** Where `navigator.share` exists on a phone, offer **Share** next to
   "Copy link", using a title and the URL only.
2. **Detect more in-app browsers:** LINE, Instagram, Facebook, Messenger, TikTok, X/Twitter and
   WeChat. Keep the detection in one tested function, `inAppBrowser(ua)`, which returns
   `{inApp, name}`. Name the app in the notice: "You're inside LINE…".
3. **Downloads in in-app browsers.** Replace **Download** with **Copy as text**, which copies the
   export or itinerary as readable text, plus **Share** where it's available. Say why in one line.
4. **Clipboard blocked.** Fall back to a read-only field with the text pre-selected and the hint
   "Press and hold to copy."
5. **Don't promise exact menu labels.** Write "Open this page in Safari or Chrome from the app's
   menu" unless a label has been checked.

**Tests:** unit `test_in_app_detection` with 10 real user-agent strings, including 3 that are **not**
in-app. Playwright `line_ua_shows_copy_text_not_download` and `clipboard_blocked_fallback`.

### EC7 · Saving My needs with nothing selected, and consent errors (Low–Medium)

**Root cause:** saving was a silent overwrite, and errors appeared away from their cause.

**Already done:** a confirm sheet "Remove your saved needs?" with **Keep them** focused, and a clearer
consent message.

**Gaps to close:**
1. **Unsaved changes.** Show a small "Unsaved changes" tag on the card while the draft differs from
   what's saved. On leaving the screen, keep the draft; on return, show "You have unsaved changes"
   with **Save** and **Discard**.
2. **Error next to its cause.** A missing consent shows its error **directly under the consent
   checkbox**, scrolls it into view, focuses it and sets `aria-describedby`.
3. **Preview before saving:** "We'll save: nut-free, step-free. The group will see: 1 person:
   nut-free."
4. **Withdrawing consent** while values exist asks first: "Turn this off? We'll delete your food
   needs now."
5. **Guardian case.** For 12–17, the consent text and the error both mention a parent or guardian.

**Tests:** Playwright `dirty_state_tag_and_return_prompt`, `consent_error_under_checkbox_focused`,
`withdraw_consent_confirms`, `empty_save_confirm_keeps_by_default`.

### EC8 · Long text everywhere (Low)

**Root cause:** text that can't wrap (no spaces, `nowrap`) and limits enforced only on some fields.

**Already done:** `overflow-wrap: anywhere` on names, headings, banners and captions; chips limited to
the container width.

**Gaps to close:**
1. **Clamp, then expand.** Long names show 2 lines (`line-clamp: 2`), with the full text available on
   tap and through the accessible name.
2. **Limits on every text field**, with a live counter near the limit ("38/40"). Cut text by
   **characters** (`[...str].slice(0, n)`), not UTF-16 units, so emoji and kanji never break.
3. **Buttons with longer Spanish copy** must not overflow at 280 px. Let button text wrap onto two
   lines, centred.
4. **URLs** (`pre.url`) wrap and offer **Copy**.
5. **Pasting** a 2,000-character string into any field must not freeze or break the layout.

**Tests:** unit `test_truncate_by_code_point` (emoji, kanji, surrogate pairs). Playwright
`paste_2000_chars_no_overflow`, `spanish_buttons_fit_280`.

---

## 4. Cross-cutting checks

- **Accessibility:**
  - Tab through the happy path on desktop and with VoiceOver gestures in mind.
  - Every icon-only control has an `aria-label`.
  - Sheets trap focus, and focus returns to the control that opened them.
  - Live regions announce saves, errors and toasts.
- **Motion:** with `prefers-reduced-motion: reduce`, there are no sheet or toast animations.
- **Performance:**
  - A full render takes under 16 ms on D4 with the demo data (measure it).
  - Saves are debounced.
  - No layout thrashing in scroll handlers.
- **Spanish:** run the happy path in Spanish on D1 and D4 and fix any text that overflows.

---

## 5. Microcopy to add (both languages)

| Key | English |
|---|---|
| `state.restore_failed` | We couldn't restore your last session, so we started fresh. |
| `state.not_saving` | This browser isn't saving your trip. Open it in Safari or Chrome to keep your changes. |
| `state.other_tab` | Updated from another tab. |
| `net.offline` | You're offline. Your plan is saved on this phone. Links and AI ideas need a connection. |
| `ideas.offline` | AI ideas need a connection. Try again when you're back online. |
| `ideas.slow` | The map is slow right now. Try again. |
| `num.example` | Enter a price, like 48000. |
| `num.no_decimals` | {currency} has no decimals. Enter a whole number, like 480. |
| `num.confirm_big` | That's {amount}. Is that right? |
| `inapp.notice` | You're inside {app}. Links and downloads work best in Safari or Chrome. |
| `inapp.copy_text` | Copy as text |
| `copy.hold` | Press and hold to copy. |
| `needs.unsaved` | Unsaved changes |
| `needs.preview` | We'll save: {list}. The group will see: {summary}. |
| `needs.withdraw_confirm` | Turn this off? We'll delete your food needs now. |
| `data.delete_device` | Delete my data on this phone |

---

## 6. Definition of done

- [ ] Every gap above is closed, or written down with a reason in the report.
- [ ] Unit tests: the existing 63 plus every new one, all passing in Node and on the Checks screen.
- [ ] The evaluation still shows 0 invented places as real, including the 30-name Japanese set.
- [ ] Every Playwright test passes on every device in the matrix (D1–D8), with no console errors.
- [ ] You opened and looked at screenshots of the happy path on D1, D4, D5 and D6.
- [ ] The Checks screen's "Found while building" lists anything new you discovered.
- [ ] Republished to the same artifact with `shared_live: "org"`, and you confirmed the live version
  loads.

---

## 7. Things you must not do

- Don't add a framework, a bundler or a CDN script.
- Don't save sensitive needs without consent, or keep them past the auto-delete date, anywhere,
  device storage included.
- Don't show an invented place as Found to make a test pass. Fix the rule or the test data.
- Don't block a payment. Warn and let the user choose.
- Don't silence an error to make a check pass.

---

## 8. Note for the Python app

Every rule you add to `core.js` (`parseAmount`, `inAppBrowser`, the Japanese matching additions, state
versioning) needs a matching Python version in `fravel/core/` with the same test cases. List each one
in the report under "Port to Python".

---

## 9. Report (use exactly this structure)

```markdown
# FRAVEL prototype: 8 edge cases resolved

## Summary
<3–5 plain sentences: what a first-time Tokyo phone user now experiences.>

## Edge cases
| # | Edge case | Before | Now | Tests added | Status |
|---|---|---|---|---|---|

## Evidence
- Unit tests: x/y passing (list the new ones)
- Evaluation: real a/b · invented shown as real 0/n · Japanese c/d
- Device matrix: table of screens × D1–D8 (✓ or the issue)
- Screenshots looked at: list

## Decisions
<numbered, one line each>

## Not done / risks
<anything partial, why, and what's needed>

## Port to Python
<function → target module → test names>
```

Be honest. A smaller set of fully working fixes beats a larger set with quiet gaps.
