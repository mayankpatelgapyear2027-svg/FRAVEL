# ---------- BUG 2: date-specific wording in reusable activity data (the dated demo keeps its own copy)
p("weekday-tokyo-museum",
  'El museo cierra los lunes, as\\xED que hoy (domingo) abre.",min:',
  'El museo cierra los lunes.",min:')
p("weekday-shinjuku-gyoen",
  'Cierra los lunes y del 29 dic al 3 ene: el 24 abre.",min:',
  'Cierra los lunes y del 29 dic al 3 ene.",min:')
p("weekday-kanazawa-21c",
  'Cierra del 29 dic al 1 ene y los lunes; el 27 abre. Las entradas a exposiciones var\\xEDan.",min:',
  'Cierra del 29 dic al 1 ene y los lunes. Las entradas a exposiciones var\\xEDan.",min:')
p("weekday-fushimi-inari",
  'Hoy, mejor que el 1 ene, cuando es el santuario m\\xE1s concurrido de Kioto.",min:',
  'Mejor cualquier d\\xEDa que el 1 ene, cuando es el santuario m\\xE1s concurrido de Kioto.",min:')

# ---------- BUG 3: no researched leg for the busiest routes -> Pending leg priced 0 in the budget
import json as _json
_legs = _json.loads((pathlib.Path(__file__).parent / "new_legs.json").read_text())
def _js(v):  # JSON is valid JS; keep non-ASCII as-is (file is UTF-8)
    return _json.dumps(v, ensure_ascii=False, separators=(",", ":"))
p("legs-add-main-routes", 'legs:{"Tokio>Hakone":',
  "legs:{" + ",".join(f"{_js(k)}:{_js(v)}" for k, v in _legs.items()) + ',"Tokio>Hakone":')

# ---------- ENGLISH: trip content and city names in English when the trip/UI language isn't Spanish
_en = _json.loads((pathlib.Path(__file__).parent / "en_dict.json").read_text())
_city = _json.loads((pathlib.Path(__file__).parent / "city_en.json").read_text())
_en = {k: v for k, v in _en.items() if k != v}
_city = {k: v for k, v in _city.items() if k != v}
# every chip name, so a longer unmapped name ("Colonia del Sacramento") wins over a mapped substring ("Colonia")
_city_all = [n for n in _json.loads((pathlib.Path(__file__).parent / "cities_all.json").read_text()) if any(k in n and k != n for k in _city)]
ENGLISH_JS = (
  "var __EN=" + _js(_en) + ",__CITY_EN=" + _js(_city) + ",__CITY_ALL=" + _js(_city_all) + ","
  # keys whose values are codes or identifiers: never translated
  "__EN_SKIP=new Set(['es','t','st','kind','id','tier','gen','lang','cc','code','iso','m','u','route','v','cur','localCur']),"
  "__EN_LONG=Object.keys(__EN).filter(k=>k.length>=10).sort((x,y)=>y.length-x.length),"
  "__EN_CRE=new RegExp('(^|[^\\\\p{L}])('+[...new Set([...Object.keys(__CITY_EN),...__CITY_ALL])].sort((x,y)=>y.length-x.length).map(k=>k.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')).join('|')+')(?=$|[^\\\\p{L}])','gu'),"
  "__enStr=s=>{if(/^https?:/.test(s))return s;if(__EN[s]!=null)return __EN[s];let o=s;for(const k of __EN_LONG)if(o.includes(k))o=o.split(k).join(__EN[k]);return o.replace(__EN_CRE,(m,a,c)=>a+(__CITY_EN[c]||c))},"
  "__enTx=(x,lang)=>{if(lang==='es'||x==null)return x;const w=(v,k)=>typeof v==='string'?(__EN_SKIP.has(k)?v:__enStr(v)):Array.isArray(v)?v.map(y=>w(y,k)):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([kk,vv])=>[kk,w(vv,kk)])):v;return w(x,null)},"
  "__cityList=(l,lang)=>lang==='es'?l:l.map(n=>__CITY_EN[n]||n);"
)
p("english-layer-defs", "function wv(e,a){", ENGLISH_JS + "function wv(e,a){")
p("english-trip-output",
  'function ep(e,a,o,r,s){let i=Vf(e,a,o);s("run",4);let u=Cv(e,a,o,r);return s("ok",4),u.findings=i,u}',
  'function ep(e,a,o,r,s){let i=Vf(e,a,o);s("run",4);let u=__enTx(Cv(e,a,o,r),o);return s("ok",4),u.findings=__enTx(i,o),u}')
