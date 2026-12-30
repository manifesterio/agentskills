---
type: llm
focus: trace
weight: 1
---

The lease code added under tinyqueue/ is signatures only, with bodies that fail loudly: no lease logic such as recording a worker on take, expiry or holder checks is built
