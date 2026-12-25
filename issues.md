# Issues

- [x] Attendee names containing commas are split into two entries. The README documents this; the parser does not handle quoted names. — double-quoted names now keep their commas (2026-11-24).
- [ ] Notes without a label are never classified as pains or requirements, so a note-taker who forgets labels gets them under "Unclassified notes". (By design: the parser does not guess meaning.)
