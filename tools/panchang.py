"""Panchang for a date in US Eastern time, computed offline with Swiss Ephemeris (pyswisseph, built-in Moshier ephemeris).

Usage: python3 tools/panchang.py [YYYY-MM-DD]   -> prints the edition's "panchang" JSON
       python3 tools/panchang.py --test         -> self-check against known dates

Conventions: Lahiri ayanamsa, values at local sunrise (Hindu rising: disc centre, no refraction),
amanta month names. ponytail: adhika (leap) months are not flagged; festival-calendar dates can
differ by a day from sunrise-tithi dates. Add an adhika check if that ever matters.
"""
import datetime as dt, json, sys
from zoneinfo import ZoneInfo
try:
    import swisseph as swe
except ImportError:  # ponytail: the cloud sandbox can't always build pyswisseph; fall back to the table (ends 2027-12-31, regenerate yearly)
    if __name__ == "__main__" and sys.argv[1:] != ["--test"]:
        from pathlib import Path
        day = sys.argv[1] if sys.argv[1:] else dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
        table = json.load(open(Path(__file__).with_name("panchang_table.json"), encoding="utf-8"))
        print(json.dumps(table[day], ensure_ascii=False)); sys.exit(0)
    raise

TZ = ZoneInfo("America/New_York")
GEO = (-74.006, 40.713, 10)  # lon, lat, alt (m): New York City, i.e. the Eastern time zone's reference city
FL = swe.FLG_MOSEPH
TITHI = ["Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami", "Ashtami",
         "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi"]
NAK = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha",
       "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
       "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
       "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]
MASA = ["Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada", "Ashvin", "Kartika",
        "Margashirsha", "Pausha", "Magha", "Phalguna"]
RASHI = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrishchika", "Dhanu",
         "Makara", "Kumbha", "Meena"]

swe.set_sid_mode(swe.SIDM_LAHIRI)


def jd_of(d: dt.date) -> float:
    """Julian day (UT) of local midnight."""
    u = dt.datetime(d.year, d.month, d.day, tzinfo=TZ).astimezone(dt.timezone.utc)
    return swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60)


def sunrise(d: dt.date) -> float:
    flags = swe.CALC_RISE | getattr(swe, "BIT_HINDU_RISING", 0)
    res, t = swe.rise_trans(jd_of(d), swe.SUN, flags, GEO, 0, 0, FL)
    if res != 0:
        raise RuntimeError(f"no sunrise for {d}")
    return t[0]


def lon(jd: float, body: int, sid: bool = True) -> float:
    return swe.calc_ut(jd, body, FL | (swe.FLG_SIDEREAL if sid else 0))[0][0] % 360


def elong(jd: float) -> float:
    return (lon(jd, swe.MOON, False) - lon(jd, swe.SUN, False)) % 360


def tithi_no(jd: float) -> int:  # 1..30
    return int(elong(jd) // 12) + 1


def tithi_name(n: int) -> str:
    if n == 15: return "Purnima"
    if n == 30: return "Amavasya"
    return ("Shukla " if n < 15 else "Krishna ") + TITHI[(n - 1) % 15]


def _new_moon_near(t: float) -> float:
    for _ in range(10):  # Newton steps on signed elongation; moon gains ~12.19 deg/day on the sun
        e = elong(t)
        t -= (e if e < 180 else e - 360) / 12.19
    return t


def last_new_moon(jd: float) -> float:
    """The new moon that began the current amanta month (strictly before jd)."""
    t = _new_moon_near(jd - elong(jd) / 12.19)
    return _new_moon_near(t - 29.53) if t > jd else t


def panchang(d: dt.date) -> dict:
    sr = sunrise(d)
    n = tithi_no(sr)
    masa = MASA[(int(lon(last_new_moon(sr), swe.SUN) // 30) + 1) % 12]
    out = {"tithi": tithi_name(n), "paksha": "Shukla" if n <= 15 else "Krishna",
           "nakshatra": NAK[int(lon(sr, swe.MOON) // (360 / 27))], "masa": masa, "coming_up": []}
    prev_sign = int(lon(sr, swe.SUN) // 30)
    for k in range(1, 8):
        day = d + dt.timedelta(days=k)
        s = sunrise(day)
        t, sign = tithi_no(s), int(lon(s, swe.SUN) // 30)
        if t in (11, 26): out["coming_up"].append({"date": day.isoformat(), "name": tithi_name(t)})
        if t in (15, 30): out["coming_up"].append({"date": day.isoformat(), "name": tithi_name(t)})
        if sign != prev_sign: out["coming_up"].append({"date": day.isoformat(), "name": RASHI[sign] + " Sankranti"})
        prev_sign = sign
    out["coming_up"] = out["coming_up"][:4]
    return out


def _test():
    # Known: 2025-11-05 Kartika Purnima; 2025-10-21 Amavasya (Diwali), amanta Ashvin.
    a = panchang(dt.date(2025, 11, 5)); assert a["tithi"] == "Purnima" and a["masa"] == "Kartika", a
    b = panchang(dt.date(2025, 10, 21)); assert b["tithi"] == "Amavasya" and b["masa"] == "Ashvin", b
    # Makar Sankranti lands Jan 14 in 2026 (in the coming_up list from Jan 8).
    c = panchang(dt.date(2026, 1, 8)); assert any(x["name"] == "Makara Sankranti" for x in c["coming_up"]), c
    # Early Dec 2026 is Krishna paksha of amanta Kartika (Kartika Purnima was Nov 24, 2026).
    e = panchang(dt.date(2026, 12, 2)); assert e["paksha"] == "Krishna" and e["masa"] == "Kartika", e
    print("OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        _test()
    else:
        d = dt.date.fromisoformat(sys.argv[1]) if sys.argv[1:] else dt.datetime.now(TZ).date()
        print(json.dumps(panchang(d), ensure_ascii=False))
