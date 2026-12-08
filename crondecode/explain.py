"""Turn a cron expression into plain English."""

from .parser import (
    parse_expression, parse_field, MONTH_NAMES, DOW_NAMES, FIELD_SPECS,
    CronParseError,
)

_ORDINALS = {
    1: "1st", 2: "2nd", 3: "3rd", 21: "21st", 22: "22nd", 23: "23rd",
    31: "31st",
}

_MONTH_BY_NUM = {v: k.title() for k, v in MONTH_NAMES.items()}
_DOW_BY_NUM = {v: k.title() for k, v in DOW_NAMES.items()}


def _ordinal(n):
    return _ORDINALS.get(n, f"{n}th")


def _join(words):
    if len(words) == 1:
        return words[0]
    return ", ".join(words[:-1]) + " and " + words[-1]


def _describe_field(text, name, minimum, maximum, names):
    """Describe one raw field string in words."""
    text = text.strip()
    if text == "*":
        return f"every {name}"
    if text.startswith("*/"):
        return f"every {text[2:]} {name}s"
    values = sorted(parse_field(text, minimum, maximum, names, name))
    if name == "month":
        words = [_MONTH_BY_NUM[v] for v in values]
    elif name == "day-of-week":
        words = [_DOW_BY_NUM[v] for v in values]
    elif name == "day-of-month":
        words = [_ordinal(v) for v in values]
    else:
        words = [str(v) for v in values]
    if len(values) == 1:
        return f"{name} {words[0]}"
    return f"{name}s {_join(words)}"


def explain_expression(expression):
    """Return a one-line English explanation of a cron expression."""
    expr = expression.strip()
    lowered = expr.lower()
    alias_note = None
    from .parser import ALIASES
    if lowered in ALIASES:
        alias_note = lowered
        expr = ALIASES[lowered]
    fields_text = expr.split()
    if len(fields_text) != 5:
        raise CronParseError(
            f"expected 5 fields, got {len(fields_text)}")
    parts = []
    for text, (name, minimum, maximum, names) in zip(fields_text, FIELD_SPECS):
        parts.append(_describe_field(text, name, minimum, maximum, names))

    minute_p, hour_p, dom_p, month_p, dow_p = parts

    time_bits = []
    time_bits.append(f"at {minute_p}" if minute_p != "every minute"
                     else "every minute")
    if hour_p != "every hour":
        time_bits.append(f"during {hour_p}")
    elif minute_p == "every minute":
        time_bits.append("of every hour")

    day_bits = []
    if dom_p != "every day-of-month":
        day_bits.append(f"on the {dom_p.replace('day-of-month ', '').replace('day-of-months ', '')}")
    if dow_p != "every day-of-week":
        day_bits.append(f"on {dow_p.replace('day-of-week ', '').replace('day-of-weeks ', '')}")
    if month_p != "every month":
        day_bits.append(f"in {month_p.replace('month ', '').replace('months ', '')}")

    sentence = "Runs " + " ".join(time_bits)
    if day_bits:
        sentence += ", " + ", ".join(day_bits)
    sentence += "."
    if alias_note:
        sentence += f" (alias {alias_note})"
    return sentence
