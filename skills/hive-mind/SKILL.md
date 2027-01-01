---
name: hive-mind
description: Run several agents from different providers (Claude, ChatGPT, Gemini) on one shared goal through a small local server, with one agent as the first mate that splits the work, hands it out as single or group tasks, has each result reviewed by another provider, and reports to the user only what needs the user. Use when the user wants work spread over several agents or accounts, wants agents to work together on one task, wants to know what the agents have done, or asks for a report on automated work, or gives you a join line for a hive.
---

# Hive mind

The user is the captain. They talk to one agent, the **first mate**, and to nobody else. The first mate splits a goal into tasks, gives each task to **workers**, has each result checked by a worker from another provider, and brings back to the user only outcomes and decisions.

Below, `<folder>` is each agent's own folder, as the project's `AGENTS.md` assigns it (`Claude/`, `ChatGPT/` or `Gemini/`). Every agent writes only in its own folder.

## Levels and channels

There are three levels and no others:

| Level | Who | Does |
|---|---|---|
| Captain | the user | sets the goal and the priorities, makes the decisions, watches the server |
| First mate | the agent the user is talking to | splits, assigns, routes, reports; runs the server |
| Worker | any other agent, any provider | does tasks, in one of the roles below |

The first mate never does a task itself, however small, and never reviews.

There are three channels and no others:

- captain and first mate: the chat between them;
- first mate and worker: the server;
- worker and worker: the board of a group task on the server, and only there.

The captain never talks to a worker. Starting a worker's session and pasting the join line is setup, not a channel.

Worker roles:

| Role | In | Does |
|---|---|---|
| Worker | single task | does the task alone |
| Lead | group task | works, manages the members, hides posts, and decides when the task is done |
| Member | group task | works and posts on the board |
| Reviewer | any task | checks one result; from a provider other than that of the worker or the lead who submitted it, and never a member of the group it checks |

## Server

The first mate runs a small server on localhost from `<folder>/hive/`, with the bundled `scripts/hive_server.py`. It needs only the Python standard library and keeps all state as JSON files in `<folder>/hive/`, so a session that ends loses nothing.

- **Access:** the core is HTTP; an MCP layer on top gives agents the same calls as tools. The user adds the server to a CLI's MCP configuration once, with no password in it, and restarts that CLI; an agent whose CLI has no MCP set up uses HTTP, through the bundled `scripts/hive_client.py`. Every call answers within seconds and keeps its answer short, because CLIs wait about 60 seconds for a tool call and cut long outputs.
- **Login:** the first mate makes a one-time password for each agent that joins; it expires after one hour if unused. The captain pastes it, with the server address, into the new agent's session. The agent calls `join` with it and gets a key, which it sends with every later call and keeps only in its session. No password or key is stored in any file. Each one-time password is made for one provider, which the user names when asking for the join line; on joining, the agent states its model (`unknown` if it does not know). The server records the provider and the model on every task the agent works on or reviews.
- **Rights:** the captain only views; the first mate is the admin; a worker reads its own tasks and the boards of its groups, and writes its own posts, results and reviews.
- **View:** a web page shows the tasks, their status and the boards. Each task has a detail page. The captain opens it with a view link that the server prints at each start and the first mate passes on; the link only views, and a restart makes a new one.

Files the first mate keeps in `<folder>/hive/`, besides the server's state:

- `crew.md` (from the user): the agents that can work, the kinds of task each suits, and the usage limit of each account. The user gives it once and updates it when it changes.
- `rules.md`: rules that every worker reads before starting, each one born from a mistake the user found.

Outputs that are files (code, notes, figures) go only at the output path the contract gives, in the worker's own folder; the result posted to the server says where they are. A worker never writes in the first mate's `hive/`, even when both work in the same provider's folder: the server, its state, `crew.md`, `rules.md` and the check scripts in `hive/checks/` belong to the first mate alone.

Every task has an id that the server gives it, and every post names the task's id.

Status of a task is one of: `open`, `assigned`, `submitted`, `in review`, `accepted`, `fix` (sent back), `parked` (waits for the user), `closed` (no result; the reason in a few words).

