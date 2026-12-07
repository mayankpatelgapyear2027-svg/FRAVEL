"""Build FRAVEL's reference data (fravel/data/*.json) from the prototype research export.

Run once:  python tools/build_seed.py
Facts keep their trust labels; anything new added here is ESTIMATED.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = json.loads((ROOT / "tools" / "prototype_extract.json").read_text())
OUT = ROOT / "fravel" / "data"
CHECKED = "2026-12-03"


def fact(f: dict | str) -> dict:
    """Normalise a prototype fact to {text, trust, source}."""
    if isinstance(f, str):
        return {"text": f, "trust": "ESTIMATED", "source": None}
    trust = f.get("label") or ("VERIFIED" if f.get("src") else "ESTIMATED")
    if trust == "VERIFIED" and not f.get("src"):
        trust = "ESTIMATED"
    return {"text": f["t"], "trust": trust, "source": f.get("src")}


# ---------- sources ----------
sources = {k: {"dest": v["dest"], "label": v["label"], "url": v["url"], "checked": CHECKED} for k, v in SRC["SOURCES"].items()}
sources.update({
    "jp_visa": {"dest": "Japan", "label": "MOFA Japan: visa information (incl. JAPAN eVISA)", "url": "https://www.mofa.go.jp/j_info/visit/visa/", "checked": CHECKED},
    "jp_med": {"dest": "Japan", "label": "MHLW Japan: bringing medicines for personal use", "url": "https://www.mhlw.go.jp/english/policy/health-medical/pharmaceuticals/01.html", "checked": CHECKED},
    "jp_medqa": {"dest": "Japan", "label": "Embassy of Japan (Miami): bringing medication", "url": "https://www.miami.us.emb-japan.go.jp/itpr_en/medication.html", "checked": CHECKED},
    "jp_medtime": {"dest": "Japan", "label": "Embassy of Japan in the USA: Yunyu Kakunin-sho timing", "url": "https://www.us.emb-japan.go.jp/itpr_en/bringing-medications-to-japan.html", "checked": CHECKED},
    "vn_bilat": {"dest": "Vietnam", "label": "Vietnam Tourism: bilateral and unilateral exemptions", "url": "https://www.vietnamtourism.com/en/bilateral-vs-unilateral-visa-exemption-in-vietnam-country", "checked": CHECKED},
    "vjw": {"dest": "Japan", "label": "Digital Agency (Japan): Visit Japan Web", "url": "https://www.digital.go.jp/en/services/visit_japan_web-en/", "checked": CHECKED},
    "jrpass": {"dest": "Japan", "label": "JR Group: Japan Rail Pass price changes (9 Apr 2026)", "url": "https://global.jr-central.co.jp/en/news/_pdf/2026/0001.pdf", "checked": CHECKED},
})

# ---------- extra activities so every city has 6–10 (ESTIMATED) ----------
EXTRA = {
    "Ha Long Bay": [["Sung Sot cave", "n", 0], ["Ti Top island viewpoint", "n", 0], ["Cooking demo on board", "f", 0]],
    "Ninh Binh": [["Bai Dinh pagoda", "c", 0], ["Tam Coc boat ride", "n", 10], ["Hoa Lu ancient capital", "c", 1]],
    "Sapa": [["Sapa market", "s", 0], ["Ham Rong mountain", "n", 3], ["Ta Van homestay dinner", "f", 10]],
    "Hue": [["Dong Ba market", "s", 0]],
    "Phu Quoc": [["Phu Quoc prison museum", "c", 0], ["Sao Beach", "b", 0]],
    "Hakone": [["Hakone Shrine", "c", 0], ["Pola Museum of Art", "c", 12]],
    "Nara": [["Kasuga Taisha shrine", "c", 4], ["Naramachi old streets", "c", 0], ["Nara National Museum", "c", 5], ["Isuien garden", "n", 8], ["Mochi pounding at Nakatanidou", "f", 1]],
    "Hiroshima": [["Hiroshima Castle", "c", 3], ["Shukkeien garden", "n", 2], ["Hiroshima Museum of Art", "c", 8]],
    "Kanazawa": [["Nagamachi samurai district", "c", 0], ["D.T. Suzuki Museum", "c", 2]],
    "Sapporo": [["Sapporo Beer Museum", "f", 0], ["Shiroi Koibito Park", "s", 5]],
    "Tokyo": [], "Kyoto": [], "Osaka": [], "Hanoi": [], "Da Nang": [], "Hoi An": [], "Ho Chi Minh City": [],
}
INDOOR = ("museum", "market", "puppet", "teamlab", "castle", "tea ceremony", "cooking", "tailor", "onsen", "cave", "beer", "ramen alley",
          "akihabara", "dinner", "food tour", "tunnels", "post office", "shiroi", "prison", "sky building", "bath")
NOT_STEP_FREE = ("fushimi", "kiyomizu", "climb", "trek", "marble mountains", "kayak", "cycling", "by bike", "cu chi", "snorkel", "basket boat",
                 "boat", "cat cat", "fansipan", "cruise", "son tra", "ti top", "ham rong", "hang mua", "owakudani", "philosopher")


def activity(a: list) -> dict:
    name = a[0]
    low = name.lower()
    return {"name": name, "tags": a[1], "cost_eur": a[2], "note": a[3] if len(a) > 3 else "",
            "indoor": any(k in low for k in INDOOR), "step_free": not any(k in low for k in NOT_STEP_FREE), "trust": "ESTIMATED"}


PHRASES = {
    "Japan": {"language": "Japanese", "rows": [["Hello", "こんにちは (konnichiwa)"], ["Thank you", "ありがとうございます (arigatō gozaimasu)"], ["How much is it?", "いくらですか (ikura desu ka)"],
                                             ["Where is …?", "…はどこですか (… wa doko desu ka)"], ["Please help me!", "助けてください (tasukete kudasai)"], ["I don’t understand", "わかりません (wakarimasen)"]],
              "diet": {"vegetarian": "私はベジタリアンです。肉と魚は食べられません。", "halal": "ハラールの食事のみ食べます。豚肉とアルコールは食べられません。",
                       "nuts": "ナッツアレルギーがあります。", "gluten": "小麦（グルテン）が食べられません。"}},
    "Vietnam": {"language": "Vietnamese", "rows": [["Hello", "Xin chào"], ["Thank you", "Cảm ơn"], ["How much is it?", "Bao nhiêu tiền?"], ["Where is …?", "… ở đâu?"],
                                                 ["Please help me!", "Giúp tôi với!"], ["I don’t understand", "Tôi không hiểu"]],
                "diet": {"vegetarian": "Tôi ăn chay. Tôi không ăn thịt và cá.", "halal": "Tôi chỉ ăn đồ Halal. Tôi không ăn thịt lợn và không uống rượu.",
                         "nuts": "Tôi bị dị ứng với các loại hạt.", "gluten": "Tôi không ăn được gluten (bột mì)."}},
}
LOOK_FORWARD = {"Tokyo": "Sunset from Shibuya Sky", "Kyoto": "A temple meal (shojin ryori)", "Osaka": "Takoyaki in Dotonbori", "Hakone": "An onsen with a mountain view",
                "Nara": "Bowing deer in the park", "Hiroshima": "The floating torii at Miyajima", "Kanazawa": "Gold-leaf soft-serve", "Sapporo": "Miso ramen on a cold night",
                "Hanoi": "Egg coffee by Hoan Kiem Lake", "Ha Long Bay": "Sunrise over the limestone islands", "Ninh Binh": "A boat through rice-field caves", "Sapa": "Clouds over the terraces",
                "Hue": "Lanterns on the Perfume River", "Da Nang": "The Dragon Bridge on a weekend night", "Hoi An": "A lantern boat at dusk", "Ho Chi Minh City": "Street food by scooter",
                "Phu Quoc": "Sunset at Long Beach"}
AIRPORT_OVERRIDE = {"Kyoto": "KIX", "Nara": "KIX", "Hakone": "HND", "Kanazawa": "KMQ", "Ha Long Bay": "HAN", "Ninh Binh": "HAN", "Sapa": "HAN", "Hoi An": "DAD"}
LEVELS = {"budget": "save", "balanced": "balanced", "premium": "comfort"}


def build_dest(name: str) -> dict:
    D = SRC["DEST"][name]
    cities = {}
    for city, (zone, airport, acts) in D["cities"].items():
        all_acts = acts + EXTRA.get(city, [])
        cities[city] = {
            "zone": zone, "airport": airport or AIRPORT_OVERRIDE.get(city), "coords": SRC["COORDS"][city],
            "activities": [activity(a) for a in all_acts][:10],
            "food": [{"name": n, "flags": f, "note": note} for n, f, note in SRC["FOOD"].get(city, [])],
            "stay_areas": [{"area": a, "suits": w} for a, w in SRC["STAY_AREAS"].get(city, [])],
            "look_forward": LOOK_FORWARD.get(city, ""),
        }
    legs = {}
    for key, opts in SRC["LEG_OPTS"].items():
        a, b = key.split("|")
        if a in cities and b in cities:
            legs[key] = [{"name": o[0], "mode": o[1], "hours": o[2], "changes": o[3], "eur": o[4], "comfort": o[5], "recommended": bool(o[6]),
                          "note": o[7], "step_free": o[1] in ("train", "plane", "car")} for o in opts]
    airports = {code: {"name": v[0], "lat": v[1], "lng": v[2]} for code, v in SRC["AIRPORTS"].items()
                if any(c["airport"] == code for c in cities.values()) or code in ("NRT", "KMQ")}
    if name == "Vietnam":
        airports = {code: v for code, v in airports.items() if code in ("HAN", "DAD", "SGN", "HUI", "PQC")}
    else:
        airports = {code: v for code, v in airports.items() if code in ("HND", "NRT", "KIX", "HIJ", "CTS", "KMQ")}
    G = SRC["GUIDE"][name]
    return {
        "name": name, "currency": D["cur"], "flight_pp_eur": D["flightPP"],
        "passport": {"months_after_arrival": D["passport"]["months"], "blank_pages": D["passport"]["pages"], "text": D["passport"]["text"], "source": D["passport"]["src"]},
        "power": fact(D["power"]), "money": [fact(m) for m in D["money"]],
        "sos": {"lines": D["sos"]["lines"], "note": D["sos"]["note"], "source": D["sos"]["src"]},
        "health": {"text": D["health"], "facts": [fact(f) for f in SRC["HEALTH_NOTES"].get(name, [])]},
        "climate": {z: [{"months": m, "text": t} for m, t in rows] for z, rows in D["climate"].items()},
        "cities": cities, "airports": airports, "legs": legs,
        "transfers": {k: [fact(f) for f in v] for k, v in SRC["TRANSFERS"].items() if k in airports},
        "guide": {k: [fact(f) for f in v] for k, v in G.items()},
        "diet_notes": SRC["DIET_NOTES"][name],
        "phrases": PHRASES[name],
        "costs": {LEVELS[k]: v for k, v in SRC["COSTS"][name].items()},
    }


def main() -> None:
    (OUT / "destinations").mkdir(parents=True, exist_ok=True)
    (OUT / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1))
    rates = {"base": "EUR", "date": "2026-12-01", "source": "ecb", "estimated": ["VND"], "rates": SRC["RATES"]}
    (OUT / "rates.json").write_text(json.dumps(rates, indent=1))
    other = {"costs": {LEVELS[k]: v for k, v in SRC["COSTS"]["Other"].items()}, "flight_pp_eur": 900}
    (OUT / "other.json").write_text(json.dumps(other, indent=1))
    (OUT / "interests.json").write_text(json.dumps(SRC["INTERESTS"], indent=1))
    for n in ("Japan", "Vietnam"):
        (OUT / "destinations" / f"{n.lower()}.json").write_text(json.dumps(build_dest(n), ensure_ascii=False, indent=1))
    print("seed data written to", OUT)


if __name__ == "__main__":
    main()
