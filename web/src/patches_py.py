# ---------- PYTHON: the planner's trip logic runs in Python (Pyodide) in the browser, with the JS kept as fallback
# Loaded by patches_more.py after every other patch. `p(label, old, new, count=1)` is defined in patches.py.

PYV = "314.0.8"

# 1) keep each JavaScript version under a ...JS name
p("py-keep-js-checks", "function Vf(e,a,o){let r=Ea(a,o)", "function __VfJS(e,a,o){let r=Ea(a,o)")
p("py-keep-js-qf", "function Qf(e,__tr){", "function __QfJS(e,__tr){")
p("py-keep-js-en", "__enTx=(x,lang)=>{", "__enTxJS=(x,lang)=>{")
p("py-keep-js-txt", "__tripTxt=(o,l)=>{", "__tripTxtJS=(o,l)=>{")
p("py-keep-js-ics", "__tripIcs=(o,l)=>{", "__tripIcsJS=(o,l)=>{")
p("py-keep-js-ageband", "__ageBand=v=>{", "__ageBandJS=v=>{")
p("py-keep-js-agelabel", "__ageLabel=v=>", "__ageLabelJS=v=>")
p("py-keep-js-migrate", "__migAges=a=>{", "__migAgesJS=a=>{")

# 2) generation waits briefly for Python, so a trip made right after opening the page is still checked in Python
p("py-wait-before-generating", "async function Mv(e,a,o,r){", "async function Mv(e,a,o,r){await __pyWait(8e3);")

