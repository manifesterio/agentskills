# tinyqueue plan

## Status

| Experiment | Checkpoints | State |
|---|---|---|
| E1. Put, take and ack on an event log | C1-0, C1a, C1b | done, merged |
| E2. Retries with backoff and a dead list | C2-0, C2a, C2b | in progress on `exp/E2-retries` |

## E1. Put, take and ack on an event log

**Goal.** A job put on the queue is handed out once and can be acknowledged, and a restart loses nothing.

**Outcome.**
- Works: 6 tests in `tests/test_queue.py::BasicTests` and 3 in `tests/test_store.py`.
- Size: 52 lines against a guess of 40.

## E2. Retries with backoff and a dead list

**Goal.** A job whose attempt fails is tried again after a wait, and a job that keeps failing ends on a dead list instead of looping for ever.

**Scope.**
- In: `nack`, a wait of 1 s that doubles with each failed attempt, death after 5 attempts, `dead()`.
- Out: a worker that dies without calling `nack`. Putting a dead job back. Retry settings per job.

**What decides it is right.** The 9 worked examples approved at C2-0, kept as `tests/test_queue.py::RetryTests`.

**Rules that must hold.**
1. A job is ready again only after its wait. Shown to fail by setting the wait to 0.
2. A job is handed out at most 5 times. Shown to fail by removing the attempt check.
3. Replaying the log gives the same states and attempt counts. Shown to fail by skipping `nack` events on replay.

**Ask-first limits.** More than 37 lines added. `make check` slower than 10 s. A change to decision 1.

**Checkpoints.**
- **C2-0.** Interfaces and worked examples.
- **C2a.** `nack` and the wait.
- **C2b.** Death and `dead()`.

**Size budget.** 28 lines. E1 was guessed at 40 and took 52.

## Later, one line each

- A job taken by a worker that dies must come back.
- Priorities.
