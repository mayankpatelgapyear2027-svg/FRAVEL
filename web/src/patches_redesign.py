# ---------- REDESIGN (website redesign brief, 8 Dec 2026): tokens, brand, landing, router, no early errors, trust pages
import re as _re
REDESIGN_JS = (pathlib.Path(__file__).parent / "redesign.js").read_text(encoding="utf-8")
assert "</script" not in REDESIGN_JS.lower()

# the layer lives next to the country theme, in the bundle's module scope
p("rd-insert", 'function __rrBase({kind:e="jp",pos:a="xMidYMax"}){', REDESIGN_JS + '\nfunction __rrBase({kind:e="jp",pos:a="xMidYMax"}){')

# Japan scenes (trip hero, generating, My trips) use the token-coloured Fuji, so dark mode is dark everywhere (I2)
p("rd-jp-scene", 'return __rrBase(P)}', 'return(P&&P.kind||"jp")==="jp"&&(!cc||cc==="JP")?__jpScene(P):__rrBase(P)}')

# --- root: router + copy, new landing, trust pages and 404, footer
p("rd-route-hook", ',u;if(e.screen==="quiz")u=', ',u;__useRoute(e,a,o);if(e.screen==="quiz")u=')
p("rd-pages", '}else u=(0,Ke.jsx)(Uf,{st:e,dispatch:a});',
  '}else u=__PAGES_ALL.includes(e.screen)?(0,Ke.jsx)(__Page,{st:e,dispatch:a,page:e.screen}):(0,Ke.jsx)(__Landing,{st:e,dispatch:a});')
p("rd-footer", 'let p=e.wantLang&&!Xo.has(e.wantLang)', 'u=__withFooter(u,e,a);let p=e.wantLang&&!Xo.has(e.wantLang)')
# a language switch rebuilds the example trip in the new language
p("rd-lang-cache", 'case"lang":return He("lang",a.lang),{...e,lang:a.lang,wantLang:null,langMsg:null}',
  'case"lang":return He("lang",a.lang),{...e,lang:a.lang,wantLang:null,langMsg:null,cache:(c=>{let n={...c};delete n.family;return n})(e.cache||{})}')

# --- I4: the example trip in one language. Spanish keeps the hand-written demo; other languages get the same answers planned by the engine
p("rd-demo-lang", 'r=o&&o.v>=2?Nf(o):ry();',
  'r=o&&o.v>=2?Nf(o):((__rt.st&&__rt.st.lang)||mt("lang","en"))==="es"?ry():__demoTrip((__rt.st&&__rt.st.lang)||mt("lang","en"));')
p("rd-demo-trips-entry", r'gen:"demo",dateLabel:"19 dic 2026 \u2013 4 ene 2027",country:"Jap\xF3n",version:1}',
  r'gen:"demo",dateLabel:i!=="es"?"19 Dec 2026 \u2013 4 Jan 2027":"19 dic 2026 \u2013 4 ene 2027",country:i!=="es"?"Japan":"Jap\xF3n",version:1}')

# --- I5: no errors before the user acts. Next is always enabled; tapping it with something missing shows and focuses the problem
p("rd-q-state", '[T,N]=(0,xn.useState)(null),[V,X]=(0,xn.useState)(!1);',
  '[T,N]=(0,xn.useState)(null),[V,X]=(0,xn.useState)(!1),[__tr,__setTr]=(0,xn.useState)({});')
p("rd-q-findings", 'Q=(0,b.jsx)("div",{className:"sec",children:v.map(',
  'Q=(0,b.jsx)("div",{className:"sec",id:"qerr","aria-live":"polite",children:v.filter(z=>__tr[J]||z.n!=="error").map(')
p("rd-q-invalid", 'k=z=>v.some(M=>M.field===z&&M.n==="error")', 'k=z=>!!__tr[J]&&v.some(M=>M.field===z&&M.n==="error")')
p("rd-q-fixtxt", 'x.length?(0,b.jsx)("span",{className:"xs",style:{color:"var(--red)"},children:p("fix")(x.length)}):null',
  'x.length&&__tr[J]?(0,b.jsx)("span",{className:"xs qfix",role:"status",children:p("fix")(x.length)}):null')