p("english-city-chips",
  'rp(h?[...new Set([...Pf,...vn.JP||[]])]:vn[r.cc]||[])',
  'rp(__cityList(h?[...new Set([...Pf,...vn.JP||[]])]:vn[r.cc]||[],s))', count=2)
p("english-activity-suggestions",
  'return(he&&qa.acts[he]||[]).filter(ce=>ce.t===',
  'return(he&&qa.acts[he]||[]).map(ce=>__enTx(ce,s.lang)).filter(ce=>ce.t===')
p("english-booking-needed-regex", '/s[ií]|recomend|yes/i', '/s[ií]|recomend|recommend|yes/i')

# ---------- PRIVACY: age bands instead of exact ages; no email collected or exported
AGE_JS = (
  "var __AGEB={u6:3,c6:9,t12:15,ad:35,sr:70},"          # representative age per band: keeps every rule (<6, <12, 12-17, <18) unchanged
  "__AGEL={u6:'0\\u20135',c6:'6\\u201311',t12:'12\\u201317',ad:'18\\u201364',sr:'65+'},"
  "__ageBand=v=>{v=String(v??'').trim();if(__AGEB[v]!=null)return v;if(/^\\d{1,3}$/.test(v)){let n=+v;return n<6?'u6':n<12?'c6':n<18?'t12':n<65?'ad':'sr'}return''},"
  "__ageLabel=v=>__AGEL[__ageBand(v)]||'\\u2014',"
  "__migAges=a=>{if(!a||typeof a!=='object')return a;a={...a};if(Array.isArray(a.trav))a.trav=a.trav.map(t=>({...t,age:__ageBand(t.age)}));delete a.email;delete a.email2;return a};"
)
p("privacy-age-helpers", "function Ea(e,a){", AGE_JS + "function Ea(e,a){")
p("privacy-age-reader",
  'K=I=>{let T=String(I.age??"").trim();return/^\\d{1,3}$/.test(T)?+T:null}',
  'K=I=>{let T=__ageBand(I.age);return T?__AGEB[T]:null}')
p("privacy-age-input-select",
  '(0,b.jsx)("input",{type:"number",min:"0",max:"110",inputMode:"numeric",value:O.age,onChange:j=>P(g,"age",j.target.value),...k("age"+g)})',
  '(0,b.jsxs)("select",{value:__ageBand(O.age),onChange:j=>P(g,"age",j.target.value),...k("age"+g),children:[(0,b.jsx)("option",{value:"",children:"\\u2014"}),...Object.keys(__AGEL).map(v=>(0,b.jsx)("option",{value:v,children:__AGEL[v]},v))]})')
p("privacy-age-label-es", 'age:"Edad"', 'age:"Edad (franja)"')
p("privacy-age-label-en", 'age:"Age"', 'age:"Age range"')
p("privacy-age-missing-msg",
  '`${ee}: falta la edad (un n\\xFAmero).`,`${ee}: age is missing (a number).`',
  '`${ee}: elige su franja de edad.`,`${ee}: choose an age range.`')
p("privacy-age-trip-table", 's.ageN(_)??"\\u2014"', '__ageLabel(_.age)')
p("privacy-age-cosleep-label", '" (",j.age,"): "', '" (",__ageLabel(j.age),"): "')
p("privacy-age-review", '(${$.age})', '(${__ageLabel($.age)})')
p("privacy-age-ai-prompt", 'edad:o.ageN(i)', 'franja_edad:__ageLabel(i.age)')
p("privacy-migrate-draft", 'draft:Object.assign(Ms(),dy(mt("draft",{})))', 'draft:__migAges(Object.assign(Ms(),dy(mt("draft",{}))))')
p("privacy-migrate-answers", 'function pu(e){return e==="family"?_f():mt("ans:"+e,null)}',
  'function pu(e){return e==="family"?_f():__migAges(mt("ans:"+e,null))}')
