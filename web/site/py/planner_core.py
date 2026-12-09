"""Trip logic of AI Travel Planner, in Python.

Runs in the browser through Pyodide and also under plain CPython for the tests.
The page calls the functions in ``API`` with JSON text and gets JSON text back.

Several rules come from the original JavaScript and depend on how JavaScript turns
values into numbers and text, so the helpers at the top copy those conversions
exactly (unary ``+``, ``String()``, ``trim()``, ``Date.UTC``...). Without them the
Python checks would disagree with the original on unusual input.
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from datetime import date
from decimal import Decimal
from typing import Any

# ----------------------------------------------------------------------------------
# JavaScript-compatible conversions
# ----------------------------------------------------------------------------------


class _Undefined:
    """JavaScript ``undefined``: a key that is missing (JSON.stringify drops them)."""

    _instance: _Undefined | None = None

    def __new__(cls) -> _Undefined:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "undefined"


UNDEF: Any = _Undefined()
NAN = float("nan")

# Characters JavaScript treats as white space in trim() and in \s
JS_WS = "\t\n\v\f\r                  　﻿"
JS_WS_CLASS = "[" + re.escape(JS_WS) + "]"
_EPOCH = date(1970, 1, 1).toordinal()


class JSTypeError(ValueError):
    """Where the original JavaScript throws a TypeError: the page then falls back to the JavaScript."""


def get_strict(obj: Any, key: str) -> Any:
    """``obj.key`` where obj may be null/undefined: JavaScript throws there."""
    if obj is None or obj is UNDEF:
        raise JSTypeError(f"Cannot read properties of {obj!r} (reading '{key}')")
    return get(obj, key)


def get(obj: Any, key: str) -> Any:
    """``obj.key`` in JavaScript: undefined unless obj is an object that has the key."""
    if isinstance(obj, dict):
        return obj.get(key, UNDEF)
    return UNDEF


def js_truthy(v: Any) -> bool:
    if v is None or v is UNDEF or v is False:
        return False
    if isinstance(v, str):
        return v != ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return not (v == 0 or v != v)
    return True


def js_trim(s: str) -> str:
    return s.strip(JS_WS)


_NUM_DEC = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_NUM_RADIX = {"0x": 16, "0X": 16, "0o": 8, "0O": 8, "0b": 2, "0B": 2}


def js_str_to_number(s: str) -> float:
    t = js_trim(s)
    if t == "":
        return 0.0
    if _NUM_DEC.fullmatch(t):
        return float(t)
    if t in ("Infinity", "+Infinity"):
        return math.inf
    if t == "-Infinity":
        return -math.inf
    base = _NUM_RADIX.get(t[:2])
    if base:
        digits = t[2:]
        try:
            if digits and all(c in "0123456789abcdefABCDEF"[: base if base <= 10 else 22] for c in digits):
                return float(int(digits, base))
        except ValueError:
            pass
    return NAN


def js_to_number(v: Any) -> float:
    """Unary ``+v``."""
    if v is UNDEF:
        return NAN
    if v is None or v is False:
        return 0.0
    if v is True:
        return 1.0
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        return js_str_to_number(v)
    if isinstance(v, list):
        return js_str_to_number(js_str(v))
    return NAN  # plain object


def qe(v: Any) -> float:
    """The original's ``qe``: a finite number, or 0."""
    n = js_to_number(v)
    return n if math.isfinite(n) else 0.0


def js_num_str(x: float) -> str:
    """``String(number)`` exactly as JavaScript writes it."""
    if x != x:
        return "NaN"
    if x == math.inf:
        return "Infinity"
    if x == -math.inf:
        return "-Infinity"
    if x == 0:
        return "0"
    if float(x).is_integer() and abs(x) < 1e21:
        return str(int(x))
    sign = "-" if x < 0 else ""
    tup = Decimal(repr(abs(float(x)))).normalize().as_tuple()
    digits = "".join(map(str, tup.digits))
    k = len(digits)
    n = int(tup.exponent) + k
    if k <= n <= 21:
        body = digits + "0" * (n - k)
    elif 0 < n <= 21:
        body = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        body = "0." + "0" * (-n) + digits
    else:
        e = n - 1
        es = ("+" if e >= 0 else "-") + str(abs(e))
        body = digits + "e" + es if k == 1 else digits[0] + "." + digits[1:] + "e" + es
    return sign + body


