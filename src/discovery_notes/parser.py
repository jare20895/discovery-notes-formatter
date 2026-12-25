"""Parse plain-text discovery notes with labelled lines.

Recognised labels (case-insensitive, followed by a colon):
  Account, Date, Attendees, Pain, Requirement, Question, Next

Account and Date are required and Date must be YYYY-MM-DD. Every other line is
kept in order under "unclassified" so no note is lost. Attendees are split on
commas; wrap a name in double quotes to keep a comma inside it. Repeated values are
removed while keeping the first occurrence.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field

LABELS = {
    "pain": "pains",
    "requirement": "requirements",
    "question": "questions",
    "next": "next_steps",
}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LABEL_LINE = re.compile(r"^\s*(?:[-*]\s+)?([A-Za-z]+)\s*:\s*(.*?)\s*$")


class NotesError(ValueError):
    """Raised when required fields are missing or malformed. The message says what to fix."""


@dataclass
class DiscoveryNotes:
    account: str
    date: str
    attendees: list[str] = field(default_factory=list)
    pains: list[str] = field(default_factory=list)
    requirements: list[str] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    unclassified: list[str] = field(default_factory=list)


def _add_unique(items: list[str], value: str) -> None:
    if value and value not in items:
        items.append(value)


def _split_attendees(value: str) -> list[str]:
    """Split on commas; a name in double quotes may contain commas ("Doe, Jane")."""
    try:
        row = next(csv.reader([value], skipinitialspace=True), [])
    except csv.Error as exc:
        raise NotesError(f'"Attendees:" line could not be read: {exc}') from exc
    return [name.strip() for name in row if name.strip()]


def parse_notes(text: str) -> DiscoveryNotes:
    account = ""
    date = ""
    attendees: list[str] = []
    buckets: dict[str, list[str]] = {name: [] for name in LABELS.values()}
    unclassified: list[str] = []

    for raw in text.splitlines():
        if not raw.strip():
            continue
        match = LABEL_LINE.match(raw)
        label = match.group(1).lower() if match else ""
        value = match.group(2) if match else ""
        if label == "account":
            account = value
        elif label == "date":
            date = value
        elif label == "attendees":
            for name in _split_attendees(value):
                _add_unique(attendees, name)
        elif label in LABELS:
            _add_unique(buckets[LABELS[label]], value)
        else:
            _add_unique(unclassified, raw.strip().lstrip("-* ").strip())

    if not account:
        raise NotesError('missing required "Account:" line')
    if not date:
        raise NotesError('missing required "Date:" line')
    if not DATE.match(date):
        raise NotesError(f'"Date:" must be YYYY-MM-DD; got "{date}"')
    return DiscoveryNotes(
        account=account,
        date=date,
        attendees=attendees,
        pains=buckets["pains"],
        requirements=buckets["requirements"],
        questions=buckets["questions"],
        next_steps=buckets["next_steps"],
        unclassified=unclassified,
    )
