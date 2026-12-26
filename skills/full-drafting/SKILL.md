---
name: full-drafting
description: Write the full text of a piece of writing from its outline, block by block, together with the user. Use when the user has an outline or settled material and wants it drafted into complete text, such as a paper section, report, article, or post.
---

# Full drafting

Level 3 of the writing chain: `brainstorm` collects ideas, `writing-outline` organizes them, `full-drafting` writes the text. The input is the outline (see `skills/writing-outline/SKILL.md`) and the material it points to; both are read-only. Without an outline, offer to make one first. The outline and its material are the only source: bring in outside material only when the user asks.

The text lives in your own folder. If the user did not say where, ask once and remember the path. A paper is written in LaTeX (`.tex`): only the body (sections, text, equations, figure and table environments), ready to paste into the user's template on Overleaf. For any other kind of text, ask once which format.

## Steps

1. **Read** the outline and its material in full. Start the grounded set with the outline's prerequisites (see Grounding).
2. **Opening.** Draft 2–3 candidate openings that carry the governing message from different angles, the simplest first. The user picks one or combines them.
3. **Next block.** Follow the outline. Where it leaves more than one next move, offer 2–3 candidate blocks, each reachable from the grounded set, and say what each one grounds. A block is one move (it sets a scene, lands a point, asks a question, gives an example), sized by what it needs: one sentence up to a few paragraphs. A block that needs subheadings is two blocks.
4. **Write only the agreed block** to the text file. Re-read the file from disk before every write and keep the user's edits. When the user asks to rewrite a block, edit it in place and leave the rest alone.
5. **Update the grounded set**, then go back to step 3 until the outline is covered.
6. **Check the citations.** Look up each cited source, in the local files first, then online. Check that:
   - it exists, and its authors, title, year and venue are right;
   - it says what the sentence says. If you have only the abstract, the sentence may say only what the abstract says.

   Show the user each problem with a proposed fix. If the search itself failed, report the source as "not checked", not as "not found".

Done when the outline is covered, every citation is checked or reported as not checked, and the user says the text is finished. Leftover material is fine.

## Grounding

Grounding works as in `skills/writing-outline/SKILL.md`, with blocks in place of parts. The unit is the concept, not the word: where a concept has a name, ground the idea and the name together.

## Pulling from the material

- Treat the material as a quarry, not a script: split, merge, or quote it. The text must read as one voice: the user's.
- When material needs rework to fit, first show the version closest to the user's words, then any other version.
- Material from a paper or other source keeps its source in the text.
- Start every block in your own words with your folder name in brackets (`[Claude]`, `[ChatGPT]`, `[Gemini]`), including ideas tagged that way in the material. In a `.tex` file, put the tag as a comment line above the block (`% [Claude]`). The user removes the tag.
- When the material lacks something the text needs, name the gap: "We need an example here and the material has none. Give one now, or cut this part?"

## Push back

Keep asking what each block earns, and raise weak spots as questions:

- "What does this paragraph do for the reader that the previous one didn't?"
- "If I cut this, what breaks?"
- "This sentence is doing two jobs: split it or pick one."
- "The opening promised X. We've drifted to Y. Re-thread it, or change the opening?"

## Form

Weigh the form of each block with the user, out loud:

- **Prose or list**: prose carries argument; lists carry truly parallel items.
- **Inline or callout**: a tip, warning, or aside goes in a callout only if it would derail the argument inline.
- **Table or repeated structure**: the same shape with the same fields three or more times is a table.
- **Quote or paraphrase**: quote when the wording is the point.
