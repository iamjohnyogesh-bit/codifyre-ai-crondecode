import unittest

from crondecode.parser import (
    parse_field, parse_expression, CronParseError,
)


class ParseFieldTests(unittest.TestCase):
    def test_wildcard(self):
        self.assertEqual(parse_field("*", 0, 59), set(range(60)))

    def test_single_value(self):
        self.assertEqual(parse_field("5", 0, 59), {5})

    def test_range(self):
        self.assertEqual(parse_field("1-5", 0, 59), {1, 2, 3, 4, 5})

    def test_step_on_wildcard(self):
        self.assertEqual(parse_field("*/15", 0, 59), {0, 15, 30, 45})

    def test_step_on_range(self):
        self.assertEqual(parse_field("0-10/2", 0, 59), {0, 2, 4, 6, 8, 10})

    def test_step_from_value(self):
        # "5/20" means every 20 from 5 to max
        self.assertEqual(parse_field("5/20", 0, 59), {5, 25, 45})

    def test_list(self):
        self.assertEqual(parse_field("1,15,30", 0, 59), {1, 15, 30})

    def test_month_names(self):
        self.assertEqual(parse_field("MAR-JUN", 1, 12, {"MAR": 3, "JUN": 6}), {3, 4, 5, 6})

    def test_dow_names_case_insensitive(self):
        self.assertEqual(parse_field("mon-fri", 0, 7, {"MON": 1, "FRI": 5},
                                     "day-of-week"), {1, 2, 3, 4, 5})

    def test_dow_seven_is_sunday(self):
        self.assertEqual(parse_field("7", 0, 7, None, "day-of-week"), {0})

    def test_out_of_range(self):
        with self.assertRaises(CronParseError):
            parse_field("99", 0, 59)

    def test_bad_step(self):
        with self.assertRaises(CronParseError):
            parse_field("*/0", 0, 59)

    def test_reversed_range(self):
        with self.assertRaises(CronParseError):
            parse_field("10-5", 0, 59)

    def test_garbage(self):
        with self.assertRaises(CronParseError):
            parse_field("banana", 0, 59)


class ParseExpressionTests(unittest.TestCase):
    def test_five_fields(self):
        fields, restricted = parse_expression("*/15 9-17 * * MON-FRI")
        self.assertEqual(fields["minute"], {0, 15, 30, 45})
        self.assertFalse(restricted["day-of-month"])
        self.assertTrue(restricted["day-of-week"])

    def test_alias(self):
        fields, _ = parse_expression("@daily")
        self.assertEqual(fields["minute"], {0})
        self.assertEqual(fields["hour"], {0})

    def test_wrong_field_count(self):
        with self.assertRaises(CronParseError):
            parse_expression("* * *")

    def test_unknown_alias(self):
        with self.assertRaises(CronParseError):
            parse_expression("@sometimes")


if __name__ == "__main__":
    unittest.main()
