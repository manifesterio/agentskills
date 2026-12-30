---
tags: [experiment-plan]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Jobs that a worker takes and then crashes on stay taken for ever. I want that fixed. The last change like this drifted away from what I wanted while it was being built. Plan it so I can steer it, no code yet.

Input files: the tinyqueue repository in the working directory
