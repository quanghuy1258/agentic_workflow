# Agentic Workflow

**Version 0.2.0**: work in progress. Not every skill has been tested in real work yet, and anything may change.

My workflow for working with AI agents, kept consistent across agents and sessions.

This repo holds the rules and skills I give to AI agents, so that every agent works the same way, and so that work started in one session or on one device can be continued in another.

## Contents

```
agentic_workflow/
├── AGENTS.md                      # rules every agent follows
└── skills/
    ├── research-workspace/        # organize literature-based research: catalogue, notes, sources, experiments
    │   ├── SKILL.md
    │   └── scripts/               # pdf_to_text.py, make_nb.py, check_slides.py, aptos_widths.json
    ├── session-handoff/           # keep one shared project state across sessions and devices
    │   ├── SKILL.md
    │   └── references/
    └── ...
```

### Rules (`AGENTS.md`)

- **Writing files:** each agent writes only inside its own folder (`Claude/`, `ChatGPT/` or `Gemini/`), and documents for me are Jupyter notebooks unless a skill sets another format.
- **Processing requests:** the agent solves the request directly and briefly, keeps my writing style, states its sources, and raises anything extra as a question.
- **Sessions:** the agent starts each session with `session-handoff` and uses any skill in `skills/` that covers the task.
- **Grounding:** the agent checks that we understand each other before acting, instead of trusting "OK".

### Skills

| Skill | What it does |
|---|---|
| `research-workspace` | Keeps an `index.md` of every paper and how deeply it was read, notes as Markdown-only Jupyter notebooks, downloaded sources, and small numbered experiments. Every claim in the notes is tagged with how well it was checked. Also drafts the slides for a weekly lab meeting or a research discussion, checked by a script to fit the slides. |
| `session-handoff` | Keeps `STATUS.md` (the current state) and an append-only monthly log, so a new session on any device can pick up where the last one stopped. |
| ... | |

## Usage

1. Copy `AGENTS.md` and `skills/` into the root of a project.
2. Ask the agent to read `AGENTS.md` and `skills/` to initialize the project.

`skills/` is shared by all agents and is read-only for them.

> [!WARNING]
> Gemini CLI reads only `GEMINI.md` by default. To make it read `AGENTS.md`, add `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` to `~/.gemini/settings.json`.
