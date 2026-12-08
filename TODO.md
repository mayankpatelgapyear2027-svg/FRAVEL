# To do next

- [ ] **Translate content, not only interface text.** Guide facts and to-do texts are English. The interface text (navigation, headings, buttons, wizard) is in en and es.
- [ ] **Add an RTL language** reviewed by a native speaker. The layout already supports it.
- [ ] **Re-check every source before 2027-03-03.** That is 90 days after they were checked on 2026-12-03, and the app warns once they are older.
- [ ] **Push notifications** for to-dos, as an alternative to ICS reminders.
- [ ] **More destinations** (each needs official sources checked for entry rules, emergency numbers and transport). Add a JSON file under `fravel/data/destinations/`; the validator enforces sources.
- [ ] **mypy --strict.** `mypy fravel` passes with the project settings; `--strict` would also need return types on every UI callback.
- [ ] **Production hardening:** HTTPS, a real `FRAVEL_STORAGE_SECRET`, backups of the SQLite file, and rate limiting on share-link lookups.
- [ ] **Build segments S1–S3 of the trust, money and privacy build prompt** (place checker using `core/names`, refundability and money at risk, consent for needs). v1.2 added only the mobile edge cases that apply to the current app.
- [ ] **Test on real phones:** iPhone Safari, Android Chrome, inside LINE and Instagram, VoiceOver and TalkBack, a real Japanese keyboard.
- [ ] **Spanish review** of the new messages by a native speaker.

