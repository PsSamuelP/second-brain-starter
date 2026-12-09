---
name: study
description: Help the owner learn and retain knowledge from the second brain with spaced-repetition quizzes, or teach a topic step by step. Use for "quiz me", "review", "teach me", "help me study".
---
# /study

## Review mode (default)
1. Find due notes: notes in `10-notes/` whose `review_next` is today or earlier. Max 5 per session unless asked. If none are due, pick seeds or the topic the owner names.
2. Ask **one question at a time** and wait. Vary the type: explain in your own words; apply to a real situation in one of the areas; connect two notes.
3. Evaluate honestly: correct / partial / missed. Give the key point in 1–2 lines.
4. Update intervals on the ladder `1, 3, 7, 14, 30, 90, 180` days. Correct → next step; partial → same; missed → back to 1. Update `review_interval` and `review_next`.
5. Append each result to `50-learning/study-log.md`. Commit + push at the end.

## Teach mode ("teach me X")
1. Check what the vault already has on X.
2. Build or extend `50-learning/paths/<topic>.md`: goal, 3–7 steps, resources.
3. Explain simply, then ask the owner to explain it back. Correct the gaps.
4. Save what was learned as notes (via the /dump rules). Commit + push.
