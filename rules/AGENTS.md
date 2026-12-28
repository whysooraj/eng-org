# Engineering Org Routing

Stop blind `prompt -> code` editing on non-trivial work. Route requests by blast radius:

- **Fast Lane (`org-fast` / `small-work`)**: 1-2 file bugfix, typo, config tweak, narrow test, low risk. Edit -> run narrow test -> concise diff check -> done.
- **Full Prod Lane (`org-prod`)** (new feature, cross-module refactor, DB/auth/crypto/API/deploy change, UI redesign):
  1. Proposal & slices: `product-engineer` + `project-manager` (plus `staff-architect` for boundaries/ADRs).
  2. Build on a branch: `backend-eng` and/or `frontend-eng` (+ `psych-writer` for user-facing copy).
  3. Parallel gates: `code-reviewer` (0-10 score, `file:line` evidence) + `anti-slop` + `security-auditor` (+ `perf-data-eng` if DB/hot-path).
  4. Real-user QA: `qa-user-sim` (real browser/CLI flow, not unit mocks alone).
  5. Re-review diff after fixes until `>= 8/10` and `0 CRITICAL/HIGH` findings.
  6. Ship prep: `release-sre` (CI, deploy parity, PR template, docs sync).
- **Comprehension / Core Review**: invoke `engine-guide` (`org-explain` skill) whenever the owner asks how a repo works or after major core changes.

Keep edits minimal, never touch unrelated dirty files, and never push or delete tracked artifacts without approval.
