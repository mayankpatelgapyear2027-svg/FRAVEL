"""Design tokens and global CSS (washi, sumi, one vermilion red)."""
from __future__ import annotations

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700;900&family=Noto+Sans:wght@400;500;700&display=swap" rel="stylesheet">')

CSS = r"""
:root{color-scheme:light dark;
 --bg:light-dark(#FBF9F5,#121212);--card:light-dark(#FFFFFF,#1C1C1C);--soft:light-dark(#F2EEE6,#242321);
 --ink:light-dark(#1A1A1A,#F1EEE8);--mut:light-dark(#6B675F,#A8A39A);--line:light-dark(#E4DED3,#34322E);
 --red:light-dark(#B7282E,#E0565B);--redbg:light-dark(#F8E6E5,#3A1E1F);--grn:light-dark(#2E6B3A,#7CC48A);--grnbg:light-dark(#E3F0E5,#1D2E21);
 --och:light-dark(#8A6D1F,#D9B45B);--ochbg:light-dark(#F5EDD8,#2F2919);--blue:light-dark(#1F5FA8,#7FB2F0);--fs:16px}
body.th-light{color-scheme:light}body.th-dark{color-scheme:dark}
body.sz-l{--fs:18px}body.sz-xl{--fs:20px}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg)!important;color:var(--ink)}
body{font:var(--fs)/1.55 "Noto Sans",system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans JP","Noto Sans SC","Noto Naskh Arabic",sans-serif;overflow-x:clip}
h1,h2,h3,.ttl,.big,.cd b,.dchip b,.tl-time{font-family:"Zen Kaku Gothic New","Noto Sans",system-ui,sans-serif}
h1{font-size:clamp(30px,4.2vw,46px);font-weight:900;line-height:1.08;margin:0;text-wrap:balance}
h2{font-size:clamp(22px,2.6vw,28px);font-weight:700;line-height:1.15;margin:0}
h3{font-size:18px;font-weight:700;line-height:1.2;margin:0}
p{margin:0}
ul{padding-inline-start:1.3em;margin:4px 0;list-style:disc}li{margin:2px 0}
h4{font-size:15px;font-weight:700;margin:6px 0 2px;display:flex;gap:6px;align-items:center}
a{color:var(--blue);text-underline-offset:3px}
:focus-visible{outline:3px solid var(--red)!important;outline-offset:2px}
.q-page-container,.q-layout,.q-page{background:var(--bg)!important}
.nicegui-content{padding:0!important;max-width:none}
.mut{color:var(--mut)}.fs-s{font-size:.88em}.fs-xs{font-size:.8em}.b{font-weight:700}
.page{max-width:1140px;margin:0 auto;padding:20px max(4vw,16px) 120px;width:100%}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:10px}
.soft{background:var(--soft);border-radius:14px;padding:12px 14px}
.grid2{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}
.grid3{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.between{justify-content:space-between}
.stack{display:flex;flex-direction:column;gap:14px}
.sec{margin-top:26px}
/* buttons */
.q-btn.fb{border-radius:12px;min-height:44px;padding:6px 16px;font-weight:600;letter-spacing:0;text-transform:none}
.q-btn.fb-pri{background:var(--red)!important;color:#fff!important}
.q-btn.fb-ink{background:var(--ink)!important;color:var(--bg)!important}
.q-btn.fb-ghost{background:var(--card)!important;color:var(--ink)!important;border:1px solid var(--line)}
.q-btn.fb-glass{background:#ffffffcc!important;color:#1A1A1A!important;border:1px solid #fff}
.q-btn.fb-link{background:none!important;color:var(--blue)!important;text-decoration:underline;padding:6px 4px;min-height:40px}
.q-btn.fb-sm{min-height:38px;padding:4px 12px;font-size:.9em}
.q-btn.fb-xl{min-height:54px;padding:10px 24px;font-size:1.05em;border-radius:14px}
.q-btn .q-icon{font-size:1.1em}
/* chips */
.chip{display:inline-flex;align-items:center;gap:6px;font-size:.78em;font-weight:700;padding:2px 10px;border-radius:999px;white-space:nowrap;line-height:1.7}
.chip.V{background:var(--grnbg);color:var(--grn)}.chip.O{background:var(--ochbg);color:var(--och)}.chip.P{background:var(--redbg);color:var(--red)}.chip.N{background:var(--soft);color:var(--mut)}.chip.K{background:var(--ink);color:var(--bg)}
.chip.V::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--grn)}
.est{font-size:.78em;color:var(--mut);font-weight:500}
.src{font-size:.8em;color:var(--mut)}
.src a{color:var(--mut)}
/* inputs */
.q-field--outlined .q-field__control{border-radius:12px!important;background:var(--card)}
.q-field--outlined .q-field__control:before{border-color:var(--line)!important}
.q-field__label,.q-field__native,.q-field__input{color:var(--ink)!important}
.q-checkbox__inner,.q-radio__inner,.q-toggle__inner{color:var(--red)!important}
.q-checkbox{flex-wrap:nowrap!important;align-items:center}.q-checkbox__label{line-height:1.35}
.err{color:var(--red);font-size:.85em}
/* header, sidebar, tab bar */
.top{background:color-mix(in srgb,var(--bg) 92%,transparent)!important;backdrop-filter:blur(8px);border-bottom:1px solid var(--line);color:var(--ink)!important}
.top .in{max-width:1140px;margin:0 auto;width:100%;display:flex;gap:10px;align-items:center;padding:8px max(4vw,16px);min-height:60px}
.brand{display:flex;gap:10px;align-items:center;font:900 19px "Zen Kaku Gothic New",sans-serif;letter-spacing:.06em;color:var(--ink);text-decoration:none;margin-inline-end:auto}
.brand i{width:28px;height:28px;border-radius:8px;background:var(--ink);display:grid;place-items:center}
.brand i b{width:12px;height:12px;border-radius:50%;background:var(--red)}
.side{background:var(--bg)!important;border-inline-end:1px solid var(--line)!important;padding:22px 14px}
.navb{display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:12px;color:var(--ink);text-decoration:none;font-size:15px;min-height:46px;cursor:pointer;border:0;background:none;width:100%;text-align:start}
.navb:hover{background:var(--soft)}.navb[aria-current=page]{background:var(--ink);color:var(--bg)}
.navb svg,.tabb svg{width:20px;height:20px;flex:none}
.tabbar{display:none!important}
@media(max-width:860px){
 .tabbar{display:grid!important;grid-template-columns:repeat(5,1fr);background:var(--card)!important;border-top:1px solid var(--line);padding:4px 2px calc(4px + env(safe-area-inset-bottom))!important}
 .tabb{display:grid;justify-items:center;gap:2px;font-size:11.5px;min-height:54px;color:var(--mut);text-decoration:none;padding:6px 0;border:0;background:none}
 .tabb svg{width:24px;height:24px}.tabb[aria-current=page]{color:var(--red);font-weight:700}
 .top .hide-sm{display:none!important}
}
/* hero */
.hero{position:relative;border-radius:24px;overflow:hidden;background:linear-gradient(#F6E7DA,#FBF9F5);color:#1A1A1A;min-height:300px}
.hero>.art{position:absolute;inset:0}.hero>.art svg{width:100%;height:100%;display:block}
.hero .in{position:relative;padding:clamp(22px,4vw,40px);max-width:640px;display:flex;flex-direction:column;gap:12px}
.hero h1,.hero h2{color:#1A1A1A}.hero p{color:#333}
.kicker{display:inline-flex;gap:8px;align-items:center;font-weight:700;font-size:.82em;color:#B7282E;letter-spacing:.08em;text-transform:uppercase}
.kicker::before{content:"";width:10px;height:10px;border-radius:50%;background:#B7282E}
.cd{display:flex;gap:10px;flex-wrap:wrap}.cd div{background:#ffffffdd;border-radius:14px;padding:10px 14px;min-width:84px}
.cd b{display:block;font-weight:900;font-size:28px;line-height:1;color:#1A1A1A}.cd span{font-size:13px;color:#555}
.hchip{background:#ffffffdd;border-radius:999px;padding:3px 12px;font-size:.85em;color:#1A1A1A}
.sun{animation:sun 6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}@keyframes sun{to{transform:translateY(-6px)}}
.rise{animation:rise .6s cubic-bezier(.2,.7,.2,1) both}.d1{animation-delay:.1s}.d2{animation-delay:.2s}.d3{animation-delay:.3s}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.sun,.rise,.slide{animation:none!important}}
@media(max-width:700px){.hero{min-height:380px}.hero .in{background:linear-gradient(#F4E4D6f0 78%,#F4E4D600)}}
/* stepper */
.steps{display:flex;gap:0;margin:8px 0 18px}
.st{flex:1;display:grid;justify-items:center;gap:4px;font-size:12px;color:var(--mut);position:relative}
.st::before{content:"";position:absolute;top:11px;left:-50%;right:50%;height:2px;background:var(--line)}.st:first-child::before{display:none}
.st i{width:24px;height:24px;border-radius:50%;border:2px solid var(--line);background:var(--card);display:grid;place-items:center;font:700 12px "Noto Sans",system-ui,sans-serif;font-style:normal;position:relative;z-index:1}
.st.done i{background:var(--ink);border-color:var(--ink);color:var(--bg)}.st.done::before,.st.on::before{background:var(--ink)}
.st.on i{background:var(--red);border-color:var(--red);color:#fff;box-shadow:0 0 0 5px var(--redbg)}.st.on{color:var(--ink);font-weight:700}
.qbar{background:var(--card)!important;border-top:1px solid var(--line);color:var(--ink)!important}
.qbar .in{max-width:900px;margin:0 auto;width:100%;display:flex;justify-content:space-between;gap:10px;padding:10px 16px}
.slide{animation:slide .35s ease}@keyframes slide{from{opacity:0;transform:translateX(18px)}to{opacity:1;transform:none}}
.opt{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:12px 14px;min-height:60px;display:grid;gap:2px;text-align:start;cursor:pointer;color:var(--ink)}
.opt[aria-pressed=true]{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);background:var(--soft)}
.opt.rec{border-width:2px;border-color:var(--grn)}.opt .price{font:700 18px "Zen Kaku Gothic New","Noto Sans",system-ui,sans-serif;color:var(--ink)}.opt .price small{font:400 12px "Noto Sans",system-ui,sans-serif;color:var(--mut)}
.opt b{font-size:15px}.opt span{font-size:13px;color:var(--mut)}
.tg{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:7px 14px;min-height:40px;font-size:14px;cursor:pointer;color:var(--ink)}
.tg[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
/* progress */
.pbar{height:10px;background:var(--line);border-radius:99px;overflow:hidden}.pbar i{display:block;height:100%;background:var(--red);border-radius:99px;transition:width .4s}
/* day strip + timeline */
.strip{display:flex;gap:8px;overflow-x:auto;padding:4px 2px 10px;scroll-snap-type:x mandatory}
.dchip{flex:none;width:78px;border:1px solid var(--line);background:var(--card);border-radius:14px;padding:8px 6px;text-align:center;min-height:70px;cursor:pointer;color:var(--ink);scroll-snap-align:start}
.dchip b{display:block;font-weight:900;font-size:20px;line-height:1.1}.dchip span{font-size:12px;color:var(--mut);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dchip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}.dchip[aria-pressed=true] span{color:inherit;opacity:.85}
.tl{display:flex;flex-direction:column}
.tl-row{display:grid;grid-template-columns:64px minmax(0,1fr);gap:14px}
.tl-time{font-weight:700;font-size:17px;text-align:end;padding-top:14px;white-space:nowrap}
.tl-time small{display:block;font:400 13px "Noto Sans",system-ui,sans-serif;color:var(--mut)}
.tl-body{border-inline-start:2px solid var(--line);padding:6px 0 12px 18px;position:relative}
.tl-body::before{content:"";position:absolute;inset-inline-start:-7px;top:20px;width:12px;height:12px;border-radius:50%;background:var(--card);border:2px solid var(--ink)}
.tl-row[data-k=travel] .tl-body::before{background:var(--ink)}.tl-row[data-k=food] .tl-body::before{border-color:var(--red)}.tl-row[data-k=logistics] .tl-body::before{border-color:var(--mut)}
.tl-row.now .tl-body::before{background:var(--red);border-color:var(--red);box-shadow:0 0 0 5px var(--redbg)}
.act{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.act .q-item{padding:10px 14px;min-height:44px}
.act .q-expansion-item__content{padding:0 14px 14px}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,130px),1fr));gap:8px}
.kv>div{background:var(--soft);border-radius:10px;padding:8px 10px;font-size:.9em}.kv span{display:block;font-size:.8em;color:var(--mut)}
.warnbox{border:1.5px solid var(--och);background:var(--ochbg);border-radius:14px;padding:10px 14px;font-size:.92em}
.pk{border:2px dashed var(--grn);background:var(--grnbg);border-radius:14px;padding:12px 14px}
.pk .badge{font-weight:800;color:var(--grn);font-size:.85em;letter-spacing:.04em}
.redbox{border:1.5px solid var(--red);background:var(--redbg);border-radius:14px;padding:10px 14px}
/* misc */
.seg{display:inline-flex;background:var(--soft);border-radius:999px;padding:3px;flex-wrap:wrap}
.seg .q-btn{border-radius:999px!important;min-height:34px;padding:2px 12px;font-size:.85em;text-transform:none;color:var(--ink)}
.seg .q-btn.on{background:var(--card)!important;box-shadow:0 1px 3px #0002;font-weight:700}
.fchip{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 13px;min-height:38px;font-size:.88em;cursor:pointer;color:var(--ink);white-space:nowrap}
.fchip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.bar{display:grid;grid-template-columns:minmax(0,130px) minmax(0,1fr) auto;gap:10px;align-items:center;font-size:.92em}
.bar .track{height:12px;border-radius:6px;background:var(--line);position:relative;overflow:hidden}
.bar .track i{position:absolute;inset:0 auto 0 0;background:var(--ink);border-radius:6px}.bar .track b{position:absolute;inset:0 auto 0 0;background:var(--grn);border-radius:6px}
.big{font-weight:900;font-size:clamp(26px,3.4vw,36px);line-height:1.05}
.legopt{background:var(--soft);border-radius:14px;padding:12px;display:grid;gap:6px}.legopt.sel{outline:2px solid var(--ink)}
.svgmap svg{width:100%;height:auto;display:block}
.mlabel{font:700 15px "Noto Sans",sans-serif;fill:var(--ink);paint-order:stroke;stroke:var(--soft);stroke-width:4px}.sm2{font-size:11px;font-weight:500}
.mnum{font:700 12px "Noto Sans",sans-serif;fill:#fff;pointer-events:none}
.place{display:grid;gap:2px;background:var(--soft);border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--ink)}
table.t{width:100%;border-collapse:collapse;font-size:.92em}table.t th{text-align:start;font-weight:500;color:var(--mut);border-bottom:1px solid var(--line);padding:6px}table.t td{border-bottom:1px solid var(--line);padding:8px 6px;vertical-align:top}
table.t td.num,table.t th.num{text-align:end;white-space:nowrap}
.scroll{overflow-x:auto}
.driver{position:fixed;inset:0;background:var(--bg);z-index:9000;display:grid;place-items:center;padding:24px;text-align:center}
.driver p{font-size:clamp(28px,7vw,56px);font-weight:900;line-height:1.25}
.q-notification{border-radius:14px!important;background:var(--ink)!important;color:var(--bg)!important}
.q-dialog__inner>div{border-radius:18px!important}
.q-drawer{background:var(--bg)!important}
[dir=rtl] .tl-time{text-align:start}

/* ---- edge cases (build prompt v2.1 §15): long text, tiny screens, landscape, big text ---- */
main.page{overflow-wrap:break-word}
.q-dialog .q-select{min-width:140px}.q-dialog .q-field__label{overflow:visible}
#main>.pk:first-child{margin:0 0 14px}
h1,h2,h3,.tl-body b,.opt b,.place,.soft b,td,.chip{overflow-wrap:anywhere}
.chip{max-width:100%}
.q-field__messages,.q-field__bottom{font-size:.8rem}
@media(max-width:420px){.q-btn.fb{white-space:normal}.q-btn .q-btn__content{text-align:center}.chip{white-space:normal}}
@media(max-width:300px){.tabb span{display:none}.tabb{min-height:52px}.page{padding-inline:12px!important}.card{padding:12px}}
@media(orientation:landscape) and (max-height:500px){.tabb span{display:none}.tabb{min-height:44px;padding:2px 0}.top{position:static!important}}
"""


def _to_rem(css: str) -> str:
    """Text sizes in rem, so a phone's or browser's larger-text setting works (tested at 200%)."""
    import re

    css = re.sub(r"(font-size:|--fs:)(\d+(?:\.\d+)?)px", lambda m: f"{m[1]}{float(m[2]) / 16:g}rem", css)
    return re.sub(r"(font:\s*(?:\d{3}\s+)?)(\d+(?:\.\d+)?)px", lambda m: f"{m[1]}{float(m[2]) / 16:g}rem", css)


CSS = _to_rem(CSS)
