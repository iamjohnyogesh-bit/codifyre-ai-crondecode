import unittest
from datetime import datetime

from crondecode.schedule import CronSchedule


def at(y, m, d, hh, mm):
    return datetime(y, m, d, hh, mm)


class ScheduleTests(unittest.TestCase):
    def test_every_15_minutes(self):
        s = CronSchedule("*/15 * * * *")
        times = s.next_times(4, start=at(2026, 12, 8, 13, 7))
        self.assertEqual(
            times,
            [at(2026, 12, 8, 13, 15), at(2026, 12, 8, 13, 30),
             at(2026, 12, 8, 13, 45), at(2026, 12, 8, 14, 0)])

    def test_fixed_time_daily(self):
        s = CronSchedule("30 9 * * *")
        times = s.next_times(2, start=at(2026, 12, 8, 9, 30))
        self.assertEqual(
            times, [at(2026, 12, 9, 9, 30), at(2026, 12, 10, 9, 30)])

    def test_weekday_only(self):
        # 2026-12-11 is a Friday; next run should be Monday 2026-12-14
        s = CronSchedule("0 9 * * MON-FRI")
        times = s.next_times(1, start=at(2026, 12, 11, 9, 0))
        self.assertEqual(times, [at(2026, 12, 14, 9, 0)])

    def test_specific_month(self):
        s = CronSchedule("0 0 1 1 *")  # midnight Jan 1
        times = s.next_times(1, start=at(2026, 6, 15, 12, 0))
        self.assertEqual(times, [at(2027, 1, 1, 0, 0)])

    def test_dom_dow_or_semantics(self):
        # Both dom and dow restricted -> EITHER match fires.
        # "0 0 13 * MON": the 13th of the month AND every Monday.
        s = CronSchedule("0 0 13 * MON")
        times = s.next_times(3, start=at(2026, 12, 1, 0, 0))
        # Mondays: Dec 7, Dec 14, Dec 21; 13th: Dec 13
        self.assertEqual(
            times,
            [at(2026, 12, 7, 0, 0), at(2026, 12, 13, 0, 0),
             at(2026, 12, 14, 0, 0)])

    def test_start_exclusive(self):
        s = CronSchedule("0 12 * * *")
        times = s.next_times(1, start=at(2026, 12, 8, 12, 0))
        self.assertEqual(times, [at(2026, 12, 9, 12, 0)])

    def test_sunday_zero_and_seven_equivalent(self):
        a = CronSchedule("0 0 * * 0")
        b = CronSchedule("0 0 * * 7")
        start = at(2026, 12, 8, 0, 0)
        self.assertEqual(a.next_times(2, start), b.next_times(2, start))


if __name__ == "__main__":
    unittest.main()
