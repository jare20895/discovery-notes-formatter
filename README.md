# discovery-notes-formatter

`discovery-notes-formatter` is a small Python library and command-line tool that turns rough discovery-call notes into a structured Markdown summary for internal follow-up. You write notes as plain text with a few labelled lines. The tool groups them into sections: attendees, pains, requirements, open questions, and next steps. Lines it does not recognise go under "Unclassified notes", so nothing is lost.

It uses only the Python standard library and makes no network requests.

## Requirements

- Python 3.11 or later.

## Notes format

```text
Account: Acme Retail
Date: 2026-09-03
Attendees: Jane Doe (CFO), Raj Patel (IT lead)
Pain: weekly reports take a day to assemble by hand
Requirement: SSO with Okta
Question: what is the data retention default?
Next: send the security FAQ by Friday
Budget owner is the COO; not yet confirmed.
```

- `Account:` and `Date:` are required. `Date:` must be `YYYY-MM-DD`.
- Labels are case-insensitive. Lines may start with `-` or `*`.
- `Pain:`, `Requirement:`, `Question:`, and `Next:` may repeat. Repeated values are removed, keeping the first.
- `Attendees:` is split on commas. Wrap a name in double quotes to keep a comma inside it: `Attendees: "Doe, Jane", Raj Patel`.
- Any other line is kept under "Unclassified notes", in order.

## Usage

```bash
PYTHONPATH=src python3 -m discovery_notes NOTES.txt [--format markdown|json] [--out FILE]
```

Or install and use the console script:

```bash
pip install .
discovery-notes-formatter NOTES.txt [--format markdown|json] [--out FILE]
```

Run the bundled example:

```bash
PYTHONPATH=src python3 -m discovery_notes examples/acme-call.txt
```

`examples/expected-summary.md` is the output for that example.

`--format json` prints the parsed fields as a JSON object (`account`, `date`, `attendees`, `pains`, `requirements`, `questions`, `next_steps`, `unclassified`) for use by other tools. `render_json(notes)` does the same from Python.

Library use:

```python
from discovery_notes import parse_notes, render_markdown

notes = parse_notes(open("acme-call.txt", encoding="utf-8").read())
print(render_markdown(notes))
```

## Errors

Missing `Account:` or `Date:`, or a malformed date, exits with status 2 and a message that names the problem.

## Limits

- The parser does not understand meaning. A pain written without a `Pain:` label is kept as unclassified text, not as a pain.
- Commas inside an unquoted attendee name split it into two entries; quote the name to avoid this.
- Output is Markdown (default) or JSON.
- The plan mentioned a Python CLI with typer or argparse. This project uses argparse, which the plan allows.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
```

## Lint

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check .
```

## License

MIT. See `LICENSE`.
