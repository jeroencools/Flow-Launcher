"""Dutch date formatting and parsing, without depending on the Windows locale."""
from __future__ import annotations

import re
from datetime import date, timedelta

DAYS = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
DAYS_SHORT = ["ma", "di", "wo", "do", "vr", "za", "zo"]
MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
          "augustus", "september", "oktober", "november", "december"]
MONTHS_SHORT = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]


def long(day: date) -> str:
    """maandag 21 december 2026"""
    return f"{DAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]} {day.year}"


def short(day: date, with_year: bool = True) -> str:
    """ma 21 dec 2026"""
    text = f"{DAYS_SHORT[day.weekday()]} {day.day} {MONTHS_SHORT[day.month - 1]}"
    return f"{text} {day.year}" if with_year else text


def numeric(day: date) -> str:
    """21/12/2026"""
    return f"{day.day:02d}/{day.month:02d}/{day.year}"


def span(start: date, end: date, style: str = "short") -> str:
    fmt = {"short": short, "long": long, "numeric": numeric}[style]
    if start == end:
        return fmt(start)
    if style == "short" and start.year == end.year:
        return f"{short(start, with_year=False)} t.e.m. {short(end)}"
    return f"{fmt(start)} t.e.m. {fmt(end)}"


def relative(today: date, day: date) -> str:
    delta = (day - today).days
    if delta == 0:
        return "vandaag"
    if delta == 1:
        return "morgen"
    if delta == 2:
        return "overmorgen"
    if delta == -1:
        return "gisteren"
    if delta < 0:
        return f"{-delta} dagen geleden"
    if delta <= 60:
        return f"over {delta} dagen"
    if delta <= 730:
        return f"over {round(delta / 7)} weken"
    return f"over {round(delta / 30.44)} maanden"


def plural(count: int, single: str, multiple: str) -> str:
    return f"{count} {single if count == 1 else multiple}"


_DATE = re.compile(r"^(\d{1,2})[/\-.](\d{1,2})(?:[/\-.](\d{2}|\d{4}))?$")
_WORDS = {"vandaag": 0, "nu": 0, "morgen": 1, "overmorgen": 2, "gisteren": -1}


def parse_day(text: str, today: date) -> date | None:
    """Parse 'morgen', '11/11', '25-12-2027', '3.4.27' or 'vrijdag'.

    A date without a year means the next occurrence (today included).
    A weekday name means the next such day (today included).
    """
    text = text.strip().lower()
    if text in _WORDS:
        return today + timedelta(days=_WORDS[text])
    if len(text) >= 2:
        matches = [index for index, name in enumerate(DAYS) if name.startswith(text)]
        if len(matches) == 1:
            return today + timedelta(days=(matches[0] - today.weekday()) % 7)
    match = _DATE.match(text)
    if not match:
        return None
    day_part, month_part, year_part = match.groups()
    try:
        if year_part:
            year = int(year_part) + (2000 if len(year_part) == 2 else 0)
            return date(year, int(month_part), int(day_part))
        candidate = date(today.year, int(month_part), int(day_part))
        return candidate if candidate >= today else date(today.year + 1, int(month_part), int(day_part))
    except ValueError:
        return None
