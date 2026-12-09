# FRAVEL

A trip plan you can trust, alone or together. One place for the route, the day plan, visas and passports, stays, money and the group, with every fact labelled **Verified** (with a source and a check date), **Estimate**, **Pending** or **Check**.

Written in Python only: [NiceGUI](https://nicegui.io) for the interface, SQLModel and SQLite for storage. There is no hand-written JavaScript and no separate front end.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env                                     # optional; the app works without changes
python -m fravel.app                                     # or: fravel
```

Open http://localhost:8080 and press **Open an example trip** to look around, or **Plan a trip** to start the 5-step wizard.

| Variable | Default | What it does |
|---|---|---|
| `ANTHROPIC_API_KEY` | empty | Turns on **Ideas (AI)** on the day plan. Without it, that button is hidden and nothing else changes. |
| `FRAVEL_MODEL` | `claude-sonnet-5-5` | The model used for ideas. |
| `FRAVEL_DB` | `./fravel.db` | Path to the SQLite file. |
| `FRAVEL_PORT` | `8080` | The port. |
| `FRAVEL_STORAGE_SECRET` | dev value | Signs the browser storage cookie. **Set your own in production.** |

Keep secrets in environment variables only. `.env.example` lists them, and no key is in the code.

## The website (`/web`) and its API (`/api`)

The repository also holds the FRAVEL **website**: a single-page version of the planner (questionnaire, day-by-day
trip, map, budget, bookings; 230 country looks; the redesign from `docs/prompts/website-redesign-prompt.md`). It also
runs on its own as a Claude artifact. This app serves it at **http://localhost:8080/web/** and gives it an API at
`/api` (`fravel/webapi`), so the work that needs a server happens here:

- **AI trip writing** through a pluggable writer: Claude with `ANTHROPIC_API_KEY` (default), your own service with
  `FRAVEL_WRITER=http` + `FRAVEL_WRITER_URL`, or `FRAVEL_WRITER=off`.
- **Saved trips and share links**, only with `FRAVEL_WEB_CLOUD=1` (off by default: trips stay on the device).
- **Map search and walking routes** with `FRAVEL_GEOAPIFY_KEY` (the key stays on the server).
- **Email** of trip links: a slot that answers 501 until a mail service is wired in.

See [web/README.md](web/README.md) for how the site is built, and [web/API.md](web/API.md) for the contract.

## Tests

```bash
pytest tests/unit -q                       # 236 tests, under a second (17 for the website API)
pytest -m e2e -q                           # app flows at 1280 and 390 px, plus the website at /web with a stand-in AI writer
python web/tests/check_site.py             # 19 checks on the website build (redesign brief §11)
python tools/shots.py http://localhost:8080 docs/screens   # screenshots of every screen plus an overflow check
ruff check fravel tests tools && mypy fravel
```

For the e2e tests, run `playwright install chromium` once, or point `FRAVEL_CHROME` to an installed Chrome.

## Phones and Japanese keyboards
Prices accept full-width digits, commas, ¥/円 and 万 (type "4.8万" for ¥48,000). Text follows your phone's text-size setting.
Opened inside LINE or Instagram? The app says so, and the Guide's "Copy as text" works where downloads don't.

## What's where

```
fravel/
  app.py            routes and entry point
  config.py         environment variables
  models.py         SQLModel tables + TripBundle
  db.py             save/load whole trips, share tokens, activity feed, metrics events
  data_loader.py    validated reference data (a VERIFIED fact without a known source fails to load)
  data/             sources, FX rates, Japan + Vietnam guides (cities, legs, rules, phrases)
  core/             pure logic, no UI: entry rules, dates, plan builder, legs + JR Pass, budget,
                    settle-up, to-do timeline, phases + Today, validation, export (JSON/ICS/HTML/PDF), trust
  ai/               optional Anthropic client + "Ideas" dialog
  webapi/           /api for the website: writer slot (Anthropic | your HTTP service), saved trips, map proxy, email slot
  i18n/             en + es strings, RTL flag
  ui/               theme tokens, icons, illustration, components, pages
tests/unit, tests/e2e
tools/              build_seed.py (rebuilds data/), shots.py (screenshots)
web/                the website: site/ (built), src/ (how it is built), original/, tests/check_site.py
docs/screens/       screenshots at 1280 and 390 px
```

See **REPORT.md** for what was built against the spec, **DECISIONS.md** for the choices made, **PLAN.md** for the milestones and **TODO.md** for what's left.

## Privacy in one paragraph

FRAVEL asks only for what the plan needs: a nickname and passport country per traveller, an optional passport expiry date, and optional food needs and step-free preference. It never asks for real names, birth dates, email addresses, phone numbers, home addresses or passport numbers. Trip files and calendar exports never include share links. The AI receives only the city and the travel style. You can delete one trip, or everything, from inside the app.

## No Python on your computer?

- **GitHub Codespaces (runs in your browser).** Put this folder in a GitHub repository and press **Code → Codespaces → Create codespace**. The included `.devcontainer` installs everything, starts the app and opens it in a new tab (allow pop-ups if nothing appears; the **Ports** tab has the link too).
- **Hugging Face Spaces (a public link).** Create a Space with SDK **Docker**, upload every file in this folder, and add these lines at the very top of the Space's README.md:
  ```
  ---
  sdk: docker
  app_port: 7860
  ---
  ```
  The included `Dockerfile` installs and starts the app.
