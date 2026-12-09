// ===================== FRAVEL redesign layer (tokens, brand, landing, footer, trust pages, router, copy)
// Inserted into the bundle's module scope. Uses React through `ht.default` and the app's own helpers
// (`ao` currency select, `Ir` language select, `ve` icons, `my` trip loader, `Ta`/`Pa` strings).

var __RDL = l => (l === 'es' ? 'es' : 'en');
var __e = (...a) => ht.default.createElement(...a);
var __rt = { init: false, st: null, get: null, copied: false };

// ---------- design tokens (§4.1) and component rules. Light/dark pairs via light-dark().
var __RD_CSS = `
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:500;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-500-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:700;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-700-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:900;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-900-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:500;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-ext-500-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:700;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-ext-700-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Zen Kaku Gothic New";font-style:normal;font-weight:900;font-display:swap;src:url(fonts/zen-kaku-gothic-new-latin-ext-900-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:400;font-display:swap;src:url(fonts/noto-sans-latin-400-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:500;font-display:swap;src:url(fonts/noto-sans-latin-500-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:700;font-display:swap;src:url(fonts/noto-sans-latin-700-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:400;font-display:swap;src:url(fonts/noto-sans-latin-ext-400-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:500;font-display:swap;src:url(fonts/noto-sans-latin-ext-500-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Noto Sans";font-style:normal;font-weight:700;font-display:swap;src:url(fonts/noto-sans-latin-ext-700-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
:root{
 --bg:light-dark(#FAF7F2,#111214);--card:light-dark(#FFFFFF,#1A1B1F);--soft:light-dark(#F3EEE6,#23252A);
 --line:light-dark(#E6E0D6,#2E3036);--line2:light-dark(#D6CEC1,#3C3F46);
 --ink:light-dark(#16181D,#F2EFE9);--mut:light-dark(#5C5F66,#A9ACB3);
 --red:light-dark(#C0391B,#F08A6C);--redbg:light-dark(#FBE9E3,#33201A);
 --onBrand:light-dark(#FFFFFF,#1A0D08);--brandStrong:light-dark(#9E2E14,#F5A68E);
 --grn:light-dark(#24643F,#86D0A2);--grnbg:light-dark(#E4F1E8,#16271C);
 --blue:light-dark(#2346A0,#9DB6F5);--bluebg:light-dark(#E6ECFA,#172036);
 --och:light-dark(#7A4E00,#EDC062);--ochbg:light-dark(#FBEFD6,#2E2413);
 --danger:light-dark(#A1173A,#F590A8);--dangerbg:light-dark(#FBE5EA,#3A1820);
 --e1:0 1px 2px rgb(22 24 29/.06),0 4px 14px rgb(22 24 29/.05);
 --fHead:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic","Noto Sans JP",system-ui,sans-serif;
 --fBody:"Noto Sans","Hiragino Sans","Yu Gothic","Noto Sans JP",system-ui,sans-serif;
}
html{font-size:100%}
body{font-family:var(--fBody);font-size:1rem;line-height:1.5;color:var(--ink);background:var(--bg)}
h1,h2,h3,.cpHi{font-family:var(--fHead)}
h1{font-size:1.875rem;line-height:1.2;font-weight:900}
h2{font-size:1.25rem;line-height:1.3;font-weight:700}
h3{font-size:1rem;line-height:1.35;font-weight:700}
.num,.cd b,.cd strong,.money,.tab{font-variant-numeric:tabular-nums}
:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.btn.pri{background:var(--red);border-color:var(--red);color:var(--onBrand)}
.btn.pri:hover{background:var(--brandStrong);border-color:var(--brandStrong)}
html[data-country] .btn.pri:hover{filter:brightness(.95)}
.btn{min-height:44px}
.btn.sm{min-height:38px}
@media (pointer:coarse){.btn.sm,.nav,.x,.tabbar button,.curFace,.tg,.dchip{min-height:44px}}
/* status colours: one colour, one meaning (Verified green, Estimated blue, Pending amber, errors raspberry) */
.V{background:var(--grnbg);color:var(--grn)}
.O{background:var(--bluebg);color:var(--blue)}
.P,.W{background:var(--ochbg);color:var(--och)}
.chip.X{background:var(--danger);color:light-dark(#fff,#1A0D10)}
.chip.V:not(.noi)::before{content:"\\2713\\00a0"}
.chip.O:not(.noi)::before{content:"~\\00a0"}
.chip.P:not(.noi)::before{content:"\\23F3\\00a0"}
.chip.W:not(.noi)::before{content:"!\\00a0"}
.warnTxt{color:var(--danger)}
input[aria-invalid=true],select[aria-invalid=true],textarea[aria-invalid=true]{border-color:var(--danger);box-shadow:0 0 0 3px var(--dangerbg)}
.msg.error{background:var(--dangerbg);border:1px solid var(--danger)}
.msg.aviso{background:var(--ochbg);border:1px solid var(--och)}
.msg.info{background:var(--bluebg);border:1px solid color-mix(in srgb,var(--blue) 40%,transparent)}
.qfix{color:var(--danger);font-weight:600}
/* header pills (currency, language): readable in both themes */
.curFace{color:var(--ink);background:var(--soft);border:1px solid var(--line2)}
.brand>.dot{position:relative;width:28px;height:28px;border-radius:8px;background:light-dark(#16181D,#2A2C33);overflow:hidden;flex:none;box-shadow:inset 0 0 0 1px light-dark(transparent,#3C3F46)}
.brand>.dot::before{content:"";position:absolute;left:8px;bottom:10px;width:12px;height:6px;border-radius:6px 6px 0 0;background:var(--red)}
.brand>.dot::after{content:"";position:absolute;left:5px;right:5px;bottom:8px;height:2px;border-radius:1px;background:#FAF7F2}
html[data-country] .brand>.dot{background:light-dark(#16181D,#2A2C33)}
html[data-country] .brand>.dot::before{background:var(--cA)}
.brand{font-family:var(--fHead);font-weight:900;letter-spacing:.02em}
.stepTxt{display:none;margin:6px 0 0;font-size:.875rem;color:var(--mut)}
@media (max-width:640px){.stepTxt{display:block}}
.pyb{display:none!important}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
.genCancel{margin-top:14px}
.calTog{margin:4px 0 8px}
.rdOver{font:700 .75rem/1.3 var(--fBody);letter-spacing:.08em;text-transform:uppercase;color:var(--mut);margin:0 0 8px}
/* app header, landing, pages, footer */
.rdHead{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.rdHead .in{max-width:1120px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 16px}
@media (min-width:900px){.rdHead .in{padding:12px 32px}}
.rdHead .brand{display:inline-flex;align-items:center;gap:10px;font-size:1.125rem;color:var(--ink);text-decoration:none;min-height:44px;background:none;border:0;padding:0;cursor:pointer}
.rdHead nav{display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end}
.rdHead .tagline{display:none;font:500 .8125rem/1 var(--fBody);color:var(--mut);letter-spacing:0;margin-left:2px}
@media (min-width:900px){.rdHead .tagline{display:inline}}
.rdWrap{max-width:1120px;margin:0 auto;padding:0 16px}
@media (min-width:900px){.rdWrap{padding:0 32px}}
.rdHero{position:relative;display:grid;grid-template-columns:minmax(0,1fr);gap:8px;padding:28px 0 8px}
@media (min-width:900px){.rdHero{grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);align-items:center;gap:32px;padding:56px 0 40px}}
.rdHero h1{font-size:clamp(2rem,1.2rem + 3.2vw,3.5rem);line-height:1.1;margin:0 0 14px;letter-spacing:-.01em}
.rdHero .lead{font-size:1.125rem;color:var(--mut);margin:0 0 24px;max-width:34em}
.rdHero .ctas{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.rdHero .ctas .btn{min-height:52px;padding:0 22px;font-size:1rem;border-radius:12px}
.rdLink{display:inline-flex;align-items:center;gap:6px;min-height:44px;color:var(--ink);font-weight:600;text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.rdLink:hover{text-decoration-thickness:2px}
.rdArt{border-radius:28px;overflow:hidden;aspect-ratio:16/10;background:var(--soft)}
.rdArt,.rdJp{
 --hSky1:light-dark(#FBE9E3,#0E1016);--hSky2:light-dark(#FAF7F2,#1A1B22);--hSun:light-dark(#C0391B,#F08A6C);--hSunGlow:light-dark(#F7D3C7,#3A2620);
 --hMtn:light-dark(#2A2D3542,#C9CCD32E);--hSnow:light-dark(#FFFFFF,#E9EAEE);--hFar:light-dark(#E6E0D6,#23252C);--hNear:light-dark(#D6CEC1,#2C2F37);
 --hGround:light-dark(#CFC4B4,#1C1E24);--hTorii:light-dark(#9E2E14,#F5A68E);--hStar:light-dark(transparent,#F2EFE9);--hLine:light-dark(#16181D,#F2EFE9)}
.rdArt svg{display:block;width:100%;height:100%}
@media (max-width:899px){.rdArt{aspect-ratio:auto;height:220px;border-radius:20px;margin-top:8px}}
.rdSec{padding:32px 0}
.rdSec>h2{font-size:1.5rem;margin:0 0 6px}
.rdSec>.sub{color:var(--mut);margin:0 0 18px;max-width:44em}
.rdGrid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}
.rdCard{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px;box-shadow:var(--e1)}
@media (min-width:900px){.rdCard{padding:24px}}
.rdCard h3{margin:10px 0 6px;font-size:1.0625rem}
.rdCard p{margin:0;color:var(--mut);font-size:.9375rem}
.rdIcon{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:var(--soft);color:var(--ink)}
.rdIcon.ok{background:var(--grnbg);color:var(--grn)}.rdIcon.info{background:var(--bluebg);color:var(--blue)}.rdIcon.warn{background:var(--ochbg);color:var(--och)}
.rdNum{font:900 .875rem/1 var(--fHead);color:var(--mut)}
.rdPrev{display:grid;gap:16px;grid-template-columns:minmax(0,1fr)}
@media (min-width:900px){.rdPrev{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);align-items:stretch}}
.rdPrev .rdCard h3{font-size:1.25rem;margin:4px 0}
.rdStats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:14px 0}
.rdStat{background:var(--soft);border-radius:12px;padding:10px 12px}
.rdStat b{display:block;font:900 1.5rem/1.1 var(--fHead);font-variant-numeric:tabular-nums}
.rdStat span{font-size:.8125rem;color:var(--mut)}
.rdChips{display:flex;flex-wrap:wrap;gap:6px}
.rdChips span{font-size:.8125rem;padding:4px 10px;border-radius:999px;background:var(--soft)}
.rdFaq details{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:0 16px;margin:0 0 10px}
.rdFaq summary{cursor:pointer;min-height:52px;display:flex;align-items:center;font-weight:700;list-style:none}
.rdFaq summary::-webkit-details-marker{display:none}
.rdFaq summary::after{content:"+";margin-left:auto;font-size:1.25rem;color:var(--mut)}
.rdFaq details[open] summary::after{content:"\\2212"}
.rdFaq details p{margin:0 0 16px;color:var(--mut)}
.rdFoot{margin-top:48px;border-top:1px solid var(--line);background:var(--card)}
.rdFoot .in{max-width:1120px;margin:0 auto;padding:28px 16px calc(28px + env(safe-area-inset-bottom));display:grid;gap:18px}
@media (min-width:900px){.rdFoot .in{padding:32px 32px 40px;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);align-items:start}}
.rdFoot ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 18px}
.rdFoot a,.rdFoot .lnk{color:var(--ink);text-decoration:none;min-height:44px;display:inline-flex;align-items:center;font-size:.9375rem;background:none;border:0;padding:0;cursor:pointer;font-family:inherit}
.rdFoot a:hover,.rdFoot .lnk:hover{text-decoration:underline}
.rdFoot .meta{color:var(--mut);font-size:.8125rem;margin:0}
.rdFoot .sel{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.rdPage{padding:28px 0 8px;max-width:760px}
.rdPage h1{margin:0 0 10px}
.rdPage h2{margin:28px 0 8px}
.rdPage p,.rdPage li{color:var(--ink)}
.rdPage .lead{font-size:1.125rem;color:var(--mut)}
.rdPage table{width:100%;border-collapse:collapse;font-size:.9375rem;margin:8px 0}
.rdPage th,.rdPage td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}
.rdBanner{display:flex;gap:12px;align-items:flex-start;border-radius:12px;padding:12px 14px;margin:12px 0;border:1px solid}
.rdBanner.info{background:var(--bluebg);border-color:color-mix(in srgb,var(--blue) 35%,transparent)}
.rdBanner.ok{background:var(--grnbg);border-color:color-mix(in srgb,var(--grn) 35%,transparent)}
.rdBanner.warn{background:var(--ochbg);border-color:color-mix(in srgb,var(--och) 35%,transparent)}
.rdBanner.danger{background:var(--dangerbg);border-color:color-mix(in srgb,var(--danger) 35%,transparent)}
.rdBanner b.ic{flex:none;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:.8125rem}
.rdBanner.info b.ic{background:var(--blue);color:var(--bluebg)}.rdBanner.ok b.ic{background:var(--grn);color:var(--grnbg)}
.rdBanner.warn b.ic{background:var(--och);color:var(--ochbg)}.rdBanner.danger b.ic{background:var(--danger);color:var(--dangerbg)}
.rdBanner p{margin:0}
.btn.danger{background:var(--danger);border-color:var(--danger);color:light-dark(#fff,#1A0D10)}
.rdDS{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}
.rdDS>section{background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:20px;padding:16px}
.rdSw{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.rdSw div{border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.75rem;background:var(--card)}
.rdSw i{display:block;height:44px}
.rdSw span{display:block;padding:6px 8px}
.rdRow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.rdField{display:grid;gap:4px;margin:8px 0}
.rdField small{color:var(--mut)}.rdField .err{color:var(--danger);font-size:.875rem}
.rdField input{font-size:1rem;min-height:44px;border-radius:12px;border:1px solid var(--line2);background:var(--soft);color:var(--ink);padding:0 12px}
.rdToast{display:inline-flex;gap:12px;align-items:center;background:var(--ink);color:var(--bg);border-radius:12px;padding:10px 14px;font-size:.9375rem}
.rdToast button{background:none;border:0;color:inherit;font-weight:700;text-decoration:underline;min-height:44px;cursor:pointer}
.rdEmpty{text-align:center;padding:24px 12px}
.rdEmpty svg{width:120px;height:80px}
.rdConfirm{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.rdSkip{position:absolute;left:-9999px;top:0;z-index:99;background:var(--ink);color:var(--bg);padding:10px 14px;border-radius:0 0 12px 0}
.rdSkip:focus{left:0}
`;
var __rdInstallCSS = () => { try { if (typeof document === 'undefined' || document.getElementById('rd-base')) return; const s = document.createElement('style'); s.id = 'rd-base'; s.textContent = __RD_CSS; document.head.appendChild(s); } catch (_) {} };
__rdInstallCSS();