p("rd-q-next", 'disabled:!!x.length,onClick:()=>S(J+1)',
  'onClick:()=>x.length?(__setTr(t=>({...t,[J]:1})),__focusErr()):S(J+1)')
p("rd-q-gen", 'disabled:!!x.length,onClick:o,', 'onClick:()=>x.length?(__setTr(t=>({...t,[J]:1})),__focusErr()):o(),', 2)
p("rd-q-steps-label", '"aria-label":"Pasos"', '"aria-label":__rd(s,"steps")')
p("rd-q-steptxt", '(0,b.jsx)("div",{className:"qprog","aria-hidden":"true"',
  '(0,b.jsx)("p",{className:"stepTxt",children:__rd(s,"stepOf")(J+1,i.steps[J])}),(0,b.jsx)("div",{className:"qprog","aria-hidden":"true"')

# --- I14: country picker. Search first (any language: Japón, Japan, 日本), popular chips, the full list folded under "All countries"
p("rd-country-match", 'q=z?M.filter(([P,O])=>O.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").includes(z)||P.toLowerCase()===z):M',
  'q=z?M.filter(([P,O])=>__ccMatch(P,O,z)):M')
p("rd-country-layout",
  '(0,b.jsxs)("section",{className:"sec",children:[(0,b.jsx)("h3",{children:i.popular}),(0,b.jsx)("div",{className:"tags",children:[...kv].sort((P,O)=>Ht(P,s).localeCompare(Ht(O,s),s)).map(P=>(0,b.jsxs)("button",{className:"tg","aria-pressed":r.cc===P,onClick:()=>H(P),children:[Ai(P)," ",Ht(P,s)]},P))})]}),(0,b.jsxs)("section",{className:"sec",children:[(0,b.jsxs)("label",{className:"f",children:[i.destSearch,(0,b.jsx)("input",{type:"search",value:r._q||"",placeholder:i.destPh,onChange:P=>C("_q",P.target.value),...k("country")})]}),(0,b.jsxs)("div",{className:"countryList",role:"listbox","aria-label":i.destSearch,children:[q.map(([P,O])=>(0,b.jsxs)("button",{role:"option","aria-selected":r.cc===P,className:"cItem",onClick:()=>H(P),children:[(0,b.jsx)("span",{"aria-hidden":"true",children:Ai(P)}),O]},P)),q.length?null:(0,b.jsx)("p",{className:"sm mut",children:i.destNone})]}),(0,b.jsx)("p",{className:"xs mut",children:i.destNote2})]}),Q]})}',
  '(0,b.jsxs)("section",{className:"sec",children:[(0,b.jsxs)("label",{className:"f",children:[i.destSearch,(0,b.jsx)("input",{type:"search",value:r._q||"",placeholder:i.destPh,autoComplete:"off",onChange:P=>C("_q",P.target.value),...k("country")})]}),z?(0,b.jsxs)("div",{className:"countryList",role:"listbox","aria-label":i.destSearch,children:[q.map(([P,O])=>(0,b.jsxs)("button",{role:"option","aria-selected":r.cc===P,className:"cItem",onClick:()=>H(P),children:[(0,b.jsx)("span",{"aria-hidden":"true",children:Ai(P)}),O]},P)),q.length?null:(0,b.jsx)("p",{className:"sm mut",children:i.destNone})]}):null]}),'
  'z?null:(0,b.jsxs)("section",{className:"sec",children:[(0,b.jsx)("h2",{className:"h3",children:i.popular}),(0,b.jsx)("div",{className:"tags",children:[...kv].sort((P,O)=>Ht(P,s).localeCompare(Ht(O,s),s)).map(P=>(0,b.jsxs)("button",{className:"tg","aria-pressed":r.cc===P,onClick:()=>H(P),children:[Ai(P)," ",Ht(P,s)]},P))})]}),'
  'z?null:(0,b.jsxs)("details",{className:"sec allC",children:[(0,b.jsx)("summary",{className:"btn",children:__rd(s,"allC")(M.length)}),(0,b.jsx)("div",{className:"countryList",role:"listbox","aria-label":__rd(s,"allC")(M.length),children:M.map(([P,O])=>(0,b.jsxs)("button",{role:"option","aria-selected":r.cc===P,className:"cItem",onClick:()=>H(P),children:[(0,b.jsx)("span",{"aria-hidden":"true",children:Ai(P)}),O]},P))})]}),'
  '(0,b.jsx)("p",{className:"xs mut",children:i.destNote2}),Q]})}')

