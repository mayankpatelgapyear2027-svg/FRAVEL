"""Exact, count-checked replacements applied to the ORIGINAL minified bundle. Run: python patches.py"""
from __future__ import annotations
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent / "original" / "bundle.orig.js"
OUT = HERE.parent / "build" / "bundle.js"
P: list[tuple[str, str, str, int]] = []   # (label, old, new, expected count)
POST: list = []   # functions applied after all replacements (s -> s)

def p(label: str, old: str, new: str, count: int = 1) -> None:
    P.append((label, old, new, count))

# ---------- BUG 1: repeated city matched the first stop again ("Kioto: 5 nights; you asked for 1")
p("nights-check-in-order",
  'a.mode==="pick"&&a.cities.filter(S=>S.n.trim()).forEach(S=>{let I=D.find(T=>String(We(T).nombre||"").toLowerCase().includes(S.n.trim().toLowerCase().split(" ")[0]));',
  'a.mode==="pick"&&(__u=>a.cities.filter(S=>S.n.trim()).forEach(S=>{let I=D.find(T=>!__u.has(T)&&String(We(T).nombre||"").toLowerCase().includes(S.n.trim().toLowerCase().split(" ")[0]));I&&__u.add(I);')
p("nights-check-in-order-close",
  'is missing; you asked for it.`,"Q1")});let v=K.map(We)',
  'is missing; you asked for it.`,"Q1")}))(new Set);let v=K.map(We)')

exec((pathlib.Path(__file__).parent / "patches_more.py").read_text()) if (pathlib.Path(__file__).parent / "patches_more.py").exists() else None
exec((pathlib.Path(__file__).parent / "patches_redesign.py").read_text()) if (pathlib.Path(__file__).parent / "patches_redesign.py").exists() else None

def main() -> None:
    s = SRC.read_bytes().decode("utf-8")
    for label, old, new, want in P:
        n = s.count(old)
        if n != want:
            sys.exit(f"[{label}] expected {want} match(es), found {n}")
        s = s.replace(old, new)
    for f in POST:
        s = f(s)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(s.encode("utf-8"))
    print(f"applied {len(P)} patches -> {OUT} ({len(s)} chars)")

if __name__ == "__main__":
    main()
