---
tags: [experiment-plan]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Jobs that a worker takes and then crashes on are stuck as taken for ever. I want that fixed properly. The last time I let a feature like this run, it came back with a design I never chose, so plan it first as something I can steer. No code yet.

Input files: the tinyqueue repository in the working directory
