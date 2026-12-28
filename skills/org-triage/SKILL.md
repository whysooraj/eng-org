---
name: org-triage
description: Route any engineering request into the right eng-org lane (Fast Lane vs Full Prod Lane vs Core Comprehension / Portfolio Review) and list which agents to invoke in order.
---

# org-triage

Classify the user's request before editing any code:

1. **Fast Lane (`small-work`)**: 1-2 files, typo, config tweak, narrow bugfix, no auth/crypto/DB/API/deploy/UI-redesign impact.
   - Invoke `small-work` -> run narrow test -> concise diff check -> done.
2. **Full Prod Lane**: new feature, cross-module refactor, auth/crypto/security/DB/API/deploy change, or visual UI redesign.
   - Proposal: `product-engineer` + `project-manager` (+ `staff-architect` for boundaries/ADRs). Wait for user approval before coding.
   - Build (branch): `backend-eng` and/or `frontend-eng` (+ `psych-writer` for user-facing prose).
   - Parallel gates: `code-reviewer` + `anti-slop` + `security-auditor` (+ `perf-data-eng` for DB/hot-path).
   - Real-user QA: `qa-user-sim`.
   - Fix -> `code-reviewer` diff re-eval until `>= 8.0/10` and `0 CRITICAL/HIGH`.
   - Ship prep: `release-sre`.
3. **Comprehension / Portfolio Review**: "how does X work?", onboarding, core engine audit, multi-repo health check.
   - Run `org-explain` (`engine-guide`) or `org-portfolio`.

State the chosen lane and agent sequence in 2 lines before starting work.