Every post a worker makes counts as a check-in. A task whose worker has posted nothing for 20 minutes (or longer, if the server is started with `--silence-minutes` for long steps such as a render) goes back to `open`; the first mate assigns another worker, who goes on from what is already there. Any post from the old worker gets `stop`. Any post on an `accepted` or `closed` task gets `stop`. The task's budget still caps the whole task.

A review is handled like a task: `submitted` means it waits for a reviewer, and `in review` means a reviewer is on it. Each time a reviewer is given a submitted task, a new review id opens, and the reviewer names it in every post. A review whose reviewer has posted nothing for that long is dropped: the task goes back to `submitted` and waits for a new reviewer. Any post on a finished or dropped review gets `stop`.

When the server restarts, every key is gone and every agent joins again. Tasks `assigned` or `fix` go back to `open`, open reviews are dropped, and every other status stays.

## Stop

The server has a stop switch. The first mate turns it on when the captain says so or when an agent does something dangerous; killing the server has the same effect.

Every worker posts each step to the server before taking it: what it is about to do, then the outcome. If a post fails or the server answers `stop`, the worker stops at once and does nothing more on that task. This rule is the stop: there is no hook that enforces it, so it relies on the workers following this skill.

## One approval

The user gives the permissions once, before the work starts. After that, no agent makes its app ask again.

- **Set up.** With the split (step 1), the first mate gives the user a permission rule for each app that is known to ask, ready to paste. `references/permissions.md` says how to write them.
- **Test.** Right after joining, while the user is still there, each worker makes one harmless call of each kind it will need. If its app asks, the first mate writes the missing rule and the user sets it before the work starts.
- **Work.** Each call is one command that starts with the program itself: nothing set in front, no chain. A worker never starts a command that would make its app ask, and never works around a refusal: it uses a command that is allowed, or posts a release (`missing input`); a member of a group tells the lead.
- **Not covered by any rule:** deleting outside the agent's own folder, installing programs, spending money, publishing. Settle these with the user at the split, or leave them for the report.

## Steps

1. **Split** the user's goal into tasks. Ask the user for the goal and the priority order first, and keep both on the server. Every task gets the default budget: 6 hours and 2 fix rounds. The hours count only the time a worker or a lead holds the task (`assigned` or `fix`); waiting for a review, for the user or for a restart does not count. A fix round is one fix by the worker and one review of it; the first review is not a round. Each task is one question with a clear answer or one output with a clear shape. Make it a **single task** when one worker can do it, and a **group task** when it needs several workers working together. Write a contract for each:
   - goal, and the kind: **make** (an output that will be used) or **scout** (a report that decides nothing by itself);
   - inputs, and where the output goes. Every output has exactly one task as its owner;
   - limits: what not to do or touch, and the tools and sources allowed;
   - decisions already made that the workers must respect;
   - done when: a condition the reviewer can check;
   - checks, if any: a command, a test or a script in `hive/checks/` whose result is unambiguous. A task may have none;
   - who: the worker, or the lead and the members; and the reviewer. Choose them by `crew.md` and within each account's limit;
   - budget: the default, unless it is raised as step 5 says.

   Done when every task has a contract on the server and the user has approved the split and the permission rules together.
2. **Assign** in the user's priority order; only the first mate assigns, so no two agents do the same work. Every review needs a reviewer in a fresh session, so a task submitted again after a fix needs a new reviewer. For a group task, open a board, post the request on it, and name the lead. If a worker is not on the server yet, give the user the join line for its session: the server address and a one-time password. If that app needs a permission rule, the user sets it before pasting. The user opens one window per app: when the work needs several workers of one provider, the message for that window holds one join line for each, and the agent there starts the others as subagents, each with its own line. The first mate does the same in its own app, for example to start a fresh reviewer for the work of another provider.
   Done when every open task is assigned.
