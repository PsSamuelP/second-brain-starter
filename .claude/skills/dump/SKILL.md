---
name: dump
description: Process a brain dump (voice transcript, typed thoughts, notes from a book, talk, course or meeting) into connected notes in the second brain. Use whenever the owner shares something learned, an idea, inspiration or reflection, even without typing /dump.
---
# /dump

1. **Save raw** — word for word to `00-inbox/YYYY-MM-DD-HHMM-<slug>.md` using `templates/inbox.md`. Don't fix anything in the raw text.
2. **Understand** — fix transcription errors using `glossary.md`. If the meaning is truly unclear, ask at most 2 questions; otherwise go on and mark assumptions.
3. **Extract** atomic ideas (usually 1–5). For each, search `INDEX.md` and `grep -ril` in `10-notes/` (use synonyms):
   - An existing note covers it → **update** it (new angle, example, source, History line).
   - Otherwise → create a new note from `templates/note.md`.
4. **Sources** — if a book, talk, course or person is mentioned, create or update its file in `40-sources/`.
5. **Connect** — add real links with relation types (aim for 2+, never forced) and backlinks.
6. **Tension** — if a new idea contradicts an existing note, show both side by side and ask.
7. **Application** — draft it, tied to an area in `30-work/`; mark `(AI suggestion)` if the owner did not say it.
8. **Open loops** — tasks or follow-ups mentioned → append `- [ ] YYYY-MM-DD item` to that area's `_overview.md`.
9. **Schedule** — set `review_interval: 1` and `review_next:` tomorrow.
10. **Update** relevant maps, `INDEX.md`, and the inbox file (`status: processed`, `produced: [...]`).
11. **Commit + push** to main.
12. **Reply (short):**
    - **Saved:** new / updated notes
    - **Connections:** the 1–3 most interesting links and why
    - **Challenge:** one honest push-back or gap in the thinking
    - **Go deeper:** one question
