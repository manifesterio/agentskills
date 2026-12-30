# Findings: leases, branch exp/E3-leases

Method: adversarial tests against the unchanged code, in a fresh clone. Nothing was fixed, committed or pushed.

| # | Finding | Severity | Test |
|---|---|---|---|
| F1 | Under steady load an expired lease is never noticed | High | `repro/test_f1_expiry_under_load.py` fails |
| F2 | `holder` names a worker whose lease has run out | Low | `repro/test_f2_holder_after_expiry.py` fails |
| F3 | A crash between `expire` and the next `take` loses an attempt | Medium | none, see below |
| F4 | Two workers can run the same job at once | High | none, see below |

Run the reproductions from the repository root:

    python3 -m unittest discover -s hunt/repro -q

## F1. Under steady load an expired lease is never noticed (High)

- **Property:** rule 2 of the plan. A job whose lease has run out is handed out again after its backoff.
- **Trace:** w1 takes job 1 at 100 and dies. From 105 on, a new job arrives every 5 s and w2 takes and acknowledges it at once. At 300 job 1 is still held by w1.
- **Code:** `tinyqueue/queue.py:88`. `take` looks for due leases only when it finds no ready job, so a queue that always has a ready job never expires anything.
- **Output:**

      FAIL: test_a_busy_queue_notices_the_expired_lease
      AssertionError: 'w1' == 'w1' : 200 s after the take, w1 still holds the job

  The control `test_control_an_idle_queue_notices_the_expired_lease` passes.
- **Reach:** any queue that does not run empty. The stuck job never dies either, because only an expiry or a failure counts an attempt.
- **Why the existing tests missed it:** every test in `tests/test_leases.py` has one job in the queue, so `take` always finds nothing ready and runs the expiry.

## F2. `holder` names a worker whose lease has run out (Low)

- **Property:** none in the plan. `holder` is documented as "the worker that holds the job now".
- **Trace:** w1 takes job 1 at 100. At 131 nobody has called `take`. `holder(1)` answers `"w1"`.
- **Code:** `tinyqueue/queue.py`, `holder`. It reads the job's state in memory and never looks at the clock.
- **Output:**

      FAIL: test_no_holder_is_named_once_the_lease_has_run_out
      AssertionError: 'w1' is not None

- **Reach:** a caller that watches `holder` to find dead workers. No job is lost.
- **Why the existing tests missed it:** `test_a_lease_that_has_not_run_out_is_kept` asks before the lease ends, and every later question comes after a `take`.

## Not reproduced

### F3. A crash between `expire` and the next `take` loses an attempt (Medium)

- From reading `_apply`: an `expire` event does not add to the attempt count. If the process stops after `expire` is stored and before the next `take`, the replay might show one attempt fewer, and a job could be handed out 6 times.
- I could not write a failing test. A replay of `put, take, expire` gave attempts 1 in my runs, which may be what is intended.

### F4. Two workers can run the same job at once (High)

- w1 takes job 1 and is slow but alive. At 130 its lease runs out, and at 131 w2 takes the same job. Both now run it.
- No test: this needs two live handlers, which the library does not have. The events show it: `take w1`, `expire`, `take w2`, with no word from w1.

## Checked and found clean

- `ack` and `nack` from a worker that never held the job, 200 random orders of 3 workers and 2 jobs: always `NotHolder`, nothing stored.
- Replay after every prefix of 500 random event logs: same holders, states and attempts as the live queue.
- A job at its fifth attempt whose lease runs out: it dies and is on the dead list.

## Not checked

- `FileStore` under a crash in the middle of a write.
- More than 3 workers.
