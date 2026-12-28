---
name: org-fast
description: Run the eng-org Fast Lane workflow (workflows/fast_lane.py) via run_workflow for tiny, low-risk 1-2 file fixes with automatic escalation if scope touches auth/crypto/DB/API/deploy.
---

# org-fast

Use for typos, narrow bugfixes, tiny config tweaks, or single-test additions.

## Steps
1. Call `run_workflow` with:
   - `ScriptPath`: `~/.gemini/config/plugins/eng-org/workflows/fast_lane.py`
   - `Args`: `{"repo": "<abs-path>", "task": "<concise task>", "verify_cmd": "<optional narrow cmd>"}`
   - `Description`: `Fast Lane: <short task>`
2. If `status == "ESCALATE_TO_PROD_LANE"`, stop and switch to `org-prod` (`mode: "proposal"`).
3. Otherwise report files changed, verification output, and `code-reviewer` diff verdict.
