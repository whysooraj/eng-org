"""Fast Lane workflow for tiny, low-risk tasks (1-2 files, no auth/crypto/DB/API/deploy).

Args (via run_workflow Args dict):
  repo (str, required): Absolute path to target git repository.
  task (str, required): Narrow task description and acceptance criteria.
  verify_cmd (str, optional): Exact narrow test/build command to run.
"""
import json
from pathlib import Path

repo = str(Path(args["repo"]).expanduser().resolve())
task = str(args["task"]).strip()
verify_cmd = str(args.get("verify_cmd", "")).strip()

if not Path(repo).is_dir():
    raise ValueError(f"repo directory does not exist: {repo}")
if not task:
    raise ValueError("task must be non-empty")

SMALL_WORK_SCHEMA = {
    "type": "object",
    "required": ["status", "summary", "files_changed", "verification", "residual_risk"],
    "properties": {
        "status": {"type": "string", "enum": ["DONE", "ESCALATE_TO_PROD_LANE", "BLOCKED"]},
        "summary": {"type": "string"},
        "files_changed": {"type": "array", "items": {"type": "string"}},
        "verification": {"type": "string"},
        "residual_risk": {"type": "string"},
    },
}

DIFF_REVIEW_SCHEMA = {
    "type": "object",
    "required": ["verdict", "score", "blocking_findings", "notes"],
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "BLOCK"]},
        "score": {"type": "number", "minimum": 0, "maximum": 10},
        "blocking_findings": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
}

phase("Fast Lane: Small Work Edit")
edit_res = await agent(
    (
        f"Repo: {repo}\n"
        f"Task: {task}\n"
        f"Verify command: {verify_cmd or 'choose the narrowest relevant existing check'}\n\n"
        "Follow your small-work boundary rules strictly. If this touches auth, crypto, security boundaries, "
        "DB schema/migrations, public API contracts, deploy/infra, or >3 files, do NOT edit and return "
        "status='ESCALATE_TO_PROD_LANE'. Otherwise apply the minimal fix, run the narrow check, and report "
        "exact files changed + command output. Do not touch unrelated dirty files or commit/push."
    ),
    schema=SMALL_WORK_SCHEMA,
    role="Small Work Engineer",
    type_name="small-work",
    workspace="inherit",
)
log(f"small-work status={edit_res['status']} files={edit_res['files_changed']}")

if edit_res["status"] != "DONE":
    result = {"lane": "fast", "stage": "edit", "edit": edit_res, "review": None}
    print(json.dumps(result, indent=2))
else:
    phase("Fast Lane: Quick Diff Check")
    review_res = await agent(
        (
            f"Repo: {repo}\n"
            f"Task: {task}\n"
            f"Files touched: {edit_res['files_changed']}\n"
            f"Verification reported: {edit_res['verification']}\n\n"
            "Run a token-frugal diff-only review (`git diff` + touched callers only). Read-only. "
            "Pass only if no CRITICAL/HIGH defects remain and scope stayed minimal."
        ),
        schema=DIFF_REVIEW_SCHEMA,
        role="Diff Reviewer",
        type_name="code-reviewer",
        workspace="inherit",
    )
    log(f"review verdict={review_res['verdict']} score={review_res['score']}")
    result = {"lane": "fast", "stage": "complete", "edit": edit_res, "review": review_res}
    print(json.dumps(result, indent=2))