def js_str(v: Any) -> str:
    """``String(v)``."""
    if v is UNDEF:
        return "undefined"
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        return js_num_str(float(v))
    if isinstance(v, list):
        return ",".join("" if (x is None or x is UNDEF) else js_str(x) for x in v)
    return "[object Object]"


def js_or_str(v: Any, fallback: str = "") -> str:
    """``String(v || fallback)``."""
    return js_str(v) if js_truthy(v) else fallback


def utf16_slice(s: str, start: int, end: int | None = None) -> str:
    """``s.slice(start, end)`` counting UTF-16 code units, as JavaScript does."""
    if all(ord(c) < 0x10000 for c in s):
        return s[start:end]
    u = s.encode("utf-16-le", "surrogatepass")
    a = start * 2
    b = None if end is None else end * 2
    return u[a:b].decode("utf-16-le", "surrogatepass")


def Z(v: Any) -> str:
    """The original's ``Z``: text without < >, at most 300 UTF-16 units."""
    s = "" if (v is None or v is UNDEF) else js_str(v)
    return utf16_slice(s.replace("<", "").replace(">", ""), 0, 300)


def We(v: Any) -> dict[str, Any]:
    return v if isinstance(v, dict) else {}


def na(v: Any) -> list[Any]:
    return v if isinstance(v, list) else []


_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def Oe(v: Any) -> int | None:
    """ISO date to a day number (days since 1970-01-01), with Date.UTC's month/day overflow."""
    if not isinstance(v, str) or not _ISO.fullmatch(v):
        return None
    y, m, d = int(v[0:4]), int(v[5:7]), int(v[8:10])
    if not 2000 <= y <= 2100:
        return None
    y += (m - 1) // 12
    m0 = (m - 1) % 12
    return date(y, m0 + 1, 1).toordinal() - _EPOCH + d - 1


def sa(n: int) -> str:
    return date.fromordinal(_EPOCH + n).isoformat()


def Sa(t: str) -> int:
    return int(js_to_number(t[0:2])) * 60 + int(js_to_number(t[3:]))


_TIME = re.compile(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]")


def time_ok(v: Any) -> bool:
    return bool(_TIME.fullmatch(js_str(v)))


_CODE = re.compile(r"<" + JS_WS_CLASS + r"*[a-z!/]", re.I | re.A)  # JS /i without u: ASCII case folding only


def Go(v: Any) -> bool:
    return bool(_CODE.search(js_or_str(v)))


_JAPAN = re.compile(r"jap[oó]n|japan|日本|nippon", re.I)


def is_japan(country: Any) -> bool:
    return bool(_JAPAN.search(js_or_str(country)))


def js_parse_int(v: Any) -> float:
    m = re.match(r"[+-]?[0-9]+", js_trim(js_str(v)))
    return float(int(m.group(0))) if m else NAN


def js_lt(a: Any, b: float) -> bool:
    x = js_to_number(a) if not isinstance(a, (dict,)) else NAN
    return x == x and x < b


def js_gt(a: Any, b: float) -> bool:
    x = js_to_number(a) if not isinstance(a, (dict,)) else NAN
    return x == x and x > b


# ----------------------------------------------------------------------------------
# Answers
# ----------------------------------------------------------------------------------


def nights_of(a: dict[str, Any]) -> int | None:
    """How many nights the questionnaire answers describe (``Ea().nightsOf``)."""
    if get(a, "fl") == "no":
        n = js_parse_int(get(a, "days"))
        return int(n) - 1 if n == n and n >= 2 else None
    i, t = Oe(get(a, "arr")), Oe(get(a, "dep"))
    return t - i if i is not None and t is not None and t > i else None


