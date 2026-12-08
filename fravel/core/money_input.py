"""Reading amounts typed on any keyboard: full-width digits, commas, ¥ / 円, currency codes and 万.

parse_amount("４．８万", "JPY") -> AmountResult(ok=True, minor=48000). Errors are i18n keys (see en.json "num.*").
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

MINOR_UNITS = {"JPY": 0, "VND": 0, "KRW": 0, "IDR": 2, "INR": 2, "USD": 2, "EUR": 2, "PHP": 2, "SGD": 2, "GBP": 2, "THB": 2, "CNY": 2, "TWD": 2}
LIMIT_MAJOR = {"JPY": 10_000_000, "VND": 2_000_000_000, "INR": 7_000_000, "USD": 70_000, "EUR": 65_000, "PHP": 4_000_000, "IDR": 1_100_000_000, "SGD": 90_000}
_CODES = "JPY|USD|EUR|VND|INR|PHP|IDR|SGD|GBP|KRW|THB|CNY|TWD"


@dataclass(frozen=True, slots=True)
class AmountResult:
    ok: bool
    minor: int = 0
    error: str = ""
    big: bool = False


def minor_units(currency: str) -> int:
    return MINOR_UNITS.get(currency, 2)


def to_major(minor: int, currency: str) -> float:
    return minor / 10 ** minor_units(currency)


def parse_amount(text: object, currency: str) -> AmountResult:
    s = unicodedata.normalize("NFKC", str(text if text is not None else "")).strip()
    if not s:
        return AmountResult(False, error="num.example")
    s = re.sub(r"[\s,、]", "", s)
    s = re.sub(rf"^({_CODES})", "", s, flags=re.I)
    s = re.sub(rf"({_CODES})$", "", s, flags=re.I)
    s = re.sub(r"^[¥$€₫₹₱£]", "", s)
    s = re.sub(r"円$", "", s).replace("。", ".")
    if re.match(r"^[-−]", s):
        return AmountResult(False, error="num.negative")
    man = re.fullmatch(r"(\d+(?:\.\d+)?)万(\d{1,4})?", s)
    if man:
        if man.group(2) and "." in man.group(1):
            return AmountResult(False, error="num.example")
        major = float(man.group(1)) * 10_000 + (int(man.group(2)) if man.group(2) else 0)
        frac = 0 if float(major).is_integer() else len(repr(major).split(".")[1])
    elif re.fullmatch(r"\d+(\.\d+)?", s):
        major = float(s)
        frac = len(s.split(".")[1]) if "." in s else 0
    else:
        return AmountResult(False, error="num.example")
    d = minor_units(currency)
    if d == 0 and not float(major).is_integer():
        return AmountResult(False, error="num.no_decimals")
    if d > 0 and frac > d:
        return AmountResult(False, error="num.too_precise")
    if major <= 0:
        return AmountResult(False, error="num.zero")
    return AmountResult(True, minor=round(major * 10**d), big=major > LIMIT_MAJOR.get(currency, 10_000_000))


CURRENCY_NAME = {"JPY": "Yen", "VND": "Dong", "KRW": "Won"}
MESSAGES = {
    "num.example": "Enter a price, like 48000.",
    "num.no_decimals": "{currency} has no decimals. Enter a whole number, like 480.",
    "num.too_precise": "Use at most 2 decimals, like 45.50.",
    "num.zero": "Enter an amount above 0.",
    "num.negative": "Amounts can't be negative.",
}


def amount_message(key: str, currency: str) -> str:
    return MESSAGES.get(key, MESSAGES["num.example"]).format(currency=CURRENCY_NAME.get(currency, currency))
