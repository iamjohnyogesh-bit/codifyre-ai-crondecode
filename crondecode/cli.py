"""Command-line interface for crondecode."""

import argparse
import json
import sys
from datetime import datetime

from .dashboard import render_dashboard
from .explain import explain_expression
from .parser import CronParseError
from .schedule import CronSchedule


def build_arg_parser():
    p = argparse.ArgumentParser(
        prog="crondecode",
        description="Explain a cron expression and preview its next run times.")
    p.add_argument("expression", help="5-field cron expression or @daily style alias")
    p.add_argument("--next", type=int, default=5, metavar="N",
                   help="number of upcoming run times to show (default 5)")
    p.add_argument("--start", metavar="ISO_DATETIME",
                   help="start time (e.g. 2026-12-08T13:00); default: now")
    p.add_argument("--html", metavar="PATH",
                   help="write a standalone HTML dashboard to PATH")
    p.add_argument("--json", action="store_true",
                   help="print machine-readable JSON instead of text")
    return p


def main(argv=None):
    args = build_arg_parser().parse_args(argv)
    if args.next < 1:
        print("error: --next must be >= 1", file=sys.stderr)
        return 2
    start = None
    if args.start:
        try:
            start = datetime.fromisoformat(args.start)
        except ValueError:
            print(f"error: bad --start datetime: {args.start!r}", file=sys.stderr)
            return 2
    try:
        schedule = CronSchedule(args.expression)
        explanation = explain_expression(args.expression)
    except CronParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    times = schedule.next_times(count=args.next, start=start)

    if args.html:
        page = render_dashboard(args.expression, count=args.next, start=start)
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(page)
        print(f"dashboard written to {args.html}")

    if args.json:
        print(json.dumps({
            "expression": args.expression,
            "explanation": explanation,
            "next": [t.isoformat() for t in times],
        }, indent=2))
    else:
        print(f"Expression : {args.expression}")
        print(f"Meaning    : {explanation}")
        print(f"Next {len(times)} run(s):")
        for t in times:
            print(f"  {t.strftime('%a %Y-%m-%d %H:%M')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
