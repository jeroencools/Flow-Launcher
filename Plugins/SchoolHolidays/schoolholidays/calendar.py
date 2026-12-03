"""Rules for school holidays, school-free days and public holidays in Flanders.

Everything is calculated from fixed rules, so the plugin needs no internet
connection and keeps working for future school years.

Sources:
- Onderwijs Vlaanderen, "Schoolvakanties" (official dates 2023-2024 up to 2029-2030)
- Regulation on the organisation of the school year (rules below)

Rules (Flemish education):
- Herfstvakantie: 1 week, starts on the Monday of the week of 1 November.
  If 1 November is a Sunday, it starts on 2 November.
- Kerstvakantie: 2 weeks, starts on the Monday of the week of 25 December.
  If 25 December is a Saturday or Sunday, it starts on the next Monday.
- Krokusvakantie: 1 week, starts on the 7th Monday before Easter.
- Paasvakantie: 2 weeks, starts on the first Monday of April.
  Easter in March: starts on Easter Monday.
  Easter after 15 April: starts on the 2nd Monday before Easter (and ends on Easter Monday).
- Zomervakantie: 1 July up to and including 31 August.
- Free days: 11 November, Easter Monday, 1 May, Ascension Day and the day after,
  Whit Monday.
- First school day: 1 September (Saturday or Sunday: the next Monday).
- Last school day: 30 June (Saturday or Sunday: the Friday before).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from functools import lru_cache


class Kind(str, Enum):
    VACATION = "schoolvakantie"
    FREE_DAY = "vrije dag"
    PUBLIC_HOLIDAY = "wettelijke feestdag"
    SCHOOL_YEAR = "schooljaar"


@dataclass(frozen=True)
class Period:
    key: str
    name: str
    start: date
    end: date
    kind: Kind
    note: str = ""

    def contains(self, day: date) -> bool:
        return self.start <= day <= self.end

    @property
    def length(self) -> int:
        return (self.end - self.start).days + 1


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def easter_sunday(year: int) -> date:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def monday_of_week(day: date) -> date:
    return day - timedelta(days=day.weekday())


def next_monday(day: date) -> date:
    return day + timedelta(days=7 - day.weekday())


def first_monday_of(year: int, month: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(7 - first.weekday()) % 7)


def school_year_of(day: date) -> int:
    """Start year of the school year that contains this day (1 Sep - 31 Aug)."""
    return day.year if day.month >= 9 else day.year - 1


# ---------------------------------------------------------------------------
# School holidays
# ---------------------------------------------------------------------------

def autumn_break(year: int) -> Period:
    nov1 = date(year, 11, 1)
    start = nov1 + timedelta(days=1) if nov1.weekday() == 6 else monday_of_week(nov1)
    return Period("herfst", "Herfstvakantie", start, start + timedelta(days=6), Kind.VACATION)


def christmas_break(year: int) -> Period:
    xmas = date(year, 12, 25)
    start = next_monday(xmas) if xmas.weekday() >= 5 else monday_of_week(xmas)
    return Period("kerst", "Kerstvakantie", start, start + timedelta(days=13), Kind.VACATION)


def carnival_break(year: int) -> Period:
    start = easter_sunday(year) - timedelta(days=48)
    return Period("krokus", "Krokusvakantie", start, start + timedelta(days=6), Kind.VACATION)


def easter_break(year: int) -> Period:
    easter = easter_sunday(year)
    easter_monday = easter + timedelta(days=1)
    if easter.month == 3:
        start, end = easter_monday, easter_monday + timedelta(days=13)
    elif easter > date(year, 4, 15):
        start, end = easter_monday - timedelta(days=14), easter_monday
    else:
        start = first_monday_of(year, 4)
        end = start + timedelta(days=13)
    return Period("pasen", "Paasvakantie", start, end, Kind.VACATION,
                  note=f"paasmaandag {easter_monday.day}/{easter_monday.month}")


def summer_break(year: int) -> Period:
    return Period("zomer", "Zomervakantie", date(year, 7, 1), date(year, 8, 31), Kind.VACATION)


def first_school_day(start_year: int) -> date:
    day = date(start_year, 9, 1)
    return next_monday(day) if day.weekday() >= 5 else day


def last_school_day(start_year: int) -> date:
    day = date(start_year + 1, 6, 30)
    return day - timedelta(days=day.weekday() - 4) if day.weekday() >= 5 else day


@lru_cache(maxsize=32)
def school_calendar(start_year: int) -> tuple[Period, ...]:
    """All school holidays and school-free days of school year start_year-(start_year+1)."""
    end_year = start_year + 1
    easter = easter_sunday(end_year)
    easter_monday = easter + timedelta(days=1)
    ascension = easter + timedelta(days=39)
    whit_monday = easter + timedelta(days=50)
    paas = easter_break(end_year)

    periods = [
        autumn_break(start_year),
        Period("wapenstilstand", "Wapenstilstand", date(start_year, 11, 11),
               date(start_year, 11, 11), Kind.FREE_DAY),
        christmas_break(start_year),
        carnival_break(end_year),
        paas,
        Period("1mei", "Dag van de Arbeid", date(end_year, 5, 1), date(end_year, 5, 1), Kind.FREE_DAY),
        Period("hemelvaart", "Hemelvaart", ascension, ascension + timedelta(days=1), Kind.FREE_DAY,
               note="deeltijds kunstonderwijs: enkel donderdag"),
        Period("pinksteren", "Pinkstermaandag", whit_monday, whit_monday, Kind.FREE_DAY),
        summer_break(end_year),
    ]
    if not paas.contains(easter_monday):
        periods.append(Period("paasmaandag", "Paasmaandag", easter_monday, easter_monday, Kind.FREE_DAY))
    return tuple(sorted(periods, key=lambda p: p.start))


# ---------------------------------------------------------------------------
# Public holidays (Belgium)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=32)
def public_holidays(year: int) -> tuple[Period, ...]:
    easter = easter_sunday(year)

    def one(key: str, name: str, day: date, note: str = "") -> Period:
        return Period(key, name, day, day, Kind.PUBLIC_HOLIDAY, note)

    holidays = [
        one("nieuwjaar", "Nieuwjaar", date(year, 1, 1)),
        one("paasmaandag", "Paasmaandag", easter + timedelta(days=1)),
        one("1mei", "Dag van de Arbeid", date(year, 5, 1)),
        one("hemelvaart", "O.L.H. Hemelvaart", easter + timedelta(days=39)),
        one("pinksteren", "Pinkstermaandag", easter + timedelta(days=50)),
        one("11juli", "Feest van de Vlaamse Gemeenschap", date(year, 7, 11),
            note="geen wettelijke feestdag, wel vrij voor Vlaamse overheid"),
        one("21juli", "Nationale feestdag", date(year, 7, 21)),
        one("15aug", "O.L.V. Hemelvaart", date(year, 8, 15)),
        one("allerheiligen", "Allerheiligen", date(year, 11, 1)),
        one("wapenstilstand", "Wapenstilstand", date(year, 11, 11)),
        one("kerstmis", "Kerstmis", date(year, 12, 25)),
    ]
    return tuple(holidays)


# ---------------------------------------------------------------------------
# Lookups
# ---------------------------------------------------------------------------

def periods_around(day: date, years_ahead: int = 1) -> list[Period]:
    """School periods of the current school year and the following ones."""
    start = school_year_of(day)
    result: list[Period] = []
    for year in range(start - 1, start + years_ahead + 1):
        result.extend(school_calendar(year))
    return sorted(result, key=lambda p: p.start)


def school_period_on(day: date) -> Period | None:
    for period in school_calendar(school_year_of(day)):
        if period.contains(day):
            return period
    return None


def public_holiday_on(day: date) -> Period | None:
    for holiday in public_holidays(day.year):
        if holiday.contains(day):
            return holiday
    return None


def is_school_day(day: date) -> bool:
    if day.weekday() >= 5:
        return False
    year = school_year_of(day)
    if not first_school_day(year) <= day <= last_school_day(year):
        return False
    return school_period_on(day) is None


def count_school_days(start: date, end_exclusive: date) -> int:
    days = (end_exclusive - start).days
    return sum(1 for n in range(max(days, 0)) if is_school_day(start + timedelta(days=n)))


def next_school_day(after: date) -> date:
    return _walk_to_school_day(after, +1)


def previous_school_day(before: date) -> date:
    return _walk_to_school_day(before, -1)


def _walk_to_school_day(origin: date, step: int) -> date:
    day = origin + timedelta(days=step)
    for _ in range(400):
        if is_school_day(day):
            return day
        day += timedelta(days=step)
    raise ValueError("no school day found")


def free_span(period: Period) -> tuple[date, date]:
    """The days without school around a period, including adjoining weekends.

    Example: Kerstvakantie 2026 officially runs Mon 21 Dec - Sun 3 Jan,
    but there is no school from Sat 19 Dec onwards.
    """
    return (previous_school_day(period.start) + timedelta(days=1),
            next_school_day(period.end) - timedelta(days=1))
