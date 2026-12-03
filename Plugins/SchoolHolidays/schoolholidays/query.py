"""Turns a search string into a list of plain result items (no Flow specifics here)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from . import calendar as cal
from . import dates
from .calendar import Kind, Period

# Search words per school period key. Matching is by prefix, so "kers" finds "kerst".
ALIASES: dict[str, tuple[str, ...]] = {
    "herfst": ("herfst", "herfstvakantie", "allerheiligen"),
    "wapenstilstand": ("wapenstilstand",),
    "kerst": ("kerst", "kerstvakantie", "kerstmis", "winter"),
    "krokus": ("krokus", "krokusvakantie", "carnaval"),
    "pasen": ("pasen", "paas", "paasvakantie", "lente"),
    "paasmaandag": ("paasmaandag",),
    "1mei": ("1 mei", "dag van de arbeid", "arbeid"),
    "hemelvaart": ("hemelvaart",),
    "pinksteren": ("pinksteren", "pinkstermaandag"),
    "zomer": ("zomer", "zomervakantie", "grote vakantie"),
}
COMMANDS: dict[str, tuple[str, ...]] = {
    "feest": ("feest", "feestdag", "feestdagen"),
    "school": ("school", "schooljaar", "eerste schooldag", "laatste schooldag", "start"),
    "alles": ("alles", "lijst", "overzicht"),
    "help": ("help", "?"),
}

_SCHOOL_YEAR = re.compile(r"^(\d{2}|\d{4})\s*[-/]\s*(\d{2}|\d{4})$")
_YEAR = re.compile(r"^\d{4}$")


@dataclass
class Item:
    title: str
    subtitle: str
    copy_text: str
    period: Period | None = None
    school_year: int | None = None
    change_query: str | None = None  # when set, Enter changes the query instead of copying
    tags: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------

def _label(period: Period) -> str:
    if period.kind == Kind.VACATION:
        return f"{period.name} ({dates.plural(period.length, 'dag', 'dagen')})"
    return period.name


def _has_weekday(period: Period) -> bool:
    return any((period.start + timedelta(days=n)).weekday() < 5 for n in range(period.length))


def _free_text(period: Period) -> str:
    """'vrij za 19 dec t.e.m. zo 3 jan 2027 (16 dagen)' when the free days run longer than the official period."""
    if period.kind == Kind.PUBLIC_HOLIDAY:
        return ""
    if not _has_weekday(period):
        return "valt in het weekend"
    start, end = cal.free_span(period)
    if (start, end) == (period.start, period.end):
        return ""
    days = (end - start).days + 1
    if end == period.end:
        return f"vrij vanaf {dates.short(start, with_year=False)} ({days} dagen)"
    if start == period.start:
        return f"vrij t.e.m. {dates.short(end, with_year=False)} ({days} dagen)"
    return f"vrij {dates.span(start, end)} ({days} dagen)"


def free_period_on(day: date) -> Period | None:
    """The school period whose free days (weekends included) contain this day."""
    if cal.is_school_day(day):
        return None
    for period in cal.periods_around(day):
        if _has_weekday(period):
            start, end = cal.free_span(period)
            if start <= day <= end:
                return period
    return None


def _school_days_until(day: date, today: date) -> str:
    """' (44 schooldagen)' for a future day, empty otherwise. Today is counted."""
    if day <= today:
        return ""
    count = cal.count_school_days(today, day)
    return f" ({dates.plural(count, 'schooldag', 'schooldagen')})"


def _period_item(period: Period, today: date) -> Item:
    parts = [dates.span(period.start, period.end), _free_text(period), period.note]
    if period.contains(today):
        status = "nu bezig" if period.length > 1 else "vandaag"
    elif period.end < today:
        status = "voorbij"
    else:
        status = dates.relative(today, period.start)
    return Item(
        title=f"{_label(period)}: {status}{_school_days_until(period.start, today)}",
        subtitle=" | ".join(part for part in parts if part),
        copy_text=f"{period.name}: {dates.span(period.start, period.end, 'long')}",
        period=period,
        school_year=cal.school_year_of(period.start),
    )


def _matches(text: str, words: tuple[str, ...]) -> bool:
    return len(text) >= 2 and any(word.startswith(text) for word in words)


def _school_year_label(start_year: int) -> str:
    return f"{start_year}-{start_year + 1}"


def _current_school_year(today: date) -> int:
    year = cal.school_year_of(today)
    return year + 1 if today > cal.last_school_day(year) else year


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

def overview(today: date) -> list[Item]:
    items: list[Item] = []
    upcoming = [p for p in cal.periods_around(today) if p.end >= today]
    current = free_period_on(today)

    if current:
        free_start, free_end = cal.free_span(current)
        left = (free_end - today).days + 1
        back = free_end + timedelta(days=1)
        if today < current.start:
            title = f"Vrijaf! {current.name} begint {dates.relative(today, current.start)}"
        else:
            title = f"{current.name}: nog {dates.plural(left, 'vrije dag', 'vrije dagen')}"
        items.append(Item(
            title=title,
            subtitle=(f"officieel {dates.span(current.start, current.end)} | "
                      f"terug naar school: {dates.short(back)}"),
            copy_text=f"{current.name}: {dates.span(current.start, current.end, 'long')}",
            period=current, school_year=cal.school_year_of(current.start),
        ))
        upcoming = [p for p in upcoming if p is not current]
    else:
        nxt = next(p for p in upcoming if p.kind == Kind.VACATION)
        free_start, free_end = cal.free_span(nxt)
        school_days = cal.count_school_days(today, nxt.start)
        last = cal.previous_school_day(nxt.start)
        items.append(Item(
            title=(f"{nxt.name} {dates.relative(today, nxt.start)} "
                   f"({dates.plural(school_days, 'schooldag', 'schooldagen')})"),
            subtitle=(f"{dates.span(nxt.start, nxt.end)} | laatste schooldag "
                      f"{dates.short(last, with_year=False)}, vrij vanaf "
                      f"{dates.short(free_start, with_year=False)} ({(free_end - free_start).days + 1} dagen)"),
            copy_text=f"{nxt.name}: {dates.span(nxt.start, nxt.end, 'long')}",
            period=nxt, school_year=cal.school_year_of(nxt.start),
        ))
        upcoming = [p for p in upcoming if p is not nxt]

    items.extend(_period_item(p, today) for p in upcoming[:6])

    holiday = next(h for h in _public_holidays_from(today) if h.start >= today)
    items.append(Item(
        title=(f"Volgende feestdag: {holiday.name}, {dates.relative(today, holiday.start)}"
               f"{_school_days_until(holiday.start, today)}"),
        subtitle=dates.long(holiday.start) + (f" | {holiday.note}" if holiday.note else ""),
        copy_text=f"{holiday.name}: {dates.long(holiday.start)}",
        period=holiday, change_query="feest",
    ))
    return items


def _public_holidays_from(today: date, count: int = 12) -> list[Period]:
    found: list[Period] = []
    year = today.year
    while len(found) < count:
        found.extend(h for h in cal.public_holidays(year) if h.start >= today)
        year += 1
    return found[:count]


def public_holidays_view(today: date, year: int | None) -> list[Item]:
    holidays = list(cal.public_holidays(year)) if year else _public_holidays_from(today, 11)
    items = []
    for holiday in holidays:
        school = cal.school_period_on(holiday.start)
        if holiday.start.weekday() >= 5:
            info = "valt in het weekend"
        elif school:
            info = f"schoolvrij ({school.name})"
        else:
            info = "geen schoolvrije dag"
        note = f" | {holiday.note}" if holiday.note else ""
        status = dates.relative(today, holiday.start) if holiday.start >= today else "voorbij"
        items.append(Item(
            title=f"{holiday.name}: {status}{_school_days_until(holiday.start, today)}",
            subtitle=f"{dates.long(holiday.start)} | {info}{note}",
            copy_text=f"{holiday.name}: {dates.long(holiday.start)}",
            period=holiday,
        ))
    return items


def school_year_view(start_year: int, today: date) -> list[Item]:
    first = cal.first_school_day(start_year)
    last = cal.last_school_day(start_year)
    label = _school_year_label(start_year)
    total = cal.count_school_days(first, last + timedelta(days=1))
    items = [Item(
        title=f"Schooljaar {label}",
        subtitle=(f"eerste schooldag {dates.short(first)} | laatste schooldag {dates.short(last)} | "
                  f"{total} schooldagen (zonder door de school gekozen vrije dagen)"),
        copy_text=f"Schooljaar {label}: {dates.long(first)} t.e.m. {dates.long(last)}",
        school_year=start_year,
    )]
    items.extend(_period_item(p, today) for p in cal.school_calendar(start_year))
    return items


def first_last_view(today: date) -> list[Item]:
    year = _current_school_year(today)
    items = []
    for start_year in (year, year + 1):
        first = cal.first_school_day(start_year)
        last = cal.last_school_day(start_year)
        for label, day in (("Eerste schooldag", first), ("Laatste schooldag", last)):
            status = dates.relative(today, day) if day >= today else "voorbij"
            items.append(Item(
                title=f"{label} {_school_year_label(start_year)}: {status}",
                subtitle=dates.long(day),
                copy_text=f"{label} {_school_year_label(start_year)}: {dates.long(day)}",
                school_year=start_year,
            ))
    return items


def calendar_year_view(year: int, today: date) -> list[Item]:
    periods = [p for start in (year - 1, year) for p in cal.school_calendar(start)
               if p.start.year == year or p.end.year == year]
    return [_period_item(p, today) for p in periods]


def keyword_view(key: str, today: date, year: int | None) -> list[Item]:
    if year:
        candidates = [*cal.school_calendar(year - 1), *cal.school_calendar(year)]
        periods = [p for p in candidates if p.key == key and p.start.year == year]
    else:
        periods = [p for p in cal.periods_around(today, years_ahead=3)
                   if p.key == key and p.end >= today][:3]
    return [_period_item(p, today) for p in periods]


def day_view(day: date, today: date) -> list[Item]:
    period = cal.school_period_on(day)
    holiday = cal.public_holiday_on(day)
    year = cal.school_year_of(day)
    if cal.is_school_day(day):
        verdict, reason = "schooldag", "gewone lesdag (tenzij de school zelf een vrije dag koos)"
    elif period:
        reason = period.name if period.length == 1 else f"{period.name} ({dates.span(period.start, period.end)})"
        verdict = "geen school"
    elif day.weekday() >= 5:
        verdict, reason = "geen school", "weekend"
        around = free_period_on(day)
        if around:
            free_start, free_end = cal.free_span(around)
            reason += f", vrij {dates.span(free_start, free_end)} ({around.name})"
    elif day < cal.first_school_day(year):
        verdict, reason = "geen school", f"schooljaar start {dates.short(cal.first_school_day(year))}"
    else:
        verdict, reason = "geen school", "na de laatste schooldag"
    if holiday and not (period and period.name == holiday.name):
        reason += f" | {holiday.name} ({holiday.kind.value})"
    elif holiday:
        reason += f" ({holiday.kind.value})"
    return [Item(
        title=f"{dates.long(day).capitalize()}: {verdict}",
        subtitle=f"{reason} | {dates.relative(today, day)}",
        copy_text=f"{dates.long(day)}: {verdict} ({reason})",
        period=period, school_year=year,
    )]


def help_view() -> list[Item]:
    examples = [
        ("", "Volgende vakantie, aantal schooldagen en komende vrije dagen"),
        ("kerst", "Kerstvakantie (ook: herfst, krokus, pasen, zomer, hemelvaart, ...)"),
        ("kerst 2027", "Een vakantie in een bepaald jaar"),
        ("feest", "Wettelijke feestdagen (ook: feest 2027)"),
        ("school", "Eerste en laatste schooldag"),
        ("2026-2027", "Volledig schooljaar"),
        ("2027", "Alle vakanties en vrije dagen in een kalenderjaar"),
        ("11/11", "Is er school op een datum? (ook: morgen, vrijdag, 3/4/2027)"),
    ]
    return [Item(title=f"vak {q}".strip(), subtitle=text, copy_text="", change_query=q)
            for q, text in examples]


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def search(text: str, today: date | None = None) -> list[Item]:
    today = today or date.today()
    text = " ".join(text.lower().split())
    if not text:
        return overview(today)

    match = _SCHOOL_YEAR.match(text)
    if match:  # "2026-2027" or "26-27", but not a date such as "11/11"
        start, end = (int(part) % 100 for part in match.groups())
        if end == (start + 1) % 100:
            return school_year_view(2000 + start, today)
    if _YEAR.match(text):
        return calendar_year_view(int(text), today)

    day = dates.parse_day(text, today)
    if day:
        return day_view(day, today)

    words = text.split(" ")
    year = int(words[-1]) if len(words) > 1 and _YEAR.match(words[-1]) else None
    term = " ".join(words[:-1]) if year else text

    if _matches(term, COMMANDS["help"]):
        return help_view()
    if _matches(term, COMMANDS["feest"]):
        return public_holidays_view(today, year)
    if _matches(term, COMMANDS["school"]):
        return first_last_view(today)
    if _matches(term, COMMANDS["alles"]):
        return school_year_view(year or _current_school_year(today), today)

    items: list[Item] = []
    for key, words_for_key in ALIASES.items():
        if _matches(term, words_for_key):
            items.extend(keyword_view(key, today, year))
    if items:
        return items
    return [Item(
        title=f"Niets gevonden voor '{text}'",
        subtitle="Kies hieronder een voorbeeld, of typ 'vak help'",
        copy_text="",
    )] + help_view()
