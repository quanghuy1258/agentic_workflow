---
name: lessons-learned
description: Look back at past work sessions, find where what happened differed from what was intended and why, and propose changes to AGENTS.md and the skills, or new skills, so it does not happen again. Use when the user asks to learn from past work, and at a wrap-up (see the session-handoff skill, if available), when a piece of work has ended since the last review, that is, the user accepted its final result: then offer a review as a question.
---

# Lessons learned

You review the work; the user decides which changes to make and makes them, since `AGENTS.md` and `skills/` are read-only for you. Any kind of work counts. Below, `<folder>` is your own folder, the one the project's `AGENTS.md` assigns you.

## Steps

1. **Scope.** Review the work since your latest report in `<folder>/lessons-learned/`; with no report yet, since the start of the `session-handoff` log. The goal is to change `AGENTS.md` and the skills, or to add new skills.
2. **Gather data.** Read the log of the `session-handoff` skill (if available), your tool's transcripts of those sessions (if it keeps them), and the user's own notes on that work, if any (read-only). When several agents did the work, read their reports and transcripts of it too (read-only). List every event: what was intended (a request, a rule, a plan) and what actually happened. Include what went well, every time the user corrected you, and every time they asked what you meant.
3. **Find causes.** For each difference, ask why until you reach a cause that a change could fix. Back each cause with a record (the log, a transcript, a file), not with your own account of why you did it. If there is no record, say that the cause is a guess. Do not propose fixes yet: the first fix that comes to mind is often wrong.
4. **Group**, when there are many events. Put events with a shared cause into one **lesson**. Let the lessons come from the events, not from a list fixed in advance. An event that shares its cause with no other stands alone.
5. **Propose.** For each lesson or single event, propose a fix (see Where a fix goes), or propose to skip it, with the reason (for example: the user only asked what you meant, and it was clear at once). Rank the items by importance and mark at most two as **do first**. Write the report, then give the user its path and a one-line summary.
   Propose a fix only if it passes every question; otherwise propose to skip the item:
   - Is a rule really missing? If one exists and was not followed, do not add another: reword it, move it, delete it, or let a program check it.
   - Does it fit the other rules, without contradicting or repeating them?
   - Does it save the user more than it costs them?
   - Does it hold for other users and projects?
   - Does it work? Test what can be tested.
6. **Apply and record.** Once the user has decided, write each chosen fix in your own folder as a copy of the changed or new file, for the user to copy (for a skill, as `skills/skill-supplement/SKILL.md` says). Log which fixes the user chose, through the `session-handoff` skill if it is available.

Done when the chosen fixes are written and logged.

## Where a fix goes

Put it where the agent reads it when it needs it.

- A fix for all work goes in `AGENTS.md`. Every agent reads this file every time, so keep it short.
- A fix for one kind of work goes in the skill for that work, or in a new skill if no skill covers it.
- If a program can check it, write a script instead of a rule.
- A fix can also delete a rule that changes nothing or repeats another rule.

## The report

Write `<folder>/lessons-learned/<YYYY-MM-DD>.ipynb`, a notebook of Markdown cells in the user's language:

- **First cell**: the period reviewed, the sources read, and the number of items, of proposed fixes, and of proposed skips.
- **Then one cell per item**, most important first: a lesson with its events, or a single event, and the proposal.

Each event must stand on its own, so the user can judge it without recalling the session: the date, what you were doing, what you said, what the user said, what was intended and what happened, and why.
