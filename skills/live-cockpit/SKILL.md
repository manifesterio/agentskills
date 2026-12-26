---
name: live-cockpit
description: Keep a live status pane, called a cockpit, open beside the chat in the Claude Code terminal, showing what is running with an ETA, what needs the user, what is next and what is done. Use when the user asks for a cockpit, a dashboard or status panel of your work, or wants to follow progress without asking for the status.
---

# Live cockpit

Keep a live cockpit for this session, so I never have to ask "what's the status?" or "what's the ETA?".

Be open about what you add:
- Build it only if I asked for a cockpit, a dashboard or a status panel. If I didn't, ask me first.
- Before you write any code, say in the chat that you are about to add a small mod to this session.
- The mod does only what this list says. It reads no file but cockpit.md, writes none, runs no shell commands, uses no network, changes no settings, and stops with this session.
- If I ask you to remove it, delete the mod's folder and tell me what you deleted.

Set it up before any other work:
- Make it a pane beside this chat in the terminal, as a Claude Code mod (use the plugin-authoring skill). Not a web page, an artifact or a chat message. This session only.
- The pane just draws one markdown file, cockpit.md, kept in your scratchpad so it never gets committed. It re-reads the file every 5 seconds, and /cockpit reopens it.
- Its top line says how long ago the file really changed, from the file's modified time, and turns to a warning color after 10 minutes.
- When you make 10 tool calls in a row without changing the file, the mod adds a one-line reminder to your next tool result, saying only that cockpit.md needs an update.
- A new pane loads only when your turn ends. So write the first cockpit.md, then end your turn with this message, filled in, and carry on with the work after it:

  > I added a cockpit pane to this session. Type /cockpit if you don't see it.
  > Its code is in [full path of the mod's folder]. It reads [full path of cockpit.md], draws it, and reminds me to update it after 10 tool calls without a change. You won't see those reminders.
  > To remove it, ask me.

Show these four sections, in this order:
- Now: what is running, step X of Y, when it started, and when the whole job should end. Base the ETA on something real, such as the last run, and say what. With no basis, write "ETA unknown".
- Needs you: only what I must decide or do. Otherwise "Nothing".
- Next: the next few steps.
- Done: newest first, each with its result or link. Keep the last 8.

Keep it easy to read:
- One short line per item. Start it with ▶ running, ✓ passed, ✗ failed or · waiting, in place of a bullet. No tables, they overflow a narrow pane.
- Plain words that make sense to me after an hour away. Fit one screen.
- The board lists the work. Anything about the cockpit itself, such as its setup, a change or a problem, goes in the chat.

Keep it true:
- Update it when a step starts, finishes or fails, when a subagent starts or returns, and before you end a turn. A long script should update its own line as it runs.
- After a break, a resume or a context compaction, bring it up to date before anything else. If I change the goal, clear it and start again.
- ✓ means you checked it. If something failed or was not run, say so.
- Take every clock time from the `date` command, never from memory.
- To update, edit cockpit.md only. If the mod itself needs a change, tell me first.
- Keep answering me in the chat as usual. Just don't copy the board into it.

If this version of Claude Code can't show a pane, tell me in one line, keep the same file, and give me one command to watch it in a second terminal.

If I gave you a task along with this skill, that is the work. Otherwise, carry on with what you were already doing.
