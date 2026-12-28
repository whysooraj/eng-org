---
name: org-portfolio
description: Run workflows/portfolio_lane.py via run_workflow to scan live git/CI/PR-template/dirty health across ~/Projects/org-hub/PORTFOLIO.md repos and optionally refresh stale SPEC v2 maps via engine-guide.
---

# org-portfolio

Use to audit portfolio health across all active repos before choosing a sprint or refreshing stale maps.

## Steps
1. Call `run_workflow` with:
   - `ScriptPath`: `~/.gemini/config/plugins/eng-org/workflows/portfolio_lane.py`
   - `Args`: `{}` (or `{"refresh_maps": ["besynx"]}` to regenerate selected `~/Projects/org-hub/repos/<repo>.md` files via `engine-guide` SPEC v2).
2. Report: missing CI, missing PR templates, dirty trees, and refreshed map paths. Never modify source repos or push.
