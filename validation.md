# Validation

Run from the project folder on Linux with Python 3.12.3. The standard library is the only dependency. `pytest` and `ruff` are not installed on this machine, so the tests use `unittest` and no lint result is reported.

## Commands Run

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
PYTHONPATH=src python3 -m discovery_notes examples/acme-call.txt
python3 -m venv <venv> && <venv>/bin/pip install .                 # fresh virtualenv, non-editable
<venv>/bin/discovery-notes-formatter examples/acme-call.txt         # installed console script
<venv>/bin/discovery-notes-formatter <noacct>.txt                   # no Account line
```

`<noacct>.txt` was written to a scratch directory outside the project with the single line `Date: 2026-01-01`.

## Input Used

`examples/acme-call.txt`: an account, a date, three attendee names with one repeated, two pains, two requirements, one question, two next steps, and two lines with no recognised label.

## Output Produced

### Tests

```
Ran 13 tests in 0.001s

OK
```

The tests cover label classification, case and bullet handling, de-duplication, unlabelled lines, empty values, missing and malformed `Account:` and `Date:`, the always-present sections, the heading, the golden summary, and CLI exit codes for invalid notes and a missing file.

### Summary (`examples/acme-call.txt`)

```
# Discovery summary: Acme Retail

Date: 2026-09-03

## Attendees

- Jane Doe (CFO)
- Raj Patel (IT lead)

## Pains

- weekly reports take a day to assemble by hand
- data arrives after the pricing decision is made

## Requirements

- SSO with Okta
- data stored in the EU

## Open questions

- what is the data retention default?

## Next steps

- send the security FAQ by Friday
- book a 30-minute technical session with Raj

## Unclassified notes

- Competitor mentioned: a spreadsheet add-in they already pay for
- Budget owner is the COO; not yet confirmed.
```

Exit status 0. `examples/expected-summary.md` matches this output; the golden test passes.

### Installed console script

`pip install .` into a fresh virtualenv succeeded. The installed `discovery-notes-formatter` printed output identical to `examples/expected-summary.md` (`diff`, no differences).

### Error case

```
<noacct>.txt -> error: missing required "Account:" line   (exit 2)
```

## Why the output is correct

- "Jane Doe (CFO)" was listed twice in the input and appears once in the output.
- Lines labelled `Pain:` and `Requirement:` appear under those headings. "Competitor mentioned:" has a label the parser does not know, so it is kept under "Unclassified notes" instead of being guessed at.
- "Budget owner is the COO" has no label, so it is unclassified. It is not dropped.

## Environment

- Python 3.12.3. The package declares `requires-python >= 3.11`, but only 3.12.3 was run here.

## Update 2026-11-24: JSON output, quoted attendees, lint, offline run

```
$ PYTHONPATH=src python3 -m unittest discover -s tests -t .
Ran 20 tests in 0.005s
OK
$ ruff check .
All checks passed!
$ ruff format --check .     (after one `ruff format .` pass)
15 files already formatted
$ PYTHONPATH=src python3 -m discovery_notes examples/acme-call.txt | diff - examples/expected-summary.md && echo GOLDEN-OK
GOLDEN-OK
$ PYTHONPATH=src python3 -m discovery_notes examples/acme-call.txt --format json | head -6
{
  "account": "Acme Retail",
  "date": "2026-09-03",
  "attendees": [
    "Jane Doe (CFO)",
    "Raj Patel (IT lead)"
$ unshare -rn sh -c '... python3 -m discovery_notes examples/acme-call.txt | diff - examples/expected-summary.md && echo OFFLINE-OK; python3 -c "socket.create_connection((\"1.1.1.1\",443),2)"'
OFFLINE-OK
OSError: [Errno 101] Network is unreachable
```

New tests: JSON output fields, JSON with `--out`, Markdown default unchanged, quoted attendee names with commas, duplicate/blank attendees, apostrophes not treated as quotes.

## Not Verified

- Python versions other than 3.12.3 and 3.13.18 (the 2026-11-24 run).
- Whether `pip install .` fetched build tools from the network.
