"""Full Production SDLC Lane workflow.

Args (via run_workflow Args dict):
  repo (str, required): Absolute path to target git repository.
  request (str, required): Feature request, refactor, or bugfix spec.
  mode (str, optional): "proposal" (default; stops before editing!) or "build" (runs full gated build).
  approved_plan (str, optional): User-approved proposal/plan text (recommended when mode="build").
  include_frontend (bool, optional): Run frontend-eng alongside/after backend-eng (default False).
  include_copy (bool, optional): Run psych-writer for user-facing copy/docs (default False).
  include_perf (bool, optional): Include perf-data-eng gate (default False).
  max_fix_rounds (int, optional): Bounded fix + re-review cycles (default 2, max 3).
"""
import json
from pathlib import Path

repo = str(Path(args["repo"]).expanduser().resolve())
request = str(args["request"]).strip()
mode = str(args.get("mode", "proposal")).strip().lower()
approved_plan = str(args.get("approved_plan", "")).strip()
include_frontend = bool(args.get("include_frontend", False))
include_copy = bool(args.get("include_copy", False))
include_perf = bool(args.get("include_perf", False))
max_fix_rounds = max(0, min(int(args.get("max_fix_rounds", 2)), 3))

if not Path(repo).is_dir():
    raise ValueError(f"repo directory does not exist: {repo}")
if not request:
    raise ValueError("request must be non-empty")
if mode not in ("proposal", "build"):
    raise ValueError("mode must be 'proposal' or 'build'")

TEXT_SCHEMA = {"type": "string"}

BUILD_SCHEMA = {
    "type": "object",
    "required": ["team", "summary", "files_changed", "commands_run", "open_risks"],
    "properties": {
        "team": {"type": "string"},
        "summary": {"type": "string"},
        "files_changed": {"type": "array", "items": {"type": "string"}},
        "commands_run": {"type": "array", "items": {"type": "string"}},
        "open_risks": {"type": "array", "items": {"type": "string"}},
    },
}

REVIEW_SCHEMA = {
    "type": "object",
    "required": ["verdict", "overall_score", "critical_high_count", "findings", "prior_status", "summary"],
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "BLOCK"]},
        "overall_score": {"type": "number", "minimum": 0, "maximum": 10},
        "critical_high_count": {"type": "integer", "minimum": 0},
        "findings": {"type": "array", "items": {"type": "string"}},
        "prior_status": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
}

