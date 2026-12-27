---
name: skill-supplement
description: Additions to your tool's own skill-creation guide. Use when creating, editing, or reviewing a skill in `skills/`.
---

# Skill supplement

Your tool has its own guide for creating skills (if it has one), covering format, packaging, and testing. That guide is primary: follow it first. This skill is secondary: it adds what the guide leaves out, so that every skill in `skills/` works the same way for Claude, ChatGPT, and Gemini. Where the two disagree, your tool's guide wins. Your tool's guide is kept up to date with its model; this skill is rarely updated, so it only fills gaps. The rules of `AGENTS.md` stay above both.

## Where to write

Since the project's `AGENTS.md` keeps `skills/` read-only, draft a new or changed skill in `<folder>/skill_drafts/<name>/`, where `<folder>` is your own folder, and tell the user which files to copy into `skills/`.

## Changing an existing skill

Propose each edit to the user in this frame, and write it into the draft only after the user approves it:

1. **Original**: quote the current text and say where it is. If something is missing, say where it should be.
2. **Why change it**: say what goes wrong now, with a small example.
3. **Proposed change**: give the exact new text.

## Conventions

Here S is the skill you are drafting, and A is any agent that will later run S.

1. **Own folder.** S refers to A's folder as "your own folder" or as `<folder>`; when it uses `<folder>`, it says once that this is the folder the project's `AGENTS.md` assigns to A.
2. **Chosen by intent.** S keeps a `description` that A matches against the user's request, and no setting that stops A from choosing it (such as `disable-model-invocation` or `allow_implicit_invocation: false`).
3. **Cross-references.** S points to another skill by its file, `skills/<name>/SKILL.md`, or by its name when that skill may be absent ("if the `session-handoff` skill is available").
4. **Tags.** When S has A add text to a file the user also writes, that text starts with A's folder name in brackets (`[Claude]`, `[ChatGPT]`, `[Gemini]`).
5. **Logging.** When S has A log its work, A logs through the `session-handoff` skill, if it is available.
6. **Formats.** S states the format of every file A writes; `.ipynb` is the default that `AGENTS.md` sets for documents the user reads.

## Writing

- **Description**: what the skill does and when to use it, one trigger per distinct case. The description is always in context, so every word costs on every turn.
- **Steps end on a completion criterion**: "Done when ..." with a condition the agent can check. A vague one ("understanding reached") lets the agent stop too early.
- **Keep `SKILL.md` for what every run needs.** Move reference that only some cases need into a separate file in the skill's folder, and point to it with the case that needs it.
- **One place per meaning.** Each rule lives in one file; elsewhere, point to it. Rules already in `AGENTS.md` or another skill are pointed to, not copied.
- **Cut what changes nothing**: a sentence the agent would follow anyway, or a fact it can look up (a file, a config, `--help`).
- **Leading words.** Prefer one familiar word that carries a whole behaviour (_frontier_, _saturation_) over a sentence that spells it out.
- **Say what to do.** State the target behaviour; keep a prohibition only as a hard guardrail, next to the behaviour you want instead.

## Before handing over

Read the other skills in `skills/` and `AGENTS.md` (and `README.md`, if there is one), and check the new text against them: shared terms mean the same thing, cross-references point to files that exist, and no rule contradicts another.

Done when every convention above holds and no contradiction is left, or each one left is reported to the user as a question.
