"""Render parsed discovery notes as Markdown."""

from __future__ import annotations

import json
from dataclasses import asdict

from .parser import DiscoveryNotes

SECTIONS = (
    ("Attendees", "attendees"),
    ("Pains", "pains"),
    ("Requirements", "requirements"),
    ("Open questions", "questions"),
    ("Next steps", "next_steps"),
    ("Unclassified notes", "unclassified"),
)


def render_markdown(notes: DiscoveryNotes) -> str:
    lines = [f"# Discovery summary: {notes.account}", "", f"Date: {notes.date}", ""]
    for title, attr in SECTIONS:
        items = getattr(notes, attr)
        lines.append(f"## {title}")
        lines.append("")
        if items:
            lines.extend(f"- {item}" for item in items)
        else:
            lines.append("- None recorded")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def render_json(notes: DiscoveryNotes) -> str:
    """Render the parsed notes as a JSON object (stable key order, UTF-8 kept)."""
    return json.dumps(asdict(notes), indent=2, ensure_ascii=False) + "\n"
