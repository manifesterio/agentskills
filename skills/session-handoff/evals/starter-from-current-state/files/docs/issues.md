# Open issues

## 8. `holder` names a worker whose lease has run out

- Label: hunt. Severity: low. Opened on 2026-03-20.
- `holder(job_id)` answers from memory and never looks at the clock. Until the next `take` expires the lease, it names a worker that no longer holds the job.
- Reproduction: put a job, take it as w1, move the clock 31 s on, call `holder`. It answers `"w1"`.
- Needs a decision: `holder` could read the clock, or its name could change to say what it reports.

## 9. `test_a_file_store_returns_its_events_in_order` fails about once in 20 runs on a slow disk

- Label: flaky. Opened on 2026-03-19.
- Seen twice on the build machine. Not explained yet. Do not rerun until green: find the cause.

# Closed

## 7. Under steady load an expired lease was never noticed

- Label: hunt. Severity: high. Fixed before E3 merged. `take` now expires due leases before it looks for a ready job, and `tests/test_leases.py` holds the failing case.
