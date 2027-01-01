# Permission rules

The goal is one rule that covers every call to `scripts/hive_client.py`, whatever its arguments are. Apps, versions and the user's own settings differ, so the test in "One approval" decides, not this file: give a rule beforehand only to an app that is known to ask, and add one when the test shows that an app asks.

## When an app asks

1. Look up how this app writes permission rules now, in its own documentation: what a rule is compared with (the first words or the whole line), and whether it also lets the command leave the app's sandbox, which may block `127.0.0.1`.
2. Write a rule for the client with any arguments, using the same path as in the calls. Do not rely on an "always allow" button before reading what it saves: it may save the exact line, with its key and post id, and then it never matches again.
3. Run the test again.

Scripts and programs that the contracts need get a rule of their own, written the same way. A rule for a whole interpreter, such as `python`, allows any code: tell the user when one is needed.

## Starting points

These may be out of date. Only the Antigravity rule for Windows has been tried; the others come from the apps' documentation. `python` stands for the interpreter as it is written in the calls.

| App | What to expect | Rule, if it asks |
|---|---|---|
| Claude Code | in auto mode, no rule was needed | `Bash(python skills/hive-mind/scripts/hive_client.py *)`, and the same with `PowerShell(...)` on Windows, under `permissions.allow` in its settings or through `/permissions` |
| Codex | with automatic review on, no rule was needed | a `prefix_rule` with the interpreter and the script's path in `~/.codex/rules/default.rules`, then restart |
| Antigravity | its Auto preset still asked for every call | Settings > Permissions > Terminal commands > Allow. On Windows a rule must match the whole line, see below. Elsewhere the first words are enough: `python skills/hive-mind/scripts/hive_client.py` |

Antigravity on Windows:

```text
regex:[^\s;&|]*python\.exe skills/hive-mind/scripts/hive_client\.py( [^;&|<>$()\n]*)?
```

It matches only calls that start with a path to `python.exe` without spaces, and no call with `;`, `&`, `|`, `<`, `>`, `$` or brackets in it. So write the full path, and pass every text with `text=@<file>`.
