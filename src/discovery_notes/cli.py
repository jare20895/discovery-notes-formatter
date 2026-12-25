"""Command-line entry point: discovery-notes-formatter NOTES.txt [--format markdown|json] [--out FILE]."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .parser import NotesError, parse_notes
from .render import render_json, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="discovery-notes-formatter",
        description="Format rough discovery notes into a structured Markdown summary.",
    )
    parser.add_argument(
        "notes", type=Path, help="plain-text notes file with labelled lines"
    )
    parser.add_argument(
        "--out", type=Path, help="write the summary to FILE instead of stdout"
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="output format (default: markdown)",
    )
    args = parser.parse_args(argv)
    try:
        text = args.notes.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.notes}: {exc.strerror}", file=sys.stderr)
        return 2
    try:
        notes = parse_notes(text)
        output = render_json(notes) if args.format == "json" else render_markdown(notes)
    except NotesError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        args.out.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
