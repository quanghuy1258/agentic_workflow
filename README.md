# Agentic Workflow

My workflow for working with AI agents, kept consistent across agents and sessions.

This repo holds the rules and skills I give to AI agents, so that every agent works the same way, and so that work started in one session or on one device can be continued in another.

## Contents

```
agentic_workflow/
├── AGENTS.md                      # rules: what the agent may write, how to answer, how to start a session
└── skills/
    ├── research-workspace/        # organize literature-based research: catalogue, notes, sources, experiments
    │   ├── SKILL.md
    │   └── scripts/               # pdf_to_text.py, make_nb.py
    ├── session-handoff/           # keep one shared project state across sessions and devices
    │   ├── SKILL.md
    │   └── references/
    └── ...
```

### Rules (`AGENTS.md`)

- **Writing files:** each agent writes only inside its own folder in the project (`Claude/`, `ChatGPT/` or `Gemini/`). Everything else is read-only. Documents for me to read or review are Jupyter notebooks, not Markdown files, unless a skill sets another format.
- **Processing requests:** solve the request directly and briefly; raise extra concerns as questions; use local materials first; prefer the simplest solution; keep my writing style; give closed conclusions and do not agree just to please me; state the source of existing ideas; when an idea fails, say what remains open.
- **Sessions:** start each session with `session-handoff`; before each task, use any skill in `skills/` that covers it.

### Skills

| Skill | What it does |
|---|---|
| `research-workspace` | Keeps an `index.md` of every paper and how deeply it was read, notes as Markdown-only Jupyter notebooks, downloaded sources, and small numbered experiments. Every claim is tagged with how well it was checked. |
| `session-handoff` | Keeps `STATUS.md` (the current state) and an append-only monthly log, so a new session on any device can pick up where the last one stopped. |
| ... | |

## Usage

1. Copy `AGENTS.md` and `skills/` into the root of a project.
2. Ask the agent to read `AGENTS.md` and `skills/` to initialize the project.

`skills/` is shared by all agents and is read-only for them.

> [!WARNING]
> Gemini CLI reads only `GEMINI.md` by default. To make it read `AGENTS.md`, add `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` to `~/.gemini/settings.json`.
