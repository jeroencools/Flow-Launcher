"""Checks the calculated dates against the official Flemish calendar (2023-2024 to 2029-2030).

Run from the plugin folder:  python -m unittest discover tests
"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from schoolholidays import calendar as cal  # noqa: E402
from schoolholidays import query  # noqa: E402

D = date
# Source: onderwijs.vlaanderen.be, "Schoolvakanties" (start year: herfst, kerst, krokus, pasen, zomer)
OFFICIAL = {
    2023: [(D(2023, 10, 30), D(2023, 11, 5)), (D(2023, 12, 25), D(2024, 1, 7)),
           (D(2024, 2, 12), D(2024, 2, 18)), (D(2024, 4, 1), D(2024, 4, 14)),
           (D(2024, 7, 1), D(2024, 8, 31))],
    2024: [(D(2024, 10, 28), D(2024, 11, 3)), (D(2024, 12, 23), D(2025, 1, 5)),
           (D(2025, 3, 3), D(2025, 3, 9)), (D(2025, 4, 7), D(2025, 4, 21)),
           (D(2025, 7, 1), D(2025, 8, 31))],
    2025: [(D(2025, 10, 27), D(2025, 11, 2)), (D(2025, 12, 22), D(2026, 1, 4)),
           (D(2026, 2, 16), D(2026, 2, 22)), (D(2026, 4, 6), D(2026, 4, 19)),
           (D(2026, 7, 1), D(2026, 8, 31))],
    2026: [(D(2026, 11, 2), D(2026, 11, 8)), (D(2026, 12, 21), D(2027, 1, 3)),
           (D(2027, 2, 8), D(2027, 2, 14)), (D(2027, 3, 29), D(2027, 4, 11)),
           (D(2027, 7, 1), D(2027, 8, 31))],
    2027: [(D(2027, 11, 1), D(2027, 11, 7)), (D(2027, 12, 27), D(2028, 1, 9)),
           (D(2028, 2, 28), D(2028, 3, 5)), (D(2028, 4, 3), D(2028, 4, 17)),
           (D(2028, 7, 1), D(2028, 8, 31))],
    2028: [(D(2028, 10, 30), D(2028, 11, 5)), (D(2028, 12, 25), D(2029, 1, 7)),
           (D(2029, 2, 12), D(2029, 2, 18)), (D(2029, 4, 2), D(2029, 4, 15)),
           (D(2029, 7, 1), D(2029, 8, 31))],
    2029: [(D(2029, 10, 29), D(2029, 11, 4)), (D(2029, 12, 24), D(2030, 1, 6)),
           (D(2030, 3, 4), D(2030, 3, 10)), (D(2030, 4, 8), D(2030, 4, 22)),
           (D(2030, 7, 1), D(2030, 8, 31))],
}
# Ascension Thursday and Whit Monday, per school year
OFFICIAL_FREE = {
    2023: (D(2024, 5, 9), D(2024, 5, 20)), 2024: (D(2025, 5, 29), D(2025, 6, 9)),
    2025: (D(2026, 5, 14), D(2026, 5, 25)), 2026: (D(2027, 5, 6), D(2027, 5, 17)),
    2027: (D(2028, 5, 25), D(2028, 6, 5)), 2028: (D(2029, 5, 10), D(2029, 5, 21)),
    2029: (D(2030, 5, 30), D(2030, 6, 10)),
}


class OfficialDates(unittest.TestCase):
    def test_vacations(self):
        for year, expected in OFFICIAL.items():
            vacations = [(p.start, p.end) for p in cal.school_calendar(year) if p.kind == cal.Kind.VACATION]
            self.assertEqual(vacations, expected, f"schooljaar {year}-{year + 1}")

    def test_free_days(self):
        for year, (ascension, whit_monday) in OFFICIAL_FREE.items():
            periods = {p.key: p for p in cal.school_calendar(year)}
            self.assertEqual((periods["hemelvaart"].start, periods["hemelvaart"].length), (ascension, 2))
            self.assertEqual(periods["pinksteren"].start, whit_monday)
            self.assertEqual(periods["wapenstilstand"].start, D(year, 11, 11))
            self.assertEqual(periods["1mei"].start, D(year + 1, 5, 1))

    def test_easter_monday_always_free(self):
        for year in range(2000, 2100):
            monday = cal.easter_sunday(year + 1).toordinal() + 1
            self.assertIsNotNone(cal.school_period_on(D.fromordinal(monday)), year)

    def test_first_and_last_school_day(self):
        self.assertEqual(cal.first_school_day(2024), D(2024, 9, 2))   # 1 Sep = Sunday
        self.assertEqual(cal.first_school_day(2029), D(2029, 9, 3))   # 1 Sep = Saturday
        self.assertEqual(cal.first_school_day(2028), D(2028, 9, 1))   # Friday
        self.assertEqual(cal.last_school_day(2029), D(2030, 6, 28))   # 30 Jun 2030 = Sunday
        self.assertEqual(cal.last_school_day(2027), D(2028, 6, 30))   # Friday
        self.assertEqual(cal.last_school_day(2026), D(2027, 6, 30))   # Wednesday


class Queries(unittest.TestCase):
    TODAY = D(2026, 12, 3)

    def titles(self, text):
        return [item.title for item in query.search(text, self.TODAY)]

    def test_overview(self):
        first = query.search("", self.TODAY)[0]
        self.assertEqual(first.title, "Kerstvakantie over 18 dagen (12 schooldagen)")
        self.assertIn("vrij vanaf za 19 dec (16 dagen)", first.subtitle)

    def test_school_days_in_titles(self):
        kerst = query.search("kerst", self.TODAY)[0]
        self.assertTrue(kerst.title.endswith("(12 schooldagen)"), kerst.title)
        krokus = query.search("krokus", self.TODAY)[0]
        # 12 until Christmas + 20 in January (4-29 Jan) + 5 in February (1-5 Feb)
        self.assertTrue(krokus.title.endswith("(37 schooldagen)"), krokus.title)
        self.assertNotIn("schooldag", query.search("herfst 2026", self.TODAY)[0].title)

    def test_free_span(self):
        periods = {p.key: p for p in cal.school_calendar(2026)}
        self.assertEqual(cal.free_span(periods["kerst"]), (D(2026, 12, 19), D(2027, 1, 3)))
        self.assertEqual(cal.free_span(periods["hemelvaart"]), (D(2027, 5, 6), D(2027, 5, 9)))
        self.assertEqual(cal.free_span(periods["wapenstilstand"]), (D(2026, 11, 11), D(2026, 11, 11)))
        self.assertEqual(cal.free_span(periods["zomer"]), (D(2027, 7, 1), D(2027, 8, 31)))

    def test_weekend_before_vacation(self):
        first = query.search("", D(2026, 12, 19))[0]
        self.assertEqual(first.title, "Vrijaf! Kerstvakantie begint overmorgen")
        self.assertIn("terug naar school: ma 4 jan 2027", first.subtitle)

    def test_during_vacation(self):
        first = query.search("", D(2026, 12, 30))[0]
        self.assertEqual(first.title, "Kerstvakantie: nog 5 vrije dagen")
        self.assertIn("ma 4 jan 2027", first.subtitle)

    def test_keywords(self):
        self.assertTrue(self.titles("kers")[0].startswith("Kerstvakantie"))
        self.assertEqual(len(query.search("pasen 2028", self.TODAY)), 1)
        self.assertTrue(self.titles("feest")[0].startswith("Kerstmis"))

    def test_day(self):
        self.assertIn("geen school", self.titles("11/11")[0])
        self.assertIn("schooldag", self.titles("vrijdag")[0])
        self.assertIn("weekend", query.search("za", self.TODAY)[0].subtitle)

    def test_views_do_not_crash(self):
        for text in ["", "2026-2027", "26-27", "2027", "school", "alles", "help", "zomer",
                     "hemel", "1 mei", "feest 2027", "xyz", "31/02", "morgen"]:
            self.assertTrue(query.search(text, self.TODAY), text)


if __name__ == "__main__":
    unittest.main()