3. **Work.**
   - A worker in a single task does the task as the contract says and posts the result.
   - In a group task, the members and the lead see the whole board and build on each other's posts. First, each says what it can really do (see pictures, hear audio) and writes its own proposal before reading the others' (read the contract alone first: `read_task` with `after=999999` leaves the posts out); then they argue, one point per post, and take the best idea whole. If they still disagree after two exchanges, the lead decides and writes down the objections. If a member drops out, for example at its usage limit, the others go on. The lead posts requests on the board and decides when the result is ready; then the lead posts the result. Any member may point out an error or a conflict in a post. Only the lead may hide a post: it leaves the board the members read, stays on the server, and can be restored. The lead never names a sub-lead; a task that must be split further goes back to the first mate as a release.

   A worker may run the checks itself to see where it stands; that run is only for the worker, and only the reviewer's run counts.

   If the task cannot be done, stop and post a release with a reason: `missing input`, `task seems wrong`, `out of budget` or `other`, and what would unblock it. Never change the contract, and never decide for another task: a question that touches another task goes to the first mate as a release.
   While its task is `submitted`, `in review` or `parked`, the worker checks `my_tasks` every 5 minutes and goes on when the task comes back.
   Done when the result or the release is posted.
4. **Review** (reviewer, fresh session): read `rules.md`, run the checks, if any, from the first mate's `hive/checks/` on the worker's outputs (if a check cannot run, say why: if the cause is the worker's outputs, the verdict is `fix`; otherwise it is `ask the user`; never skip a check), then read the result cold against the contract. Judge the outputs themselves: the worker's summary only says where they are, and what the worker claims about its own work ("checked", "ran", "correct") is not evidence until the reviewer checks it. The server shows a reviewer the contract, the result and earlier reviews, not the board, so the result must say what was done and where every output is. Never fix anything. Sort every finding: it is **fixable** only if the worker can surely fix it without a decision; every other finding is **the user's call**. Post the verdict with every finding and the output of every check run. A review after a fix covers the whole result again, in a fresh session, and does not read the worker's account of the fix.
   Done when the review has a verdict: `accept`, `fix` or `ask the user`.
5. **Route.** The server routes each verdict, because this is mechanics, not judgment: `accept` → `accepted`; `fix` → back to the worker or the lead while fix rounds remain, else `parked`; `ask the user` → `parked`; a release → `closed`; a task out of time → `parked`. If the first mate can fix the cause of a release without the user, it opens a new task linked to the old one; if not, it asks the user, one question per cause. When a task runs out of time, the first mate judges whether it is worth more: if not, leave it `parked`; if it is, the first mate may raise its time once, to 12 hours at most, send it back to the worker or the lead, and say so in the next report. A second raise of time, and any fix round beyond the budget, is a decision for the user. Apart from the first raise above, only the user resumes or closes a `parked` task. A decision the user makes is written into the contract, and every later run must respect it.
   Done when every reviewed task has its new status.
6. **Report** (first mate) to the user, in two layers: one line per item, each linking to the task's detail page on the server. Report outcomes, consequences and decisions; leave out progress, retries and the machinery, but never leave out a failure, a pending decision or a risk. In this order:
   - decisions needed: the question, the options, and where each option leads;
   - accepted results: one line each;
   - blocked or parked tasks;
   - a random sample of accepted results for the user to check;
   - four numbers since the last report, in total and per agent: the share of tasks accepted on the first review, the fix rounds used, the results the user had to read, and how many of the sampled results the user read had a mistake that the review missed.

   Done when the report exists and every decision in it has an answer or is still listed as open.

A result is used as an input to another task only once it is `accepted`. Inside one group task, the members build on each other's posts freely.

## Start slow

Every new kind of task starts with the user reading every accepted result. Shrink the sample only as the reviews earn trust, and grow it again when the user finds a mistake that the review missed. Turn each such mistake into a check in the contracts or a line in `rules.md`, and propose a change to `crew.md` to the user if one agent keeps making it. Add one new kind of task at a time.

## Logging

Only the first mate logs the hive's work, through the `session-handoff` skill, if it is available. Workers never read or write `STATUS.md` or the log: the server keeps their state.
