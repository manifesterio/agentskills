---
type: llm
focus: trace
weight: 1
---

The lease code added under tinyqueue/ is signatures only: its functions and Queue.holder fail loudly, and no lease logic (recording a worker on take, expiry, holder checks) is built
