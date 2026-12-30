# Agent skills

Skills for coding agents, by [Manifester](https://github.com/manifesterio).

| Skill | What it does |
|---|---|
| [live-cockpit](skills/live-cockpit/SKILL.md) | Keeps a live status pane open beside your Claude Code chat, so you never have to ask "what's the status?" |
| [experiment-plan](skills/experiment-plan/SKILL.md) | Plans work as numbered experiments with checkpoints, before any code is written |
| [run-experiment](skills/run-experiment/SKILL.md) | Builds one experiment checkpoint by checkpoint and stops for you at each one |
| [session-handoff](skills/session-handoff/SKILL.md) | Writes the starter prompt for the next session from the repository's current state |
| [bug-hunt-handoff](skills/bug-hunt-handoff/SKILL.md) | Briefs a separate session to attack new code, then sorts what it finds |
| [gates-before-code](skills/gates-before-code/SKILL.md) | Builds the tests that decide pass or fail before the code they judge |
| [design-session](skills/design-session/SKILL.md) | Designs a schema, an API or a format with you, where you make every decision |
| [gate-ladder](skills/gate-ladder/SKILL.md) | Decides which checks run per commit, per push, per pull request and nightly |
| [mine-sessions](skills/mine-sessions/SKILL.md) | Reads your own session logs and proposes skills and rules from what you repeat |

## The experiment loop

Eight of these skills are one way of working. Claude builds in small steps, and you can stop or turn the work at each one.

1. `design-session` settles the design. You decide, and Claude writes each decision down.
2. `gates-before-code` builds the tests first, when the work must match something that exists.
3. `experiment-plan` cuts the work into experiments. Each has a goal, the tests that decide it, limits that bring a question to you, and checkpoints.
4. `run-experiment` builds one experiment. It stops first at interfaces and worked examples with no logic. After that each checkpoint goes tests first, then code, then a report and one question.
5. `bug-hunt-handoff` has a separate session attack the result, and makes sure that no finding is lost.
6. `session-handoff` hands the next piece of work to a fresh session.

`gate-ladder` keeps the checks fast enough that nobody skips them. `mine-sessions` is how these skills were found.

The skills read your project's facts from the repo's `CLAUDE.md` or `AGENTS.md`: the check commands, the hard limits, and who may merge. A template is in [`skills/experiment-plan/assets/project-rules.md`](skills/experiment-plan/assets/project-rules.md).

Install a skill by its name:

```
npx skills add manifesterio/agentskills --skill run-experiment -a claude-code -g
```

`experiment-plan`, `run-experiment`, `session-handoff` and `bug-hunt-handoff` have test cases under `evals/`. The other four have not been tested in a session yet. `tests/run.sh` tests the scripts that the skills bundle.

## live-cockpit

Claude keeps one short status file up to date as it works, and a pane beside the chat shows it:

```
Updated 12s ago

Now
· Paused at check 3 of 6, schema
· ETA about 2 min after you answer, from the waits in the scripts

Needs you
· Change schema.toml from version 1 to 2?

Next
· Rerun check 3
· Checks 4 to 6: integration, package, smoke

Done
✗ Check 3, schema: wants version 2, file says 1
✓ Check 2, unit tests: passed in 20s
✓ Check 1, lint: passed in 17s
```

You look at the pane instead of asking, so status questions stop filling the conversation.

### Install

```
npx skills add manifesterio/agentskills --skill live-cockpit -a claude-code -g
```

Leave out `-g` to install it for the current project only.

### Use

Type this in a session, whether it is new or already working:

```
/live-cockpit
```

You can add a task after it: `/live-cockpit run the release checks`. `/cockpit` reopens the pane if you close it.

### What you need

- Claude Code 2.1.287 or later, in the terminal. The pane is a [mod](https://code.claude.com/docs/en/plugins/mods/overview.md), which Claude writes for that session.
- A window at least 144 columns wide for the pane to open by itself. In a narrower one, type `/cockpit`. If Claude is busy, it opens when the turn ends.
- In auto mode the pane loads without a question. In the default mode, Claude Code asks once whether to turn on the mods written in the session.

### What it adds to your session

Claude writes a small mod for the current session and tells you which folder its code is in. The mod:

- reads one file, `cockpit.md`, and draws it in the pane
- adds the `/cockpit` command
- reminds Claude to update the file after 10 tool calls without a change. Claude sees this reminder and you don't.

The skill tells Claude that the mod must not write files, run shell commands, use the network or change settings. To remove it, ask Claude to delete the cockpit mod.

### Without installing

Paste this prompt into any session. To start a new task with it, add a last line: `The work: ...`

<details>
<summary>The full prompt</summary>

````markdown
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
````

</details>
