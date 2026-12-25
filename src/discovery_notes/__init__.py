"""Turn rough discovery-call notes into a structured summary for internal follow-up."""

from .parser import DiscoveryNotes, NotesError, parse_notes
from .render import render_json, render_markdown

__all__ = [
    "DiscoveryNotes",
    "NotesError",
    "parse_notes",
    "render_json",
    "render_markdown",
]
__version__ = "0.1.0"
