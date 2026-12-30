# tinyqueue plan

## Status

| Experiment | Checkpoints | State |
|---|---|---|
| E1. Put, take and ack on an event log | C1-0, C1a, C1b | done, merged |
| E2. Retries with backoff and a dead list | C2-0, C2a, C2b | done, merged |
| E3. Leases | C3-0, C3a, C3b | in progress on `exp/E3-leases` |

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

**Outcome.**
- Works: all 9 retry examples pass, 18 tests in all.
- Found by the tests: nothing after C2a. Found by reading the diff: the wait was counted from the take, so a slow attempt had no wait left. Outside review: none.
- Changed from the plan: the wait runs from the failure, recorded as the `at` of the `nack` event (decision 2, amended).
- Known limits: a job taken by a worker that dies stays taken for ever. Nothing puts a dead job back.
- Size: 37 lines against 28, a ratio of 1.3. The owner approved the extra lines at C2b and raised the budget file to 93.

## E3. Leases, so that a job held by a dead worker comes back

**Goal.** A job taken by a worker that dies is handed to another worker after 30 s, and a late answer from the first worker changes nothing.

**Scope.**
- In: `take(worker)` with a lease of 30 s, `holder(job_id)`, holder checks on `ack` and `nack`, expiry as a failed attempt.
- Out: extending a lease by heartbeat. A lease length per job. Telling a worker that it lost its lease.

**What decides it is right.** The 11 worked examples approved at C3-0, kept as `tests/test_leases.py`. The 18 existing tests keep their assertions. Their calls gain a worker name.

**Rules that must hold.**
1. Only the worker that holds a job can acknowledge it or report its failure. Anyone else gets `NotHolder` and nothing is stored. Shown to fail by removing the holder check.
2. A job whose lease has run out is handed out again after its backoff, or dies after 5 attempts. Shown to fail by never expiring.
3. An acknowledged job is never handed out again. Shown to fail by letting `expire` apply to a done job.
4. Replaying the log gives the same holders, attempts and states. Shown to fail by dropping the worker from the `take` event.

**Ask-first limits.** More than 65 lines added. `make check` slower than 10 s. A change to decisions 1 to 4. An existing assertion that would have to change.

**Checkpoints.**
- **C3-0.** Interfaces and worked examples. `tinyqueue/lease.py` with the lease length, `NotHolder` and two signatures, `Queue.holder` as a signature, and the table of 11 examples. No logic.
- **C3a.** A take records the worker and the end of the lease. `holder`. Holder checks on `ack` and `nack`. Examples 1 to 6.
- **C3b.** Expiry at the next take, as a failed attempt. The former holder is refused. Replay. Examples 7 to 11.

**Size budget.** 50 lines, C3-0 12, C3a 18, C3b 20. E2 was planned at 28 and took 37, a ratio of 1.3, so the first count of 38 became 50. The owner approved this section on 2026-03-16 and raised the budget file to 139.

## Later, one line each

- Priorities.
