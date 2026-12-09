"""Build the FRAVEL website: python web/src/build.py  ->  web/site/

1. patches.py applies every count-checked patch to web/original/bundle.orig.js (-> web/build/bundle.js).
2. The patched bundle replaces the original one inside web/original/index.html.
3. Head edits: FRAVEL title and icons, self-hosted fonts (no Google Fonts), config.js before the bundle.
4. Copies data/, i18n/, py/ (the in-page Python core) and fonts/ next to it, and writes the default config.js.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys

SRC = pathlib.Path(__file__).resolve().parent
WEB = SRC.parent
ORIG = WEB / "original"
SITE = WEB / "site"

FAV = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%2316181D'/%3E"
       "%3Cpath d='M9 21a7 7 0 0 1 14 0z' fill='%23E0573A'/%3E%3Crect x='6' y='21' width='20' height='2.2' rx='1.1' fill='%23FAF7F2'/%3E%3C/svg%3E")
DESC = ("FRAVEL plans your trip from a short questionnaire: a day-by-day itinerary, map, hotels, transport and budget, "
        "with every price and time labelled Verified, Estimated or Pending. No account; trips stay on your device.")
# Default runtime config: no server. The FRAVEL app serves its own /web/config.js with {api: "/api", ...} instead.
CONFIG_JS = ("// FRAVEL website runtime config. Empty = standalone (as a Claude artifact or on any static host).\n"
             "// When the FRAVEL app serves the site at /web, it answers /web/config.js itself with {api: \"/api\", cloud: ...}.\n"
             "window.ATP_CONFIG = window.ATP_CONFIG || {};\n")


def build() -> pathlib.Path:
    subprocess.run([sys.executable, str(SRC / "patches.py")], check=True)
    bundle = (WEB / "build" / "bundle.js").read_bytes().decode("utf-8").removesuffix("\n")
    lines = (ORIG / "index.html").read_bytes().decode("utf-8").split("\n")
    assert lines[1025].startswith("<script>(()=>{var CL=") and lines[1100].endswith("</script>"), "original index.html changed"
    html = "\n".join(lines[:1025] + ["<script>" + bundle + "</script>"] + lines[1101:])

    head_edits = [
        ('<meta name="theme-color" content="#FBF9F5">',
         '<meta name="theme-color" content="#FAF7F2" media="(prefers-color-scheme: light)">\n'
         '<meta name="theme-color" content="#111214" media="(prefers-color-scheme: dark)">\n<meta name="color-scheme" content="light dark">'),
        ('<title>AI Travel Planner</title>', '<title>FRAVEL · Travel made easy, honestly</title>\n'
         f'<link rel="icon" href="{FAV}">\n<link rel="apple-touch-icon" href="{FAV}">\n'
         '<meta property="og:title" content="FRAVEL · Travel made easy, honestly">\n'
         f'<meta property="og:description" content="{DESC}">\n<meta property="og:type" content="website">\n'
         '<meta name="referrer" content="strict-origin-when-cross-origin">\n<script src="config.js"></script>'),
    ]
    for old, new in head_edits:
        assert html.count(old) == 1, old
        html = html.replace(old, new)
    out, n_desc = [], 0
    for ln in html.split("\n"):
        if ln.startswith('<meta name="description"') or ln.startswith('<meta name="claude:search"'):
            out.append(f'<meta name="{ln.split(chr(34))[1]}" content="{DESC}">')
            n_desc += 1
        elif "fonts.googleapis.com" in ln or "fonts.gstatic.com" in ln:
            continue  # fonts are self-hosted
        else:
            out.append(ln)
    assert n_desc == 2
    html = "\n".join(out).replace('<html lang="es">', '<html lang="en">', 1)

    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_bytes(html.encode("utf-8"))
    for d in ("data", "i18n"):
        shutil.copytree(ORIG / d, SITE / d, dirs_exist_ok=True)
    shutil.copytree(SRC / "python", SITE / "py", dirs_exist_ok=True)
    # the artifact host does not serve .py files: the page loads the source wrapped as a JSON string
    (SITE / "py" / "planner_core.json").write_text(json.dumps((SRC / "python" / "planner_core.py").read_text(encoding="utf-8")), encoding="utf-8")
    shutil.copytree(SRC / "fonts", SITE / "fonts", dirs_exist_ok=True)
    (SITE / "config.js").write_text(CONFIG_JS, encoding="utf-8")
    return SITE / "index.html"


if __name__ == "__main__":
    print(build())