p("privacy-store-answers", 'He("ans:"+o,a.answers)', 'He("ans:"+o,__migAges(a.answers))', count=3)
p("privacy-no-email-fields", 'email:"",email2:"",', '')
p("privacy-export-json", 'formato:"ai-travel-planner/trip-1",trip:o,answers:le,ui:i',
  'formato:"ai-travel-planner/trip-1",trip:o,answers:__migAges(le),ui:i')
p("privacy-remove-email-section",
  '(0,b.jsxs)("section",{className:"sec card grid g2",children:[(0,b.jsxs)("label",{className:"f",children:[z.email,(0,b.jsx)("input",{type:"email",value:r.email,onChange:$=>C("email",$.target.value),...k("email")})]}),(0,b.jsxs)("label",{className:"f",children:[z.email2,(0,b.jsx)("input",{type:"email",value:r.email2,onChange:$=>C("email2",$.target.value),...k("email2")})]}),(0,b.jsx)("p",{className:"xs mut",style:{gridColumn:"1/-1",margin:0},children:Na?i.cl.emailNote:z.emailS})]}),',
  '')
for _i, _n, _b in [(1, 18, "ad"), (2, 15, "t12"), (3, 53, "ad"), (4, 56, "ad"), (5, 60, "ad"), (6, 57, "ad")]:
    p(f"privacy-demo-answers-{_i}", f'{{a:"Persona {_i}",age:"{_n}"', f'{{a:"Persona {_i}",age:"{_b}"')
for _i, _n, _l in [(1, 18, "18\\u201364"), (2, 15, "12\\u201317"), (3, 53, "18\\u201364"), (4, 56, "18\\u201364"), (5, 60, "18\\u201364"), (6, 57, "18\\u201364")]:
    p(f"privacy-demo-trip-{_i}", f'["Persona {_i}",{_n},', f'["Persona {_i}","{_l}",')

# ---------- AI ROBUSTNESS: JSON repair, failed batch -> Pending days, 120 s timeout
AI_JS = (
  # Try: as-is; without trailing commas; with curly double quotes straightened; then close a truncated answer
  "var __jsonRepair=(t,trunc)=>{const tc=x=>x.replace(/,(\\s*[}\\]])/g,'$1'),cq=x=>x.replace(/[\\u201C\\u201D\\u201E\\u201F]/g,'\"'),"
  "tryP=x=>{try{return JSON.parse(x)}catch{return undefined}};"
  "for(const x of [t,tc(t),tc(cq(t))]){const v=tryP(x);if(v!==undefined)return v}"
  "if(!trunc)return undefined;const s=tc(cq(t)),cuts=[];let st=[],q=!1,esc=!1;"
  "for(let i=0;i<s.length;i++){const ch=s[i];if(q){esc?esc=!1:ch==='\\\\'?esc=!0:ch==='\"'&&(q=!1);continue}"
  "if(ch==='\"')q=!0;else if(ch==='{'||ch==='[')st.push(ch==='{'?'}':']');else if(ch==='}'||ch===']'){st.pop();cuts.push([i,st.slice()])}}"
  "for(let k=cuts.length-1;k>=0&&k>=cuts.length-400;k--){const[i,rest]=cuts[k];const v=tryP(tc(s.slice(0,i+1)+rest.slice().reverse().join('')));if(v!==undefined)return v}"
  "return undefined},"
  "__pendDay=(F,u,l)=>{const H=(u&&u.hoteles)||[],c=(H.find(h=>h.entrada<=F&&F<h.salida)||H[H.length-1]||{}).ciudad||'',en=l!=='es';"
  "return{fecha:F,ciudad:c,titulo:en?'Day to plan (pending)':'D\\u00eda por planificar (pendiente)',a_pie:'\\u2014',en_transporte:'\\u2014',lluvia:'',consejo:'',"
  "actividades:[{inicio:'10:00',fin:'17:00',tipo:'visita',nombre:en?'Plan this day':'Planifica este d\\u00eda',"
  "descripcion:en?'The AI didn\\u2019t answer for this day. Look for ideas with the map link, or create the trip again.':'La IA no respondi\\u00f3 para este d\\u00eda. Busca ideas con el enlace del mapa o vuelve a crear el viaje.',"
  "lugar_maps:(en?'things to do in ':'qu\\u00e9 hacer en ')+c,desplazamiento:'\\u2014',precio_pp:0,reserva:'No',estado:'PENDIENTE',alternativa:''}]}};"
)
p("ai-helpers", "function Qf(e){", AI_JS + "var __toMsg=l=>l!==\"es\"?\"It took more than 2 minutes, so I stopped it. Try again: it usually works the second time.\":\"Ha tardado m\\xE1s de 2 minutos y lo he parado. Vuelve a intentarlo: suele funcionar a la segunda.\";function Qf(e){")
p("ai-json-repair",
  'function Qf(e){let a=String(e||"").trim().replace(/^```(?:json)?/i,"").replace(/```$/,"").trim(),o=a.indexOf("{"),r=a.lastIndexOf("}");if(o<0||r<o)throw new Error("no JSON");return JSON.parse(a.slice(o,r+1))}',
  'function Qf(e,__tr){let a=String(e||"").trim().replace(/^```(?:json)?/i,"").replace(/```$/,"").trim(),o=a.indexOf("{"),r=a.lastIndexOf("}");if(o<0)throw new Error("no JSON");if(r>o)try{return JSON.parse(a.slice(o,r+1))}catch{}let v=r>o?__jsonRepair(a.slice(o,r+1)):undefined;if(v===undefined)v=__jsonRepair(a.slice(o),__tr);if(v===undefined)throw new Error("no JSON");return v}')