# ----------------------------------------------------------------------------------
# Automatic checks of a drafted trip (the original's ``Vf``)
# ----------------------------------------------------------------------------------

Finding = dict[str, str]


def check_trip(e: Any, a: dict[str, Any], lang: str, today: str) -> list[Finding]:
    out: list[Finding] = []

    def add(level: str, es: str, en: str, code: str) -> None:
        out.append({"n": level, "es": es, "en": en, "code": code})

    if not js_truthy(e) or not isinstance(e, (dict, list)):
        add("error", "La respuesta no es un viaje.", "The answer is not a trip.", "G1")
        return out
    japan = is_japan(get_strict(a, "country"))
    cur = "JPY" if japan else "EUR"
    vuelo = We(get(e, "vuelo"))
    h = js_or_str(get(vuelo, "llegada_fecha")) if get(a, "fl") == "no" else get(a, "arr")
    m = js_or_str(get(vuelo, "salida_fecha")) if get(a, "fl") == "no" else get(a, "dep")
    A, C = Oe(h), Oe(m)
    w = nights_of(a)
    R, D, K = na(get(e, "dias")), na(get(e, "ciudades")), na(get(e, "hoteles"))

    if not R:
        add("error", "El viaje no tiene días.", "The trip has no days.", "G2")
    if get(a, "fl") == "no":
        if A is None or C is None:
            add("error", "Falta el vuelo propuesto con fecha de llegada y de salida (AAAA-MM-DD).",
                "The suggested flight with arrival and departure dates is missing.", "G2")
        else:
            if utf16_slice(js_str(get(vuelo, "llegada_fecha")), 0, 7) != get(a, "month"):
                z = Z(get(vuelo, "llegada_fecha"))
                add("error", f"La llegada propuesta ({z}) no es en el mes pedido.",
                    f"The suggested arrival ({z}) isn't in the month asked for.", "Q1")
            if w is not None and C - A != w:
                add("error", f"El vuelo propuesto da {C - A} noches y deberían ser {w}.",
                    f"The suggested flight gives {C - A} nights; it should be {w}.", "G4")
            t0 = Oe(today)
            if t0 is not None and A <= t0:
                add("error", "La llegada propuesta ya ha pasado.", "The suggested arrival has already passed.", "Q1")

    if w is not None and len(R) != w + 1:
        add("error", f"Tiene {len(R)} días y deberían ser {w + 1}.", f"It has {len(R)} days; it should have {w + 1}.", "G4")
    for idx, day in enumerate(R):
        day = We(day)
        if A is not None and get(day, "fecha") != sa(A + idx):
            z = Z(get(day, "fecha"))
            add("error", f"Día {idx + 1}: fecha {z} en vez de {sa(A + idx)}.",
                f"Day {idx + 1}: date {z} instead of {sa(A + idx)}.", "G6")

    total = 0.0
    for c in D:                       # plain left-to-right float addition, like Array.reduce (not math.fsum / sum())
        total = total + qe(get(We(c), "noches"))
    if w is not None and total != w:
        add("error", f"Las ciudades suman {js_num_str(total)} noches; el viaje tiene {w}.",
            f"Cities add up to {js_num_str(total)} nights; the trip has {w}.", "G4")
    if get(a, "mode") == "pick":
        used: set[int] = set()
        cities = get(a, "cities")
        if not isinstance(cities, list):
            raise JSTypeError("a.cities.filter is not a function")
        for req in cities:
            name = get_strict(req, "n")
            if not isinstance(name, str):
                raise JSTypeError("S.n.trim is not a function")
            if not js_trim(name):
                continue
            key = js_trim(name).lower().split(" ")[0]
            hit = None
            for pos, stop in enumerate(D):
                if pos not in used and key in js_or_str(get(We(stop), "nombre")).lower():
                    hit = pos
                    break
            zn = Z(get(req, "n"))
            if hit is None:
                add("error", f"Falta {zn}, que pediste.", f"{zn} is missing; you asked for it.", "Q1")
                continue
            used.add(hit)
            got, asked = qe(get(D[hit], "noches")), qe(get(req, "k"))
            if js_trim(js_str(get(req, "k"))) != "" and abs(got - asked) > 1:
                g, k = js_num_str(got), js_num_str(asked)
                add("error", f"{zn}: {g} noches; pediste {k} (se puede mover como mucho 1).",
                    f"{zn}: {g} nights; you asked for {k} (±1 at most).", "Q1")

    hotels = sorted((We(x) for x in K if Oe(get(We(x), "entrada")) is not None and Oe(get(We(x), "salida")) is not None),
                    key=lambda x: Oe(get(x, "entrada")) or 0)
    if not hotels and js_truthy(w):
        add("error", "No hay alojamiento.", "There's no accommodation.", "G2")
    lo, hi = (3000, 400000) if cur == "JPY" else (20, 3000)
    for idx, hotel in enumerate(hotels):
        if idx == 0 and A is not None and Oe(get(hotel, "entrada")) != A:
            add("error", "La primera noche no tiene hotel.", "The first night has no hotel.", "G4")
        if idx > 0:
            prev_out, this_in = Oe(get(hotels[idx - 1], "salida")) or 0, Oe(get(hotel, "entrada")) or 0
            if this_in > prev_out:
                s = js_str(get(hotels[idx - 1], "salida"))
                add("error", f"Noche sin hotel el {s}.", f"A night with no hotel on {s}.", "G4")
            if this_in < prev_out:
                z = Z(get(hotel, "ciudad"))
                add("error", f"Dos hoteles la misma noche ({z}).", f"Two hotels on the same night ({z}).", "G4")
        if idx == len(hotels) - 1 and C is not None and Oe(get(hotel, "salida")) != C:
            add("error", "La última noche no tiene hotel o sobra una.", "The last night has no hotel, or one too many.", "G4")
        for opt in na(get(hotel, "opciones")):
            opt = We(opt)
            price = qe(get(opt, "precio_hab_noche"))
            z = Z(get(hotel, "ciudad"))
            if price and (price < lo or price > hi):
                p = js_num_str(price)
                add("aviso", f"{z}: {p} {cur} por habitación y noche parece un error.",
                    f"{z}: {p} {cur} per room per night looks wrong.", "R3")
            if get(opt, "estado") == "VERIFICADO":
                add("error", f"{z}: un precio no puede salir como verificado sin consulta en directo.",
                    f"{z}: a price can't be verified without a live lookup.", "G3")

    for idx, day in enumerate(R):
        day = We(day)
        n = idx + 1
        prev: dict[str, Any] | None = None
        weekday = ((Oe(get(day, "fecha")) or 0) + 4) % 7          # 0 = Sunday, as getUTCDay()
        md = utf16_slice(js_or_str(get(day, "fecha")), 5)
        for act in na(get(day, "actividades")):
            act = We(act)
            nm = Z(get(act, "nombre"))
            if get(act, "estado") not in ("ESTIMADO", "PENDIENTE"):
                z = Z(get(act, "estado"))
                add("error", f"Día {n}, «{nm}»: etiqueta «{z}» no permitida (solo Estimado o Pendiente).",
                    f"Day {n}, “{nm}”: label “{z}” not allowed (Estimated or Pending only).", "G3")
            for field in ("inicio", "fin"):
                v = get(act, field)
                if js_truthy(v) and not time_ok(v):
                    z = Z(v)
                    add("error", f"Día {n}: hora «{z}» no válida.", f"Day {n}: invalid time “{z}”.", "G5")
            ini, fin = js_or_str(get(act, "inicio")), js_or_str(get(act, "fin"))
            if time_ok(ini) and time_ok(fin):
                if Sa(fin) <= Sa(ini):
                    add("error", f"Día {n}, «{nm}»: termina antes de empezar.",
                        f"Day {n}, “{nm}”: ends before it starts.", "G5")
                if prev is not None and Sa(ini) < Sa(js_str(get(prev, "fin"))):
                    pn = Z(get(prev, "nombre"))
                    add("error", f"Día {n}: «{nm}» empieza antes de que acabe «{pn}».",
                        f"Day {n}: “{nm}” starts before “{pn}” ends.", "G5")
                prev = act
            name_text = js_or_str(get(act, "nombre"))
            if weekday == 1 and re.search(r"museo|museum", name_text, re.I | re.A) and get(act, "tipo") == "visita":
                add("aviso", f"Día {n} es lunes y «{nm}» es un museo: muchos cierran los lunes.",
                    f"Day {n} is a Monday and “{nm}” is a museum: many close on Mondays.", "R7")
            if japan and (md >= "12-29" or md <= "01-03") and re.search(r"museo|museum|castillo|castle|mercado|market", name_text, re.I | re.A):
                add("aviso", f"Día {n} ({md}): «{nm}» puede estar cerrado por Año Nuevo.",
                    f"Day {n} ({md}): “{nm}” may be closed for New Year.", "R7")
            if any(Go(v) for v in act.values()):
                add("aviso", f"Día {n}: había código en el texto; se muestra como texto.",
                    f"Day {n}: there was code in the text; it's shown as text.", "G7")

    if japan:
        for city in D:
            city = We(city)
            lon, lat = get(city, "lon"), get(city, "lat")
            if lon is not UNDEF and lon is not None and (
                js_lt(lon, 122) or js_gt(lon, 154) or js_lt(lat, 20) or js_gt(lat, 46)
            ):
                z = Z(get(city, "nombre"))
                add("aviso", f"{z}: coordenadas fuera de Japón.", f"{z}: coordinates outside Japan.", "G9")

    for leg in na(get(e, "transporte")):
        for opt in na(get(We(leg), "opciones")):
            if get(We(opt), "estado") == "VERIFICADO":
                fr, to = Z(get(leg, "de")), Z(get(leg, "a"))
                add("error", f"Transporte «{fr} → {to}»: etiqueta no válida.",
                    f"Transport “{fr} → {to}”: invalid label.", "G3")
    return out