# --- generating: the country name in the interface language, and a Cancel button while it runs
p("rd-gen-country", '(0,Je.jsxs)("p",{className:"mut",children:[e.draft.country," \\xB7 "',
  '(0,Je.jsxs)("p",{className:"mut",children:[e.draft.cc?Ht(e.draft.cc,e.lang):e.draft.country," \\xB7 "')
p("rd-gen-okchip", '(0,Je.jsx)("span",{className:"chip V",children:(0,Je.jsx)(ve,{n:"check",size:13})})',
  '(0,Je.jsx)("span",{className:"chip V noi",children:(0,Je.jsx)(ve,{n:"check",size:13})})')
p("rd-gen-fixchip", '(0,Je.jsx)("span",{className:"chip O",children:"!"})', '(0,Je.jsx)("span",{className:"chip W noi",children:"!"})')

# --- trip URLs: #/trip/<id>/<section> (English slugs) instead of #dias
p("rd-trip-sec-init", 'vp.includes(location.hash.slice(1))?location.hash.slice(1):"inicio"', '__secOf(location.hash)')
p("rd-trip-sec-listen", 'let _=location.hash.slice(1);vp.includes(_)&&', 'let _=__secOf(location.hash,1);_&&')
p("rd-trip-sec-go", 'location.hash==="#"+le?(w(le),window.scrollTo(0,0)):location.hash=le',
  'location.hash===__secHash(o.id,le)?(w(le),window.scrollTo(0,0)):location.hash=__secHash(o.id,le)')
p("rd-trips-open", 'location.hash="inicio",', '')

# --- itinerary: one day picker; the month calendars behind a button
p("rd-cal-toggle", '(0,d.jsx)(qk,{day:M,setDay:W})', '(0,d.jsx)(__CalToggle,{day:M,setDay:W})')
p("rd-today-chip", '(0,d.jsx)("span",{className:"chip P",children:s.today})', '(0,d.jsx)("span",{className:"chip K",children:s.today})')

# --- trip home: plain-language headings, no internal codes, "we" voice, an Edit link on decisions
p("rd-home-decided-h", '(0,d.jsx)("h3",{children:i!=="es"?"Decisions made for you":"Decisiones que se tomaron por ti"})',
  '(0,d.jsx)("h2",{className:"h3",children:__rd(i,"decided")})')
p("rd-home-decided-list",
  '(0,d.jsx)("ul",{className:"sm",children:e.assumptions.map((W,xe)=>(0,d.jsx)("li",{children:typeof W=="string"?W:i!=="es"?W.en:W.es},xe))})]})',
  '(0,d.jsx)("ul",{className:"sm",children:e.assumptions.map((W,xe)=>(0,d.jsx)("li",{children:__voice(typeof W=="string"?W:i!=="es"?W.en:W.es,i)},xe))}),o.ansOf&&o.ansOf(e.id)?(0,d.jsxs)("button",{className:"btn sm",onClick:()=>r({type:"editAnswers",answers:o.ansOf(e.id),id:e.id}),children:[(0,d.jsx)(ve,{n:"edit"}),__rd(i,"editAns")]}):null]})')
p("rd-home-check-h", '(0,d.jsx)("h3",{children:i!=="es"?"Automatic check":"Revisi\\xF3n autom\\xE1tica"})',
  '(0,d.jsx)("h2",{className:"h3",children:__rd(i,"goodToKnow")})')
