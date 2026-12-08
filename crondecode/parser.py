"""Parsing of standard 5-field cron expressions.

Supports: wildcards (*), steps (*/n, a-b/n, a/n), ranges (a-b),
comma-separated lists, and English month / day-of-week names
(JAN-DEC, SUN-SAT, case-insensitive). Day-of-week accepts 0-7 where
both 0 and 7 mean Sunday.

Predefined aliases (@hourly, @daily, @weekly, @monthly, @yearly,
@annually) expand to their standard 5-field equivalents.
"""

MONTH_NAMES = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}

DOW_NAMES = {
    "SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6,
}

ALIASES = {
    "@hourly": "0 * * * *",
    "@daily": "0 0 * * *",
    "@midnight": "0 0 * * *",
    "@weekly": "0 0 * * 0",
    "@monthly": "0 0 1 * *",
    "@yearly": "0 0 1 1 *",
    "@annually": "0 0 1 1 *",
}

# name, minimum, maximum, name-map (or None)
FIELD_SPECS = [
    ("minute", 0, 59, None),
    ("hour", 0, 23, None),
    ("day-of-month", 1, 31, None),
    ("month", 1, 12, MONTH_NAMES),
    ("day-of-week", 0, 7, DOW_NAMES),
]

FIELD_NAMES = [spec[0] for spec in FIELD_SPECS]


class CronParseError(ValueError):
    """Raised when a cron expression cannot be parsed."""


def _resolve(token, names):
    """Resolve a single number or name token to an int."""
    token = token.strip()
    if names and token.upper() in names:
        return names[token.upper()]
    try:
        return int(token)
    except ValueError:
        raise CronParseError(f"unrecognized value: {token!r}")


def parse_field(field, minimum, maximum, names=None, field_name="field"):
    """Expand one cron field into a sorted set of matching integers."""
    field = field.strip()
    if not field:
        raise CronParseError(f"empty {field_name}")
    values = set()
    for part in field.split(","):
        values |= _parse_part(part, minimum, maximum, names, field_name)
    if field_name == "day-of-week":
        # 0 and 7 are both Sunday
        values = {0 if v == 7 else v for v in values}
    return values


def _parse_part(part, minimum, maximum, names, field_name):
    part = part.strip()
    if not part:
        raise CronParseError(f"empty list item in {field_name}")
    if "/" in part:
        base, step_text = part.split("/", 1)
        try:
            step = int(step_text)
        except ValueError:
            raise CronParseError(f"invalid step {step_text!r} in {field_name}")
        if step < 1:
            raise CronParseError(f"step must be >= 1 in {field_name}")
    else:
        base, step = part, 1

    if base == "*":
        low, high = minimum, maximum
    elif "-" in base:
        lo_text, hi_text = base.split("-", 1)
        low = _resolve(lo_text, names)
        high = _resolve(hi_text, names)
        if low > high:
            raise CronParseError(
                f"range {base!r} in {field_name} has low > high")
    else:
        low = _resolve(base, names)
        if step > 1 or "/" in part:
            # "a/n" means a-max stepped by n
            high = maximum
        else:
            high = low

    if low < minimum or high > maximum:
        raise CronParseError(
            f"{base!r} out of range {minimum}-{maximum} in {field_name}")
    return set(range(low, high + 1, step))


def parse_expression(expression):
    """Parse a full cron expression.

    Returns (fields, restricted) where fields is a dict mapping field
    name to a sorted set of ints, and restricted is a dict with keys
    'day-of-month' and 'day-of-week' saying whether that field is
    restricted (not '*'), needed for standard dom/dow OR semantics.
    """
    expr = expression.strip()
    if not expr:
        raise CronParseError("empty expression")
    lowered = expr.lower()
    if lowered in ALIASES:
        expr = ALIASES[lowered]
    elif lowered.startswith("@"):
        raise CronParseError(f"unsupported alias: {expr!r}")

    parts = expr.split()
    if len(parts) != 5:
        raise CronParseError(
            f"expected 5 fields (minute hour dom month dow), got {len(parts)}")

    fields = {}
    for text, (name, minimum, maximum, names) in zip(parts, FIELD_SPECS):
        fields[name] = parse_field(text, minimum, maximum, names, name)
    restricted = {
        "day-of-month": parts[2] != "*",
        "day-of-week": parts[4] != "*",
    }
    return fields, restricted