// ---------- copy: one voice ("we"), no internal jargon (§6). Applied by key path to the app's own string tables.
var __COPY = {
  en: {
    T: {
      appName: 'FRAVEL',
      w1: 'Answer a few questions', w1s: 'Your dates, your group and how you like to travel. About 5 minutes.',
      w2: 'Check what we understood', w2s: 'See every answer in one place and change anything before we plan.',
      w3: 'Get your day-by-day plan', w3s: 'Itinerary, map, hotels, transport, budget and a list of what to book.',
      wT: 'Your trip, planned in minutes, and honest about what’s checked',
      wS: 'Tell us how you like to travel. We’ll plan the days around you and label every price and time so you know how far to trust it.',
      honestT: 'How we plan your trip',
      'honest.0': 'With Claude available, it writes your trip from your answers. We don’t search live prices yet, so prices are marked Estimated.',
      'honest.1': 'Without AI, we use only facts we’ve already researched (for Japan) and mark everything else Pending.',
      'honest.2': 'Your trips are saved on this device only.',
      demo: 'See an example trip', cont: 'Carry on where you left off',
      destNone: 'We can’t find that country.',
      sameNote: 'Enter each person’s departure city below. If someone leaves it empty, we’ll use the one from “Dates & route”.',
      flBuyNote: 'We don’t search flights live yet. We suggest dates and airports, and open Google Flights with the search ready so you can see real prices and book.',
      modeAIs: 'Claude writes the trip from your answers. We don’t search live prices yet, so prices and times are marked Estimated or Pending.',
      modeLocalJP: 'AI isn’t available here, so we’ll use only facts we’ve researched for Japan (each with its label and date) and mark anything missing as Pending.',
      modeLocalX: 'AI isn’t available here and we haven’t researched this country yet. We’ll build the structure (days, cities, nights, rooms) and mark everything else Pending.',
      modeLocal: 'Without AI', localBadge: 'Planned without AI', 'genWith.local': 'Planned without AI',
      gLocal: 'Planning with the facts we’ve researched',
      gFail: 'We couldn’t make a trip without errors',
      saved: 'Saved on this device',
      'tm.noKey': 'Placing spots and walking routes needs a map service that isn’t connected here yet.',
      'tm.offline': 'Street maps can’t load here, so you see coasts and borders only.',
      'tm.gpsInsecure': 'Your location only works on a secure (https) page. Choose a starting point instead:',
      printNote: 'If Print does nothing here, use Download PDF.',
      modeBackend: 'Through the FRAVEL server',
      modeBackendS: 'Only when this page is served by the FRAVEL app: AI runs on the server, which keeps the key.',
      modeBackendOn: 'On: AI runs on the FRAVEL server (the key isn’t in the page).',
    },
    P: {
      brand: 'FRAVEL',
      'w.l': 'Answer a few questions and we’ll prepare a day-by-day itinerary, a budget and a list of what to book.',
      'w.h1': 'We only ask what changes the trip: exact dates, who’s travelling and what you enjoy.',
      'w.h2': 'If something’s missing we don’t make it up: we tell you first and you decide.',
      'w.h4': 'Before showing you the trip we check it (dates, nights, clashing times) and fix what we can.',
      'w.cont': 'Carry on where you left off',
      'f.l': 'Let’s start with the flight. If you have one, we’ll use its dates. If not, we’ll suggest some.',
      'f.fl.yes.1': 'We’ll use your exact dates and airports',
      'f.fl.no.1': 'Tell us where you fly from, the month and how many days',
      'f.flNote': 'We’ll suggest dates and airports that fit the route and open the Google Flights search for you. We don’t check live flight prices yet.',
      'f.routeL': 'Add the cities you’re sure about. Nights are optional: we’ll share out any you leave, and we may add cities in between that fit.',
      'f.rest': e => `We’ll share out the other ${e}.`,
      'r.l': 'This is what we’ll use. If something’s wrong, tap Edit and change it.',
      'r.assume': 'What we’ll decide because you didn’t say',
      'r.assumeOk': 'OK: these decisions will be marked in the trip and you can change them.',
      'r.noAssume': 'Nothing to guess: you gave every detail.',
      'r.noAI': 'AI isn’t available on this page. You can copy your request and paste it into a chat with Claude.',
      'out.fail': 'We couldn’t make a trip without errors',
      'out.assumeT': 'Things we decided, and you can change',
      'out.checkT': 'Good to know',
      'out.checkL': 'Things we checked before showing you the trip.',
      'v.alias': 'Nickname', 'v.aliasS': 'e.g. Ana, Dad. No surnames needed.',
    },
  },
  es: {
    T: {
      appName: 'FRAVEL',
      w1: 'Responde unas preguntas', w1s: 'Tus fechas, tu grupo y cómo te gusta viajar. Unos 5 minutos.',
      w2: 'Revisa lo que entendimos', w2s: 'Ves todas tus respuestas juntas y cambias lo que quieras antes de planificar.',
      w3: 'Recibe tu plan día a día', w3s: 'Itinerario, mapa, hoteles, transporte, presupuesto y lista de lo que hay que reservar.',
      wT: 'Tu viaje, planificado en minutos y honesto sobre lo que está comprobado',
      wS: 'Cuéntanos cómo te gusta viajar. Planificamos los días a tu medida y etiquetamos cada precio y horario para que sepas cuánto fiarte.',
      honestT: 'Cómo planificamos tu viaje',
      'honest.0': 'Si Claude está disponible, escribe tu viaje a partir de tus respuestas. Aún no buscamos precios en directo, así que los precios salen como Estimado.',
      'honest.1': 'Sin IA, usamos solo datos que ya hemos investigado (de Japón) y marcamos lo demás como Pendiente.',
      'honest.2': 'Tus viajes se guardan solo en este dispositivo.',
      demo: 'Ver un viaje de ejemplo', cont: 'Seguir donde lo dejaste',
      destNone: 'No encontramos ese país.',
      sameNote: 'Escribe abajo la ciudad de salida de cada persona. Si alguien la deja vacía, usamos la de «Fechas y ruta».',
      flBuyNote: 'Aún no buscamos vuelos en directo. Proponemos fechas y aeropuertos y abrimos Google Flights con la búsqueda hecha para que veas precios reales y reserves.',
      modeAIs: 'Claude escribe el viaje con tus respuestas. Aún no buscamos precios en directo: precios y horarios saldrán como Estimado o Pendiente.',
      modeLocalJP: 'Aquí no hay IA, así que usaremos solo datos investigados de Japón (cada uno con su etiqueta y fecha) y marcaremos como Pendiente lo que falte.',
      modeLocalX: 'Aquí no hay IA y aún no hemos investigado este país. Crearemos la estructura (días, ciudades, noches, habitaciones) y marcaremos lo demás como Pendiente.',
      modeLocal: 'Sin IA', localBadge: 'Planificado sin IA', 'genWith.local': 'Planificado sin IA',
      gLocal: 'Planificando con los datos que hemos investigado',
      gFail: 'No hemos podido crear un viaje sin errores',
      saved: 'Guardado en este dispositivo',
      'tm.noKey': 'Para situar lugares y rutas a pie hace falta un servicio de mapas que aún no está conectado aquí.',
      'tm.offline': 'Aquí no se pueden cargar los mapas de calles: solo ves costas y fronteras.',
      'tm.gpsInsecure': 'Tu ubicación solo funciona en una página segura (https). Elige un punto de partida:',
      printNote: 'Si Imprimir no hace nada aquí, usa Descargar PDF.',
      modeBackend: 'A través del servidor de FRAVEL',
      modeBackendS: 'Solo cuando esta página la sirve la app de FRAVEL: la IA funciona en el servidor, que guarda la clave.',
      modeBackendOn: 'Activo: la IA funciona en el servidor de FRAVEL (la clave no está en la página).',
    },
    P: {
      brand: 'FRAVEL',
      'w.l': 'Respondes unas preguntas y te preparamos un itinerario día a día, un presupuesto y la lista de lo que hay que reservar.',
      'w.h1': 'Solo preguntamos lo que cambia el viaje: fechas exactas, quién viaja y qué os gusta.',
      'w.h2': 'Si falta un dato, no nos lo inventamos: te lo decimos antes y decides tú.',
      'w.h4': 'Antes de enseñártelo, revisamos el viaje (fechas, noches, horarios que se pisan) y corregimos lo que podemos.',
      'w.cont': 'Seguir donde lo dejaste',
      'f.l': 'Empecemos por el vuelo. Si ya lo tienes, usamos sus fechas. Si no, te proponemos unas.',
      'f.fl.yes.1': 'Usamos tus fechas y aeropuertos exactos',
      'f.fl.no.1': 'Dinos desde dónde sales, el mes y cuántos días',
      'f.flNote': 'Te propondremos fechas y aeropuertos que encajen con la ruta y abriremos la búsqueda en Google Flights. Aún no comprobamos precios de vuelos en directo.',
      'f.routeL': 'Pon las ciudades que tengas claras. Las noches son opcionales: las que no repartas las repartimos nosotros, y podemos añadir ciudades entre medias que encajen.',
      'f.rest': e => `El resto (${e}) lo repartimos nosotros.`,
      'r.l': 'Esto es lo que vamos a usar. Si algo no está bien, toca Editar y cámbialo.',
      'r.assume': 'Lo que decidiremos porque no lo has dicho',
      'r.assumeOk': 'De acuerdo: estas decisiones saldrán marcadas en el viaje y podrás cambiarlas.',
      'r.noAssume': 'No hay nada que suponer: has dado todos los datos.',
      'r.noAI': 'En esta página no hay IA. Puedes copiar tu petición y pegarla en un chat con Claude.',
      'out.fail': 'No hemos podido crear un viaje sin errores',
      'out.assumeT': 'Lo que decidimos y puedes cambiar',
      'out.checkT': 'Conviene saber',
      'out.checkL': 'Lo que revisamos antes de enseñarte el viaje.',
      'v.alias': 'Apodo', 'v.aliasS': 'p. ej. Ana, papá. Sin apellidos.',
    },
  },
};
var __setPath = (o, p, v) => { if (!o) return; const ks = p.split('.'); let c = o; for (let i = 0; i < ks.length - 1; i++) { if (c[ks[i]] == null) return; c = c[ks[i]]; } const last = ks[ks.length - 1]; if (last in c) c[last] = v; };
var __applyCopy = () => { for (const L of ['en', 'es']) { const c = __COPY[L]; for (const k in c.T) __setPath(Ta[L], k, c.T[k]); for (const k in c.P) __setPath(Pa[L], k, c.P[k]); } };

