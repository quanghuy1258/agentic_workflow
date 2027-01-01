---
name: session-handoff
description: Keep one shared, up-to-date project state across separate agent sessions, such as a laptop terminal or IDE and a phone, using the agent's own folder (`Claude/`, `ChatGPT/` or `Gemini/`, as set by the project's AGENTS.md), which holds STATUS.md (current snapshot) and an append-only monthly log. Use it at the start of every session in a project that has an AGENTS.md or a `<folder>/STATUS.md`, whenever the user says "wrap up", "handover", "bàn giao", "tổng hợp lại", "where are we", "I'm going out", "I'm back", or switches device, after finishing a task or making a decision worth keeping, and when setting up a new project so that later sessions can continue the work. Use it even if the user does not name the files, because any sign that work must survive the end of this conversation counts.
---

# Session handoff

Sessions on different devices do not share a conversation. Only files carry over. This skill keeps two files current so that any new session can pick up where the last one stopped:

- **`STATUS.md`** is the snapshot of now. It is rewritten freely and kept short enough to read first.
- **`log/YYYY-MM.md`** is the history. Entries are only ever added, never edited, so nothing that was decided gets lost.

The user runs **one session at a time** (for example, the laptop at the desk and the phone when out). Because of that, no locking is needed. What matters is that every session updates the files before it ends.

## Your folder

- Both files live in your own folder, as set by the project's `AGENTS.md`: `Claude/` for Claude models, `ChatGPT/` for GPT models, `Gemini/` for Gemini models. Below, `<folder>` means your own folder.
- Keep every write inside `<folder>`. Treat everything else as read-only, including the user's own files, the shared `skills/` folder and the other models' folders.
- Durable rules and preferences, such as "notes as .ipynb" or "only write in your own folder", belong in `AGENTS.md` or in your own memory, if your tool has one. Project state belongs here. Don't copy one into the other. Point to it instead.

If `<folder>/STATUS.md` does not exist and the user wants continuity, create it from the template below and an empty `<folder>/log/` folder.

## At the start of a session

1. Read `<folder>/STATUS.md` in full, then the latest entries of the newest log.
2. Look for changes made outside your folder since the last update, because the user often adds materials from another device:
   ```bash
   find . -path ./<folder> -prune -o -path ./.git -prune -o -type f -newer <folder>/STATUS.md -print
   ```
   Use an equivalent command if your shell is not Bash. Mention anything new, and read it if it is relevant. Do not open debate files in this step, the user's or another agent's: `skills/debate/SKILL.md` says when to read them.
3. If `STATUS.md` has **reminders** (things only the user can do, such as re-login or fixing a setting outside your folder), tell the user at the start of the session in one or two lines.
4. Append a short "session start" entry to the log.
5. If the user asked "where are we", answer from STATUS: current state, the latest conclusions, open questions and the next step. Keep it short.

## While working: when to log

Append to the log:
- after each finished task: what was asked, what was done, which files changed;
- when the user decides something or answers an open question, and what it applies to (this draft, this piece of work, or the whole project), so a later session doesn't argue it again;
- **before starting a long task**: what is about to happen and where the output will go. If the session dies halfway, the next one can resume.
- when you find that an earlier entry was wrong. Add a correction line instead of editing the old entry.

Entry format: a heading per session, then short bullets.

```markdown
## 2026-11-27 (Claude Code, Remote Control)
- Session start: read STATUS and log; the user added 2 PDFs from the phone.
- Decided: attack model is stateless (the user's choice).
- Done: notes/X.ipynb (new), index.md (2 rows). Next: Y.
```

Name the tool and the device or session type in the heading (for example Claude Code in VS Code, Codex CLI, Antigravity). It helps the user when reading the history.

## Wrap-up ("wrap up", "bàn giao", the user is leaving or switching device)

1. **Rewrite `STATUS.md`** so it describes the state now:
   - the "last updated" line, with the date, the tool and the device;
   - current state, conclusions, open questions and the next step;
   - reminders.
   
   Remove what is no longer true. History lives in the log, not in STATUS.
2. **Append a wrap-up entry** to the log.
3. If notes or other generated files changed, check that they are valid, for example that a notebook opens.
4. Tell the user in a few lines what was saved. If they are switching device, add the steps to do so (for Claude Code, see `references/remote-control.md`).

## STATUS.md template

```markdown
# STATUS — <project>

_Last updated: <YYYY-MM-DD> (<tool/device>, <one-line reason>)_

## Read first
- Write rules: only `<folder>/` is writable; the project rules live in `AGENTS.md`.
- One session at a time; update this file before a session ends.

## Reminders for the user
- <things only the user can do; mark DONE with a date, then delete once confirmed>

## Where to start reading
1. <most useful file first>

## Current state
- <what exists, what is in progress>

## Conclusions so far
- <short, with pointers to the notes that hold the details>

## Open questions for the user
- <decisions only the user can make>

## Next step
- <the very next action>

## Setup notes
- <environment facts that later sessions need: interpreter, tools, quirks>
```

Leave out sections that are empty. Keep STATUS short enough to read in a minute. Details go into notes, and STATUS points to them.

## Switching devices

`references/remote-control.md` covers continuing a Claude Code session on the phone: starting Remote Control from the laptop, keeping the laptop awake, Windows Git Bash quirks (`winpty`), and checking when the sign-in expires. Read it when the user asks how to continue on the phone with Claude Code, or when a remote session misbehaves.
