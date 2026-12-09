"""Automated checks from the redesign brief §11, on the built site (headless Chrome, fixed clock).

Usage: python web/tests/check_site.py [web/site]   (FRAVEL_CHROME=/path/to/chrome to pick a browser)
"""
from __future__ import annotations
import contextlib, functools, http.server, json, re, sys, threading, pathlib
from playwright.sync_api import sync_playwright
import os
SITE = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[1] / "site")
OUT = pathlib.Path(os.environ.get("FRAVEL_CHECK_OUT", "/tmp/fravel-site-check")); OUT.mkdir(parents=True, exist_ok=True)
CHROME = os.environ.get("FRAVEL_CHROME", "/usr/bin/google-chrome")
R: dict = {}
FAIL: list = []
def check(name, ok, info=""):
    R[name] = {"ok": bool(ok), "info": info}
    if not ok: FAIL.append(name)

@contextlib.contextmanager
def server():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE); h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start()
    try: yield f"http://127.0.0.1:{s.server_address[1]}/index.html"
    finally: s.shutdown()

def new(b, w=390, dark=False, lang="en", h=860, extra=""):
    c = b.new_context(viewport={"width": w, "height": h}, color_scheme="dark" if dark else "light", locale="en-GB")
    pg = c.new_page(); pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.route("https://cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.route("https://fonts.googleapis.com/**", lambda r: (pg.errs.append("google fonts requested"), r.abort()))
    pg.clock.install(time="2026-12-08T12:00:00+09:00")
    pg.add_init_script(f"localStorage.setItem('atp:v1:lang','\"{lang}\"');{extra}")
    return c, pg

HSCROLL = "()=>document.documentElement.scrollWidth-document.documentElement.clientWidth"
CONTRAST = r"""(sel)=>{const px=c=>{const m=c.match(/[\d.]+/g).map(Number);if(c.startsWith('color('))return{r:m[0]*255,g:m[1]*255,b:m[2]*255,a:m.length>3?m[3]:1};return{r:m[0],g:m[1],b:m[2],a:m.length>3?m[3]:1}};
 const lum=({r,g,b})=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
 const bgOf=el=>{let stack=[];while(el){const c=px(getComputedStyle(el).backgroundColor);if(c.a>0)stack.push(c);if(c.a>=1)break;el=el.parentElement}
   let out={r:255,g:255,b:255};const root=px(getComputedStyle(document.body).backgroundColor);if(!stack.length||stack[stack.length-1].a<1)stack.push(root.a?root:out);
   out=stack.pop();while(stack.length){const c=stack.pop();out={r:c.r*c.a+out.r*(1-c.a),g:c.g*c.a+out.g*(1-c.a),b:c.b*c.a+out.b*(1-c.a)}}return out};
 return [...document.querySelectorAll(sel)].filter(e=>e.offsetParent!==null&&e.textContent.trim()).slice(0,12).map(e=>{const f=px(getComputedStyle(e).color),b=bgOf(e);
   const L1=lum(f),L2=lum(b);return{t:e.textContent.trim().slice(0,30),r:+((Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05)).toFixed(2)}})}"""
ES_WORDS = re.compile(r"\b(noches|noche|viajeros|Llegada|Tokio|Kioto|Sáb|Mié|Jue|Vie|días|Persona \d|Hab\.|Pendiente|Estimado|Verificado|siguiente|Volver)\b")
EN_WORDS = re.compile(r"\b(nights|travellers|Arrival|Pending|Estimated|Verified|Next|Back|Create my trip|See an example)\b")
CODES = re.compile(r"\b[RGPQX]\d\b")

with server() as url, sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"], **({"executable_path": CHROME} if pathlib.Path(CHROME).exists() else {}))

    # 1 sideways scroll matrix: 280/320/390/landscape, light+dark, key screens
    rows = []
    for w, h in ((280, 700), (320, 640), (390, 860), (844, 390), (1280, 860)):
        for dark in (False, True):
            for route in ("#/", "#/plan/destination", "#/trip/family/home", "#/trip/family/days", "#/trip/family/budget", "#/trips", "#/privacy", "#/design"):
                c, pg = new(b, w, dark, h=h); pg.goto(url + route); pg.wait_for_timeout(500)
                sx = pg.evaluate(HSCROLL); rows.append((w, h, dark, route, sx)); c.close()
    bad = [r for r in rows if r[4] > 1]
    check("no_sideways_scroll", not bad, f"{len(rows)} combos; overflow: {bad[:6]}")

    # 1b 200% text on a 390 phone
    c, pg = new(b, 390); pg.goto(url + "#/"); pg.wait_for_timeout(400)
    pg.add_style_tag(content="html{font-size:200%!important}"); pg.wait_for_timeout(200)
    check("no_sideways_scroll_200pct_text", pg.evaluate(HSCROLL) <= 1, str(pg.evaluate(HSCROLL))); c.close()

    # 2 contrast of key controls in both themes
    worst = []
    for dark in (False, True):
        for route, sels in (("#/", ".curFace, .btn.pri, .rdHead .btn, h1, .lead, .rdCard p, .rdFoot a, .chip"),
                            ("#/plan/destination", ".curFace, .btn.pri, .btn, h1, .stepTxt, .tg, .mut"),
                            ("#/trip/family/home", ".btn.pri, .chip, h1, .mut, .msg div"),
                            ("#/design", ".btn.pri, .btn.danger, .chip, .rdBanner p")):
            c, pg = new(b, 390, dark); pg.goto(url + route); pg.wait_for_timeout(600)
            res = pg.evaluate(CONTRAST, sels)
            for x in res:
                if x["r"] < 4.5: worst.append((route, "dark" if dark else "light", x["t"], x["r"]))
            c.close()
    check("contrast_key_text_ge_4.5", not worst, json.dumps(worst[:10], ensure_ascii=False))

    # 3 no red before the user acts (steps 1 and 2 on arrival) + Next shows and focuses the first problem
    c, pg = new(b, 390); pg.goto(url + "#/"); pg.wait_for_timeout(400)
    pg.get_by_role("button", name="Create my trip").click(); pg.wait_for_timeout(400)
    red1 = pg.evaluate("()=>({inv:document.querySelectorAll('[aria-invalid=true]').length,err:document.querySelectorAll('.msg.error').length,fix:document.querySelectorAll('.qfix').length})")
    nxt = pg.get_by_role("button", name="Next")
    check("next_always_enabled", nxt.is_enabled())
    nxt.click(); pg.wait_for_timeout(400)
    after = pg.evaluate("()=>({inv:document.querySelectorAll('[aria-invalid=true]').length,err:document.querySelectorAll('.msg.error').length,fix:document.querySelectorAll('.qfix').length,focus:document.activeElement&&(document.activeElement.getAttribute('aria-invalid')||document.activeElement.className),hash:location.hash})")
    check("no_red_on_arrival_step1", red1 == {"inv": 0, "err": 0, "fix": 0}, str(red1))
    check("next_shows_and_focuses_error", after["err"] >= 1 and after["fix"] == 1 and after["hash"] == "#/plan/destination" and after["focus"] in ("true", "msg error"), str(after))
    pg.screenshot(path=str(OUT / "step1_after_next.png"))
    pg.get_by_role("button", name=re.compile("Japan")).first.click(); pg.wait_for_timeout(300)
    pg.get_by_role("button", name="Next").click(); pg.wait_for_timeout(400)
    red2 = pg.evaluate("()=>({inv:document.querySelectorAll('[aria-invalid=true]').length,err:document.querySelectorAll('.msg.error').length,fix:document.querySelectorAll('.qfix').length,hash:location.hash})")
    check("no_red_on_arrival_step2", red2 == {"inv": 0, "err": 0, "fix": 0, "hash": "#/plan/dates"}, str(red2))
    pg.screenshot(path=str(OUT / "step2_arrival.png"), full_page=True)
    # 4 back / forward through the questionnaire, reload keeps the draft and the step
    pg.go_back(); pg.wait_for_timeout(400); h_back = pg.evaluate("location.hash"); t_back = pg.inner_text("h1")
    pg.go_forward(); pg.wait_for_timeout(400); h_fwd = pg.evaluate("location.hash")
    pg.reload(); pg.wait_for_timeout(700); h_rel = pg.evaluate("location.hash"); cc = pg.evaluate("(()=>{let v=JSON.parse(localStorage.getItem('atp:v1:draft'));if(typeof v==='string')v=JSON.parse(v);return v.cc})()")
    pg.go_back(); pg.go_back(); pg.wait_for_timeout(400); h_home = pg.evaluate("location.hash")
    check("back_forward_reload", h_back == "#/plan/destination" and "Where" in t_back and h_fwd == "#/plan/dates" and h_rel == "#/plan/dates" and cc == "JP" and h_home in ("#/", ""),
          f"back={h_back} fwd={h_fwd} reload={h_rel} cc={cc} home={h_home}")
    # reload of the bare address shows the home page (with Carry on), not step 2
    pg.goto(url); pg.wait_for_timeout(600)
    check("bare_address_shows_home", pg.evaluate("location.hash") in ("", "#/") and pg.get_by_role("button", name="Carry on where you left off").count() == 1, pg.evaluate("location.hash"))
    c.close()

    # 5 one language: English mode has no Spanish on the main screens; Spanish mode has no English UI words on the same screens
    leaks = {}
    for lang, rx in (("en", ES_WORDS), ("es", EN_WORDS)):
        for route in ("#/", "#/plan/destination", "#/trip/family/home", "#/trip/family/days", "#/trip/family/hotels", "#/trip/family/transport", "#/trip/family/budget", "#/trip/family/bookings", "#/trip/family/info", "#/trips", "#/facts", "#/privacy"):
            c, pg = new(b, 1280, lang=lang); pg.goto(url + route); pg.wait_for_timeout(700)
            txt = pg.inner_text("body"); hits = sorted(set(m.group(0) for m in rx.finditer(txt)))
            if hits: leaks[f"{lang} {route}"] = hits[:8]
            c.close()
    check("one_language_per_screen", not leaks, json.dumps(leaks, ensure_ascii=False))

    # 6 no internal codes visible
    codes = {}
    for route in ("#/trip/family/home", "#/plan/profile"):
        c, pg = new(b, 1280); pg.goto(url + route); pg.wait_for_timeout(700)
        hits = sorted(set(CODES.findall(pg.inner_text("body"))))
        if hits: codes[route] = hits
        c.close()
    check("no_internal_codes", not codes, str(codes))

    # 7 landmarks, one h1, no skipped heading levels, links are <a>
    lm = {}
    for route in ("#/", "#/about", "#/facts", "#/privacy", "#/terms", "#/contact", "#/design", "#/nope", "#/trips"):
        c, pg = new(b, 1280); pg.goto(url + route); pg.wait_for_timeout(500)
        lm[route] = pg.evaluate("""()=>{const hs=[...document.querySelectorAll('h1,h2,h3,h4')].filter(h=>h.offsetParent!==null).map(h=>+h.tagName[1]);let skip=0;for(let i=1;i<hs.length;i++)if(hs[i]>hs[i-1]+1)skip++;
          return{header:!!document.querySelector('header'),main:!!document.querySelector('main'),footer:!!document.querySelector('footer'),nav:!!document.querySelector('nav'),h1:document.querySelectorAll('h1').length,skip,first:hs[0],title:document.title,errs:0}}""")
        lm[route]["errs"] = len(pg.errs); c.close()
    badlm = {k: v for k, v in lm.items() if not (v["header"] and v["main"] and v["footer"] and v["nav"] and v["h1"] == 1 and v["skip"] == 0 and v["first"] == 1 and not v["errs"])}
    check("landmarks_headings_pages", not badlm, json.dumps(badlm, ensure_ascii=False))
    check("404_page", "find that page" in lm["#/nope"]["title"], lm["#/nope"]["title"])

    # 8 trip URLs, one day picker (calendar behind a button), example in nicknames + age bands
    c, pg = new(b, 390); pg.goto(url + "#/trip/family/home"); pg.wait_for_timeout(700)
    t = pg.inner_text("body")
    check("example_nicknames_no_exact_ages", "Persona" not in t and "Pablo" in t and not re.search(r"\b(15|53|56|57|60) (years|años)", t), "")
    tb = pg.locator(".tabbar").get_by_text("Days", exact=True)
    (tb.first.click() if tb.count() else pg.get_by_text("See the itinerary").first.click()); pg.wait_for_timeout(500)
    cal_before = pg.locator(".calendar").count()
    pg.get_by_role("button", name="Show calendar").click(); pg.wait_for_timeout(300)
    check("trip_section_url_and_day_picker", pg.evaluate("location.hash") == "#/trip/family/days" and cal_before == 0 and pg.locator(".calendar").count() == 1,
          f"hash={pg.evaluate('location.hash')} cal_before={cal_before}")
    pg.go_back(); pg.wait_for_timeout(400)
    check("trip_back_returns_to_home_section", pg.evaluate("location.hash") == "#/trip/family/home", pg.evaluate("location.hash"))
    c.close()

    # 9 Spanish mode keeps the hand-written demo (with nicknames)
    c, pg = new(b, 1280, lang="es"); pg.goto(url + "#/trip/family/home"); pg.wait_for_timeout(700)
    t = pg.inner_text("body")
    check("spanish_demo", "Viaje a Japón" in t and "Lucía" in t and "Persona" not in t, t[:80]); c.close()

    # 10 no Google Fonts, fonts self-hosted and loaded; no page errors on the landing
    c, pg = new(b, 1280); pg.goto(url + "#/"); pg.wait_for_timeout(1200)
    fonts = pg.evaluate("()=>[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight)")
    check("fonts_self_hosted", not pg.errs and any("Zen Kaku" in f for f in fonts) and any("Noto Sans" in f for f in fonts), str(fonts) + str(pg.errs)); c.close()

    # 11 Privacy: delete everything is safe by default (Keep focused), and works
    c, pg = new(b, 390); pg.goto(url + "#/"); pg.wait_for_timeout(300); pg.get_by_role("button", name="Create my trip").click(); pg.wait_for_timeout(300)
    pg.goto(url + "#/privacy"); pg.wait_for_timeout(500)
    pg.get_by_role("button", name="Delete everything from this device").click(); pg.wait_for_timeout(200)
    focused = pg.evaluate("document.activeElement.textContent")
    pg.get_by_role("button", name="Delete everything", exact=True).click(); pg.wait_for_timeout(900)
    left = pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('atp:')&&k!=='atp:v1:lang').length")
    check("delete_everything_safe_default", focused == "Keep it" and left <= 2, f"focused={focused} left={left}"); c.close()

    b.close()

json.dump(R, open(OUT / "results.json", "w"), indent=1, ensure_ascii=False)
for k, v in R.items(): print(("PASS " if v["ok"] else "FAIL ") + k + ("" if v["ok"] else "  " + v["info"][:600]))
print(f"\n{len(R) - len(FAIL)}/{len(R)} passed")
sys.exit(1 if FAIL else 0)