# ----------------------------------------------------------------------------------
# Reading the AI's answer: JSON with prose, code fences, trailing commas, curly quotes
# ----------------------------------------------------------------------------------

_TRAILING_COMMA = re.compile(r"," + "(" + JS_WS_CLASS + r"*[}\]])")
_CURLY = re.compile("[“”„‟]")
_NOT_FOUND: Any = object()


def _reject_constant(name: str) -> Any:
    raise ValueError(name)


def _try_json(text: str) -> Any:
    try:
        return json.loads(text, parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        return _NOT_FOUND


def json_repair(text: str, allow_truncated: bool = False) -> Any:
    def tc(x: str) -> str:
        return _TRAILING_COMMA.sub(r"\1", x)

    def cq(x: str) -> str:
        return _CURLY.sub('"', x)

    for candidate in (text, tc(text), tc(cq(text))):
        v = _try_json(candidate)
        if v is not _NOT_FOUND:
            return v
    if not allow_truncated:
        return _NOT_FOUND
    s = tc(cq(text))
    cuts: list[tuple[int, list[str]]] = []
    stack: list[str] = []
    in_str = escaped = False
    for i, ch in enumerate(s):
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]":
            if stack:
                stack.pop()
            cuts.append((i, list(stack)))
    for k in range(len(cuts) - 1, max(-1, len(cuts) - 401), -1):
        i, rest = cuts[k]
        v = _try_json(tc(s[: i + 1] + "".join(reversed(rest))))
        if v is not _NOT_FOUND:
            return v
    return _NOT_FOUND


