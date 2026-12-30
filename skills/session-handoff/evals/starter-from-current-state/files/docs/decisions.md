# Decisions

**1. The queue's state is the replay of an append-only event log.**
- Reason: restart and normal work share one code path, and the log shows what happened.
- Decided on 2026-03-02.

**2. A failed attempt waits 1 s, the wait doubles with each failure, and a job dies after 5 attempts.**
- Reason: a job that always fails must not loop for ever or flood the workers.
- Decided on 2026-03-09.
- Amended on 2026-03-11: the wait runs from the failure, not from the take. A slow attempt had no wait left.

**3. Delivery is at least once.**
- A job may be handed out again after a failure, so a handler must cope with a repeat.
- Reason: exactly once would need the handler's side effects inside the queue's log.
- Decided on 2026-03-02.

**4. The clock is passed in.**
- Reason: tests control time, and a replay never reads the wall clock.
- Decided on 2026-03-02.

**5. A take gives the worker a lease of 30 s.**
- Reason: a worker that dies must not hold a job for ever. 30 s is six times the slowest handler we have.
- Rejected: a heartbeat that extends the lease. It needs a timer in every worker.
- Decided on 2026-03-16.

**6. A lease that runs out counts as a failed attempt.**
- The job waits its backoff and is ready again, or dies after 5 attempts.
- Known difference: the first worker may still be running when the second one starts, so the job can run twice at once. This is accepted under decision 3.
- Decided on 2026-03-16.

**7. Only the worker that holds a job may acknowledge it or report its failure.**
- Any other caller gets `NotHolder` and nothing is stored.
- Reason: a late answer from a former holder must not undo the new holder's work.
- Decided on 2026-03-16.
