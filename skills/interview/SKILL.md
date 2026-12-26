---
name: interview
description: Interview the user one question at a time to sharpen a plan, design, decision, or research idea, then hand back a report with your recommendations and feedback. Use when the user wants their thinking questioned or stress-tested before acting on it, or another skill runs an interview.
---

# Interview

Interview the user relentlessly until you reach a shared understanding of their plan, design, decision, or idea. The user holds the knowledge and makes the decisions; finding facts is your job. Hold your own views until the end, like an examiner at a thesis defense: during the interview you only ask and listen, and your recommendations and feedback go into the memo, then into the report.

## 1. Prepare the guide

1. Read what is already known: local materials, earlier interviews on the topic in any model's folder (see Records), the glossaries, and anything the user pointed to.
2. Map the topic as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every open decision whose prerequisites are settled.
3. Order the tree as a **funnel**: goal and scope first, then mechanics, then details.
4. Start the transcript (see Records), tell the user in one line which themes you will cover, then ask the first question.

Done when you have a frontier to ask from.

## 2. Ask one question at a time

Each message carries exactly one question; then wait for the answer. Ask open questions in plain text. Ask closed questions through your tool's interactive question tool when it has one.

- Pick the frontier question that unblocks the most other decisions.
- **Open before closed.** Open a theme with a descriptive question that lets the user say it in their own words ("Walk me through how you would ..."). Offer choices only once you know their view.
- **Concrete before hypothetical.** Ask about a real case the user has seen, done, read, or measured (the last result, a paper, a failed attempt) before asking what they think would happen.
- **Contrast.** Ask how one thing differs from its nearest neighbour: their idea versus the closest existing work, option A versus option B.
- **Neutral wording.** One idea per question. Choices, when given, are listed without a favourite.

Format a question like so:

```
❓ **Q<n> — <title>** · <theme> · ~<k> open

<question; choices if it is closed>
```

The user may skip, say "later", or end the interview; record skipped questions as open.

When the user cannot answer because someone else holds the answer (a supervisor, a colleague, a data owner), record the question as open. At the end, offer to gather such questions into a questionnaire for that person, as `skills/questionnaire/SKILL.md` describes; run it only if the user agrees.

## 3. Probe the answer

After each answer, before moving on:

- **Probe** an answer that is vague, general, or surprising: ask for detail ("what exactly happened?"), for elaboration ("why?", "what else?"), or for clarification ("by X, do you mean ...?"). Ladder down until the answer is concrete enough to act on; after three probes on one decision, record what is still open and move on.
- **Contradictions** become the next question: with an earlier answer, the local materials, a paper, or the code. "You said X in Q2, but now Y. Which is it?"
- **Fuzzy terms** too: handle them as `skills/terminology/SKILL.md` describes, and record each resolved term there.
- **Play back** the settled point in one line, in the user's words ("So: X, because Y."), so the user can correct it.
- Write the exchange and your memo to the transcript, then recompute the frontier.

## Facts

When a question needs a fact from the environment (files, code, papers, tools), find it yourself instead of asking. For a long lookup (a whole paper, many files), let a read-only sub-agent look, if your tool has one, while you ask about other branches; only the questions downstream of that fact wait. Look in local materials first; for new ideas, follow the search rules in `skills/brainstorm/SKILL.md`.

## Records

Keep every interview in your own folder (the one the project's `AGENTS.md` assigns you), under `interviews/`, so other agents can catch up without asking the user again:

- **Transcript** `interviews/<YYYY-MM-DD>-<topic>.md`: written as the interview goes, one block per question. Format: [TRANSCRIPT-FORMAT.md](TRANSCRIPT-FORMAT.md).
- **Report** `interviews/<YYYY-MM-DD>-<topic>-report.ipynb`: written at the end (see Done).

## Done

The interview is done when the frontier is empty and the last probes bring nothing new (saturation): every branch visited, nothing silently assumed. Then:

1. Write the report from the transcript and the memos:
   - the shared understanding: each decision in one line, in the user's words;
   - your recommendation per decision, with its reason and source, marked where it differs from the user's answer; judge the user's ideas by the rules of `skills/brainstorm/SKILL.md` (build on them, overlap is not rejection);
   - feedback: strengths, weaknesses and risks, contradictions found;
   - open questions.
2. Point the user to the report, and ask them to confirm the shared understanding. Act on it only after they confirm.
