import unittest

from crondecode.explain import explain_expression


class ExplainTests(unittest.TestCase):
    def test_every_15_minutes(self):
        text = explain_expression("*/15 * * * *").lower()
        self.assertIn("every 15 minutes", text)

    def test_weekdays(self):
        text = explain_expression("0 9 * * MON-FRI")
        self.assertIn("Mon", text)
        self.assertIn("Fri", text)

    def test_alias_label(self):
        text = explain_expression("@daily")
        self.assertIn("@daily", text)

    def test_month_name(self):
        text = explain_expression("0 0 1 JAN *")
        self.assertIn("Jan", text)

    def test_ordinal(self):
        text = explain_expression("0 0 1 * *")
        self.assertIn("1st", text)


if __name__ == "__main__":
    unittest.main()
