# Schoolvakanties Vlaanderen

A Flow Launcher plugin that shows school holidays, school-free days and public holidays for Flemish education (Vlaanderen). All dates are calculated from the official rules, so the plugin works offline and keeps working for future school years.

- **Language:** Python (standard library only, no `pip install` needed)
- **Action keyword:** `vak`

## Usage

| Query | Result |
|-------|--------|
| `vak` | Current or next holiday, school days left, upcoming free days and the next public holiday |
| `vak kerst` | Next Christmas holidays (also `herfst`, `krokus`, `pasen`, `zomer`, `hemelvaart`, `pinksteren`, `wapenstilstand`, `1 mei`) |
| `vak kerst 2027` | A holiday in a specific year |
| `vak feest` | Belgian public holidays, with whether they are school-free (also `vak feest 2027`) |
| `vak school` | First and last school day |
| `vak 2026-2027` / `vak 26-27` | Full school year |
| `vak 2027` | All holidays and free days in a calendar year |
| `vak 11/11`, `vak morgen`, `vak vrijdag`, `vak 3/4/2027` | Is there school on that day? |
| `vak alles` | Current school year |
| `vak help` | Examples |

Partial words work: `vak kers`, `vak hemel`.

Every future holiday, free day and public holiday shows the number of school days left in its title, for example `Krokusvakantie (7 dagen): over 10 weken (37 schooldagen)`. Today is counted when it is a school day. Free days that a school chooses itself are not known, so the real number can be lower.

Results always show the **official** dates. When the days off run longer because of an adjoining weekend, the subtitle adds when you are actually free, for example `vrij vanaf za 19 dec (16 dagen)` for the Christmas holidays or `vrij t.e.m. zo 9 mei (4 dagen)` for Ascension. On the weekend before a holiday, `vak` already shows *Vrijaf!*. The copied text keeps the official dates.

**Enter** copies the dates as text. The **context menu** (Shift+Enter or right arrow) offers:

- copy in full (`Kerstvakantie: maandag 21 december 2026 t.e.m. zondag 3 januari 2027`)
- copy as numbers (`Kerstvakantie: 21/12/2026 t.e.m. 03/01/2027`)
- show the whole school year
- open the official calendar on onderwijs.vlaanderen.be

## Rules used

| Period | Rule |
|--------|------|
| Herfstvakantie | 1 week from the Monday of the week of 1 November. If 1 November is a Sunday: from 2 November. |
| Wapenstilstand | 11 November |
| Kerstvakantie | 2 weeks from the Monday of the week of 25 December. If 25 December is a Saturday or Sunday: from the next Monday. |
| Krokusvakantie | 1 week from the 7th Monday before Easter |
| Paasvakantie | 2 weeks from the first Monday of April. Easter in March: from Easter Monday. Easter after 15 April: from the 2nd Monday before Easter, up to and including Easter Monday. |
| Free days | Easter Monday, 1 May, Ascension Day and the day after, Whit Monday |
| Zomervakantie | 1 July up to and including 31 August |
| First school day | 1 September. Saturday or Sunday: the next Monday. |
| Last school day | 30 June. Saturday or Sunday: the Friday before. |

11 July (Feest van de Vlaamse Gemeenschap) is listed with the public holidays, but it is not a legal public holiday.

Not included: free days that each school chooses itself (pedagogical study days, exam days and so on). The school-day counts therefore are a maximum.

## Structure

```
SchoolHolidays/
├── plugin.json
├── main.py                  # Entry point: reads the JSON-RPC request, writes the answer
├── schoolholidays/
│   ├── calendar.py          # Rules: holidays, free days, public holidays, school days
│   ├── dates.py             # Dutch date formatting and parsing
│   ├── query.py             # Search text -> result items (no Flow specifics)
│   ├── flow.py              # Flow JSON-RPC layer: results, context menu, actions
│   └── clipboard.py         # Windows clipboard via the Win32 API
├── tests/
│   └── test_calendar.py     # Checks against the official dates 2023-2024 to 2029-2030
└── Images/                  # icon, vacation, free day and public holiday icons
```

## Installation

1. Copy the `SchoolHolidays` folder to `%APPDATA%\FlowLauncher\Plugins\`.
2. Restart Flow Launcher. If Python is not configured yet, Flow Launcher offers to download it.
3. Type `vak`.

## Tests

```
cd SchoolHolidays
python -m unittest discover tests
```

The tests compare every calculated holiday with the official calendar of Onderwijs Vlaanderen for 2023-2024 up to 2029-2030. Dates further in the future follow the same rules but cannot be checked against an official list yet.
