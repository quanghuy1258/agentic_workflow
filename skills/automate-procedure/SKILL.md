---
name: automate-procedure
description: Find recurring tasks worth automating and specify each one as a procedure an agent or a tool can run. Use when the user wants to automate or delegate a recurring task, describes something they do again and again, or wants to design an automated procedure.
---

# Automate procedure

Interview the user (see `skills/interview/SKILL.md`) with one goal: **procedure** specs. Specs are records of the interview, like its transcript: create, edit, and delete them as the interview settles things.

## Routines and procedures

A **routine** is a recurring pattern in the user's life: their career, their week, their morning, a single repeated activity. Seeing a life as routines inside routines shows how predictable its activities are, which is what makes them worth **delegating**. Find routines worth specifying, and propose ones the user has not noticed, as questions. Derive them from the user's world first; search only if the user asks.

A **procedure** is the spec of one routine: what runs, when, and where the user steps in.

## Vocabulary

A shared language, reached for only when a procedure calls for it, never a checklist. **Mandate nothing structural**: a procedure needs no AI, no checkpoint, and no schedule unless the interview shows it does.

- **Trigger**: what starts each run, an **event** (a new email, a new paper in a feed) or a **schedule** (every morning). Event triggers are usually more efficient.
- **Checkpoint**: a point where the user is asked to verify or decide. Some procedures have none and run on their own; some use no AI at all.
- **Push right**: put the checkpoint as late as it can go. Do the most work before involving the user, so they are asked once, late, with everything prepared.
- **Brief**: what a checkpoint shows the user: a tight, decision-ready summary (what was produced, why, and a link to the result itself), never the raw output.

## Files

In your own folder, under `procedures/`:

- **`<name>.md`**: one spec per procedure; the source of truth.
- **`NOTES.md`**: raw notes on the user's world: the tools they use, the channels they process, and their own terms for both, in their own words. When it is empty or thin, interview the user about their world before specifying anything. Handle fuzzy terms as `skills/terminology/SKILL.md` describes.

## Done

A spec is done when an implementer agent could build it without asking a single question.
