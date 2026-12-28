---
name: org-prod
description: Run the eng-org Full Production Lane (workflows/prod_lane.py) via run_workflow: proposal gate first (product-engineer + project-manager + staff-architect), then user-approved build, parallel review/anti-slop/security/perf gates, qa-user-sim, bounded re-review loop, and release-sre check.
---

# org-prod

Use for new features, cross-module refactors, auth/crypto/security/DB/API/deploy changes, or UI redesigns.

## Steps
1. **Proposal first (always)**: run `run_workflow` with:
   - `ScriptPath`: `~/.gemini/config/plugins/eng-org/workflows/prod_lane.py`
   - `Args`: `{"repo": "<abs-path>", "request": "<feature/change>", "mode": "proposal"}`
2. Present RFC, vertical-slice tickets, and architecture/ADR notes to the user. Wait for approval.
3. **Build after approval**: run `prod_lane.py` with:
   - `mode: "build"`
   - `approved_plan: "<approved scope/decisions>"`
   - optional flags: `include_frontend`, `include_copy`, `include_perf`, `max_fix_rounds` (default `2`, max `3`)
4. Review JSON output: only call ready for PR when `status == "READY_FOR_PR"` (`overall_score >= 8.0`, `0 CRITICAL/HIGH`, all gates + QA + release check `PASS`).
