# ---------- COUNTRY LOOK: each destination gets its own accent, background pattern, illustrated scene and postcard
COUNTRY_JS = (pathlib.Path(__file__).parent / "country_theme.js").read_text(encoding="utf-8")
assert "</script" not in COUNTRY_JS.lower()

# the illustration component: Japan keeps its Fuji; every other country gets its own scene
p("country-scenes",
  'function rr({kind:e="jp",pos:a="xMidYMax"}){',
  COUNTRY_JS + '\nfunction rr(P){const cc=P&&P.cc;if(cc&&cc!=="JP"&&__CT[cc])return(0,we.jsx)("svg",{className:"cscene",viewBox:"0 0 800 420",preserveAspectRatio:(P.right?"xMaxYMax":P.pos||"xMidYMax")+" slice","aria-hidden":"true",style:__ctVars(cc),dangerouslySetInnerHTML:{__html:__ctScene(cc,{right:!!P.right})}});return __rrBase(P)}'
  + 'function __rrBase({kind:e="jp",pos:a="xMidYMax"}){')
p("country-scene-generating", 'kind:Qa(e.draft.country)?"jp":"x"', 'kind:Qa(e.draft.country)?"jp":"x",cc:e.draft.cc')
p("country-scene-trip-hero", '(0,d.jsx)(rr,{kind:e.cc==="JP"?"jp":"x"})', '(0,d.jsx)(rr,{kind:e.cc==="JP"?"jp":"x",cc:e.cc,right:!0})')
p("country-scene-my-trips", 'kind:/jap/i.test(k.country)?"jp":"x"', 'kind:/jap/i.test(k.country)?"jp":"x",cc:__ccFromName(k.country)')
# whole-page theme follows the screen: the draft's country in the questionnaire and while generating, the trip's on trip pages
p("country-page-theme", 's={...e,ansOf:pu},',
  's=(__applyTheme(e.screen==="quiz"||e.screen==="gen"?e.draft&&e.draft.cc:e.screen==="trip"&&e.active?(o(e.active)||{}).cc:null),{...e,ansOf:pu}),')
# postcard at the top of every questionnaire step once a country is chosen
p("country-postcard", '(0,b.jsxs)("main",{className:"qmain",children:[J===0&&fe(),',
  '(0,b.jsxs)("main",{className:"qmain",children:[r.cc&&__CT[r.cc]?(0,b.jsx)("div",{className:"cpost",role:"img","aria-label":(s==="es"?"Postal de ":"Postcard from ")+__ctName(r.cc,s==="es"?"es":"en"),dangerouslySetInnerHTML:{__html:__postcard(r.cc,s)}},"cp"+r.cc):null,J===0&&fe(),')
