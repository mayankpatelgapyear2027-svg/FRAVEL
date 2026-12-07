"""Entry rules: visas by passport, passport validity, deadlines (poka-yoke)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Literal

from fravel.core.dates import add_days, add_months
from fravel.data_loader import Fact, ref

Kind = Literal["free", "visa", "evisa", "check", "home"]


@dataclass
class EntryRule:
    kind: Kind
    short: str
    facts: list[Fact] = field(default_factory=list)
    documents: list[str] = field(default_factory=list)
    official_url: str | None = None
    official_label: str | None = None
    recommended_days_before: int | None = None
    latest_days_before: int | None = None
    backup: list[Fact] = field(default_factory=list)
    extra: str = ""

    @property
    def needs_action(self) -> bool:
        return self.kind in ("visa", "evisa")


def V(text: str, src: str) -> Fact:
    return Fact(text=text, trust="VERIFIED", source=src)


def E(text: str, src: str | None = None) -> Fact:
    return Fact(text=text, trust="ESTIMATED", source=src)


JP_90 = ["Spain", "United Kingdom", "Germany", "France", "Italy", "Netherlands", "Poland", "Sweden", "United States", "Canada", "Mexico",
         "Argentina", "Australia", "New Zealand", "South Korea", "Singapore"]
JP_90_EPASS = ["Brazil", "Malaysia"]
JP_15 = ["Thailand", "Indonesia"]
JP_VISA = ["China", "Philippines", "Nigeria", "South Africa", "Vietnam"]
VN_45_ANY = ["Spain", "United Kingdom", "Germany", "France", "Italy", "Japan", "South Korea", "Sweden", "Denmark", "Norway", "Finland", "Russia"]
VN_45_TOURISM = ["Netherlands", "Poland"]
VN_30 = ["Singapore", "Malaysia", "Thailand", "Indonesia"]
VN_21 = ["Philippines"]
PASSPORTS = sorted(set(JP_90 + JP_90_EPASS + JP_15 + JP_VISA + VN_45_ANY + ["India", "Japan", "Vietnam"]))


def _vn_evisa(extra: str = "") -> EntryRule:
    return EntryRule(
        kind="evisa", short="e-visa needed", extra=extra,
        facts=[V("Apply only on the official portal, evisa.gov.vn. Other sites charge more.", "vn_portal"),
               V("Fee: US$25 single entry or US$50 multiple entry, not refunded if refused. Valid up to 90 days.", "vn_fee"),
               V("Official processing time: 3 working days. Apply 2–3 weeks before you fly, because the portal can be slow.", "vn_proc")],
        documents=["Passport valid at least 6 months after arrival, with 2 blank pages", "Portrait photo 4×6 cm, white background, no glasses",
                   "Image of the passport data page", "Entry airport and dates that match your flight", "Address in Vietnam (your first hotel)", "Card to pay the fee"],
        official_url="https://evisa.gov.vn/", official_label="Apply on evisa.gov.vn", recommended_days_before=21, latest_days_before=7,
        backup=[E("Don’t pay twice. Keep your registration code and payment proof. If the payment failed, submit again before paying again."),
                V("Check your status on the official portal; it is free. Sites that charge for status checks are not official.", "vn_scam"),
                V("The embassy can’t fix or speed up an e-visa: the portal is run by Vietnam’s Immigration Department.", "vn_embassy"),
                E("Short on time: a licensed agent can file it for you, typically US$57–150 including the government fee.", "vn_scam"),
                V("Visa on arrival needs a pre-approval letter from a licensed Vietnamese agency before you fly, plus a stamping fee paid in cash.", "vn_scam")])


def entry_rule(dest: str, passport: str, stay_days: int, purpose: str = "leisure") -> EntryRule:
    """Visa rule for one traveller. Never returns 'free' for a passport we have not checked."""
    if dest == "Japan":
        if passport == "Japan":
            return EntryRule(kind="home", short="own country")
        if passport in JP_90 or passport in JP_90_EPASS:
            if stay_days > 90:
                return EntryRule(kind="check", short="check visa", facts=[V("Visa-free stays are up to 90 days. Check with the embassy before you book.", "jp_ex")],
                                 official_url="https://www.mofa.go.jp/j_info/visit/visa/", official_label="Read MOFA’s visa page")
            return EntryRule(kind="free", short="no visa needed", extra="Only with an ePassport (biometric chip)." if passport in JP_90_EPASS else "",
                             facts=[V(f"{passport} passport: up to 90 days without a visa for tourism or business meetings (no paid work).", "jp_ex")])
        if passport in JP_15:
            if stay_days > 15:
                return EntryRule(kind="check", short="check visa", facts=[V("This passport is visa-free for up to 15 days only. For longer, apply for a visa.", "jp_ex")],
                                 official_url="https://www.mofa.go.jp/j_info/visit/visa/", official_label="Read MOFA’s visa page")
            note = "Register your ePassport with a Japanese mission in Indonesia before you travel." if passport == "Indonesia" else ""
            return EntryRule(kind="free", short="no visa needed", extra=note, facts=[V(f"{passport} passport: up to 15 days without a visa.", "jp_ex")])
        if passport == "India":
            return EntryRule(
                kind="visa", short="visa needed",
                facts=[V("Apply through VFS Global (Japan Visa Application Centre). Fee Rs. 500 for applications from 1 Jul 2026 to 31 Mar 2027, plus the VFS service charge.", "jp_in"),
                       E("Allow at least 5 working days; you can apply up to 3 months before travel.")],
                documents=["Passport valid for the whole stay", "Visa application form and photo", "Flight booking and day-by-day itinerary",
                           "Bank statements (proof of funds)", "Employer letter or tax returns"],
                official_url="https://www.mumbai.in.emb-japan.go.jp/itpr_en/visa_information.html", official_label="Read the consulate’s visa page",
                recommended_days_before=30, latest_days_before=10,
                backup=[E("If your application is delayed, contact the VFS centre where you applied; keep your reference number."),
                        E("Book refundable flights and hotels until the visa is issued.")])
        if passport in JP_VISA:
            return EntryRule(
                kind="visa", short="visa needed",
                facts=[V("This passport is not on Japan’s visa-exemption list, so a visa is needed before you travel.", "jp_ex"),
                       V("Apply at the Japanese embassy or consulate for where you live. Residents of some countries can apply online (JAPAN eVISA).", "jp_visa"),
                       E("Fees and processing times differ by country; allow several weeks.")],
                documents=["Passport valid for the whole stay", "Visa application form and photo", "Flight booking and day-by-day itinerary",
                           "Proof of funds (bank statements)", "Proof of employment or study"],
                official_url="https://www.mofa.go.jp/j_info/visit/visa/", official_label="Read MOFA’s visa page", recommended_days_before=45, latest_days_before=14,
                backup=[E("Book refundable flights and stays until the visa is issued."), E("If it is delayed, contact the office where you applied, with your reference number.")])
        return EntryRule(kind="check", short="check visa",
                         facts=[V("Japan lists the countries and regions that don’t need a visa. If yours isn’t on the list, apply at a Japanese embassy or consulate.", "jp_ex")],
                         official_url="https://www.mofa.go.jp/j_info/visit/visa/short/novisa.html", official_label="See the official list")
    if dest == "Vietnam":
        if passport == "Vietnam":
            return EntryRule(kind="home", short="own country")
        tourism_only = passport in VN_45_TOURISM
        limit = 45 if (passport in VN_45_ANY or (tourism_only and purpose != "business")) else 30 if passport in VN_30 else 21 if passport in VN_21 else 0
        if tourism_only and purpose == "business":
            return _vn_evisa("The 45-day exemption for this passport covers tourism; for business, get an e-visa.")
        if limit:
            if stay_days > limit:
                return _vn_evisa(f"This trip is longer than the {limit} visa-free days.")
            src = "vn_ex229" if tourism_only else "vn_ex45" if limit == 45 else "vn_bilat"
            purpose_txt = " for tourism" if tourism_only else ", any purpose" if limit == 45 else ""
            return EntryRule(kind="free", short="no visa needed", extra="Bring a return or onward ticket." if passport in VN_21 else "",
                             facts=[V(f"{passport} passport: up to {limit} days visa-free{purpose_txt}.", src)])
        if not passport or passport == "Other":
            return _vn_evisa("Some passports are visa-free. Check the official exemption list first; if yours isn’t on it, apply for the e-visa.")
        return _vn_evisa()
    return EntryRule(kind="check", short="check visa",
                     facts=[Fact(text="We have not checked entry rules for this destination yet. Use the official government site of the country you are visiting.", trust="CHECK")])


@dataclass
class PassportCheck:
    state: Literal["ok", "fail", "missing", "check"]
    need: date | None = None
    text: str = ""
    source: str | None = None


def passport_check(dest: str, expiry: date | None, arrive: date | None, leave: date | None) -> PassportCheck:
    """Is the passport valid long enough for this destination's rule?"""
    if not expiry:
        return PassportCheck("missing")
    d = ref().dest(dest)
    if not d or not arrive or not leave:
        return PassportCheck("check")
    need = add_months(arrive, d.passport.months_after_arrival) if d.passport.months_after_arrival else leave
    return PassportCheck("ok" if expiry >= need else "fail", need, d.passport.text, d.passport.source)


def apply_by(start: date, rule: EntryRule) -> date | None:
    return add_days(start, -rule.recommended_days_before) if rule.recommended_days_before else None


def latest_safe(start: date, rule: EntryRule) -> date | None:
    return add_days(start, -rule.latest_days_before) if rule.latest_days_before else None
