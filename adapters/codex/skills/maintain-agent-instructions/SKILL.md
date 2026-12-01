---
name: maintain-agent-instructions
description: Add, fix, or clarify agent rules, skills, commands, and operational configuration by locating the authoritative owner and validating the intended routing. Use for instruction or policy changes, not ordinary implementation configuration whose owner is already explicit.
---

# Maintain Agent Instructions

Read and follow [the shared workflow](shared.md).

For Codex, an unqualified personal rule targets the personal `AGENTS.md` or an
applicable personal skill.

Run every replay arm in a fresh session on `gpt-6.2-sol` at `high` reasoning
effort, the model and effort the audit skill requires, whatever model the
current session runs on. A result from another model does not count toward an
arm: the same unedited rules can pass on one model and fail on another.
