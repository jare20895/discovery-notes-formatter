import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from discovery_notes import NotesError, parse_notes, render_markdown
from discovery_notes.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "acme-call.txt"
MINIMAL = "Account: Acme\nDate: 2026-09-03\n"


class ParseTests(unittest.TestCase):
    def test_example_fields_are_classified(self):
        notes = parse_notes(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(notes.account, "Acme Retail")
        self.assertEqual(notes.date, "2026-09-03")
        self.assertEqual(len(notes.pains), 2)
        self.assertEqual(len(notes.requirements), 2)
        self.assertEqual(notes.questions, ["what is the data retention default?"])
        self.assertEqual(len(notes.next_steps), 2)

    def test_labels_are_case_insensitive_and_bullets_are_stripped(self):
        notes = parse_notes(MINIMAL + "- PAIN: slow exports\n* requirement: SSO\n")
        self.assertEqual(notes.pains, ["slow exports"])
        self.assertEqual(notes.requirements, ["SSO"])

    def test_repeated_values_are_removed_keeping_first(self):
        notes = parse_notes(MINIMAL + "Pain: a\nPain: b\nPain: a\nAttendees: X, Y, X\n")
        self.assertEqual(notes.pains, ["a", "b"])
        self.assertEqual(notes.attendees, ["X", "Y"])

    def test_unlabelled_lines_are_kept_not_dropped(self):
        notes = parse_notes(
            MINIMAL + "Budget owner is the COO\nCompetitor: spreadsheet add-in\n"
        )
        self.assertEqual(
            notes.unclassified,
            ["Budget owner is the COO", "Competitor: spreadsheet add-in"],
        )

    def test_empty_labelled_value_is_ignored(self):
        notes = parse_notes(MINIMAL + "Pain:\n")
        self.assertEqual(notes.pains, [])

    def test_missing_account_is_rejected(self):
        with self.assertRaisesRegex(NotesError, 'missing required "Account:" line'):
            parse_notes("Date: 2026-09-03\n")

    def test_missing_date_is_rejected(self):
        with self.assertRaisesRegex(NotesError, 'missing required "Date:" line'):
            parse_notes("Account: Acme\n")

    def test_bad_date_is_rejected_with_the_value(self):
        with self.assertRaisesRegex(NotesError, 'must be YYYY-MM-DD; got "03/09/2026"'):
            parse_notes("Account: Acme\nDate: 03/09/2026\n")


class RenderTests(unittest.TestCase):
    def test_every_section_appears_even_when_empty(self):
        out = render_markdown(parse_notes(MINIMAL))
        for title in (
            "Attendees",
            "Pains",
            "Requirements",
            "Open questions",
            "Next steps",
            "Unclassified notes",
        ):
            self.assertIn(f"## {title}", out)
        self.assertEqual(out.count("- None recorded"), 6)

    def test_heading_uses_account_name(self):
        self.assertTrue(
            render_markdown(parse_notes(MINIMAL)).startswith(
                "# Discovery summary: Acme\n"
            )
        )


class CliTests(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def test_example_matches_golden(self):
        code, out, _ = self.run_cli(EXAMPLE)
        self.assertEqual(code, 0)
        self.assertEqual(
            out, (ROOT / "examples" / "expected-summary.md").read_text(encoding="utf-8")
        )

    def test_invalid_notes_exit_two_and_print_nothing_to_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "n.txt"
            path.write_text("Pain: no account here\n", encoding="utf-8")
            code, out, err = self.run_cli(path)
            self.assertEqual(code, 2)
            self.assertEqual(out, "")
            self.assertIn('missing required "Account:" line', err)

    def test_missing_file_exits_two(self):
        code, _, err = self.run_cli("nope.txt")
        self.assertEqual(code, 2)
        self.assertIn("cannot read nope.txt", err)

    def test_json_format_outputs_all_fields(self):
        code, out, _ = self.run_cli(EXAMPLE, "--format", "json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["account"], "Acme Retail")
        self.assertEqual(data["date"], "2026-09-03")
        self.assertEqual(data["attendees"], ["Jane Doe (CFO)", "Raj Patel (IT lead)"])
        self.assertEqual(len(data["pains"]), 2)
        self.assertEqual(
            set(data),
            {
                "account",
                "date",
                "attendees",
                "pains",
                "requirements",
                "questions",
                "next_steps",
                "unclassified",
            },
        )

    def test_json_format_with_out_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "s.json"
            code, out, _ = self.run_cli(EXAMPLE, "--format", "json", "--out", dest)
            self.assertEqual(code, 0)
            self.assertEqual(out, "")
            self.assertEqual(
                json.loads(dest.read_text(encoding="utf-8"))["account"], "Acme Retail"
            )

    def test_markdown_is_still_the_default(self):
        _, default_out, _ = self.run_cli(EXAMPLE)
        _, md_out, _ = self.run_cli(EXAMPLE, "--format", "markdown")
        self.assertEqual(default_out, md_out)


class AttendeeQuotingTests(unittest.TestCase):
    def test_quoted_name_keeps_its_comma(self):
        notes = parse_notes(MINIMAL + 'Attendees: "Doe, Jane", Raj Patel\n')
        self.assertEqual(notes.attendees, ["Doe, Jane", "Raj Patel"])

    def test_unquoted_names_still_split_on_commas(self):
        notes = parse_notes(MINIMAL + "Attendees: Jane Doe (CFO), Raj Patel\n")
        self.assertEqual(notes.attendees, ["Jane Doe (CFO)", "Raj Patel"])

    def test_quoted_duplicates_are_removed_and_blanks_ignored(self):
        notes = parse_notes(MINIMAL + 'Attendees: "Doe, Jane", , "Doe, Jane"\n')
        self.assertEqual(notes.attendees, ["Doe, Jane"])

    def test_apostrophes_are_not_quotes(self):
        notes = parse_notes(MINIMAL + "Attendees: Sean O'Neil, Ana\n")
        self.assertEqual(notes.attendees, ["Sean O'Neil", "Ana"])


if __name__ == "__main__":
    unittest.main()
