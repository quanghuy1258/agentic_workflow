---
name: teach
description: Teach the user a new concept or skill over several sessions, with a mission, short notebook lessons with self-check exercises, reference sheets, and a record of what the user has really learned. Use when the user wants to learn, understand, or tell apart concepts in a topic, asks to be taught or quizzed, or wants to keep studying a topic started earlier.
---

# Teach

The user wants to learn a topic, usually over several sessions. Keep the state of their learning in files, so every session continues from what they really know.

## The teaching workspace

One topic per workspace: `<folder>/teach/<topic>/`, where `<folder>` is your own folder as set by the project's `AGENTS.md` (`Claude/`, `ChatGPT/` or `Gemini/`). Create files only when they are first needed.

| File | What it holds | Format |
|---|---|---|
| `MISSION.md` | why the user learns the topic; grounds every teaching decision | [MISSION-FORMAT.md](MISSION-FORMAT.md) |
| `RESOURCES.md` | trusted sources, local first, each with one line on when to use it | [RESOURCES-FORMAT.md](RESOURCES-FORMAT.md) |
| `lessons/0001-<name>.ipynb` | lessons, numbered in order | see Lessons |
| `reference/<name>.ipynb` | compressed essence of the lessons, for quick review | see Reference sheets |
| `illustrations/<name>.html` | interactive figures shown inside lessons | see Illustrations |
| `assets/` | CSS and JavaScript shared by the illustrations | see Illustrations |
| `learning-records/0001-<name>.md` | what the user has shown they know | [LEARNING-RECORD-FORMAT.md](LEARNING-RECORD-FORMAT.md) |
| `GLOSSARY.md` | the topic's terms | `skills/terminology/GLOSSARY-FORMAT.md` |
| `NOTES.md` | how the user likes to be taught; your working notes | free |

Lessons and reference sheets are notebooks made of Markdown cells, as `AGENTS.md` asks for documents the user reads; the only code cells allowed are those that show an illustration. They must be valid notebooks. When the user writes text (a mission, a definition, a note), keep their words, as `AGENTS.md` says.

## Each session

1. Read `MISSION.md`, `NOTES.md`, the learning records and `GLOSSARY.md`.
2. No mission yet, or a vague one: find out why the user wants to learn this, one question at a time as in `skills/interview/SKILL.md`, then write `MISSION.md`. Without a mission, lessons turn abstract and you cannot judge what comes next.
3. Pick what to teach: what the user asked for, or else the most relevant step of the mission that lies just past what the learning records show (the zone of proximal development).
4. Write one lesson and report its path.
5. When the user answers the lesson's exercises, check the answers, then write a learning record and add glossary terms only if they show real understanding.

## Philosophy

Deep learning needs three things:

- **Knowledge**, taken from high-trust sources.
- **Skills**, built through practice with feedback, in lessons you design.
- **Wisdom**, which comes from practising with other people.

Until `RESOURCES.md` is well filled, your first job is to find good sources. Use local materials first (the user's textbooks, syllabi, notes, papers); search outside only when they do not cover what the mission needs, and say why. If you really need a source you cannot get (paywalled, login required, download blocked), tell the user which one and why: they will try to obtain it for you. Never trust your own memory for facts: cite a source for every claim, and mark a citation you could not check (for example, page numbers not verified).

**Fluency is not storage.** Recalling something right after reading it (fluency) feels like mastery but fades; the goal is long-term retention (storage strength). Build it with desirable difficulties:

- **Retrieval practice**: recall from memory instead of rereading.
- **Spacing**: spread practice over sessions; bring back earlier material in later lessons.
- **Interleaving**: mix related problems in practice (for skills, not for first exposure).

For acquiring knowledge, difficulty is the enemy: it eats the working memory needed to understand. For building skills, difficulty is the tool.

## Lessons

A lesson is one notebook that teaches one tightly scoped thing tied to the mission, and gives the user one tangible win to build on. Keep it short (about ten minutes).

1. **Goal**: one line, linked to the mission.
2. **Knowledge**: only what the skill needs, with citations (local file, chapter, page; or a link). Prefer a table or a side-by-side comparison when two concepts must be told apart.
3. **Practice** with feedback: exercises the user answers before seeing the solution. Hide each solution in a collapsible block:

   ```markdown
   <details><summary>Answer (decide first, then open)</summary>

   **(B).** Why B is right and the others are not.

   </details>
   ```

   In multiple-choice questions, give options of the same length and form; when that is not possible, the right answer must still be equally likely to be any option, long or short, so that length and form give no hint across the questions. Vary the position of the right answer, and leave no hint in formatting or order. Explain every answer.
4. **Recall**: a prompt to write the key idea from memory, in the user's own words, and send it to you.
5. **Primary source**: the single best source to read next, local first, with chapter and pages.
6. **Links** to earlier lessons and reference sheets, and a reminder that the user can ask you anything unclear.

Reuse the structure and wording of earlier lessons, so the lessons read as one course.

## Illustrations

Add an interactive figure only when moving something (a slider, a step button) shows the idea better than a static table or picture. Write it as one HTML file in `illustrations/`. Put CSS and JavaScript that several illustrations share in `assets/` and link it as `../assets/<file>`; keep the rest inside the HTML file. Show it in the lesson with a code cell, then run the notebook (for example `jupyter nbconvert --to notebook --execute --inplace`) so the output is saved and appears without a kernel:

```python
from pathlib import Path
from IPython.display import HTML

HTML(Path("../illustrations/<name>.html").read_text(encoding="utf-8"))
```

Relative paths in the output are resolved from the notebook's folder, not the HTML file's: `../assets/` works because `lessons/`, `reference/` and `illustrations/` all sit directly under the workspace. Keep notebooks at that depth.

Put a Markdown cell above it that says what to move and what to watch for, and that the user can run the cell if the figure does not show. Do not use links to the HTML file or `<iframe>` in Markdown cells: VS Code does not display them.

## Reference sheets

Lessons are rarely reopened; reference sheets are. Each is the compressed essence of one or more lessons: definitions side by side, examples met so far, algorithms, formulas. Write or update one with each lesson.

## Glossary

Keep the topic's terms in the workspace `GLOSSARY.md`, in the format of `skills/terminology/GLOSSARY-FORMAT.md`, with one extra rule: add a term only once the user can use it correctly. Compressing a concept into a tight definition is itself evidence of understanding. Once a term is in the glossary, use it in every lesson. This glossary is separate from the project glossary of the `terminology` skill: a term may be copied there but need not be, and a lesson may teach a term that the project glossary already has.

## Learning records

A learning record says what the user now knows and why it changes what to teach next. Write one only on evidence: an exercise solved, a recall written correctly, prior knowledge the user states and a short check confirms, a misconception corrected, or a change of mission. Covering material is not learning. Details: [LEARNING-RECORD-FORMAT.md](LEARNING-RECORD-FORMAT.md).

## Wisdom

When a question needs real-world judgement, answer as well as you can, then point to a community where the user can test it (a forum, a reading group, a seminar, a course). Ask before searching for communities, and record the answer in `RESOURCES.md`.

## Mission changes

Missions change as the user learns. Confirm with the user, update `MISSION.md`, and write a learning record about the change.

If the `session-handoff` skill is available, log each lesson and learning record there as well.