// app voice in findings and decisions (English): "I'll" -> "we'll" (the engine's own strings stay as they are, for parity)
var __voice = (s, lang) => {
  if (typeof s !== 'string' || lang === 'es') return s;
  return s.replace(/\bI'll\b/g, 'we’ll').replace(/\bI’ll\b/g, 'we’ll').replace(/\bI've\b/g, 'we’ve').replace(/\bI'm\b/g, 'we’re')
    .replace(/\bI (can|can't|don't|do|tell|only|have|check|checked|use|used|sent|couldn't|suggest|share|need|won't|will|made|put|keep|kept|left|added|moved|chose|picked|assume|assumed|split|gave|plan|planned|treat|treated|asked)\b/g, 'we $1')
    .replace(/(^|[.!?:]\s+|—\s*)we\b/g, (m, a) => a + 'We');
};
// plain-language headings for the automatic checks (no internal codes on screen)
var __CHK = {
  G1: ['Trip', 'Viaje'], G2: ['Something’s missing', 'Falta algo'], G3: ['Price labels', 'Etiquetas de precio'], G4: ['Nights and dates', 'Noches y fechas'],
  G5: ['Times and pace', 'Horarios y ritmo'], G6: ['Dates', 'Fechas'], G7: ['Text cleaned up', 'Texto limpiado'], G9: ['Map position', 'Posición en el mapa'],
  P6: ['Luggage', 'Equipaje'], Q1: ['Your answers', 'Tus respuestas'], Q2: ['Travellers', 'Viajeros'], R1: ['Busy season', 'Temporada alta'],
  R3: ['Check the price', 'Revisa el precio'], R4: ['Room size', 'Tamaño de habitación'], R5: ['Rooms and ages', 'Habitaciones y edades'], R7: ['Closures', 'Cierres'],
  X1: ['Destination', 'Destino'], X2: ['Accommodation', 'Alojamiento'],
};
var __checkHead = (code, lang) => { const h = __CHK[code]; return h ? h[__RDL(lang) === 'es' ? 1 : 0] : (__RDL(lang) === 'es' ? 'Aviso' : 'Note'); };

// ---------- new strings for the new screens
var __RDS = {
  en: {
    tagline: 'Travel made easy, honestly', skip: 'Skip to content', myTrips: 'My trips', create: 'Create my trip', cont: 'Carry on where you left off', example: 'See an example trip',
    over: 'Trip planner',
    howT: 'How it works', howS: 'Three steps. You see and can change everything before we plan.',
    trustT: 'Why you can trust it', trustS: 'A plan is only useful if you know which parts are checked.',
    t1: 'Every fact has a label', t1s: 'Verified, Estimated or Pending, next to every price and time, so a guess never looks like a fact.',
    t2: 'AI ideas are marked as ideas', t2s: 'When Claude suggests prices or times, they stay Estimated or Pending. We never label them Verified.',
    t3: 'Your trips stay on this device', t3s: 'No account and no email. Trips are saved in this browser; export a trip file to move one.',
    t4: '27 checks before you see it', t4s: 'Dates, nights, hotels for every night, clashing times, room rules for children, closures on public holidays.',
    exT: 'An example trip', exS: 'A family trip to Japan over the New Year, with six travellers arriving on different days.',
    exOpen: 'Open the example', days: 'days', nights: 'nights', trav: 'travellers', cities: 'Cities',
    faqT: 'Questions',
    q1: 'What does it cost?', a1: 'Nothing. This is a prototype: there are no fees, and links open the booking sites directly. We earn nothing from them.',
    q2: 'Do I need an account?', a2: 'No. Your answers and trips are saved in this browser. To use a trip on another device, export a trip file and open it there.',
    q3: 'Which languages?', a3: 'English and Spanish are written by people. Other languages are translated by AI the first time you pick them, which needs Claude to be available, and some new screens stay in English.',
    q4: 'What is actually checked?', a4: 'For Japan we have researched train fares, hotels and opening times, each with the date we checked. For other countries we build the structure (days, cities, nights, rooms) and mark prices and times Pending until you check them.',
    q5: 'Does it book anything?', a5: 'No. We never book or pay for anything. You book on the airline, rail and hotel sites yourself.',
    footAbout: 'About', footFacts: 'How we check facts', footPrivacy: 'Privacy', footTerms: 'Terms', footContact: 'Contact', footDS: 'Design system', footPy: 'Python status',
    footNote: 'Trips are saved on this device only.', footCopy: '© 2026 FRAVEL. A prototype.',
    back: 'Back', home: 'Home',
    nfT: 'We can’t find that page', nfS: 'The link may be old, or the trip may have been deleted from this device.', nfHome: 'Go to the home page',
    calShow: 'Show calendar', calHide: 'Hide calendar', cancel: 'Cancel',
    editAns: 'Edit my answers', stepOf: (n, t) => `Step ${n} of 6 · ${t}`, steps: 'Steps',
    goodToKnow: 'Good to know', decided: 'Things we decided, and you can change',
  },
  es: {
    tagline: 'Viajar fácil, con honestidad', skip: 'Saltar al contenido', myTrips: 'Mis viajes', create: 'Crear mi viaje', cont: 'Seguir donde lo dejaste', example: 'Ver un viaje de ejemplo',
    over: 'Planificador de viajes',
    howT: 'Cómo funciona', howS: 'Tres pasos. Ves y puedes cambiar todo antes de que planifiquemos.',
    trustT: 'Por qué puedes fiarte', trustS: 'Un plan solo sirve si sabes qué partes están comprobadas.',
    t1: 'Cada dato lleva su etiqueta', t1s: 'Verificado, Estimado o Pendiente junto a cada precio y horario, para que una suposición nunca parezca un hecho.',
    t2: 'Las ideas de la IA se marcan como ideas', t2s: 'Cuando Claude sugiere precios u horarios, se quedan como Estimado o Pendiente. Nunca los marcamos como Verificado.',
    t3: 'Tus viajes se quedan en este dispositivo', t3s: 'Sin cuenta ni email. Los viajes se guardan en este navegador; exporta un archivo para llevarlos a otro.',
    t4: '27 comprobaciones antes de enseñártelo', t4s: 'Fechas, noches, hotel para cada noche, horarios que se pisan, normas de habitación con menores y cierres en festivos.',
    exT: 'Un viaje de ejemplo', exS: 'Un viaje en familia a Japón por Año Nuevo, con seis viajeros que llegan en días distintos.',
    exOpen: 'Abrir el ejemplo', days: 'días', nights: 'noches', trav: 'viajeros', cities: 'Ciudades',
    faqT: 'Preguntas',
    q1: '¿Cuánto cuesta?', a1: 'Nada. Es un prototipo: no hay comisiones y los enlaces abren directamente las webs de reserva. No ganamos nada con ellos.',
    q2: '¿Necesito una cuenta?', a2: 'No. Tus respuestas y viajes se guardan en este navegador. Para usar un viaje en otro dispositivo, exporta el archivo del viaje y ábrelo allí.',
    q3: '¿En qué idiomas?', a3: 'El inglés y el español los escriben personas. Los demás idiomas los traduce la IA la primera vez que los eliges (hace falta que Claude esté disponible), y algunas pantallas nuevas siguen en inglés.',
    q4: '¿Qué está comprobado de verdad?', a4: 'De Japón hemos investigado tarifas de tren, hoteles y horarios, cada uno con la fecha de la consulta. En otros países creamos la estructura (días, ciudades, noches, habitaciones) y marcamos precios y horarios como Pendiente hasta que los compruebes.',
    q5: '¿Reserva algo?', a5: 'No. Nunca reservamos ni pagamos nada. Tú reservas en las webs de la aerolínea, el tren y el hotel.',
    footAbout: 'Quiénes somos', footFacts: 'Cómo comprobamos los datos', footPrivacy: 'Privacidad', footTerms: 'Condiciones', footContact: 'Contacto', footDS: 'Sistema de diseño', footPy: 'Estado de Python',
    footNote: 'Los viajes se guardan solo en este dispositivo.', footCopy: '© 2026 FRAVEL. Un prototipo.',
    back: 'Volver', home: 'Inicio',
    nfT: 'No encontramos esa página', nfS: 'Puede que el enlace sea antiguo o que el viaje se haya borrado de este dispositivo.', nfHome: 'Ir al inicio',
    calShow: 'Ver calendario', calHide: 'Ocultar calendario', cancel: 'Cancelar',
    editAns: 'Editar mis respuestas', stepOf: (n, t) => `Paso ${n} de 6 · ${t}`, steps: 'Pasos',
    goodToKnow: 'Conviene saber', decided: 'Lo que decidimos y puedes cambiar',
  },
};
var __rd = (lang, k) => { const t = __RDS[__RDL(lang)]; return t[k] !== undefined ? t[k] : __RDS.en[k]; };

// ---------- router: real URLs for steps, trip sections and pages (§5 Stepper, §8.1)
var __STEPS = ['destination', 'dates', 'travellers', 'style', 'stay', 'profile'];
var __SECS = { inicio: 'home', dias: 'days', ruta: 'map', hoteles: 'hotels', transporte: 'transport', presupuesto: 'budget', comida: 'food', reservas: 'bookings', info: 'info' };
var __SECR = Object.fromEntries(Object.entries(__SECS).map(([a, b]) => [b, a]));
var __PAGES = ['about', 'facts', 'privacy', 'terms', 'contact', 'design'];
var __PAGES_ALL = [...__PAGES, 'notfound'];
var __parseHash = h => {
  h = String(h || '').replace(/^#\/?/, '');
  let p; try { p = h.split('/').filter(Boolean).map(decodeURIComponent); } catch (_) { p = ['?']; }
  if (!p.length) return { screen: 'welcome' };
  if (p[0] === 'plan') { if (p[1] === 'creating') return { screen: 'gen' }; const i = __STEPS.indexOf(p[1] || 'destination'); return i < 0 ? { screen: 'notfound' } : { screen: 'quiz', step: i }; }
  if (p[0] === 'trips' && p.length === 1) return { screen: 'trips' };
  if (p[0] === 'trip' && p[1]) { const s = p[2] || 'home'; return __SECR[s] && p.length <= 3 ? { screen: 'trip', id: p[1], sec: __SECR[s] } : { screen: 'notfound' }; }
  if (p.length === 1 && __PAGES.includes(p[0])) return { screen: p[0] };
  if (p.length === 1 && __SECS[p[0]]) return { screen: 'trip', sec: p[0], legacy: 1 };
  return { screen: 'notfound' };
};
var __secOf = (h, strict) => { const r = __parseHash(h); return r.screen === 'trip' ? r.sec : strict ? null : 'inicio'; };
var __secHash = (id, sec) => '#/trip/' + encodeURIComponent(id) + '/' + (__SECS[sec] || 'home');
var __hashFor = e => {
  const s = e.screen;
  if (s === 'quiz') return '#/plan/' + __STEPS[Math.min(5, Math.max(0, (e.draft && e.draft.step) || 0))];
  if (s === 'gen') return '#/plan/creating';
  if (s === 'trips') return '#/trips';
  if (s === 'trip') { if (!e.active) return '#/trips'; const cur = __parseHash(location.hash); return __secHash(e.active, cur.screen === 'trip' && cur.id === e.active ? cur.sec : 'inicio'); }
  if (s === 'notfound') return location.hash || '#/404';
  if (__PAGES.includes(s)) return '#/' + s;
  return '#/';
};
var __routeTo = (r, a) => {
  const st = __rt.st || {};
  switch (r.screen) {
    case 'welcome': if (st.screen !== 'welcome') a({ type: 'screen', screen: 'welcome' }); break;
    case 'quiz': if ((st.draft && st.draft.step) !== r.step) a({ type: 'draft', fn: d => (d.step = r.step, d) }); if (st.screen !== 'quiz') a({ type: 'screen', screen: 'quiz' }); break;
    case 'gen': if (st.screen !== 'gen') { a({ type: 'draft', fn: d => (d.step = 5, d) }); a({ type: 'screen', screen: 'quiz' }); } break;
    case 'trips': if (st.screen !== 'trips') a({ type: 'screen', screen: 'trips' }); break;
    case 'trip':
      if (r.legacy) { if (st.screen !== 'trip') a({ type: 'screen', screen: 'trips' }); break; }
      if (st.active !== r.id || st.screen !== 'trip') { let t = null; try { t = __rt.get && __rt.get(r.id); } catch (_) {} if (t || r.id === 'family') a({ type: 'open', id: r.id }); else a({ type: 'screen', screen: 'notfound' }); }
      break;
    default: if (st.screen !== r.screen) a({ type: 'screen', screen: r.screen });
  }
};
function __useRoute(e, a, getTrip) {
  __rt.st = e; __rt.get = getTrip;
  if (!__rt.copied) { __rt.copied = true; try { __applyCopy(); } catch (_) {} }
  const R = ht.default;
  R.useEffect(() => {
    // first load: an empty address shows the home page (with "Carry on"), never a half-finished step
    if (!location.hash || location.hash === '#' || location.hash === '#/') { if (e.screen !== 'welcome') a({ type: 'screen', screen: 'welcome' }); }
    else __routeTo(__parseHash(location.hash), a);
    __rt.init = true;
    const on = () => __routeTo(__parseHash(location.hash), a);
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  const want = __hashFor(e), first = R.useRef(true);
  R.useEffect(() => {
    // the first render still shows the stored screen: let the address decide first, then keep them in step
    if (first.current) { first.current = false; return; }
    if (!__rt.init) return;
    const cur = location.hash || '#/';
    if (cur === want) return;
    try { if (!location.hash && want === '#/') return; location.hash = want; } catch (_) {}
  }, [want]);
  R.useEffect(() => { try { document.title = __titleFor(e); } catch (_) {} }, [e.screen, e.lang, e.draft && e.draft.step, e.active]);
}
var __titleFor = e => {
  const L = e.lang, b = 'FRAVEL';
  if (e.screen === 'quiz') { const st = (Ta[L] && Ta[L].steps) || Ta.en.steps; return (st[(e.draft && e.draft.step) || 0] || '') + ' · ' + b; }
  if (e.screen === 'trips') return __rd(L, 'myTrips') + ' · ' + b;
  if (__PAGES.includes(e.screen)) return __pageTitle(e.screen, L) + ' · ' + b;
  if (e.screen === 'notfound') return __rd(L, 'nfT') + ' · ' + b;
  return b + ' · ' + __rd(L, 'tagline');
};

// ---------- example trip: in Spanish the hand-written demo; in every other language the same answers planned by the engine,
// so the example is in one language (I4). Memoised per language.
var __demoMemo = {};
var __demoTrip = lang => {
  const L = lang || 'en';
  if (!__demoMemo[L]) {
    const a = _f(); const R = wv(a, L);
    const v = ep(R, a, L, 'local', () => {});
    v.id = 'family'; v.demo = !0; v.gen = 'demo';
    __demoMemo[L] = JSON.stringify(v);
  }
  return JSON.parse(__demoMemo[L]);
};

// ---------- brand
var __Logo = ({ size = 28 }) => __e('svg', { width: size, height: size, viewBox: '0 0 32 32', 'aria-hidden': 'true', focusable: 'false', className: 'rdLogo' },
  __e('rect', { width: 32, height: 32, rx: 8, style: { fill: 'light-dark(#16181D,#2A2C33)' } }),
  __e('path', { d: 'M9 21a7 7 0 0 1 14 0z', style: { fill: 'var(--red)' } }),
  __e('rect', { x: 6, y: 21, width: 20, height: 2.2, rx: 1.1, fill: '#FAF7F2' }));
var __Brand = ({ lang }) => __e('a', { className: 'brand', href: '#/', 'aria-label': 'FRAVEL, ' + __rd(lang, 'home') },
  __e(__Logo, { size: 30 }), 'FRAVEL', __e('span', { className: 'tagline', 'aria-hidden': 'true' }, '· ' + __rd(lang, 'tagline')));
function __Head({ st, dispatch }) {
  const L = st.lang;
  return __e('header', { className: 'rdHead' },
    __e('div', { className: 'in' },
      __e(__Brand, { lang: L }),
      __e('nav', { 'aria-label': L === 'es' ? 'Principal' : 'Main' },
        __e('a', { className: 'btn sm', href: '#/trips' }, __rd(L, 'myTrips')),
        __e(ao, { st, dispatch, compact: !0 }),
        __e(Ir, { st, dispatch }))));
}

// ---------- hero illustration: one SVG, token colours, real light and dark versions (§3.4)
var __HERO_INNER = '<defs><linearGradient id="rdSky{ID}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--hSky1)"/><stop offset="1" style="stop-color:var(--hSky2)"/></linearGradient>'
  + '<radialGradient id="rdGlow{ID}"><stop offset="0" style="stop-color:var(--hSunGlow)"/><stop offset="1" style="stop-color:var(--hSunGlow);stop-opacity:0"/></radialGradient></defs>'
  + '<rect width="800" height="500" fill="url(#rdSky{ID})"/>'
  + '<g style="fill:var(--hStar)"><circle cx="120" cy="70" r="1.6"/><circle cx="230" cy="40" r="1.2"/><circle cx="330" cy="95" r="1.4"/><circle cx="420" cy="35" r="1.1"/><circle cx="480" cy="120" r="1.3"/><circle cx="760" cy="60" r="1.5"/><circle cx="700" cy="130" r="1"/><circle cx="60" cy="150" r="1.2"/><circle cx="270" cy="160" r="1"/></g>'
  + '<circle cx="610" cy="175" r="150" fill="url(#rdGlow{ID})"/>'
  + '<circle cx="610" cy="175" r="74" style="fill:var(--hSun)"/>'
  + '<path d="M190 420 L455 165 Q470 152 485 165 L760 420 Z" style="fill:var(--hMtn)"/>'
  + '<path d="M410 208 L455 165 Q470 152 485 165 L532 210 L515 222 L498 206 L480 226 L462 204 L442 224 Z" style="fill:var(--hSnow)"/>'
  + '<path d="M0 372 Q150 330 300 360 T600 350 T800 340 V500 H0 Z" style="fill:var(--hFar)"/>'
  + '<path d="M0 420 Q200 385 420 410 T800 395 V500 H0 Z" style="fill:var(--hNear)"/>'
  + '<g style="fill:var(--hTorii)"><path d="M626 270 Q690 258 754 270 L756 282 Q690 272 624 282 Z"/><rect x="636" y="284" width="108" height="9" rx="2"/><rect x="646" y="276" width="11" height="140" rx="2"/><rect x="723" y="276" width="11" height="140" rx="2"/><rect x="684" y="283" width="10" height="12"/></g>'
  + '<path d="M0 452 Q260 430 520 444 T800 436 V500 H0 Z" style="fill:var(--hGround)"/>'
  + '<path d="M40 470 H760" style="stroke:var(--hLine);stroke-opacity:.18;stroke-width:2;stroke-linecap:round"/>';
var __heroN = 0;
var __heroInner = () => __HERO_INNER.split('{ID}').join(String(++__heroN));
var __heroSvg = () => '<svg viewBox="0 0 800 500" preserveAspectRatio="xMaxYMax slice" aria-hidden="true" focusable="false">' + __heroInner() + '</svg>';
function __jpScene(P) { return __e('svg', { className: 'cscene rdJp', viewBox: '0 0 800 500', preserveAspectRatio: (P && P.right ? 'xMaxYMax' : (P && P.pos) || 'xMidYMax') + ' slice', 'aria-hidden': 'true', focusable: 'false', dangerouslySetInnerHTML: { __html: __heroInner() } }); }
var __HeroArt = () => __e('div', { className: 'rdArt', dangerouslySetInnerHTML: { __html: __heroSvg() } });

var __Icon = (n, cls) => __e('span', { className: 'rdIcon ' + (cls || ''), 'aria-hidden': 'true' }, __e(ve, { n }));

// ---------- landing (§7.1): header -> hero -> 3 steps -> why you can trust it -> example -> FAQ -> footer
function __Landing({ st, dispatch }) {
  const L = st.lang, t = k => __rd(L, k), T = Ta[L] || Ta.en, r = st.draft;
  const resume = (r.step > 0 || !!r.cc) && (r.fl || r.country || r.trav.some(i => i.age));
  let ex = null; try { ex = __demoTrip(L === 'es' ? null : L); } catch (_) {}
  if (L === 'es') { try { ex = ry(); } catch (_) { ex = null; } }
  const exDays = ex && ex.days ? ex.days.length : 17, exNights = Math.max(0, exDays - 1);
  const exCities = ex && Array.isArray(ex.cityCards) ? ex.cityCards.map(c => Array.isArray(c) ? c[0] : (c.name || c.n || c.city)).filter(Boolean) : String((ex && ex.sub) || '').split(' · ');
  const exTrav = ex && Array.isArray(ex.travelers) ? ex.travelers.length : 6;
  return __e('div', { className: 'rdLanding' },
    __e('a', { className: 'rdSkip', href: '#main', onClick: ev => { ev.preventDefault(); const m = document.getElementById('main'); m && (m.setAttribute('tabindex', '-1'), m.focus()); } }, t('skip')),
    __e(__Head, { st, dispatch }),
    __e('main', { id: 'main' },
      __e('div', { className: 'rdWrap' },
        __e('section', { className: 'rdHero', 'aria-labelledby': 'rdH1' },
          __e('div', null,
            __e('p', { className: 'rdOver' }, 'FRAVEL · ' + t('over')),
            __e('h1', { id: 'rdH1' }, T.wT),
            __e('p', { className: 'lead' }, T.wS),
            __e('div', { className: 'ctas' },
              __e('button', { className: 'btn pri xl', onClick: () => dispatch({ type: 'newDraft' }) }, __e(ve, { n: 'spark' }), t('create')),
              resume ? __e('button', { className: 'btn xl', onClick: () => dispatch({ type: 'screen', screen: 'quiz' }) }, t('cont')) : null),
            __e('p', { style: { margin: '10px 0 0' } }, __e('a', { className: 'rdLink', href: '#/trip/family/home' }, t('example'), ' →'))),
          __e(__HeroArt)),
        __e('section', { className: 'rdSec', 'aria-labelledby': 'rdHow' },
          __e('h2', { id: 'rdHow' }, t('howT')), __e('p', { className: 'sub' }, t('howS')),
          __e('ol', { className: 'rdGrid', style: { listStyle: 'none', padding: 0, margin: 0 } },
            [[T.w1, T.w1s, 'edit'], [T.w2, T.w2s, 'check'], [T.w3, T.w3s, 'dias']].map(([h, s, ic], n) =>
              __e('li', { key: n, className: 'rdCard' }, __e('div', { className: 'row', style: { justifyContent: 'space-between' } }, __Icon(ic), __e('span', { className: 'rdNum' }, String(n + 1).padStart(2, '0'))), __e('h3', null, h), __e('p', null, s))))),
        __e('section', { className: 'rdSec', 'aria-labelledby': 'rdTrust' },
          __e('h2', { id: 'rdTrust' }, t('trustT')), __e('p', { className: 'sub' }, t('trustS')),
          __e('div', { className: 'rdGrid rdGrid4' },
            [['t1', 'check', 'ok'], ['t2', 'spark', 'info'], ['t3', 'users', ''], ['t4', 'dias', 'warn']].map(([k, ic, cls]) =>
              __e('div', { key: k, className: 'rdCard' }, __Icon(ic, cls), __e('h3', null, t(k)), __e('p', null, k === 't3' ? __rdc(L, 't3s') : t(k + 's'))))),
          __e('p', { className: 'xs mut', style: { marginTop: 12 } }, __e('a', { className: 'rdLink', href: '#/facts' }, t('footFacts'), ' →'))),
        __e('section', { className: 'rdSec', 'aria-labelledby': 'rdEx' },
          __e('h2', { id: 'rdEx' }, t('exT')), __e('p', { className: 'sub' }, t('exS')),
          __e('div', { className: 'rdPrev' },
            __e('div', { className: 'rdCard' },
              __e('p', { className: 'rdOver', style: { margin: 0 } }, ex ? ex.dateLabel : ''),
              __e('h3', null, ex ? ex.title : ''),
              __e('div', { className: 'rdStats' },
                __e('div', { className: 'rdStat' }, __e('b', null, exDays), __e('span', null, t('days'))),
                __e('div', { className: 'rdStat' }, __e('b', null, exNights), __e('span', null, t('nights'))),
                __e('div', { className: 'rdStat' }, __e('b', null, exTrav), __e('span', null, t('trav')))),
              __e('p', { className: 'xs mut', style: { margin: '0 0 6px' } }, t('cities')),
              __e('div', { className: 'rdChips' }, [...new Set(exCities)].slice(0, 8).map(c => __e('span', { key: c }, c))),
              __e('p', { className: 'xs', style: { margin: '14px 0 0' } },
                __e('span', { className: 'chip V' }, T.V || 'Verified'), ' ', __e('span', { className: 'chip O' }, T.O || 'Estimated'), ' ', __e('span', { className: 'chip P' }, T.P || 'Pending')),
              __e('p', { style: { margin: '14px 0 0' } }, __e('a', { className: 'btn', href: '#/trip/family/home' }, t('exOpen'), ' →'))),
            __e('div', { className: 'rdCard rdFaq', 'aria-labelledby': 'rdFaq', role: 'region' },
              __e('h3', { id: 'rdFaq', style: { marginTop: 0 } }, t('faqT')),
              ['1', '2', '3', '4', '5'].map(n => __e('details', { key: n }, __e('summary', null, t('q' + n)), __e('p', null, n === '2' ? __rdc(L, 'a2') : t('a' + n))))))),
        __e('section', { className: 'rdSec', 'aria-labelledby': 'rdHonest' },
          __e('div', { className: 'rdCard' }, __e('h2', { id: 'rdHonest', style: { marginTop: 0 } }, T.honestT),
            __e('ul', { style: { margin: '8px 0 0', paddingLeft: 18, color: 'var(--mut)' } }, (T.honest || []).map((x, i) => __e('li', { key: i }, x))))))));
}

// ---------- footer (§5)
function __Footer({ st, dispatch }) {
  const L = st.lang, t = k => __rd(L, k);
  const links = [['about', 'footAbout'], ['facts', 'footFacts'], ['privacy', 'footPrivacy'], ['terms', 'footTerms'], ['contact', 'footContact'], ['design', 'footDS']];
  return __e('footer', { className: 'rdFoot' },
    __e('div', { className: 'in' },
      __e('div', null,
        __e('div', { className: 'rdHead', style: { position: 'static', background: 'none', border: 0, backdropFilter: 'none' } }, __e(__Brand, { lang: L })),
        __e('nav', { 'aria-label': L === 'es' ? 'Pie de página' : 'Footer' },
          __e('ul', null, links.map(([p, k]) => __e('li', { key: p }, __e('a', { href: '#/' + p }, t(k)))),
            __e('li', null, __e('button', { type: 'button', className: 'lnk', onClick: () => { try { __pyEl && __pyEl.click(); } catch (_) {} } }, t('footPy')))))),
      __e('div', { style: { display: 'grid', gap: 10 } },
        __e('div', { className: 'sel' }, __e(ao, { st, dispatch, compact: !0 }), __e(Ir, { st, dispatch })),
        __e('p', { className: 'meta' }, __rdc(L, 'footNote')),
        __e('p', { className: 'meta' }, t('footCopy')))));
}
var __withFooter = (u, e, a) => (e.screen === 'welcome' || e.screen === 'trips' || __PAGES_ALL.includes(e.screen) || (e.screen === 'trip' && !e.active))
  ? __e(ht.default.Fragment, null, u, __e(__Footer, { st: e, dispatch: a })) : u;

// ---------- trust pages (§7.8), design system page (§2 deliverable), 404
var __pageTitle = (p, L) => ({ about: __rd(L, 'footAbout'), facts: __rd(L, 'footFacts'), privacy: __rd(L, 'footPrivacy'), terms: __rd(L, 'footTerms'), contact: __rd(L, 'footContact'), design: __rd(L, 'footDS'), notfound: __rd(L, 'nfT') })[p] || 'FRAVEL';
var __P = (...c) => __e('p', null, ...c);
var __H2 = s => __e('h2', null, s);
var __Banner = (kind, icon, ...c) => __e('div', { className: 'rdBanner ' + kind, role: kind === 'danger' ? 'alert' : undefined }, __e('b', { className: 'ic', 'aria-hidden': 'true' }, icon), __e('div', null, ...c));

function __DeleteAll({ L }) {
  const [ask, setAsk] = ht.default.useState(false), keep = ht.default.useRef(null);
  ht.default.useEffect(() => { ask && keep.current && keep.current.focus(); }, [ask]);
  const n = (() => { try { return Object.keys(localStorage).filter(k => k.startsWith('atp:')).length; } catch (_) { return 0; } })();
  const go = () => { try { Object.keys(localStorage).filter(k => k.startsWith('atp:')).forEach(k => localStorage.removeItem(k)); } catch (_) {} location.hash = '#/'; location.reload(); };
  if (!ask) return __e('button', { type: 'button', className: 'btn', onClick: () => setAsk(true), disabled: !n }, L === 'es' ? 'Borrar todo de este dispositivo' : 'Delete everything from this device');
  return __Banner('danger', '!', __e('p', null, L === 'es' ? `Se borrarán tus respuestas, tus viajes y tus ajustes de este navegador (${n} elementos). No se puede deshacer.` : `This deletes your answers, trips and settings from this browser (${n} items). It can’t be undone.`),
    __e('div', { className: 'rdConfirm' },
      __e('button', { type: 'button', className: 'btn', ref: keep, onClick: () => setAsk(false) }, L === 'es' ? 'Conservarlo' : 'Keep it'),
      __e('button', { type: 'button', className: 'btn danger', onClick: go }, L === 'es' ? 'Borrar todo' : 'Delete everything')));
}

var __ratio = (a, b) => { const lum = h => { const c = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4)); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; }; const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
var __TOK = [
  ['--bg', '#FAF7F2', '#111214', 'Page'], ['--card', '#FFFFFF', '#1A1B1F', 'Cards'], ['--soft', '#F3EEE6', '#23252A', 'Inputs, panels'], ['--line', '#E6E0D6', '#2E3036', 'Borders'],
  ['--ink', '#16181D', '#F2EFE9', 'Text'], ['--mut', '#5C5F66', '#A9ACB3', 'Secondary text'], ['--red', '#C0391B', '#F08A6C', 'Brand: main action only'],
  ['--grn', '#24643F', '#86D0A2', 'Verified'], ['--blue', '#2346A0', '#9DB6F5', 'Estimated, links'], ['--och', '#7A4E00', '#EDC062', 'Pending'], ['--danger', '#A1173A', '#F590A8', 'Errors only'],
];
function __DSPanel({ L, mode }) {
  const es = L === 'es', dark = mode === 'dark';
  return __e('section', { style: { colorScheme: mode }, 'aria-label': dark ? (es ? 'Tema oscuro' : 'Dark theme') : (es ? 'Tema claro' : 'Light theme') },
    __e('h2', { style: { marginTop: 0 } }, dark ? (es ? 'Oscuro' : 'Dark') : (es ? 'Claro' : 'Light')),
    __e('h3', null, es ? 'Colores' : 'Colour'),
    __e('div', { className: 'rdSw' }, __TOK.map(([k, l, d, use]) => { const hex = dark ? d : l, bg = dark ? '#111214' : '#FAF7F2', bgc = dark ? '#1A1B1F' : '#FFFFFF';
      const r = ['--bg', '--card', '--soft', '--line'].includes(k) ? null : Math.min(__ratio(hex, bg), __ratio(hex, bgc));
      return __e('div', { key: k }, __e('i', { style: { background: 'var(' + k + ')' } }), __e('span', null, __e('b', null, k), __e('br'), hex, r ? ' · ' + r.toFixed(2) + ':1' : '', __e('br'), use)); })),
    __e('h3', null, es ? 'Botones' : 'Buttons'),
    __e('div', { className: 'rdRow' }, __e('button', { className: 'btn pri' }, es ? 'Crear mi viaje' : 'Create my trip'), __e('button', { className: 'btn' }, es ? 'Guardar' : 'Save'), __e('a', { className: 'rdLink', href: '#/design' }, es ? 'Ver el día 1' : 'See day 1')),
    __e('div', { className: 'rdRow' }, __e('button', { className: 'btn pri', disabled: true }, es ? 'Desactivado' : 'Disabled'), __e('button', { className: 'btn' }, __e('span', { className: 'spin' }), es ? 'Cargando' : 'Loading'), __e('button', { className: 'btn danger' }, es ? 'Borrar viaje' : 'Delete trip')),
    __e('p', { className: 'xs mut' }, (() => { const fg = dark ? '#1A0D08' : '#FFFFFF', bg = dark ? '#F08A6C' : '#C0391B'; return (es ? 'Texto del botón principal: ' : 'Main button text: ') + __ratio(fg, bg).toFixed(2) + ':1'; })()),
    __e('h3', null, es ? 'Etiquetas de confianza' : 'Trust labels'),
    __e('div', { className: 'rdRow' }, __e('span', { className: 'chip V' }, es ? 'Verificado' : 'Verified'), __e('span', { className: 'chip O' }, es ? 'Estimado' : 'Estimated'), __e('span', { className: 'chip P' }, es ? 'Pendiente' : 'Pending'), __e('span', { className: 'chip W' }, es ? 'Compruébalo tú' : 'Check it yourself')),
    __e('h3', null, es ? 'Avisos' : 'Banners'),
    __Banner('info', 'i', __P(es ? 'Los precios son estimaciones hasta que reserves.' : 'Prices are estimates until you book.')),
    __Banner('ok', '✓', __P(es ? 'Todo listo: no falta nada.' : 'All clear: nothing missing.')),
    __Banner('warn', '⏳', __P(es ? 'Pendiente: confirma el horario de Año Nuevo.' : 'Pending: confirm the New Year opening hours.')),
    __Banner('danger', '!', __P(es ? 'Elige un país para continuar.' : 'Choose a country to continue.')),
    __e('h3', null, es ? 'Campos' : 'Fields'),
    __e('label', { className: 'rdField' }, es ? 'Ciudad de salida' : 'Departure city', __e('input', { type: 'text', placeholder: 'Madrid' }), __e('small', null, es ? 'La ciudad desde la que vuelas.' : 'The city you fly from.')),
    __e('label', { className: 'rdField' }, es ? 'Días' : 'Days', __e('input', { type: 'text', defaultValue: '2', 'aria-invalid': 'true' }), __e('small', null, '3–60'), __e('span', { className: 'err' }, es ? 'Elige entre 3 y 60 días. (Solo se ve después de tocar Siguiente.)' : 'Choose 3 to 60 days. (Shown only after Next is tapped.)')),
    __e('h3', null, es ? 'Avisos breves y estado vacío' : 'Toast and empty state'),
    __e('div', { className: 'rdToast', role: 'status' }, es ? 'Enlace copiado' : 'Link copied', __e('button', { type: 'button' }, es ? 'Deshacer' : 'Undo')),
    __e('div', { className: 'rdEmpty' }, __e('div', { style: { width: 160, height: 90, margin: '0 auto', borderRadius: 14, overflow: 'hidden' }, className: 'rdArt', dangerouslySetInnerHTML: { __html: __heroSvg() } }), __P(es ? 'Aún no hay viajes.' : 'No trips yet.'), __e('a', { className: 'btn pri', href: '#/' }, es ? 'Crear mi primer viaje' : 'Create your first trip')));
}

function __Page({ st, dispatch, page }) {
  const L = st.lang, es = L === 'es', t = k => __rd(L, k);
  let body;
  if (page === 'notfound') body = [__e('h1', { key: 'h' }, t('nfT')), __e('p', { key: 'p', className: 'lead' }, t('nfS')), __e('p', { key: 'a' }, __e('a', { className: 'btn pri', href: '#/' }, t('nfHome')), ' ', __e('a', { className: 'btn', href: '#/trips' }, t('myTrips')))];
  else if (page === 'about') body = es ? [
    __e('h1', { key: 1 }, 'Quiénes somos'), __e('p', { key: 2, className: 'lead' }, 'FRAVEL es un planificador de viajes: respondes unas preguntas sobre cómo te gusta viajar y te devuelve un plan día a día que puedes revisar y cambiar.'),
    __H2('Qué es hoy'), __P('Es un prototipo. Funciona en el navegador, sin cuenta, y guarda tus viajes solo en este dispositivo. Para Japón usamos datos que hemos investigado nosotros; para otros países creamos la estructura del viaje y marcamos lo que falta como Pendiente.'),
    __H2('Lo que nos importa'), __e('ul', null, __e('li', null, 'Tranquilo: el plan está resuelto y puedes respirar.'), __e('li', null, 'Honesto: decimos qué hemos comprobado y qué no.'), __e('li', null, 'Preciso: horas, precios y distancias con los que puedes actuar.')),
    __H2('Lo que no hacemos'), __P('No reservamos ni cobramos nada, no buscamos precios en directo y no tenemos agencia. Los enlaces abren las webs de reserva y tú decides.'),
  ] : [
    __e('h1', { key: 1 }, 'About FRAVEL'), __e('p', { key: 2, className: 'lead' }, 'FRAVEL is a trip planner. You answer a few questions about how you like to travel, and it gives you a day-by-day plan you can check and change.'),
    __H2('What it is today'), __P('It’s a prototype. It runs in your browser, with no account, and keeps your trips on this device only. For Japan we use facts we’ve researched ourselves; for other countries we build the trip’s structure and mark what’s missing as Pending.'),
    __H2('What we care about'), __e('ul', null, __e('li', null, 'Calm: the plan is handled, so you can breathe.'), __e('li', null, 'Honest: we tell you what we checked and what we didn’t.'), __e('li', null, 'Precise: times, prices and distances you can act on.')),
    __H2('What we don’t do'), __P('We don’t book or charge for anything, we don’t search live prices, and we’re not a travel agency. Links open the booking sites and you decide.'),
  ];
  else if (page === 'facts') body = es ? [
    __e('h1', { key: 1 }, 'Cómo comprobamos los datos'), __e('p', { key: 2, className: 'lead' }, 'Cada precio y horario del viaje lleva una etiqueta. Así nunca confundes una suposición con un hecho.'),
    __e('table', null, __e('thead', null, __e('tr', null, __e('th', null, 'Etiqueta'), __e('th', null, 'Qué significa'), __e('th', null, 'Qué hacer'))), __e('tbody', null,
      __e('tr', null, __e('td', null, __e('span', { className: 'chip V' }, 'Verificado')), __e('td', null, 'Lo hemos comprobado en una fuente que nombramos, en la fecha que indicamos.'), __e('td', null, 'Úsalo para planificar; confirma el precio al reservar.')),
      __e('tr', null, __e('td', null, __e('span', { className: 'chip O' }, 'Estimado')), __e('td', null, 'Una cifra razonable de nuestra investigación o de la IA. No es un presupuesto.'), __e('td', null, 'Compruébalo antes de pagar.')),
      __e('tr', null, __e('td', null, __e('span', { className: 'chip P' }, 'Pendiente')), __e('td', null, 'Aún no lo sabemos.'), __e('td', null, 'Compruébalo tú o vuelve a crear el viaje.')))),
    __H2('De dónde salen los datos'), __P('De Japón hemos consultado webs de operadores (JR, Odakyu, Keisei y otros), buscadores de tarifas como ekitan y búsquedas en Booking con fechas concretas. Cada dato verificado guarda su fuente y la fecha de la consulta, que verás en el viaje. Los precios cambian: confírmalos siempre en la web donde reserves.'),
    __H2('Lo que hace la IA'), __P('Si Claude está disponible, escribe el viaje a partir de tus respuestas. Lo que proponga sale como Estimado o Pendiente: una comprobación rechaza cualquier precio de la IA marcado como Verificado. En Japón comprobamos además que cada lugar propuesto está dentro del país en el mapa.'),
    __H2('27 comprobaciones automáticas'), __P('Antes de enseñarte el viaje revisamos fechas, número de noches, que haya hotel para cada noche, horarios que se pisan, normas de habitación con menores, cierres en lunes y en Año Nuevo, y texto con código. Lo que encontramos aparece en «Conviene saber».'),
  ] : [
    __e('h1', { key: 1 }, 'How we check facts'), __e('p', { key: 2, className: 'lead' }, 'Every price and time in your trip carries a label, so a guess never looks like a fact.'),
    __e('table', null, __e('thead', null, __e('tr', null, __e('th', null, 'Label'), __e('th', null, 'What it means'), __e('th', null, 'What to do'))), __e('tbody', null,
      __e('tr', null, __e('td', null, __e('span', { className: 'chip V' }, 'Verified')), __e('td', null, 'We checked it against a source we name, on the date we show.'), __e('td', null, 'Plan with it; confirm the price when you book.')),
      __e('tr', null, __e('td', null, __e('span', { className: 'chip O' }, 'Estimated')), __e('td', null, 'A reasonable figure from our research or from AI. It isn’t a quote.'), __e('td', null, 'Check it before you pay.')),
      __e('tr', null, __e('td', null, __e('span', { className: 'chip P' }, 'Pending')), __e('td', null, 'We don’t know yet.'), __e('td', null, 'Check it yourself, or create the trip again.')))),
    __H2('Where the facts come from'), __P('For Japan we used operators’ own sites (JR, Odakyu, Keisei and others), fare finders such as ekitan, and Booking searches on specific dates. Each verified fact keeps its source and the date we checked it, which you’ll see in the trip. Prices change, so always confirm them on the site where you book.'),
    __H2('What AI does'), __P('When Claude is available, it writes the trip from your answers. Whatever it suggests is marked Estimated or Pending: an automatic check rejects any AI price labelled Verified. In Japan we also check that every suggested place is inside the country on the map.'),
    __H2('27 automatic checks'), __P('Before you see the trip we check dates, the number of nights, a hotel for every night, clashing times, room rules for children, Monday and New Year closures, and text that contains code. What we find is shown under “Good to know”.'),
  ];
  else if (page === 'privacy') body = es ? [
    __e('h1', { key: 1 }, 'Privacidad'), __e('p', { key: 2, className: 'lead' }, 'Recogemos lo mínimo y lo guardamos en tu dispositivo.'),
    __H2('Qué se guarda y dónde'), __e('ul', null, __e('li', null, __cloudOnNow() ? 'Tus respuestas, tus viajes y tus ajustes (idioma, moneda), en el almacenamiento de este navegador; los viajes, también en el servidor de FRAVEL. No hay cuenta.' : 'Tus respuestas, tus viajes y tus ajustes (idioma, moneda), en el almacenamiento de este navegador. No hay cuenta ni servidor que los guarde.'), __e('li', null, 'Viajeros por apodo y franja de edad, nunca la edad exacta. No pedimos email.')),
    __H2('Qué recibe cada servicio externo'), __e('table', null, __e('tbody', null, ...__serverRows(true),
      __e('tr', null, __e('th', null, 'Claude (IA)'), __e('td', null, 'Solo si está disponible y creas un viaje con IA: tus respuestas, para escribir el viaje.')),
      __e('tr', null, __e('th', null, 'jsDelivr'), __e('td', null, 'Al abrir la página se descarga Python (Pyodide) desde esta red de contenidos, que ve tu dirección IP. No recibe tus respuestas.')),
      __e('tr', null, __e('th', null, 'OpenStreetMap'), __e('td', null, 'Si abres el mapa y hay conexión: las teselas del mapa de la zona que miras.')),
      __e('tr', null, __e('th', null, 'Google Maps, Google Flights, Booking'), __e('td', null, 'Solo cuando tocas un enlace: la búsqueda que contiene (lugar, fechas, número de personas).')))),
    __P('Las fuentes de letra se sirven desde esta misma página, no desde Google Fonts.'),
    __H2('Cómo borrarlo todo'), __P('Puedes borrar un viaje desde «Mis viajes», o todo lo de este dispositivo aquí:'), __e(__DeleteAll, { L }),
    __H2('Legal'), __P('FRAVEL está diseñado para seguir los principios del RGPD, la APPI japonesa y la DPDP india. Aún no ha pasado una revisión legal.'),
  ] : [
    __e('h1', { key: 1 }, 'Privacy'), __e('p', { key: 2, className: 'lead' }, 'We collect as little as we can, and we keep it on your device.'),
    __H2('What’s stored, and where'), __e('ul', null, __e('li', null, __cloudOnNow() ? 'Your answers, trips and settings (language, currency), in this browser’s storage; trips also on the FRAVEL server. There’s no account.' : 'Your answers, trips and settings (language, currency), in this browser’s storage. There’s no account and no server that keeps them.'), __e('li', null, 'Travellers by nickname and age band, never exact age. We don’t ask for an email.')),
    __H2('What each outside service receives'), __e('table', null, __e('tbody', null, ...__serverRows(false),
      __e('tr', null, __e('th', null, 'Claude (AI)'), __e('td', null, 'Only if it’s available and you create a trip with AI: your answers, to write the trip.')),
      __e('tr', null, __e('th', null, 'jsDelivr'), __e('td', null, 'When the page opens, Python (Pyodide) is downloaded from this content network, which sees your IP address. It doesn’t receive your answers.')),
      __e('tr', null, __e('th', null, 'OpenStreetMap'), __e('td', null, 'If you open the map while online: map tiles for the area you look at.')),
      __e('tr', null, __e('th', null, 'Google Maps, Google Flights, Booking'), __e('td', null, 'Only when you tap a link: the search inside it (place, dates, number of people).')))),
    __P('Fonts are served from this page itself, not from Google Fonts.'),
    __H2('How to delete everything'), __P('You can delete one trip from My trips, or everything on this device here:'), __e(__DeleteAll, { L }),
    __H2('Legal'), __P('FRAVEL is designed to follow GDPR, Japan’s APPI and India’s DPDP principles. It hasn’t had a legal review yet.'),
  ];
  else if (page === 'terms') body = es ? [
    __e('h1', { key: 1 }, 'Condiciones'), __e('p', { key: 2, className: 'lead' }, 'En pocas palabras, mientras FRAVEL sea un prototipo.'),
    __e('ul', null, __e('li', null, 'FRAVEL te ayuda a planificar; no es una agencia y no reserva ni vende nada.'), __e('li', null, 'Los precios, horarios y normas pueden cambiar. Compruébalos siempre antes de reservar o pagar, sobre todo lo marcado como Estimado o Pendiente.'), __e('li', null, 'Requisitos de entrada, visados y seguros son responsabilidad de cada viajero.'), __e('li', null, 'Puedes usarlo gratis. Puede fallar o cambiar sin aviso.')),
    __Banner('warn', '!', __P('Este texto aún no lo ha revisado un abogado.')),
  ] : [
    __e('h1', { key: 1 }, 'Terms'), __e('p', { key: 2, className: 'lead' }, 'In short, while FRAVEL is a prototype.'),
    __e('ul', null, __e('li', null, 'FRAVEL helps you plan. It isn’t a travel agency, and it doesn’t book or sell anything.'), __e('li', null, 'Prices, times and rules change. Always check before you book or pay, especially anything marked Estimated or Pending.'), __e('li', null, 'Entry rules, visas and insurance are each traveller’s responsibility.'), __e('li', null, 'It’s free to use. It may break or change without notice.')),
    __Banner('warn', '!', __P('A lawyer hasn’t reviewed this text yet.')),
  ];
  else if (page === 'contact') body = es ? [
    __e('h1', { key: 1 }, 'Contacto'), __e('p', { key: 2, className: 'lead' }, 'Aún no tenemos una dirección de contacto pública.'),
    __P('Mientras tanto, envía tus comentarios a la persona que te compartió este enlace. Si algo del viaje está mal, dínoslo: nos ayuda a corregir los datos.'),
  ] : [
    __e('h1', { key: 1 }, 'Contact'), __e('p', { key: 2, className: 'lead' }, 'We don’t have a public contact address yet.'),
    __P('For now, send feedback to the person who shared this link with you. If something in a trip is wrong, tell us: it helps us fix the facts.'),
  ];
  else if (page === 'design') body = [
    __e('h1', { key: 1 }, es ? 'Sistema de diseño' : 'Design system'),
    __e('p', { key: 2, className: 'lead' }, es ? 'Los colores, botones, etiquetas, avisos y campos que usa FRAVEL, en tema claro y oscuro. Cada color tiene un solo significado.' : 'The colours, buttons, labels, banners and fields FRAVEL uses, in light and dark. Every colour has one meaning.'),
    __e('div', { key: 3, className: 'rdDS' }, __e(__DSPanel, { L, mode: 'light' }), __e(__DSPanel, { L, mode: 'dark' })),
    __H2(es ? 'Tipografía' : 'Type'), __e('p', { style: { font: '900 2.5rem/1.1 var(--fHead)', margin: '0 0 8px' } }, 'Display 2.5rem'), __e('p', { style: { font: '900 1.875rem/1.2 var(--fHead)', margin: '0 0 6px' } }, 'H1 1.875rem'), __e('p', { style: { font: '700 1.25rem/1.3 var(--fHead)', margin: '0 0 6px' } }, 'H2 1.25rem'), __e('p', { style: { font: '700 1rem/1.35 var(--fHead)', margin: '0 0 6px' } }, 'H3 1rem'), __P('Body 1rem / 1.5. Noto Sans.'), __e('p', { className: 'rdOver' }, 'Overline 0.75rem'),
    __H2(es ? 'Reglas' : 'Rules'), __e('ul', null,
      __e('li', null, es ? 'Como mucho un elemento de color de marca por pantalla: la acción principal.' : 'At most one brand-coloured element per screen: the main action.'),
      __e('li', null, es ? 'Pendiente es ámbar, no rojo. El rojo frambuesa es solo para errores.' : 'Pending is amber, not red. Raspberry is for errors only.'),
      __e('li', null, es ? 'Cada estado lleva icono + palabras + color.' : 'Every status pairs an icon, words and colour.'),
      __e('li', null, es ? 'Los errores solo aparecen después de que actúes.' : 'Errors appear only after you act.'),
      __e('li', null, es ? 'Zonas táctiles de al menos 44 × 44 px.' : 'Touch targets at least 44 × 44 px.')),
  ];
  return __e('div', { className: 'rdLanding' },
    __e('a', { className: 'rdSkip', href: '#main', onClick: ev => { ev.preventDefault(); const m = document.getElementById('main'); m && (m.setAttribute('tabindex', '-1'), m.focus()); } }, t('skip')),
    __e(__Head, { st, dispatch }),
    __e('main', { id: 'main' }, __e('div', { className: 'rdWrap' }, __e('article', { className: 'rdPage', style: page === 'design' ? { maxWidth: 'none' } : null }, ...body))));
}

// ---------- itinerary: one day picker; the month view sits behind a "Calendar" button (§5 Day picker)
function __CalToggle(P) {
  const [open, setOpen] = ht.default.useState(false), L = (__rt.st && __rt.st.lang) || 'en';
  return __e(ht.default.Fragment, null,
    __e('button', { type: 'button', className: 'btn sm calTog', 'aria-expanded': open, onClick: () => setOpen(o => !o) }, __e(ve, { n: 'dias' }), open ? __rd(L, 'calHide') : __rd(L, 'calShow')),
    open ? __e(qk, P) : null);
}

// ---------- questionnaire: errors only after the user acts (§7.2)
var __focusErr = () => setTimeout(() => {
  try {
    const el = document.querySelector('.qmain [aria-invalid="true"]') || document.querySelector('#qerr .msg.error');
    if (!el) return;
    el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    if (!/^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(el.tagName)) el.setAttribute('tabindex', '-1');
    el.focus({ preventScroll: true });
  } catch (_) {}
}, 60);

// country search in any language: Japón, Japan, 日本, JP
var __ccNames = {};
var __ccMatch = (cc, shown, z) => {
  const n = x => String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  if (!__ccNames[cc]) __ccNames[cc] = [shown, Ht(cc, 'en'), Ht(cc, 'es'), Ht(cc, 'ja'), Ht(cc, 'fr'), Ht(cc, 'de'), Ht(cc, 'pt'), Ht(cc, 'it')].map(n);
  return n(cc) === z || __ccNames[cc].some(x => x.includes(z)) || n(shown).includes(z);
};
__RDS.en.allC = n => `All countries (${n})`;
__RDS.es.allC = n => `Todos los países (${n})`;
__RD_CSS += `.h3{font-size:1rem;line-height:1.35}
.allC>summary{list-style:none;display:inline-flex;align-items:center;gap:8px}
.allC>summary::-webkit-details-marker{display:none}
.allC>summary::after{content:"\\25BE";font-size:.875rem}
.allC[open]>summary::after{content:"\\25B4"}
.allC .countryList{margin-top:10px}`;
(() => { try { const el = document.getElementById('rd-base'); if (el) el.textContent = __RD_CSS; } catch (_) {} })();

__RD_CSS += `@media (min-width:900px){.rdGrid4{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (min-width:600px) and (max-width:899px){.rdGrid4{grid-template-columns:repeat(2,minmax(0,1fr))}}
.stepTxt{padding:0 16px}`;
(() => { try { const el = document.getElementById('rd-base'); if (el) el.textContent = __RD_CSS; } catch (_) {} })();
// stat tiles: big numbers shrink to fit their tile (no sideways scroll in landscape)
__RD_CSS += `.grid.g4>*{container-type:inline-size;min-width:0}
.big{font-size:clamp(1.5rem,15cqi,2.75rem);font-variant-numeric:tabular-nums}`;
(() => { try { const el = document.getElementById('rd-base'); if (el) el.textContent = __RD_CSS; } catch (_) {} })();


// ---------- when a FRAVEL server is connected (window.ATP_CONFIG), the trust and privacy text says so
var __apiOn = () => { try { return !!Na; } catch (_) { return false; } };
var __cloudOnNow = () => { try { return !!__cloudOn; } catch (_) { return false; } };
Object.assign(__RDS.en, {
  t3sCloud: 'No account and no email. Trips are saved in this browser and on the FRAVEL server, so a link opens them on another device.',
  a2Cloud: 'No. Trips are saved in this browser and on the FRAVEL server, which gives each trip a link you can open on another device or share.',
  footNoteCloud: 'Trips are saved on this device and on the FRAVEL server.',
});
Object.assign(__RDS.es, {
  t3sCloud: 'Sin cuenta ni email. Los viajes se guardan en este navegador y en el servidor de FRAVEL, para abrirlos con un enlace en otro dispositivo.',
  a2Cloud: 'No. Los viajes se guardan en este navegador y en el servidor de FRAVEL, que da a cada viaje un enlace para abrirlo en otro dispositivo o compartirlo.',
  footNoteCloud: 'Los viajes se guardan en este dispositivo y en el servidor de FRAVEL.',
});
var __rdc = (lang, k) => (__cloudOnNow() ? __rd(lang, k + 'Cloud') : __rd(lang, k));
var __serverRows = es => {
  if (!__apiOn()) return [];
  const rows = [__e('tr', { key: 'srv' }, __e('th', null, es ? 'Servidor de FRAVEL' : 'FRAVEL server'),
    __e('td', null, es ? 'Si creas un viaje con IA: tus respuestas, que el servidor envía al servicio de IA para escribir el viaje. La clave de la IA está en el servidor, nunca en la página. Si buscas en el mapa: el texto de la búsqueda.'
      : 'If you create a trip with AI: your answers, which the server sends to the AI service to write the trip. The AI key stays on the server, never in the page. If you search the map: the search text.'))];
  if (__cloudOnNow()) rows.push(__e('tr', { key: 'cloud' }, __e('th', null, es ? 'Servidor de FRAVEL (viajes)' : 'FRAVEL server (trips)'),
    __e('td', null, es ? 'Tus viajes y respuestas, para abrirlos en otro dispositivo y compartirlos con un enlace. Quien tenga el enlace puede ver y editar el viaje.'
      : 'Your trips and answers, so they open on another device and can be shared by link. Anyone with the link can see and edit the trip.')));
  return rows;
};