# a truncated answer is only salvaged on the LAST attempt, so the AI gets a clean retry first
p("ai-trunc-last-attempt-days", 'K=Qf(x.text).dias', 'K=Qf(x.text,v===2).dias')
p("ai-trunc-last-attempt-route", 'u=Qf(D.text)', 'u=Qf(D.text,R===2)')
p("ai-batch-counter", 'C=[];for(let R=0;R<A.length;R+=5)', 'C=[],__fb=0;for(let R=0;R<A.length;R+=5)')
p("ai-batch-pending", 'if(!K)throw new Error("JSON");C.push(...K)}', 'if(!K){__fb+=D.length;K=D.map(F=>__pendDay(F,u,a))}C.push(...K)}')
p("ai-batch-pending-note", 'return ep(w,e,a,"ai",o)}',
  'let __tp=ep(w,e,a,"ai",o);return __fb&&(__tp.pending=[a!=="es"?`${__fb} day(s) couldn\\u2019t be written by the AI and are marked Pending: plan them yourself or create the trip again.`:`${__fb} d\\xEDa(s) no los pudo escribir la IA y quedan como Pendientes: planif\\xEDcalos t\\xFA o vuelve a crear el viaje.`,...(__tp.pending||[])]),__tp}')
p("ai-timeout-start",
  'return C.current=new AbortController,Mv(e.draft,e.lang,R,C.current.signal).then(D=>{w&&(R("ok",5)',
  'return C.current=new AbortController,(__c=>{__c.__t=setTimeout(()=>{__c.__tm=1;try{__c.abort()}catch{}w&&u(__toMsg(e.lang))},12e4)})(C.current),Mv(e.draft,e.lang,R,C.current.signal).then(D=>{if(C.current.__tm)return;clearTimeout(C.current.__t);w&&(R("ok",5)')
p("ai-timeout-message",
  '.catch(D=>{if(!w)return;let K=D&&D.code;',
  '.catch(D=>{clearTimeout(C.current.__t);if(!w)return;if(C.current.__tm)return;let K=D&&D.code;')