_FENCE_START = re.compile(r"^```(?:json)?", re.I | re.A)
_FENCE_END = re.compile(r"```\Z")


def parse_ai_json(raw: Any, allow_truncated: bool = False) -> Any:
    """The original's ``Qf``: pull the JSON object out of an AI answer. Raises ValueError('no JSON')."""
    a = js_trim(_FENCE_END.sub("", _FENCE_START.sub("", js_trim(js_or_str(raw)), count=1), count=1))
    o, r = a.find("{"), a.rfind("}")
    if o < 0:
        raise ValueError("no JSON")
    if r > o:
        v = _try_json(a[o : r + 1])
        if v is not _NOT_FOUND:
            return v
        v = json_repair(a[o : r + 1])
    else:
        v = _NOT_FOUND
    if v is _NOT_FOUND:
        v = json_repair(a[o:], allow_truncated)
    if v is _NOT_FOUND:
        raise ValueError("no JSON")
    return v


# ----------------------------------------------------------------------------------
# Age ranges (no exact ages are kept)
# ----------------------------------------------------------------------------------

AGE_REPRESENTATIVE = {"u6": 3, "c6": 9, "t12": 15, "ad": 35, "sr": 70}
AGE_LABEL = {"u6": "0–5", "c6": "6–11", "t12": "12–17", "ad": "18–64", "sr": "65+"}


