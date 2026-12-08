# crondecode

**Codifyre AI** project. Stop guessing what a cron expression does. `crondecode`
reads a standard 5-field cron expression, explains it in plain English, and
shows you the exact upcoming run times. It can also render a self-contained
HTML dashboard (dark/light theme) for any expression.

Pure Python 3.8+ standard library. No dependencies, no build step.

## Features

- Parses all standard cron syntax: `*`, lists, ranges, steps (`*/15`,
  `9-17/2`, `5/20`), month and day-of-week names (`JAN`, `MON-FRI`,
  case-insensitive), and aliases (`@hourly`, `@daily`, `@weekly`,
  `@monthly`, `@yearly`, `@annually`).
- Correct day-of-month / day-of-week **OR** semantics: when both are
  restricted, standard cron fires when *either* matches (e.g.
  `0 0 13 * MON` runs on the 13th **and** every Monday).
- Day-of-week accepts `0-7`, where both `0` and `7` are Sunday.
- Next-N run time preview with minute precision.
- Plain-English explanation of any expression.
- Standalone HTML dashboard with dark/light toggle (no server needed).
- JSON output for scripting.

## Quickstart

```bash
git clone https://github.com/iamjohnyogesh-bit/codifyre-ai-crondecode.git
cd codifyre-ai-crondecode

# Explain an expression and show the next 5 runs
python -m crondecode "*/15 9-17 * * MON-FRI"

# Preview the next 10 runs from a fixed start time
python -m crondecode "0 0 13 * MON" --next 10 --start 2026-12-01T00:00

# JSON for scripting
python -m crondecode "@daily" --json

# Generate the HTML dashboard
python -m crondecode "30 8 * * MON-FRI" --html dashboard.html
open dashboard.html   # or double-click it
```

## Sample output

```text
$ python -m crondecode "*/15 9-17 * * MON-FRI" --start 2026-12-08T08:50
Expression : */15 9-17 * * MON-FRI
Meaning    : Runs at every 15 minutes during hours 9, 10, 11, 12, 13, 14,
             15, 16 and 17, on Mon, Tue, Wed, Thu and Fri.
Next 5 run(s):
  Tue 2026-12-08 09:00
  Tue 2026-12-08 09:15
  Tue 2026-12-08 09:30
  Tue 2026-12-08 09:45
  Tue 2026-12-08 10:00
```

## Use as a library

```python
from crondecode import CronSchedule, explain_expression

schedule = CronSchedule("*/15 9-17 * * MON-FRI")
print(explain_expression("*/15 9-17 * * MON-FRI"))
for when in schedule.next_times(5):
    print(when)
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Project layout

```
crondecode/
  crondecode/
    parser.py     # field + expression parsing (steps, ranges, names, aliases)
    schedule.py   # match + next-N fire time computation
    explain.py    # plain-English explanations
    dashboard.py  # standalone HTML dashboard (dark/light)
    cli.py        # argparse CLI
  tests/          # unittest suite (parser, schedule, explain, cli)
  examples/       # sample generated dashboard
```

## License

MIT - Copyright (c) 2026 Yogesh Ramasubbu. See [LICENSE](LICENSE).