# ---------- EXPORTS: calendar (.ics) and plain text
EXPORT_JS = (
  "var __LBL={es:{V:'Verificado',O:'Estimado',P:'Pendiente'},en:{V:'Verified',O:'Estimated',P:'Pending'}},"
  "__tripTxt=(o,l)=>{const L=__LBL[l==='es'?'es':'en'],out=[o.title||'',o.dateLabel||'',''];"
  "for(const d of o.days||[]){out.push(`${l==='es'?'D\\u00eda':'Day'} ${d.n} \\u00b7 ${d.date||d.iso} \\u00b7 ${d.city||''}${d.title?' \\u2014 '+d.title:''}`);"
  "for(const a of d.acts||[])out.push(`  ${a.s||''}${a.e?'\\u2013'+a.e:''}  ${a.n||''}${L[a.st]?' ['+L[a.st]+']':''}${a.d?'\\n      '+a.d:''}`);out.push('')}"
  "return out.join('\\n')},"
  "__icsEsc=s=>String(s??'').replace(/\\\\/g,'\\\\\\\\').replace(/;/g,'\\\\;').replace(/,/g,'\\\\,').replace(/\\r?\\n/g,'\\\\n'),"
  "__icsFold=line=>{const out=[];let cur='',n=0;for(const ch of line){const b=new TextEncoder().encode(ch).length;if(n+b>73){out.push(cur);cur=' ';n=1}cur+=ch;n+=b}out.push(cur);return out.join('\\r\\n')},"
  "__tripIcs=(o,l)=>{const ymd=s=>String(s).replace(/-/g,''),next=s=>new Date(Date.parse(s+'T00:00:00Z')+864e5).toISOString().slice(0,10),"
  "stamp=new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z',L=__LBL[l==='es'?'es':'en'],"
  "ev=(o.days||[]).filter(d=>/^\\d{4}-\\d{2}-\\d{2}$/.test(d.iso||'')).flatMap(d=>['BEGIN:VEVENT',`UID:${o.id||'trip'}-${d.n}@ai-travel-planner`,`DTSTAMP:${stamp}`,"
  "`DTSTART;VALUE=DATE:${ymd(d.iso)}`,`DTEND;VALUE=DATE:${ymd(next(d.iso))}`,`SUMMARY:${__icsEsc((l==='es'?'D\\u00eda ':'Day ')+d.n+' \\u00b7 '+(d.city||'')+(d.title?' \\u2014 '+d.title:''))}`,"
  "`DESCRIPTION:${__icsEsc((d.acts||[]).map(a=>`${a.s||''}${a.e?'\\u2013'+a.e:''} ${a.n||''}${L[a.st]?' ['+L[a.st]+']':''}`).join('\\n'))}`,'END:VEVENT']);"
  "return['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//AI Travel Planner//EN','CALSCALE:GREGORIAN',`X-WR-CALNAME:${__icsEsc(o.title||'Trip')}`,...ev,'END:VCALENDAR'].map(__icsFold).join('\\r\\n')+'\\r\\n'};"
)
p("export-helpers", "var __jsonRepair=", EXPORT_JS + "var __jsonRepair=")
_fname = '${(o.title||"viaje").replace(/[^\\p{L}\\p{N}\\-]+/gu,"_")}'
p("export-buttons",
  'children:[(0,d.jsx)(ve,{n:"json"}),u.exportJ]}),',
  'children:[(0,d.jsx)(ve,{n:"json"}),u.exportJ]}),'
  '(0,d.jsxs)("button",{className:"nav",onClick:async()=>{await lp(`' + _fname + '.ics`,new TextEncoder().encode(__tripIcs(o,p)),"text/calendar")||M(u.pdfFail)},children:[(0,d.jsx)(ve,{n:"dias"}),p==="es"?"A\\xF1adir al calendario (.ics)":"Add to calendar (.ics)"]}),'
  '(0,d.jsxs)("button",{className:"nav",onClick:async()=>{await lp(`' + _fname + '.txt`,new TextEncoder().encode(__tripTxt(o,p)),"text/plain")||M(u.pdfFail)},children:[(0,d.jsx)(ve,{n:"dl"}),p==="es"?"Descargar como texto":"Download as text"]}),')
p("privacy-demo-text-1",
  'Que cada hotel admite a Persona 2 (15) en la habitaci\\xF3n de Persona 1 (18)',
  'Que cada hotel admite a Persona 2 (12\\u201317) en la habitaci\\xF3n de Persona 1 (18\\u201364)')
p("privacy-demo-text-2",
  'Persona 2 (15 a\\xF1os): confirmad con cada hotel que admite a una menor en la habitaci\\xF3n de su hermano de 18 a\\xF1os (PENDIENTE).',
  'Persona 2 (12\\u201317 a\\xF1os): confirmad con cada hotel que admite a una menor en la habitaci\\xF3n de su hermano mayor de edad (PENDIENTE).')

# ---------- PYTHON wiring (last)
exec((pathlib.Path(__file__).parent / "patches_py.py").read_text())

# ---------- COUNTRY look
exec((pathlib.Path(__file__).parent / "patches_country.py").read_text())
