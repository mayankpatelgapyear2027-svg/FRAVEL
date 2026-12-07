"""Original hero illustration: layered hills, one grey peak with a white cap, a red rising sun, soft cloud lines."""
from __future__ import annotations

HERO = """<svg viewBox="0 0 1200 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="fvsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6E7DA"/><stop offset="1" stop-color="#FBF9F5"/></linearGradient></defs>
<rect width="1200" height="420" fill="url(#fvsky)"/>
<circle class="sun" cx="900" cy="150" r="74" fill="#B7282E"/>
<path d="M640 110 h120 M680 126 h140 M1010 92 h110 M980 108 h90" stroke="#E7CDBA" stroke-width="6" stroke-linecap="round"/>
<path d="M0 300 L170 230 L300 270 L460 200 L620 262 L760 214 L900 258 L1060 206 L1200 250 V420 H0 Z" fill="#EADBC9"/>
<path d="M560 330 L800 150 L860 196 L900 168 L1110 330 Z" fill="#7F8B99"/>
<path d="M800 150 L760 180 L790 176 L815 194 L840 178 L860 196 L828 166 Z" fill="#FFFFFF"/>
<path d="M0 350 C160 312 300 336 440 318 S760 296 900 324 S1100 338 1200 318 V420 H0 Z" fill="#E2CDB6"/>
<path d="M0 384 C200 362 380 380 600 368 S980 356 1200 376 V420 H0 Z" fill="#FBF9F5"/>
</svg>"""

MINI = HERO.replace('viewBox="0 0 1200 420"', 'viewBox="420 60 780 360"').replace('class="sun"', "")