p("rd-home-check-items",
  'e.findings.slice(0,8).map((W,xe)=>(0,d.jsxs)("div",{className:"msg "+W.n,children:[(0,d.jsx)("span",{className:"chip "+(W.n==="error"?"X":"O"),children:W.code}),(0,d.jsx)("div",{children:i!=="es"?W.en:W.es})]},xe))',
  'e.findings.slice(0,8).map((W,xe)=>(0,d.jsxs)("div",{className:"msg "+W.n,children:[(0,d.jsx)("span",{className:"chip "+(W.n==="error"?"X":"W"),children:__checkHead(W.code,i)}),(0,d.jsx)("div",{children:__voice(i!=="es"?W.en:W.es,i)})]},xe))')
# questionnaire findings: warnings in amber with the app voice
p("rd-zf", 'className:"chip "+(e.n==="error"?"X":e.n==="aviso"?"O":"N"),children:o[e.n]}),(0,we.jsx)("div",{children:a!=="es"?e.en:e.es})',
  'className:"chip "+(e.n==="error"?"X":e.n==="aviso"?"W":"N"),children:o[e.n]}),(0,we.jsx)("div",{children:__voice(a!=="es"?e.en:e.es,a)})')

# --- nicknames instead of "Persona 1-6" in the example (I13, §9). Applied to the demo answers and the hand-written Spanish demo.
_NICK = {"1": "Pablo", "2": "Lucía", "3": "Marta", "4": "Jorge", "5": "Carmen", "6": "Luis"}
def _nicknames(s: str) -> str:
    a = s.find("var ty={consulta:"); b = s.find('gen:"demo",v:2};', a)
    f = s.find("function _f(){"); g = s.find("}", s.find("trav:[", f))
    assert a > 0 and b > a and f > 0 and g > f, "demo anchors"
    def fix(t: str) -> str:
        t = _re.sub(r"Personas ((?:\d, )*\d) y (\d)", lambda m: ", ".join(_NICK[x] for x in m.group(1).split(", ")) + " y " + _NICK[m.group(2)], t)
        return _re.sub(r"Persona (\d)", lambda m: _NICK[m.group(1)], t)
    s = s[:a] + fix(s[a:b]) + s[b:]
    f = s.find("function _f(){"); h = s.find("nRooms:", f)
    return s[:f] + _re.sub(r'a:"Persona (\d)"', lambda m: 'a:"' + _NICK[m.group(1)] + '"', s[f:h]) + s[h:]
POST.append(_nicknames)
# My trips: trip cards are h2 (no skipped heading level under the page h1)
p("rd-trips-h", '(0,ie.jsx)("h3",{children:k.title', '(0,ie.jsx)("h2",{className:"h3",children:k.title')

# ---------- BACKEND HOOK: window.ATP_CONFIG = {api, cloud} (set by web/site/config.js, served by the FRAVEL app)
# AI and map searches go through `api` whenever it is set. Saving trips on the server (share links, other devices)
# is a separate opt-in, `cloud: true`, so "your data stays on your device" stays the default (brief §2.8, §9).
p("api-cloud-flag", 'Na=!!Ln&&!(typeof window<"u"&&window.claude);',
  'Na=!!Ln&&!(typeof window<"u"&&window.claude);var __cloudOn=Na&&!!(window.ATP_CONFIG&&window.ATP_CONFIG.cloud===!0);')
p("api-cloud-open", '[A,C]=(0,it.useState)(()=>Na&&!!Jf())', '[A,C]=(0,it.useState)(()=>__cloudOn&&!!Jf())')
p("api-cloud-link", '(0,it.useEffect)(()=>{if(!Na)return;let T=Jf();', '(0,it.useEffect)(()=>{if(!__cloudOn)return;let T=Jf();')
p("api-cloud-pull", '(0,it.useEffect)(()=>{if(!Na)return;let T=x&&s[x];', '(0,it.useEffect)(()=>{if(!__cloudOn)return;let T=x&&s[x];')
p("api-cloud-push", '!Na||!x||!S||', '!__cloudOn||!x||!S||')
p("api-cloud-online", '(0,it.useEffect)(()=>{if(!Na)return;let T=()=>x&&k(x);', '(0,it.useEffect)(()=>{if(!__cloudOn)return;let T=()=>x&&k(x);')
p("api-cloud-on", '{on:Na,opening:A,', '{on:__cloudOn,opening:A,')
