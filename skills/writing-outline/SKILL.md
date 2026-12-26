---
name: writing-outline
description: Organize settled ideas into an outline for a piece of writing (a paper, report, article, or talk) in which every part has a clear job. Use when the user has collected ideas or material and wants to structure them before drafting, or asks for an outline.
---

# Writing outline

Level 2 of the writing chain: `brainstorm` collects ideas, `writing-outline` organizes them, `full-drafting` writes the text. The input is the settled ideas, usually a brainstorm file: read it in full and treat it as read-only. The output is an outline, not prose: each part gets a few lines.

## The pyramid

Build the outline as a **pyramid**:

- The top is the **governing message**: the one thing the reader should take away.
- Each part summarizes the parts below it, and the parts below support it: they explain, prove, or illustrate it.
- The parts in one group are of the same kind and in a logical order (time, structure, or importance).

For every part, write:

- **Job**: what this part does for the reader, and what it contributes to the part above.
- **Question**: the question the reader has at this point, which this part answers.
- **Message**: the answer, in one sentence.
- **Needs / Grounds**: the concepts it leans on, and the new concepts it introduces (see Grounding).
- **Material**: the ideas from the input it uses, or `[gap]` with what is missing.

## Steps

1. **Read the input** in full.
2. **Settle the reader**: who reads it, and the **prerequisites** (what they know walking in).
3. **Pick the governing message.** Offer 2–3 candidates, each implying a different angle, the simplest first. The user picks one or combines them.
4. **Build top-down.** For each part, ask what question the reader asks next; the answers become its children. Repeat until every leaf points to material or a named gap. When a choice is the user's, ask it one question at a time, as in `skills/interview/SKILL.md`.
5. **Write as you go** to the outline file. Re-read it from disk before every write, and keep the user's edits.
6. **Check the pyramid**: every child supports its parent; every group is of one kind and ordered; every part's needs are grounded earlier or are prerequisites; every leaf has material or a named gap. Leftover ideas are fine.
7. **Check the chain**, only for a paper that proposes a method. Follow the outline from the limitations of prior work to the key idea, the challenges, the method and the contributions. Check that:
   - the key idea answers every limitation;
   - every challenge comes from carrying out the key idea;
   - every challenge is solved by a part of the method, and every part of the method solves a challenge;
   - every contribution is backed by a part of the method, an experiment or a proof.

   Show the user each broken link with a proposed fix.

Done when the checks pass and the user approves the outline.

## Grounding

A **concept** is **grounded** when the reader either brings it (a prerequisite) or met it in an earlier part. A part may only lean on grounded concepts. When a part needs an ungrounded concept, either add a part that grounds it earlier, or ask the user to make it a prerequisite. Demand too much up front and you shut readers out; ground too much inside and the opening drowns in definitions.

## The outline file

Keep it as plain text in your own folder: `writing/<slug>-outline.txt`.

```text
<Working title>

Reader: <who>
Prerequisites: <concepts>
Governing message: <one sentence>

1. <Part title>
   Job: ...
   Question: ...
   Message: ...
   Needs: ...   Grounds: ...
   Material: ...

   1.1 <Sub-part title>
       Job: ...
```

When a part needs a complex formula, a figure, a table, or a diagram, put that in a notebook next to the file (`writing/<slug>-<name>.ipynb`) and write its path in the part.