GATE_SCHEMA = {
    "type": "object",
    "required": ["gate", "verdict", "findings", "summary"],
    "properties": {
        "gate": {"type": "string"},
        "verdict": {"type": "string", "enum": ["PASS", "BLOCK"]},
        "findings": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
}

if mode == "proposal":
    phase("Proposal: Product, PM & Architecture (Read-Only)")
    product_rfc, pm_plan, arch_review = await parallel(
        [
            (
                "product-engineer",
                "Product Engineer",
                f"Repo: {repo}\nRequest: {request}\n\nProduce a concise RFC/proposal grounded in real code: "
                "verdict, user value, core gaps (`path:line`), smallest vertical slice, non-goals (YAGNI), and success metric. Read-only.",
            ),
            (
                "project-manager",
                "Project Manager",
                f"Repo: {repo}\nRequest: {request}\n\nBreak this into vertical-slice tickets (respecting `.beads/` if present, "
                "do NOT write files in proposal mode), owners, acceptance criteria, verify commands, and dirty/CI risks.",
            ),
            (
                "staff-architect",
                "Staff Architect",
                f"Repo: {repo}\nRequest: {request}\n\nLock boundaries, contracts, invariants, blast radius "
                "(`change -> must also update -> proof test`), and key ADRs/trade-offs. Read-only.",
            ),
        ],
        lambda spec: agent(spec[2], schema=TEXT_SCHEMA, role=spec[1], type_name=spec[0], workspace="inherit"),
    )
    output = {
        "lane": "prod",
        "mode": "proposal",
        "status": "AWAITING_USER_APPROVAL",
        "product_rfc": product_rfc,
        "pm_slices": pm_plan,
        "architecture": arch_review,
    }
    print(json.dumps(output, indent=2))
else:
    plan_ctx = approved_plan or request
    phase("Build: Implementation Teams")
    build_reports = []
    backend_res = await agent(
        (
            f"Repo: {repo}\nApproved plan:\n{plan_ctx}\n\n"
            "Implement backend/core changes on the current repo (never touch unrelated dirty files; never commit/push). "
            "Add one compact regression test for new non-trivial logic/bugs. Run relevant build/tests and report exact results."
        ),
        schema=BUILD_SCHEMA,
        role="Backend Engineer",
        type_name="backend-eng",
        workspace="inherit",
    )
    build_reports.append(backend_res)
    log(f"backend-eng files={len(backend_res['files_changed'])}")

    if include_frontend:
        fe_res = await agent(
            (
                f"Repo: {repo}\nApproved plan:\n{plan_ctx}\nBackend summary:\n{backend_res['summary']}\n\n"
                "Implement UI/UX changes preserving DESIGN.md (if present), accessibility, responsive states, and anti-slop rules. "
                "Never touch unrelated dirty files; never commit/push. Verify build/lint/UI check."
            ),
            schema=BUILD_SCHEMA,
            role="Frontend Engineer",
            type_name="frontend-eng",
            workspace="inherit",
        )
        build_reports.append(fe_res)
        log(f"frontend-eng files={len(fe_res['files_changed'])}")

    if include_copy:
        copy_res = await agent(
            (
                f"Repo: {repo}\nApproved plan:\n{plan_ctx}\n\n"
                "Polish user-facing prose, README, microcopy, and empty/error states for honesty, human tone, and clear mental models. "
                "No emojis, no AI slop, no invented claims. Never commit/push."
            ),
            schema=BUILD_SCHEMA,
            role="Psych & Copy Writer",
            type_name="psych-writer",
            workspace="inherit",
        )
        build_reports.append(copy_res)
        log(f"psych-writer files={len(copy_res['files_changed'])}")

    phase("Parallel Gates: Review, Anti-Slop, Security" + (", Perf" if include_perf else ""))
    reviewer = agent(
        "You are the stateful PR Code Reviewer across fix rounds. Track every prior finding ID/text across turns.",
        role="Code Reviewer",
        type_name="code-reviewer",
        workspace="inherit",
    )
    review_res = await reviewer(
        (
            f"Repo: {repo}\nApproved plan:\n{plan_ctx}\nBuild reports:\n{json.dumps(build_reports)}\n\n"
            "Review `git diff` plus direct callers and tests. Read-only. Score 0-10 on all 6 axes. "
            "PASS only when overall_score >= 8.0 and critical_high_count == 0."
        ),
        REVIEW_SCHEMA,
    )

    gate_specs = [
        (
            "anti-slop",
            "Anti-Slop Gate",
            f"Repo: {repo}\nAudit `git diff` and touched files for code/UI/copy slop. Read-only. Return gate='anti-slop'.",
        ),
        (
            "security-auditor",
            "Security Gate",
            f"Repo: {repo}\nAudit `git diff` and affected trust boundaries (auth, origin, crypto, injection, FS/process, CI). Read-only. Return gate='security-auditor'.",
        ),
    ]
    if include_perf:
        gate_specs.append(
            (
                "perf-data-eng",
                "Perf & Data Gate",
                f"Repo: {repo}\nAudit `git diff` for persistence atomicity, DB locks/indexes, races, leaks, O(N^2) loops, payload bloat. Read-only. Return gate='perf-data-eng'.",
            )
        )
    gate_results = await parallel(
        gate_specs,
        lambda spec: agent(spec[2], schema=GATE_SCHEMA, role=spec[1], type_name=spec[0], workspace="inherit"),
    )

    phase("QA & Adversarial User Simulation")
    qa_res = await agent(
        (
            f"Repo: {repo}\nApproved plan:\n{plan_ctx}\n\n"
            "Simulate first-time, impatient, and offline/degraded users against the real changed behavior (distinguish EXECUTED vs INSPECTED). "
            "Read-only. Return gate='qa-user-sim'."
        ),
        schema=GATE_SCHEMA,
        role="QA User Simulator",
        type_name="qa-user-sim",
        workspace="inherit",
    )

    def gates_passing(rev, gates, qa):
        return (
            rev["verdict"] == "PASS"
            and rev["overall_score"] >= 8.0
            and rev["critical_high_count"] == 0
            and all(g["verdict"] == "PASS" for g in gates)
            and qa["verdict"] == "PASS"
        )

    fix_history = []
    for round_idx in range(1, max_fix_rounds + 1):
        if gates_passing(review_res, gate_results, qa_res):
            break
        phase(f"Fix & Re-Review Round {round_idx}")
        blockers = {
            "review": review_res,
            "gates": [g for g in gate_results if g["verdict"] == "BLOCK"],
            "qa": qa_res if qa_res["verdict"] == "BLOCK" else None,
        }
        fix_res = await agent(
            (
                f"Repo: {repo}\nFix ONLY these blocking review/gate/QA findings (minimal diff, keep unrelated dirty files untouched, "
                f"add/update targeted regression test, run tests, never commit/push):\n{json.dumps(blockers, indent=2)}"
            ),
            schema=BUILD_SCHEMA,
            role=f"Fix Round {round_idx}",
            type_name="backend-eng",
            workspace="inherit",
        )
        review_res = await reviewer(
            (
                f"Repo: {repo}\nRound {round_idx} fix summary:\n{json.dumps(fix_res)}\n\n"
                "Re-audit `git diff` + direct callers + tests. Mark EVERY prior finding FIXED, PARTIALLY FIXED, STILL PRESENT, "
                "or REGRESSION in prior_status. Re-score 0-10. PASS only if overall_score >= 8.0 and critical_high_count == 0."
            ),
            REVIEW_SCHEMA,
        )
        gate_results = await parallel(
            gate_specs,
            lambda spec: agent(
                spec[2] + f"\nRe-check after fix round {round_idx}: {fix_res['summary']}",
                schema=GATE_SCHEMA,
                role=f"{spec[1]} R{round_idx}",
                type_name=spec[0],
                workspace="inherit",
            ),
        )
        qa_res = await agent(
            (
                f"Repo: {repo}\nRe-verify affected QA paths after fix round {round_idx}: {fix_res['summary']}. "
                "Read-only. Return gate='qa-user-sim'."
            ),
            schema=GATE_SCHEMA,
            role=f"QA R{round_idx}",
            type_name="qa-user-sim",
            workspace="inherit",
        )
        fix_history.append({"round": round_idx, "fix": fix_res, "score": review_res["overall_score"], "verdict": review_res["verdict"]})

    del reviewer
    passed = gates_passing(review_res, gate_results, qa_res)

    phase("Release Readiness Check")
    release_res = await agent(
        (
            f"Repo: {repo}\nAll gates passed: {passed}\nReview score: {review_res['overall_score']}\n\n"
            "Verify CI/deploy/doc parity and PR readiness without modifying files, committing, tagging, or pushing. "
            "Report checklist status and exact gaps if any."
        ),
        schema=GATE_SCHEMA,
        role="Release SRE Check",
        type_name="release-sre",
        workspace="inherit",
    )

    output = {
        "lane": "prod",
        "mode": "build",
        "status": "READY_FOR_PR" if passed and release_res["verdict"] == "PASS" else "NEEDS_ATTENTION",
        "passed_all_gates": passed,
        "build_reports": build_reports,
        "final_review": review_res,
        "final_gates": gate_results,
        "final_qa": qa_res,
        "fix_history": fix_history,
        "release_check": release_res,
    }
    print(json.dumps(output, indent=2))