# 3) loader, status button and the Python-backed versions of the functions
PY_JS = r"""
var __PYV='%PYV%',__PYAPI=null,__PYSTATE='loading',__pyStats={calls:0,fallbacks:0,last:''},__pyInfo={},__pySrc='',
__pyResolve=null,__pyReady=new Promise(r=>{__pyResolve=r}),
__pyWait=ms=>__PYSTATE!=='loading'?Promise.resolve():Promise.race([__pyReady,new Promise(r=>setTimeout(r,ms))]),
__J=v=>JSON.stringify(v===undefined?null:v),
__pyQ=0,__pyTick=()=>{if(__pyQ)return;__pyQ=1;(typeof requestAnimationFrame=='function'?requestAnimationFrame:setTimeout)(()=>{__pyQ=0;__pyUI()})},
__py=(name,fn,js)=>{if(!__PYAPI)return js();let v;try{v=fn()}catch(x){if(x&&x.__keep)throw x;__pyStats.fallbacks++;__pyStats.last=name+': '+String(x&&x.message||x).slice(0,160);try{console.warn('[python] '+name+' fell back to JavaScript',x)}catch(_){}__pyTick();return js()}__pyStats.calls++;__pyTick();return v};
function Vf(e,a,o){return __py('check_trip',()=>JSON.parse(__PYAPI.check_trip(__J(e),__J(a),String(o),yo())),()=>__VfJS(e,a,o))}
function Qf(e,t){return __py('parse_ai_json',()=>{const r=JSON.parse(__PYAPI.parse_ai_json(String(e||''),!!t));if(r.error)throw Object.assign(new Error(r.error),{__keep:1});return r.ok},()=>__QfJS(e,t))}
var __enTx=(x,lang)=>lang==='es'||x==null?x:__py('en_trip',()=>JSON.parse(__PYAPI.en_trip(__J(x),String(lang))),()=>__enTxJS(x,lang)),
__tripTxt=(o,l)=>__py('trip_text',()=>__PYAPI.trip_text(__J(o),String(l)),()=>__tripTxtJS(o,l)),
__tripIcs=(o,l)=>__py('trip_ics',()=>__PYAPI.trip_ics(__J(o),String(l),new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z'),()=>__tripIcsJS(o,l)),
__ageBand=v=>__py('age_band',()=>__PYAPI.age_band(__J(v)),()=>__ageBandJS(v)),
__ageLabel=v=>__py('age_label',()=>__PYAPI.age_label(__J(v)),()=>__ageLabelJS(v)),
__migAges=a=>__py('migrate_answers',()=>{const r=JSON.parse(__PYAPI.migrate_answers(__J(a)));return r},()=>__migAgesJS(a));
var __pyT=()=>{let l='en';try{l=JSON.parse(localStorage.getItem('atp:v1:lang'))||'en'}catch(_){}const es=l==='es';return es?{
 name:'Python',loading:'Cargando Python…',ready:'Python activo',off:'Python no disponible',
 title:'Python en esta página',
 bodyLoading:'Cargando Python en tu navegador (unos 10 MB la primera vez). El planificador ya funciona y pasa a Python en cuanto está listo.',
 bodyReady:v=>'Python '+v+' funciona dentro de tu navegador con Pyodide '+__PYV+'. Estas partes del planificador se ejecutan en Python:',
 bodyOff:'Python no ha podido cargar aquí, así que el planificador usa su versión en JavaScript. Todo sigue funcionando.',
 parts:['Las comprobaciones automáticas del viaje','Leer y reparar la respuesta de la IA','El texto del viaje en inglés','Las franjas de edad','La exportación al calendario y a texto'],
 stats:(c,f)=>c+' llamadas a Python · '+f+' veces se usó JavaScript',code:'Ver el código Python',close:'Cerrar'}:{
 name:'Python',loading:'Loading Python…',ready:'Python on',off:'Python unavailable',
 title:'Python in this page',
 bodyLoading:'Loading Python in your browser (about 10 MB the first time). The planner already works and switches to Python as soon as it is ready.',
 bodyReady:v=>'Python '+v+' runs inside your browser with Pyodide '+__PYV+'. These parts of the planner run in Python:',
 bodyOff:'Python couldn’t load here, so the planner is using its JavaScript version. Everything still works.',
 parts:['The automatic trip checks','Reading and repairing the AI’s answer','English trip text','Age ranges','Calendar and text export'],
 stats:(c,f)=>c+' Python calls · JavaScript used '+f+' times',code:'Show the Python code',close:'Close'}},
__pyEl=null,__pyOpen=!1,
__pyUI=()=>{try{if(typeof document==='undefined'||!document.body)return;
 if(!__pyEl){const st=document.createElement('style');st.textContent=
 '.pyb{position:fixed;right:calc(12px + env(safe-area-inset-right));bottom:calc(12px + env(safe-area-inset-bottom));z-index:9999;font:600 13px/1 system-ui,sans-serif;color:#1a1a1a;background:#fff;border:1px solid #d9d3c7;border-radius:999px;padding:0 14px 0 10px;height:36px;display:flex;align-items:center;gap:8px;box-shadow:0 2px 10px rgba(0,0,0,.08);cursor:pointer}'+
 '.pyb:focus-visible{outline:3px solid #b8292f;outline-offset:2px}.pyb i{width:9px;height:9px;border-radius:50%;background:#9a948a;flex:none}.pyb[data-s=ready] i{background:#2e7d4f}.pyb[data-s=off] i{background:#b8292f}.pyb[data-s=loading] i{animation:pyp 1s infinite alternate}'+
 '@keyframes pyp{to{opacity:.3}}@media (prefers-reduced-motion:reduce){.pyb i{animation:none!important}}'+
 '.pyp{position:fixed;right:calc(12px + env(safe-area-inset-right));bottom:calc(56px + env(safe-area-inset-bottom));z-index:9999;width:min(420px,calc(100vw - 24px));max-height:min(70vh,560px);overflow:auto;background:#fff;color:#1a1a1a;border:1px solid #d9d3c7;border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.18);padding:16px 18px;font:15px/1.5 system-ui,sans-serif}'+
 '.pyp h2{font-size:17px;margin:0 0 6px}.pyp p{margin:0 0 8px}.pyp ul{margin:0 0 10px;padding-left:20px}.pyp .mut{color:#6b655c;font-size:13px}.pyp pre{font:12px/1.45 ui-monospace,Menlo,monospace;background:#f6f3ee;border-radius:8px;padding:10px;max-height:320px;overflow:auto;white-space:pre}'+
 '.pyp .row{display:flex;gap:8px;flex-wrap:wrap}.pyp button{font:600 14px system-ui,sans-serif;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid #d9d3c7;background:#fff;color:#1a1a1a;cursor:pointer}.pyp button:focus-visible{outline:3px solid #b8292f;outline-offset:2px}'+
 '@media (max-width:720px){.pyb{bottom:calc(88px + env(safe-area-inset-bottom))}.pyp{bottom:calc(132px + env(safe-area-inset-bottom))}}'+
 '@media (prefers-color-scheme:dark){.pyb,.pyp,.pyp button{background:#211f1c;color:#f3efe8;border-color:#4a453e}.pyp pre{background:#2b2824}.pyp .mut{color:#b5ada2}}';
 document.head.appendChild(st);__pyEl=document.createElement('button');__pyEl.type='button';__pyEl.className='pyb';__pyEl.setAttribute('aria-expanded','false');
 __pyEl.onclick=()=>{__pyOpen=!__pyOpen;__pyUI()};document.body.appendChild(__pyEl)}
 const t=__pyT();__pyEl.dataset.s=__PYSTATE;__pyEl.innerHTML='';__pyEl.append(document.createElement('i'),document.createTextNode(__PYSTATE==='ready'?t.ready:__PYSTATE==='off'?t.off:t.loading));
 __pyEl.setAttribute('aria-expanded',String(__pyOpen));__pyEl.title=t.title;
 let pn=document.getElementById('py-panel');if(!__pyOpen){pn&&pn.remove();return}
 if(!pn){pn=document.createElement('div');pn.id='py-panel';pn.className='pyp';pn.setAttribute('role','dialog');pn.setAttribute('aria-label',t.title);document.body.appendChild(pn)}
 const keepCode=pn.querySelector('pre');pn.innerHTML='';const h=document.createElement('h2');h.textContent=t.title;pn.append(h);
 const P=(s,c)=>{const x=document.createElement('p');x.textContent=s;if(c)x.className=c;pn.append(x)};
 if(__PYSTATE==='ready'){P(t.bodyReady(__pyInfo.python||'3'));const ul=document.createElement('ul');for(const s of t.parts){const li=document.createElement('li');li.textContent=s;ul.append(li)}pn.append(ul);P(t.stats(__pyStats.calls,__pyStats.fallbacks),'mut')}
 else P(__PYSTATE==='off'?t.bodyOff:t.bodyLoading);
 if(__pyStats.last&&__PYSTATE!=='loading')P(__pyStats.last,'mut');
 const row=document.createElement('div');row.className='row';
 if(__pySrc){const b=document.createElement('button');b.type='button';b.textContent=t.code;b.onclick=()=>{let pr=pn.querySelector('pre');if(pr){pr.remove();return}pr=document.createElement('pre');pr.textContent=__pySrc;pr.tabIndex=0;pn.insertBefore(pr,row)};row.append(b)}
 const c=document.createElement('button');c.type='button';c.textContent=t.close;c.onclick=()=>{__pyOpen=!1;__pyUI();__pyEl.focus()};row.append(c);
 if(keepCode)pn.append(keepCode);pn.append(row)}catch(_){}};
(async()=>{if(typeof window==='undefined')return;
 try{window.pythonStatus=()=>({state:__PYSTATE,pyodide:__PYV,python:__pyInfo.python||null,calls:__pyStats.calls,fallbacks:__pyStats.fallbacks,last:__pyStats.last})}catch(_){}
 const ui=()=>{document.body?__pyUI():document.addEventListener('DOMContentLoaded',__pyUI,{once:!0})};ui();
 try{
  const srcs=['https://cdn.jsdelivr.net/pyodide/v'+__PYV+'/full/','https://cdn.jsdelivr.net/npm/pyodide@'+__PYV+'/'];let py=null,err=null;
  const code=Promise.all(['py/planner_core.json','py/en_data.json'].map(u=>fetch(u).then(r=>{if(!r.ok)throw new Error(u+': '+r.status);return r.text()})));code.catch(()=>{});
  for(const base of srcs){try{
   if(typeof loadPyodide!=='function')await new Promise((res,rej)=>{const s=document.createElement('script');s.src=base+'pyodide.js';s.onload=res;s.onerror=()=>rej(new Error('pyodide.js from '+base));document.head.appendChild(s)});
   py=await loadPyodide({indexURL:base});break}catch(x){err=x}}
  if(!py)throw err||new Error('Pyodide');
  const [srcJ,data]=await code;const src=JSON.parse(srcJ);__pySrc=src;
  py.FS.mkdirTree('/home/pyodide/app');py.FS.writeFile('/home/pyodide/app/planner_core.py',src);
  py.runPython('import sys\nif "/home/pyodide/app" not in sys.path: sys.path.insert(0, "/home/pyodide/app")');
  const m=py.pyimport('planner_core');__pyInfo=JSON.parse(m.init(data));const A=m.API,f=n=>{const g=A.get(n);return (...x)=>g(...x)};
  const api={};for(const n of ['check_trip','parse_ai_json','en_trip','age_band','age_label','migrate_answers','trip_text','trip_ics'])api[n]=f(n);
  if(api.age_label('"34"')!=='18–64')throw new Error('self-test failed');
  __PYAPI=api;__PYSTATE='ready'
 }catch(x){__PYSTATE='off';__pyStats.last=String(x&&x.message||x).slice(0,200);try{console.warn('[python] not loaded',x)}catch(_){}}
 __pyResolve();ui()})();
""".replace("%PYV%", PYV).strip()

p("py-loader-and-wrappers", '(0,s0.createRoot)(document.getElementById("root"))', PY_JS + '\n(0,s0.createRoot)(document.getElementById("root"))')
