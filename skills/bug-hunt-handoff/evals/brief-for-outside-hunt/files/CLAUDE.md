# tinyqueue rules

tinyqueue is a small job queue library. Its state is the replay of an append-only event log.

## Checks

- Before every commit: `make check`. It runs the unit tests and the size budget.
- A change to documents only may skip it.
- The checks are light and run on this machine.

## What decides right and wrong

- The worked examples approved at a checkpoint, kept as tests.
- Delivery is at least once. A handler must cope with a repeat (decision 3).

## Hard limits

Things never to do, and never to offer as an option.

- The event log is append-only. Never rewrite, truncate or delete it.
- Standard library only. No third-party packages.
- Every change of state is an event in the store first. Memory is rebuilt from events alone.
- The clock is passed in. Never read the system clock inside `tinyqueue/`.

## Code

- No decision, plan or ticket ids in code or comments. Say the rule in words.
- The size budget is in `tools/loc-budget.txt`. Raising it is the owner's decision.

## Git

- Work on `exp/<id>-<name>` branches. `main` takes pull requests only.
- Only the owner merges.

## Where things live

- Plan: `docs/plan.md`
- Decisions: `docs/decisions.md`
- Progress notes: `docs/progress/`
- Handoffs: `docs/handoff/`
- Open issues: `docs/issues.md`
