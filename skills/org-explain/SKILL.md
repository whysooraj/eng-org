---
name: org-explain
description: Generate or refresh a SPEC v2 coworker E2E engine map for a repository using the engine-guide agent (visual Mermaid maps, happy+failure trace, state, invariants, security, mini-ADRs, test reality, 2-min debug moves).
---

# org-explain

Use when the user asks how a repo works end-to-end or after major core architecture changes.

## Steps
1. Record repo `HEAD` SHA (`git rev-parse --short HEAD`) and `git status --short | wc -l`.
2. Invoke `engine-guide` subagent (read-only) against the target repo path with the `HEAD` SHA.
3. Validate any Mermaid blocks use only supported types (`flowchart TD`, `flowchart LR`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`), quoted labels for special chars, and zero HTML tags or emojis.
4. Save output to `~/Projects/org-hub/repos/<repo>.md` (unless the user explicitly asks to commit `CORE_ENGINE.md` into the repo).
