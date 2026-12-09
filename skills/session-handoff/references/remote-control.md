# Continuing on the phone with Remote Control

_Applies to Claude Code only._

Remote Control runs Claude Code on the laptop and lets the user drive it from the Claude app on the phone. Files, tools, memory and settings stay on the laptop, so the session-handoff files work unchanged.

## Start
Start from the **project root**, not from the workspace folder. Claude's memory is keyed to the starting folder, so starting elsewhere loses it.

```bash
cd "<project root>"
claude remote-control        # or type /remote-control inside a running session
```
Scan the QR code with the phone, or open the session from the app's Code section.

Stop it with Ctrl+C when back at the laptop, then continue in the IDE. The IDE chat is a separate session; STATUS.md bridges the two.

## Keep the laptop available
- Plug it in. Set sleep to Never while plugged in, and set the lid-close action to "Do nothing".
- The session ends if the laptop sleeps, restarts or goes offline. Restart Remote Control; nothing in the workspace is lost.

## Windows / Git Bash quirks
- If Git Bash runs in mintty with `MSYS=disable_pcon` (check `C:\Program Files\Git\etc\git-bash.config`), Windows console programs see no TTY. Plain `claude` then fails with *"Input must be provided either through stdin or as a prompt argument when using --print"*. Use `winpty claude remote-control`, or run Git Bash inside Windows Terminal.
- The same quirk affects an interactive `python` REPL (use `winpty python`). Scripts and `python -c` work without it.
- If `claude` is "not found" after installing, add `~/.local/bin` to PATH in `~/.bash_profile`. If `python` resolves to the WindowsApps Store stub, put the conda env first in PATH (the env folder, `Scripts`, `Library/bin`).
- After any PATH change, open a **new** Git Bash before starting Remote Control, so the session gets the new PATH.
- To check what a fresh remote session sees, ask it to run `which python; python --version` in Bash. A test launched from inside another Claude session inherits that session's environment and can mislead.

## Sign-in expiry
- `claude auth status < /dev/null` prints `loginExpiresAt`. When it is near, the user must run `claude auth login` at the laptop. It can't be done from the phone.
- Put the expiry date in STATUS.md reminders, and remind the user a few days before.

## Working from the phone
- Keep chat replies short. Put long material into notes and point to them.
- Writes and commands still ask the user for approval on the phone unless the user has pre-approved them.
- Image or PDF attachments sent from the phone land in the conversation, not on disk. Prefer links, such as arXiv URLs, that Claude downloads into the workspace.
