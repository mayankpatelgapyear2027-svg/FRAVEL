# FRAVEL website (`web/`)

The FRAVEL trip planner as a single web page: a questionnaire, then a day-by-day trip with map, hotels, transport,
budget and bookings, every price and time labelled **Verified**, **Estimated** or **Pending**. It runs on its own in
the browser (it is also published as a Claude artifact), and it can hand the work that needs a server to this app's
API (`fravel/webapi`, contract in [API.md](API.md)).

Run the app (`python -m fravel.app`) and open **http://localhost:8080/web/**.

## What's where

```
web/
  site/        the built website: index.html, config.js, data/ (world map), i18n/ (7 more languages),
               py/ (the trip logic in Python, run in the browser by Pyodide), fonts/ (self-hosted, OFL)
  src/         how site/ is made: count-checked patches to the original bundle, plus the layers they add
    build.py            python web/src/build.py  ->  web/site/
    patches.py          the runner; it chains patches_more.py -> patches_py.py -> patches_country.py, then patches_redesign.py
    patches_more.py     bug fixes, English trip text, privacy (age bands, no email), AI hardening, exports
    patches_py.py       Python (Pyodide) for checks, AI-answer repair, English text, age bands, calendar/text export
    patches_country.py  a different look for each of 230 countries (country_theme.js)
    patches_redesign.py the FRAVEL redesign (redesign.js): tokens, brand, landing, routes, trust pages, design system,
                        and the backend hook (config.js, cloud saving as an opt-in)
    python/             source of site/py
    fonts/              Zen Kaku Gothic New + Noto Sans, Latin subsets, with their licences
  original/    the original page and its minified bundle (the base every patch applies to)
  tests/check_site.py  19 automated checks from the redesign brief (sideways scroll, contrast, no early errors,
                       back/forward, one language per screen, no internal codes, landmarks, fonts…)
```

`web/build/` is a scratch folder for the patched bundle; it isn't committed.

## Build and check

```bash
python web/src/build.py                       # rebuild web/site (fails loudly if any patch no longer matches)
python web/tests/check_site.py web/site       # 19 checks in Chrome (FRAVEL_CHROME=/path/to/chrome if needed)
pytest -m e2e tests/e2e/test_website.py       # the site served by the app at /web, talking to /api
pytest tests/unit/test_webapi.py              # the API on its own
```

## Running modes

| Where it runs | config.js | AI | Trips saved |
|---|---|---|---|
| Claude artifact / static host | `{}` | Claude in the artifact, if allowed; otherwise researched data only | this browser |
| This app at `/web`, default | `{api:"/api", cloud:false}` | the app's writer (`FRAVEL_WRITER`) | this browser |
| This app with `FRAVEL_WEB_CLOUD=1` | `{api:"/api", cloud:true}` | the app's writer | this browser + the server, with share links |

## Known gaps
New screens from the redesign are written in English and Spanish; the 7 AI-translated languages show those screens in
English. Email sending is a slot (`501`). Per-day URLs, swipe between days and the phone settings sheet are not built yet.
