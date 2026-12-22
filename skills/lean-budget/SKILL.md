---
name: lean-budget
description: Check Codex or Claude Code usage, plan remaining allowance until reset, or recommend model effort when a user asks about quota.
---

Use the requested product, defaulting to the current host. Keep accounts and limits separate. Skip usage lookup for model advice alone.

- Codex only. Run `python3 "<this skill directory>/scripts/usage.py"` once using this SKILL.md's directory. Report the observation time and each window's remaining percentage and reset. Local snapshots may lag. Treat missing or expired readings as unknown. Prefer fresher values from Settings → Usage.
- Claude Code only. Use current Claude usage information if supplied. Otherwise ask for the relevant percentages and reset times from /usage. Never read Codex sessions to estimate Claude usage. Distinguish shared and model-specific limits.

For a weekly target, use the actual reset, timezone and remaining workdays including today. State assumptions. Subtract a suggested 10 percentage point reserve from the remaining weekly percentage, floor at zero, and divide by workdays. Show separate shorter limits. Never infer credits or tasks left from tokens or stop work solely because of a target.

If asked, recommend a lighter available model for mechanical changes and tests, moderate effort for cross-module decisions, and higher effort for difficult failures. In Codex consider Luna or Astra Light at Standard speed for routine edits. In Claude Code consider Haiku for simple tasks, Sonnet for implementation and Opus for complex reasoning when available. Preserve the user's selection. Keep the same thread for one bug and start fresh for unrelated features.
