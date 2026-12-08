"""Compute upcoming fire times for a parsed cron expression."""

from datetime import datetime, timedelta

from .parser import parse_expression

# Stop searching after this many days (handles impossible combos like
# "0 0 31 2 *" -> 31 February never happens).
MAX_SEARCH_DAYS = 366 * 4


class CronSchedule:
    """A compiled cron expression that can answer 'when does it run next?'."""

    def __init__(self, expression):
        self.expression = expression.strip()
        self.fields, self.restricted = parse_expression(self.expression)

    def matches(self, dt):
        """True when datetime dt is a fire time (minute precision)."""
        if dt.minute not in self.fields["minute"]:
            return False
        if dt.hour not in self.fields["hour"]:
            return False
        if dt.month not in self.fields["month"]:
            return False
        dom_match = dt.day in self.fields["day-of-month"]
        # Python weekday(): Monday=0..Sunday=6; cron: Sunday=0..Saturday=6
        cron_dow = (dt.weekday() + 1) % 7
        dow_match = cron_dow in self.fields["day-of-week"]
        if self.restricted["day-of-month"] and self.restricted["day-of-week"]:
            # Standard cron: when both are restricted, EITHER match fires
            if not (dom_match or dow_match):
                return False
        else:
            if not (dom_match and dow_match):
                return False
        return True

    def next_times(self, count=5, start=None):
        """Return the next `count` fire datetimes strictly after `start`."""
        if start is None:
            start = datetime.now()
        # Truncate to the minute, then start from the following minute
        cursor = start.replace(second=0, microsecond=0) + timedelta(minutes=1)
        deadline = cursor + timedelta(days=MAX_SEARCH_DAYS)
        results = []
        while cursor < deadline and len(results) < count:
            if self.matches(cursor):
                results.append(cursor)
            cursor += timedelta(minutes=1)
        return results
