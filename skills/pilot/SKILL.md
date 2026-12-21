---
name: pilot
description: Plan experiments under fixed resources and a time limit B, run a pilot first for any experiment longer than B so that infeasible ones are dropped early, and decide what to do after each run. Use when the user plans experiments (especially long GPU or HPC runs), asks whether to pilot or run full, designs a pilot or its success criteria, or brings back the result of a run to decide the next step.
---

# Pilot

A pilot is "a study in which a future study, or part of it, is conducted on a smaller scale to ask three questions: can it be done, should we proceed with it, and if so, how?". Here "should we proceed" also covers whether the idea works.

**Goal.** Every experiment the user lists gets an answer. Pilots spend little time finding and dropping infeasible experiments early, instead of running them full. The work goes on until a full run keeps a good result; a project does not stop.

**Roles.** The user decides and runs long jobs (such as on HPC, which you cannot access); you plan, check, and record, and read the results the user brings back. Below, `<folder>` is your own folder, the one the project's `AGENTS.md` assigns you.

## Steps

1. **Determine the constraints.**
   - Fixed constraint: the allocated resources, given as the full hardware and software specifications.
   - Cost constraint: B, the maximum run time of one pilot, set by the user for each project. Only time counts.

   Done when both are written in the plan and the user has confirmed B.
2. **List the experiments.** Every experiment must meet the fixed constraint. For each, estimate its run time C. If C ≤ B, it runs directly; if C > B, it goes to pilots.

   Done when every experiment has its C and its route.
3. **Design the runs**, for every experiment.
   - C ≤ B: the run is the experiment itself.
   - C > B: each key uncertainty of the experiment is exactly one pilot, designed from the experiment:
     1. **Choose the part** that holds the uncertainty.
     2. **Scale down:** reduce what must be reduced to fit B; keep what the uncertainty depends on.
     3. **Record the differences** from the experiment, and which conclusions should transfer to the full run.
   - No key uncertainty: no pilot; write why.
   - Total time of the pilots ≥ C: drop them and run the experiment directly.
   - A pilot that only shortens the run: save a checkpoint at its end, so that a green result continues into the full run instead of restarting.
   - Every run: before it starts, write which question it answers and two thresholds, low and high.

   Done when every run has its question and thresholds written before it starts.
4. **Run and decide.** Compare the result with the thresholds: below low is **red** (not worth going on, even with changes); between is **amber** (a problem that can be fixed); above high is **green** (go on as designed).
   - Green: a direct run is done. When all pilots of an experiment are green, run the experiment full; it goes through steps 3 and 4 itself.
   - Amber: back to step 3 to redesign the run (see What to change). Each rerun is the user's decision.
   - Red: back to step 2 to drop or replace the experiment.

   Done when the colour, the decision, and its reason are recorded.

## What to change (amber)

1. Decide where the problem lies, with evidence: only in the run (for example its scale-down or a bug), or in the experiment itself.
2. List every possible fix, in the idea, the experiment design, or the setup, and judge each for its likely effect and its cost.
3. Choose, and record why.

## The plan

Keep one plan per project, `<folder>/pilot/<project>.ipynb`, a notebook of Markdown cells in the user's language; build it as the `research-workspace` skill builds notes, if available. It holds:

- the constraints (step 1);
- a table of experiments: name, C, route (step 2);
- one cell per run: experiment, question, part, scale-down, differences, thresholds, then result, colour, decision, and reason.

Write a run's thresholds before it starts and never change them afterwards; a later change is a new run. Log each decision through the `session-handoff` skill, if it is available.
