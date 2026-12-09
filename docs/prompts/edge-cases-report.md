# FRAVEL prototype: 8 edge cases resolved

*8 December 2026 · artifact version 1796708555 (shared with the organisation)*

## Summary
A first-time traveller in Tokyo, on a phone, can now finish Overview → AI ideas → Add to Plan → Money
without losing work.

- **Back button:** steps between screens, closes open confirmation sheets first, and returns you to
  where you were on the page.
- **Saving:** the trip survives reloads, switching to LINE, two open tabs and blocked storage.
- **Offline:** shows a clear banner instead of an endless spinner.
- **Japanese:** input works, including converting to kanji, 4.8万-style prices and mixed-script place
  names.
- **Layout:** nothing scrolls sideways on a folded phone, in landscape, at 200% text or in Spanish.
- **Inside LINE:** downloads that can't work are replaced with copy and share.

## Edge cases

| # | Edge case | Before | Now | Tests added | Status |
|---|---|---|---|---|---|
| 1 | Back button / swipe-back | Hash routing only; sheets ignored back; scroll lost | Back closes a sheet first (safe choice kept); scroll restored per screen; re-tapping a tab scrolls to the top with no history entry; deep links work; unknown links fall back to Overview | back_steps_through_screens, back_closes_sheet_first, retap_tab_scrolls_top_no_history, deep_link_opens_screen | Done |
| 2 | Weak signal, reloads, switching apps | Unversioned save after each render | Versioned saves `{v:2}` with v1 migration and corrupt-data recovery; works with storage blocked (warns once); saves when hidden or closed; form drafts kept; two tabs sync; an idle tab never overwrites; offline banner; AI ideas offline message; 10 s timeout with Cancel / Try again; "Delete my data on this phone"; auto-delete also clears the saved copy | Unit: test_state_roundtrip, test_state_migrates_v1, test_corrupt_state_ignored, test_purge_also_clears_saved_copy. E2E: reload_keeps_trip, storage_blocked_still_works, offline_banner_and_ideas_message, ideas_timeout_then_retry, form_draft_survives_reload, two_tabs_sync, corrupt_state_recovers, v1_state_migrates, delete_my_data_on_this_phone | Done |
| 3 | Small screens, landscape, large text | OK at 320–390 px only | 280 px with icon-only tabs that keep their names for screen readers; landscape has a compact bar, non-sticky header and folded prototype controls; text sizes in rem, tested at 200%; tab bar hides while typing; safe-area padding | no_overflow_matrix (10 screens × D1–D8), landscape_bars_compact, text_200_no_clip, keyboard_hides_tabbar | Done |
| 4 | Japanese place names | 9-name set; no romaji, kana or old-kanji handling | Romaji variants (Ryōan-ji = Ryoan-ji = Ryouanji = Ryoanji); ヴ/ブ, small kana and ー handled; 20-entry old-kanji table; 10 station aliases (no guessing); 30-name Japanese set; partial matches say what matched and how far away | test_romaji_macrons, test_kana_variants, test_itaiji_map, test_station_alias_only, test_match_explained, test_places_eval_japanese_30, partial_match_explained_in_ui | Done |
| 5 | Prices from a Japanese keyboard | normNum only; one error at the bottom of the form | `parseAmount()` handles full-width, 万, 円, ¥ and currency codes, rejects decimals in yen, too many decimals, 0 and negatives; Enter ignored while converting; live "= ¥48,000" preview; confirm above ¥10,000,000; errors under each field with `aria-invalid` and focus on the first; everything typed is kept | test_parse_amount_table (25 cases), ime_enter_does_not_submit, field_level_errors_keep_input, price_preview_and_big_confirm | Done |
| 6 | Links and downloads inside LINE / Instagram | One user-agent check; downloads silently failed | `inAppBrowser()` detects 7 apps and names the app; "Copy as text" and Share replace Download; Share in link toasts; copy fallback sheet with text pre-selected; neutral "from the app's menu" wording | test_in_app_detection (11 user agents, 3 not in-app), line_ua_shows_copy_text_not_download, clipboard_blocked_fallback | Done |
| 7 | Empty Save on My needs, consent errors | Confirm sheet only | "Unsaved changes" tag and a Save / Discard prompt on return; consent error under its checkbox, focused, with `aria-describedby`; "We'll save… The group will see…" preview; confirm before withdrawing consent; guardian wording | dirty_state_tag_and_return_prompt, consent_error_under_checkbox_focused, withdraw_consent_confirms, empty_save_confirm_keeps_by_default | Done |
| 8 | Long text | Wrapping on some elements | Names clamp to 2 lines (tap to expand); counters near limits; cutting by character (emoji- and kanji-safe); route list wraps; buttons wrap below 420 px; links can be copied; 2,000-character paste is safe | test_truncate_by_code_point, paste_2000_chars_no_overflow, spanish_buttons_fit_280 | Done |

