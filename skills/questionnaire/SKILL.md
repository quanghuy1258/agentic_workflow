---
name: questionnaire
description: Turn what the user cannot answer alone into a questionnaire for the one person who can (a supervisor, a colleague, a data owner), to fill in async or together in a meeting, then digest the filled-in answers. Use when the user needs facts or decisions that someone else holds, says they must ask someone, or brings back a questionnaire that was answered.
---

# Questionnaire

The user needs something that only another person knows. Turn it into a **questionnaire**: a Markdown document the user hands to one person, who fills it in async or together with the user in a meeting.

**Ask about the send, not the subject.** Ask the user only what they can always answer: who the questionnaire goes to, and what they need back. The questions in the document then target the **gap** between what the recipient knows and what the user needs.

Ask the user one question per message, as in `skills/interview/SKILL.md`, and wait for the answer before the next one.

## 1. Who is it going to?

Ask, one at a time: the recipient's role, their expertise, and their relationship to the user. This fixes the tone and how much context the document must carry.

Done when you know who the recipient is and what they know that the user doesn't.

## 2. What do you need back?

Ask for the decisions or facts the user cannot settle alone, one at a time, until the user says there is nothing more.

Done when you have a concrete list of what the user must walk away able to do or decide.

## 3. Write the questionnaire

Write it to `questionnaires/<YYYY-MM-DD>-<slug>.md` in your own folder (the one the project's `AGENTS.md` assigns you), following the template below, and report the path. Markdown, not a notebook: the user sends it by email or chat.

- Write in the user's language; translation comes in step 4.
- Order the questions most important first, since async may give only one pass, and group them under `##` headings by theme once there are more than a handful.
- When the user words a question or any other text, keep their words: fix only severe grammar errors, typos, and very weird word usages.
- Material from a paper or other source states that source. Never present it as a new idea.
- Start each question or block you word with your folder name in brackets (`[Claude]`, `[ChatGPT]`, `[Gemini]`), so it stays apart from the user's words. The user removes the tag before sending.

Done when the file exists and every item from step 2 is covered by a question.

## 4. Final version

When the user approves the draft, ask, one at a time: which language the recipient reads, and whether to polish the text lightly. Write the final version to `questionnaires/<YYYY-MM-DD>-<slug>-final.md`: translated as close to the user's wording as possible, and polished only if the user said so. Keep the draft as it is.

Done when the final file exists and the user has checked it.

## 5. Digest the answers

When the user brings back the filled-in questionnaire, read it and write, at the end of the final file under `## Digest`:

- what is now known or decided, one line each, pointing to the question;
- what is still open: questions left blank, answered "I don't know", or answered in a way that raises a new question.

Tell the user both lists in short. If the `session-handoff` skill is available, log the decisions there as well, so later sessions do not ask again.

## Template

```md
# <Questionnaire title>

**Purpose:** why this questionnaire exists and the decision riding on it.

**From:** <the user>, **To:** <the recipient>, **How your answers will be used:** <where they go>

## Context

One paragraph orienting a recipient who wasn't in the user's head. Enough to answer well, not a page.

## How to answer

Deadline and rough effort. Partial answers and "I don't know" are useful: flag anything you're unsure of rather than skipping it.

## <Theme heading>

### <One question, one idea, never compound>

_Why this matters: <only where the question could be misread or invite a throwaway answer>._

>

## Anything else?

Anything we didn't ask that we should know?
```
