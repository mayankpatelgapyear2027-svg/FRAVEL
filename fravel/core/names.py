"""Do two place names mean the same place? Works for English, romaji and Japanese.

Japanese has no spaces, so it is compared character by character. English ↔ Japanese pairs with no shared
characters (Kyoto Station ↔ 京都駅) match only through STATION_ALIASES, never by guessing.
Used to stop duplicate AI ideas today, and by the place checker (build prompt S1, section 15.1) later.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Literal

MIN_SIMILARITY = 0.6
MIN_COVERAGE = 0.75
STOP = {"the", "temple", "shrine", "jinja", "dera", "ji"}
SMALL_KANA = str.maketrans({"ぁ": "あ", "ぃ": "い", "ぅ": "う", "ぇ": "え", "ぉ": "お", "っ": "つ", "ゃ": "や", "ゅ": "ゆ", "ょ": "よ", "ゎ": "わ", "ゕ": "か", "ゖ": "け", "ゔ": "ぶ"})
# Old / variant kanji → common form. Kept to 20 entries on purpose; extend only with a test.
ITAIJI = str.maketrans({"髙": "高", "﨑": "崎", "德": "徳", "邊": "辺", "邉": "辺", "澤": "沢", "濱": "浜", "廣": "広", "國": "国", "齋": "斎",
                        "齊": "斉", "櫻": "桜", "驛": "駅", "嶋": "島", "嶌": "島", "萬": "万", "圓": "円", "實": "実", "藝": "芸", "龍": "竜"})
CJK_RUN = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]+")
CJK_ALL = re.compile(r"[぀-ヿ㐀-鿿豈-﫿ｦ-ﾟ]")
CJK_SUFFIX = re.compile(r"(寺|神社|駅)$")
STATION_ALIASES = [("Tokyo Station", "東京駅"), ("Shinjuku Station", "新宿駅"), ("Shibuya Station", "渋谷駅"), ("Ueno Station", "上野駅"),
                   ("Shinagawa Station", "品川駅"), ("Ikebukuro Station", "池袋駅"), ("Kyoto Station", "京都駅"), ("Osaka Station", "大阪駅"),
                   ("Shin-Osaka Station", "新大阪駅"), ("Namba Station", "難波駅")]


def normalise(s: str) -> str:
    """NFKC, lower case, punctuation out, stop words out."""
    t = unicodedata.normalize("NFKC", s).lower()
    t = "".join(c if (c.isalnum() or c.isspace()) else " " for c in t)
    return " ".join(w for w in t.split() if w not in STOP)


def _to_hira(s: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)


def cjk_key(s: str) -> str:
    """Japanese part only: katakana→hiragana, small→large kana, ヴ→ブ, no ー, old kanji→new, split on の/・, drop 寺/神社/駅 endings."""
    t = _to_hira(unicodedata.normalize("NFKC", s)).translate(SMALL_KANA).replace("ー", "").replace("ｰ", "").translate(ITAIJI)
    parts = [p for run in CJK_RUN.findall(t) for p in re.split(r"[の・]", run)]
    return "".join(CJK_SUFFIX.sub("", p) for p in parts if p)


def latin_key(s: str) -> str:
    """Latin part only: accents stripped (Ryōan → ryoan), ou/oo→o, uu→u, stop words out."""
    t = unicodedata.normalize("NFD", unicodedata.normalize("NFKC", s))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = CJK_ALL.sub(" ", t).lower().replace("ou", "o").replace("oo", "o").replace("uu", "u")
    return normalise(t)


def compact_latin(k: str) -> str:
    c = re.sub(r"\s+", "", k)
    return re.sub(r"(dera|ji)$", "", c) if len(c) > 5 else c


def ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio() if a or b else 1.0


def coverage(a: str, b: str) -> float:
    """Share of a's words that appear (fuzzily, ≥0.8) among b's words."""
    aw, bw = a.split(), b.split()
    if not aw:
        return 0.0
    return sum(1 for w in aw if any(ratio(w, v) >= 0.8 for v in bw)) / len(aw)


def char_coverage(a: str, b: str) -> float:
    return sum(1 for c in a if c in b) / len(a) if a else 0.0


def alias_id(s: str) -> int:
    lk, ck = latin_key(s), cjk_key(s)
    for i, (en, ja) in enumerate(STATION_ALIASES):
        if (lk and lk == latin_key(en)) or (ck and not lk and ck == cjk_key(ja)):
            return i
    return -1


@dataclass(frozen=True, slots=True)
class Match:
    kind: Literal["full", "partial"]
    score: float


def name_match(suggested: str, other: str) -> Match | None:
    """'full' = same place; 'partial' = the other name sits inside a longer Japanese name (清水寺の舞台 vs 清水寺)."""
    best: Match | None = None

    def keep(kind: Literal["full", "partial"], sc: float) -> None:
        nonlocal best
        if best is None or (kind == "full" and best.kind != "full") or (kind == best.kind and sc > best.score):
            best = Match(kind, sc)

    ia, ib = alias_id(suggested), alias_id(other)
    if ia >= 0 and ia == ib:
        keep("full", 1.0)
    la, lb = latin_key(suggested), latin_key(other)
    if la and lb:
        sc = ratio(la, lb)
        if sc >= MIN_SIMILARITY and coverage(la, lb) >= MIN_COVERAGE:
            keep("full", sc)
        xa, xb = compact_latin(la), compact_latin(lb)
        if len(xa) >= 4 and xa == xb:
            keep("full", 1.0)
    ca, cb = cjk_key(suggested), cjk_key(other)
    if ca and cb:
        sc = ratio(ca, cb)
        if sc >= MIN_SIMILARITY and char_coverage(ca, cb) >= MIN_COVERAGE:
            keep("full", sc)
        elif len(cb) >= 2 and char_coverage(cb, ca) >= MIN_COVERAGE:
            keep("partial", sc)
    return best


def same_place(a: str, b: str) -> bool:
    m = name_match(a, b)
    return bool(m and m.kind == "full")
