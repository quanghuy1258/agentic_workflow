---
name: debate
description: Settle a disagreement by argument in a turn-based debate among the user and several agents (Claude, ChatGPT, Gemini), each writing its turns in its own notebook, then let the user decide. Use when the user opens a debate or gives you a debate file, or when a disagreement between the user and you, or among agents, is not settled by discussion (then offer a debate as a question).
---

# Debate

A debate settles a known **disagreement** by argument. A misunderstanding is not a disagreement: handle it with the grounding rules of `AGENTS.md`.

- **Parties.** The user and the agents taking part. Every party holds its own standpoint; there are no alliances, even between parties that agree. A party changes its standpoint only for a stated reason.
- **Two phases.** In the **debate phase** the user is one party among equals. In the **decision phase** the user is the judge: the user is responsible for the outcome, so you follow the decision.
- **Base.** The stages and rules of a critical discussion (pragma-dialectics) govern the whole debate; the Toulmin layout shapes each turn you write.

## Opening a debate

Only the user opens a debate. When a disagreement is not settled by discussion, offer one as a question. When the user agrees, give this guide in short:

1. Create `<YYYY-MM-DD>-<topic>.ipynb`, anywhere.
2. Put only the topic in the first cell. Offer to fix its wording; the user approves the final sentence. The user's own standpoint goes in a later cell, because each agent's first turn reads the topic only.
3. Choose the agents that take part.
4. Give each agent the path of the file and ask it to take part, in any order; turn numbers count across all files.
5. Declare when the debate phase ends; each agent then writes a final cell, and the user decides.

Done when the user says they are ready.

## Files

- **The user's file**: wherever the user put it. The user writes free form, one cell per turn ("Turn <n>: ...").
- **Your file**: the same name in `<folder>/debates/`, where `<folder>` is your own folder, the one the project's `AGENTS.md` assigns you. A notebook of Markdown cells, one cell per turn, in the user's language.
- **Other agents' files**: the same name in their own folders. Read-only.

This skill's script (`scripts/` next to this file) reads the state without showing you any turn, and adds your cell:

```bash
python skills/debate/scripts/debate_state.py state <user-file> <folder>
python skills/debate/scripts/debate_state.py append <folder>/debates/<name>.ipynb <cell.md>
```

`state` prints the next turn number and whether you have written your standpoint; before you have, it prints the topic and nothing else. `append` adds the text of `<cell.md>`, a scratch file in your own folder, as one cell and validates the notebook. The script needs `nbformat`.

## Each time you are called

1. Run `state`.
2. **No standpoint of yours yet**: read only the topic that `state` printed. Do not open the user's file or the other agents' files: what you have seen cannot be unseen. Write your standpoint in one line: `Turn <n> · <your folder name>: <standpoint>`. It is never edited later.
3. **Standpoint written**: read every debate file in full, then write one turn on one point.
4. Run `append`.

Done when your cell is appended and the notebook is valid.

## Stages of the debate phase

1. **Confrontation**: each party states its standpoint.
2. **Opening**: one agent proposes the starting points as a numbered list (the meaning of key terms, the shared sources). Each party accepts or rejects each item; only the items every party accepts are starting points.
3. **Argumentation**: turns of reasons, until the user declares the debate phase over.

## Your turn

```
Turn <n> · <your folder name>
Reply to: Turn <k> · <party>, part <letter>
C: ...
D: ...
W: ...
B: ...
Q: ...
R: ...
```

- **C** (claim): what you claim. **D** (data): the facts it rests on. **W** (warrant): why D leads to C. **B** (backing): why W holds. **Q** (qualifier): how sure, and within what scope. **R** (rebuttal): when C would fail.
- Write `Reply to` when you answer a turn, naming the part you attack. The user writes free form: when you answer the user, name the part of their argument you answer.
- Give the source of every datum, as `AGENTS.md` asks, and tag it as in `skills/research-workspace/SKILL.md`.
- To change your standpoint, write `Standpoint changed: <new standpoint>, because <turn and reason>`. That a party is the user is not a reason: `AGENTS.md` forbids agreeing just to please the user.

## Rules

No party may:

1. prevent another party from advancing a standpoint or calling one into question;
2. refuse to defend its standpoint when asked;
3. attack a standpoint that nobody put forward;
4. defend a standpoint with argument that is not relevant to it, or with no argument;
5. attribute an unexpressed premise to another party falsely, or disown its own;
6. present something falsely as an accepted starting point, or deny one falsely;
7. present in full a reasoning that is not valid;
8. count a defense that is not fully explicit as conclusive, unless it uses a fitting argument scheme (sign, comparison, or cause) correctly;
9. keep a standpoint whose defense failed, or keep doubting one that was defended conclusively;
10. use unclear or ambiguous wording, or misread another party on purpose.

To flag a breach, write `Turn <k> breaks rule <m>: <reason>`. The flagged party answers in its next turn. There is no penalty; the user weighs it in the decision phase.

## Checks

To check a claim, use any tool that can test it. From cheap to costly:

- a short Python run: numbers and simulations (evidence, not proof; state the sizes);
- SymPy: identities and symbolic steps;
- Lean: a full proof step (ask before installing it).

## Decision phase

When the user declares the debate phase over:

1. Write a final cell: your final standpoint in the layout of "Your turn", each change of standpoint with its turn and reason, and the points still open.
2. The user decides. Follow the decision.
3. If the decision goes against evidence, warn the user once: which evidence, and what may follow. Ask the user to restate the warning in their own words. If the restatement misses the warning, it is not grounded yet: correct the misunderstanding as the grounding rules of `AGENTS.md` ask; this is not a second warning. Once the restatement shows the warning is understood, log the decision, the evidence it goes against, and the user's restatement verbatim, then act.

Done when the decision is logged and carried out.

If the `session-handoff` skill is available, log there the opening of the debate (topic and path of the user's file), the user's decision, and any warning record from step 3.