def age_band(v: Any) -> str:
    s = js_trim("" if (v is None or v is UNDEF) else js_str(v))
    if s in AGE_REPRESENTATIVE:
        return s
    if re.fullmatch(r"[0-9]{1,3}", s):
        n = int(s)
        return "u6" if n < 6 else "c6" if n < 12 else "t12" if n < 18 else "ad" if n < 65 else "sr"
    return ""


def age_label(v: Any) -> str:
    return AGE_LABEL.get(age_band(v), "—")


def migrate_answers(a: Any) -> Any:
    """Exact ages become ranges; email fields are dropped."""
    if not js_truthy(a) or not isinstance(a, (dict, list)):
        return a
    out = dict(a) if isinstance(a, dict) else {str(i): v for i, v in enumerate(a)}
    trav = out.get("trav")
    if isinstance(trav, list):
        out["trav"] = [({**t, "age": age_band(get(t, "age"))} if isinstance(t, dict) else {"age": age_band(UNDEF)}) for t in trav]
    out.pop("email", None)
    out.pop("email2", None)
    return out


# ----------------------------------------------------------------------------------
# English trip text
# ----------------------------------------------------------------------------------


class English:
    """Translates the Spanish research data in a trip into English."""

    SKIP = {"es", "t", "st", "kind", "id", "tier", "gen", "lang", "cc", "code", "iso", "m", "u", "route", "v", "cur", "localCur"}

    def __init__(self, data: dict[str, Any]) -> None:
        self.en: dict[str, str] = data["en"]
        self.city: dict[str, str] = data["city_en"]
        self.long = sorted((k for k in self.en if len(k) >= 10), key=len, reverse=True)
        names = list(dict.fromkeys([*self.city, *data["city_all"]]))
        names.sort(key=len, reverse=True)
        letter = "[" + "".join(
            re.escape(chr(a)) if a == b else re.escape(chr(a)) + "-" + re.escape(chr(b)) for a, b in data["letter_ranges"]
        ) + "]"
        self.city_re = re.compile("(?<!" + letter + ")(?:" + "|".join(map(re.escape, names)) + ")(?!" + letter + ")")

    def text(self, s: str) -> str:
        if re.match(r"https?:", s):
            return s
        if s in self.en:
            return self.en[s]
        for k in self.long:
            if k in s:
                s = s.replace(k, self.en[k])
        return self.city_re.sub(lambda m: self.city.get(m.group(0), m.group(0)), s)

    def walk(self, v: Any, key: str | None = None) -> Any:
        if isinstance(v, str):
            return v if key in self.SKIP else self.text(v)
        if isinstance(v, list):
            return [self.walk(x, key) for x in v]
        if isinstance(v, dict):
            return {k: self.walk(x, k) for k, x in v.items()}
        return v

    def trip(self, v: Any, lang: str) -> Any:
        return v if lang == "es" or v is None else self.walk(v)


