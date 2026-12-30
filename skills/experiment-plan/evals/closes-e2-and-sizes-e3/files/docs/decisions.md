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
