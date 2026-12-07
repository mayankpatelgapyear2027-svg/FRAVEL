# To do next

- [ ] **Translate content, not only interface text.** Guide facts and to-do texts are English. The interface text (navigation, headings, buttons, wizard) is in en and es.
- [ ] **Add an RTL language** reviewed by a native speaker. The layout already supports it.
- [ ] **Re-check every source before 2027-03-03.** That is 90 days after they were checked on 2026-12-03, and the app warns once they are older.
- [ ] **Push notifications** for to-dos, as an alternative to ICS reminders.
- [ ] **More destinations** (each needs official sources checked for entry rules, emergency numbers and transport). Add a JSON file under `fravel/data/destinations/`; the validator enforces sources.
- [ ] **mypy --strict.** `mypy fravel` passes with the project settings; `--strict` would also need return types on every UI callback.
- [ ] **Production hardening:** HTTPS, a real `FRAVEL_STORAGE_SECRET`, backups of the SQLite file, and rate limiting on share-link lookups.