## Evidence
- **Unit tests:** 76/76 in Node and on the in-page Checks screen.
  - New: test_romaji_macrons, test_kana_variants, test_itaiji_map, test_station_alias_only,
    test_match_explained, test_places_eval_japanese_30, test_parse_amount_table,
    test_in_app_detection, test_truncate_by_code_point, test_state_roundtrip,
    test_state_migrates_v1, test_corrupt_state_ignored, test_purge_also_clears_saved_copy.
- **Browser tests:** 31/31, including render_under_16ms (1.6–3.0 ms per screen) and
  unit_tests_in_page.
- **Test sets:** real places 30/30 · invented shown as real 0/10 · edge cases 4/4 · Japanese 30/30
  (0 invented Japanese names shown as Found).
- **Device matrix:** 10 screens × D1 (280), D2 (320), D3 (375 + LINE), D4 (390), D5 (landscape),
  D6 (200% text), D7 (offline + storage blocked), D8 (desktop). No sideways scroll and no console
  errors anywhere.
- **Screenshots checked:** the happy path (Overview, AI ideas, Plan, Money) on D1, D4, D5 and D6.

## Decisions
1. Open disclosures (for example "3 ideas hidden") close when you navigate back. They are cheap to
   reopen.
2. A Japanese name that only partly matches a real place shows as **Check it yourself**, never Found.
   Invented names next to real ones (清水寺ナイトマーケット) land there or in Not found.
3. English–Japanese pairs with no shared characters match only through a fixed alias list (10
   stations plus checked-list aliases). The app never guesses.
4. Two tabs: an idle tab never saves. If both tabs edit at the same moment, the last save wins.
5. Text sizes are now in rem, so the phone or browser text-size setting applies.
6. AI ideas time out after 10 s. The "Slow" checker option exists only to demonstrate this.
7. In-app browser detection uses the user agent. The notice is advice only and never blocks anything.
8. Prototype controls are folded on phones and in landscape so the app gets the screen.
9. The old-kanji table is limited to 20 entries. Each new entry needs a test.

## Not done / risks
- **No real devices.** Everything ran in an emulated phone browser (Chromium). It still needs testing
  on a real iPhone (Safari), Android (Chrome), inside the real LINE and Instagram apps, and with
  VoiceOver and TalkBack.
- **Simulated input.** Japanese keyboard conversion was simulated with composition events, and the
  phone share sheet can't run in a headless browser.
- **Sensitive data on the device.** In this prototype, food and step-free needs are saved on the
  phone, unencrypted. They need consent, delete themselves after 30 days and have a delete button.
  The Python app should keep them server-side as the build prompt says.
- **Test set size.** Places total 74, against the 200 the research suggested.
- **Spanish.** The new Spanish text needs a native speaker's review.
- **Fonts.** These load from Google Fonts and fall back to system fonts when blocked. The real app
  should host them itself.

## Port to Python

| JS function (core.js) | Target module | Tests to port |
|---|---|---|
| `parseAmount` | fravel/core/money_input.py | test_parse_amount_table (all 25 cases) |
| `inAppBrowser` | fravel/core/client_env.py | test_in_app_detection (11 user agents) |
| `cjkKey`, `kanaFold`, `ITAIJI`, `latinKey`, `compactLatin`, `STATION_ALIASES`, `nameMatch`, `sameName` | fravel/core/places.py | test_romaji_macrons, test_kana_variants, test_itaiji_map, test_station_alias_only, test_japanese_*, test_places_eval_japanese_30 |
| `judge` (partial → CHECK, `match` explanation) | fravel/core/places.py | test_judge_*, test_match_explained |
| `packState` / `unpackState` | fravel/core/state.py (for exported or imported trip files) | test_state_roundtrip, test_state_migrates_v1, test_corrupt_state_ignored |
| `clip` | fravel/core/text.py | test_truncate_by_code_point |