# ----------------------------------------------------------------------------------
# Exports: plain text and calendar (.ics)
# ----------------------------------------------------------------------------------

LABELS = {"es": {"V": "Verificado", "O": "Estimado", "P": "Pendiente"}, "en": {"V": "Verified", "O": "Estimated", "P": "Pending"}}


def js_for_of(v: Any) -> list[Any]:
    """``for (x of v || [])``: arrays, characters of text, nothing for empty values; other values throw."""
    if not js_truthy(v):
        return []
    if isinstance(v, list):
        return v
    if isinstance(v, str):
        return list(v)
    raise ValueError("not iterable")


def js_array_method(v: Any) -> list[Any]:
    """``(v || []).map(...)``: only arrays have the method; anything else truthy throws."""
    if not js_truthy(v):
        return []
    if isinstance(v, list):
        return v
    raise ValueError("not an array")


def _label(labels: dict[str, str], st: Any) -> str:
    return labels.get(st, "") if isinstance(st, str) else ""


def trip_text(o: dict[str, Any], lang: str) -> str:
    labels = LABELS["es" if lang == "es" else "en"]
    out = [js_or_str(get(o, "title")), js_or_str(get(o, "dateLabel")), ""]
    word = "Día" if lang == "es" else "Day"
    for d in js_for_of(get(o, "days")):
        title = get_strict(d, "title")
        out.append(f"{word} {js_str(get(d, 'n'))} · {js_str(get(d, 'date')) if js_truthy(get(d, 'date')) else js_str(get(d, 'iso'))} · "
                   f"{js_or_str(get(d, 'city'))}{' — ' + js_str(title) if js_truthy(title) else ''}")
        for act in js_for_of(get(d, "acts")):
            lab = _label(labels, get_strict(act, "st"))
            end, desc = get(act, "e"), get(act, "d")
            out.append(f"  {js_or_str(get(act, 's'))}{'–' + js_str(end) if js_truthy(end) else ''}  {js_or_str(get(act, 'n'))}"
                       f"{' [' + lab + ']' if lab else ''}{chr(10) + '      ' + js_str(desc) if js_truthy(desc) else ''}")
        out.append("")
    return "\n".join(out)


def ics_escape(v: Any) -> str:
    s = "" if (v is None or v is UNDEF) else js_str(v)
    s = s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return re.sub(r"\r?\n", "\\\\n", s)


def ics_fold(line: str) -> str:
    out, cur, n = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8", "surrogatepass"))
        if n + b > 73:
            out.append(cur)
            cur, n = " ", 1
        cur += ch
        n += b
    out.append(cur)
    return "\r\n".join(out)


def _days_from_civil(y: int, m: int, d: int) -> int:
    """Days since 1970-01-01 for any proleptic Gregorian date, year 0 included (H. Hinnant's algorithm)."""
    y -= m <= 2
    era = y // 400                      # Python floors, so no C-style correction for negatives
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def _civil_from_days(z: int) -> str:
    """ISO date text for a day number, written like Date.prototype.toISOString()."""
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y += m <= 2
    ys = f"{y:04d}" if 0 <= y <= 9999 else ("+" if y > 0 else "-") + f"{abs(y):06d}"
    return f"{ys}-{m:02d}-{d:02d}"


def js_next_day(iso: str) -> str:
    """``new Date(Date.parse(iso + 'T00:00:00Z') + 864e5).toISOString().slice(0, 10)``.

    Like V8: month 1-12 and day 1-31 are accepted and roll over (2027-02-30 is 2 March); anything else throws.
    """
    y, m, d = int(iso[0:4]), int(iso[5:7]), int(iso[8:10])
    if not (1 <= m <= 12 and 1 <= d <= 31):
        raise JSTypeError("Invalid time value")
    return _civil_from_days(_days_from_civil(y, m, 1) + d - 1 + 1)[:10]


