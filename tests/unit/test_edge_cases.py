"""Edge cases ported from the prototype (build prompt v2.1, section 15). Same cases, same expectations."""
from __future__ import annotations

import pytest

from fravel.core.client_env import in_app_browser
from fravel.core.money_input import amount_message, parse_amount, to_major
from fravel.core.names import cjk_key, name_match, same_place
from fravel.core.text import clip

# ---------------- EC5 · amounts from any keyboard ----------------
OK = [("48000", "JPY", 48000), ("48,000", "JPY", 48000), ("４８，０００", "JPY", 48000), ("￥48000", "JPY", 48000), ("¥ 48,000", "JPY", 48000),
      ("48000円", "JPY", 48000), ("48,000円", "JPY", 48000), ("4.8万", "JPY", 48000), ("４．８万", "JPY", 48000), ("4万8000", "JPY", 48000),
      ("5万", "JPY", 50000), ("45", "USD", 4500), ("45.5", "USD", 4550), ("$45.50", "USD", 4550), ("JPY 1200", "JPY", 1200), ("2,500,000", "VND", 2500000),
      ("12.30", "EUR", 1230), ("€12", "EUR", 1200)]
BAD = [("", "JPY", "num.example"), ("abc", "JPY", "num.example"), ("12a", "JPY", "num.example"), ("-500", "JPY", "num.negative"), ("0", "JPY", "num.zero"),
       ("480.5", "JPY", "num.no_decimals"), ("45.555", "USD", "num.too_precise"), ("4.5万8000", "JPY", "num.example"), ("1万2万", "JPY", "num.example"), (None, "EUR", "num.example")]


@pytest.mark.parametrize("text,cur,minor", OK)
def test_parse_amount_ok(text: str, cur: str, minor: int) -> None:
    r = parse_amount(text, cur)
    assert r.ok and r.minor == minor


@pytest.mark.parametrize("text,cur,err", BAD)
def test_parse_amount_rejects(text: str | None, cur: str, err: str) -> None:
    r = parse_amount(text, cur)
    assert not r.ok and r.error == err


def test_parse_amount_big_and_major() -> None:
    assert parse_amount("120000000", "JPY").big and not parse_amount("48000", "JPY").big
    assert to_major(4550, "USD") == 45.5 and to_major(48000, "JPY") == 48000
    assert amount_message("num.no_decimals", "JPY").startswith("Yen has no decimals")


# ---------------- EC6 · in-app browsers ----------------
UAS = [("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Safari Line/13.20.0", "LINE"),
       ("Mozilla/5.0 (Linux; Android 13; SM-S911B; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/119.0 Mobile Safari/537.36 Line/13.21.1/IAB", "LINE"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 307.0.0.34.111 (iPhone15,2; iOS 17_1; ja_JP)", "Instagram"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [FBAN/FBIOS;FBAV/441.0.0.34.111]", "Facebook"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [FBAN/MessengerForiOS;FBAV/437.0]", "Messenger"),
       ("Mozilla/5.0 (Linux; Android 13; Pixel 7; wv) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Mobile Safari/537.36 BytedanceWebview/d8a21c6 musical_ly_32.5.0", "TikTok"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Twitter for iPhone/10.20", "X"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.44 NetType/WIFI", "WeChat"),
       ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1", None),
       ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36", None),
       ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", None)]


@pytest.mark.parametrize("ua,name", UAS)
def test_in_app_detection(ua: str, name: str | None) -> None:
    r = in_app_browser(ua)
    assert r.name == name and r.in_app is (name is not None)


def test_in_app_empty() -> None:
    assert not in_app_browser(None).in_app


# ---------------- EC4 · Japanese and romaji names ----------------
FULL = [("清水寺", "清水寺"), ("Kiyomizu-dera (清水寺)", "Kiyomizu-dera"), ("Kiyomizu-dera (清水寺)", "清水寺"), ("伏見稲荷神社", "伏見稲荷大社"),
        ("きよみずでら", "キヨミズデラ"), ("ｷﾖﾐｽﾞﾃﾞﾗ", "キヨミズデラ"), ("Ryōan-ji", "Ryoanji"), ("Ryoan-ji", "Ryoanji"), ("Ryouanji", "Ryoan-ji"),
        ("京都駅", "Kyoto Station"), ("Shinjuku Station", "新宿駅"), ("髙島屋 京都店", "高島屋 京都店"), ("伏見　稲荷大社", "伏見稲荷大社"),
        ("Fushimi Inari Shrine", "Fushimi Inari Taisha"), ("Nishiki Market", "Nishiki Market")]
PARTIAL = [("清水寺の舞台", "清水寺"), ("清水寺ナイトマーケット", "清水寺"), ("金閣寺ナイトガーデン", "金閣寺"), ("大阪城スカイブリッジ", "大阪城")]
NONE = [("Kyoto Tower", "京都タワー"), ("Hoan Kiem Jade Sky Pagoda", "Hoan Kiem Lake"), ("Shinjuku Floating Garden Deck", "Shinjuku Gyoen National Garden"),
        ("Arashiyama Moonlight Bamboo Temple", "Arashiyama Bamboo Grove"), ("新宿空中庭園デッキ", "新宿御苑"), ("嵐山月光竹寺", "嵐山竹林の小径"),
        ("Kyoto Silver Moon Station", "京都駅"), ("ふしみ稲荷ドリームパーク", "伏見稲荷大社"), ("Kyoto Tower", "Kyoto Station")]


@pytest.mark.parametrize("a,b", FULL)
def test_same_place(a: str, b: str) -> None:
    assert same_place(a, b), (a, b)


@pytest.mark.parametrize("a,b", PARTIAL)
def test_partial_is_never_full(a: str, b: str) -> None:
    m = name_match(a, b)
    assert m is not None and m.kind == "partial"


@pytest.mark.parametrize("a,b", NONE)
def test_invented_or_unrelated_never_match(a: str, b: str) -> None:
    assert name_match(a, b) is None, (a, b)


def test_kana_and_kanji_variants() -> None:
    assert cjk_key("ヴ") == cjk_key("ブ") and cjk_key("キャンプ") == cjk_key("キヤンプ") and cjk_key("ラーメン") == cjk_key("ラメン")
    assert cjk_key("長﨑") == cjk_key("長崎") and cjk_key("渡邉") == cjk_key("渡辺") and cjk_key("京都駅") == "京都"


# ---------------- EC8 · text ----------------
def test_clip_by_code_point() -> None:
    assert clip("🍣🍣🍣", 2) == "🍣🍣" and clip("寿司ラーメン", 3) == "寿司ラ" and clip(None, 5) == "" and clip("abc", -1) == ""
