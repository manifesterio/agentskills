# Plan

Done
- put, take and ack on an event log
- retries with backoff, and a dead list

Next: leases
- take(worker) gives the worker a lease of 30 s
- only the worker that holds a job can ack or nack it
- a lease that runs out counts as a failed attempt
- all of it survives a restart
