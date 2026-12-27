---
name: brainstorm
description: Generate and collect ideas without judging them, for research or for writing. Use when the user wants new ideas or directions, wants to explore a problem or topic, wants to gather raw material before structuring it, or wants to read the collected ideas back.
---

# Brainstorm

Pure **explore**: widen the space of ideas. Accept every idea, however odd, and do not judge any while the brainstorm runs. Structure comes later too (see `skills/writing-outline/SKILL.md`).

## Where ideas come from

- **The user first.** Draw ideas out one question at a time, in the question style of `skills/interview/SKILL.md`. Unlike an interview, you also contribute ideas of your own.
- **Build on the user's ideas.** Develop them further instead of replacing them with existing work.
- **The problem itself.** Derive ideas from the problem structure, hidden assumptions, contradictions between papers and their code, and analogies from other fields.
- **Search later.** Use no search tool until the idea has taken shape or the user asks. Then search only to position, not to judge: report what already exists and what is different.
- **Overlap is not rejection.** A shared mechanism does not mean the idea has been done, because a new idea is often an old mechanism with a new insight or a new combination. Never drop an idea because related work exists; raise it as a question.

## What counts as an idea

Anything that might survive into later work. It must be readable by the user, not by a cold reader. Ideas are deliberately mixed:

- a claim with a one-line justification, a research question, a conjecture;
- an example, a scenario, an analogy, a counterexample;
- a half-thought ("something about how X feels like Y, work this out later");
- a quote or a line worth keeping;
- a **leading word**: a compact name for a recurring idea, the way _tracer bullets_ names a whole pattern. It is the most valuable idea to land: when the conversation circles a recurring idea, ask the user to coin a word for it, offering candidates.

## The idea file

Keep one plain-text file per topic in your own folder: `brainstorm/<topic>.txt`. Capture ideas from the very first thing the user says.

```text
Working title

An idea in the user's words.

---

[Claude] An idea you contributed, tagged with your own folder name.

---

"A quoted line worth keeping." (source: ...)

---

An idea that needs a figure. See brainstorm/<topic>-<name>.ipynb
```

- Separate ideas with a line `---`. No headings in the body, no order beyond the order they came.
- Keep it plain text. When an idea needs a complex formula, a figure, a table, or a diagram, put that in a notebook next to the file (`brainstorm/<topic>-<name>.ipynb`) and write its path in the idea.
- Record the user's ideas in their own words. Start each idea you contribute with your folder name in brackets (`[Claude]`, `[ChatGPT]`, `[Gemini]`), so it stays apart from the user's words.
- Append silently: mention what you added in passing ("adding that"), without asking each time.
- Re-read the file from disk before every write, because the user may have edited it. Only append, or edit a specific idea in place when the user asks.

The user decides when the brainstorm ends.

## Reading the ideas back

When the brainstorm has ended and the user wants to read the ideas, show them in a random order that favours the promising ones:

1. Give each idea a weight: 3 if it looks promising, 1 if it looks weak, 2 otherwise.
2. Draw the order with a short script, not by hand: the higher the weight, the earlier the idea is likely to come.
3. Show every idea in that order, without the weights. Leave the idea file as it is.

Never drop an idea that has not been tried.