def _ymd(s: str) -> str:
    return s.replace("-", "")


def trip_ics(o: dict[str, Any], lang: str, stamp: str) -> str:
    labels = LABELS["es" if lang == "es" else "en"]
    events: list[str] = []
    for d in js_array_method(get(o, "days")):
        iso = js_or_str(get_strict(d, "iso"))
        if not _ISO.fullmatch(iso):
            continue
        nxt = js_next_day(iso)
        n = js_str(get(d, "n"))
        title = get(d, "title")
        summary = ("Día " if lang == "es" else "Day ") + n + " · " + js_or_str(get(d, "city")) + (" — " + js_str(title) if js_truthy(title) else "")
        lines: list[str] = []
        for act in js_array_method(get(d, "acts")):
            lab = _label(labels, get_strict(act, "st"))
            end = get(act, "e")
            lines.append(f"{js_or_str(get(act, 's'))}{'–' + js_str(end) if js_truthy(end) else ''} {js_or_str(get(act, 'n'))}{' [' + lab + ']' if lab else ''}")
        events += ["BEGIN:VEVENT", f"UID:{js_or_str(get(o, 'id'), 'trip')}-{n}@ai-travel-planner", f"DTSTAMP:{stamp}",
                   f"DTSTART;VALUE=DATE:{_ymd(iso)}", f"DTEND;VALUE=DATE:{_ymd(nxt)}",
                   f"SUMMARY:{ics_escape(summary)}", f"DESCRIPTION:{ics_escape(chr(10).join(lines))}", "END:VEVENT"]
    body = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AI Travel Planner//EN", "CALSCALE:GREGORIAN",
            f"X-WR-CALNAME:{ics_escape(js_or_str(get(o, 'title'), 'Trip'))}", *events, "END:VCALENDAR"]
    return "\r\n".join(ics_fold(x) for x in body) + "\r\n"


# ----------------------------------------------------------------------------------
# What the page calls (JSON text in, JSON text out)
# ----------------------------------------------------------------------------------

_english: English | None = None


def init(en_data_json: str) -> str:
    global _english
    _english = English(json.loads(en_data_json))
    import sys

    return json.dumps({"python": sys.version.split()[0]})


def _dump(v: Any) -> str:
    return json.dumps(v, ensure_ascii=True, separators=(",", ":"))


def _load(text: str) -> Any:
    return json.loads(text)


def api_check_trip(trip: str, answers: str, lang: str, today: str) -> str:
    return _dump(check_trip(_load(trip), _load(answers), lang, today))


def api_parse_ai_json(text: str, allow_truncated: bool) -> str:
    try:
        return _dump({"ok": parse_ai_json(text, bool(allow_truncated))})
    except ValueError:
        return _dump({"error": "no JSON"})


def api_en_trip(trip: str, lang: str) -> str:
    assert _english is not None, "init() first"
    return _dump(_english.trip(_load(trip), lang))


def api_age_band(v: str) -> str:
    return age_band(_load(v))


def api_age_label(v: str) -> str:
    return age_label(_load(v))


def api_migrate_answers(a: str) -> str:
    return _dump(migrate_answers(_load(a)))


def api_trip_text(trip: str, lang: str) -> str:
    return trip_text(_load(trip), lang)


def api_trip_ics(trip: str, lang: str, stamp: str) -> str:
    return trip_ics(_load(trip), lang, stamp)


API: dict[str, Callable[..., str]] = {
    "check_trip": api_check_trip,
    "parse_ai_json": api_parse_ai_json,
    "en_trip": api_en_trip,
    "age_band": api_age_band,
    "age_label": api_age_label,
    "migrate_answers": api_migrate_answers,
    "trip_text": api_trip_text,
    "trip_ics": api_trip_ics,
}
