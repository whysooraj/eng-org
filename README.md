# eng-org

`eng-org` is an Antigravity CLI (`agy`) plugin that replaces ad-hoc `prompt -> code` editing with scoped workflows and pass/fail team gates.

## Install

```bash
git clone https://github.com/whysooraj/eng-org.git && cd eng-org && ./install.sh
agy plugin validate ~/.gemini/config/plugins/eng-org --strict
```

`install.sh` copies the plugin files into `~/.gemini/config/plugins/eng-org` and marks `scripts/init_repo_gates.py` executable.

## Lanes and skills

| Skill | When to use | How to invoke |
|---|---|---|
| `org-triage` | Before editing code, to pick the lane and agent order | Load `org-triage`. Prints the lane and sequence in two lines before work starts. |
| `org-fast` | Small, low-risk fixes (1 to 2 files, typos, config tweaks, narrow tests) | `run_workflow` on `workflows/fast_lane.py` with `repo`, `task`, and optional `verify_cmd`. |
| `org-prod` (`proposal`) | New features, cross-module refactors, UI redesigns, or auth, crypto, DB, API, and deploy changes | `run_workflow` on `workflows/prod_lane.py` with `repo`, `request`, and `mode="proposal"` (default). Stops at `AWAITING_USER_APPROVAL`. |
| `org-prod` (`build`) | After you approve a proposal | `run_workflow` on `workflows/prod_lane.py` with `mode="build"`, `approved_plan` (recommended), and optional `include_frontend`, `include_copy`, `include_perf`, and `max_fix_rounds` (default `2`, max `3`). |
| `org-portfolio` | Health scan across active repos (branch, HEAD, dirty count, CI, PR template, `.beads/`) | `run_workflow` on `workflows/portfolio_lane.py` with `{}`. Pass `refresh_maps: ["<repo>"]` to regenerate engine maps. |
| `org-explain` | End-to-end map of how a repository works | Load `org-explain`. Runs `engine-guide` at the current `HEAD` SHA and saves a SPEC v2 map to `~/Projects/org-hub/repos/<repo>.md`. |

All workflow paths live under `~/.gemini/config/plugins/eng-org/`.

In `workflows/fast_lane.py`, `small-work` returns `ESCALATE_TO_PROD_LANE` without editing if a task touches auth, crypto, security boundaries, DB schema, public API contracts, deploy config, or more than 3 files. Otherwise it edits, runs the narrow check, and passes the diff to `code-reviewer`.

In `workflows/prod_lane.py`, proposal mode runs `product-engineer`, `project-manager`, and `staff-architect` in parallel without editing files. Build mode runs `backend-eng` (plus `frontend-eng` and `psych-writer` when enabled), runs a stateful `code-reviewer`, then runs `anti-slop` and `security-auditor` in parallel (plus `perf-data-eng` when enabled), and finishes review with `qa-user-sim`. Failing gates trigger up to `max_fix_rounds` fix and re-review cycles before `release-sre` checks readiness. The workflow returns `READY_FOR_PR` only when `code-reviewer` scores at least `8.0` with `0` CRITICAL/HIGH findings and every gate, QA, and release check returns `PASS`.

## Team roster (14 agents)

Eight agents set `mainAgent: true` so they appear directly in `/agents` and `agy --agent <name>`: `engine-guide`, `product-engineer`, `project-manager`, `staff-architect`, `code-reviewer`, `security-auditor`, `small-work`, and `psych-writer`. The other six (`backend-eng`, `frontend-eng`, `anti-slop`, `qa-user-sim`, `perf-data-eng`, `release-sre`) stay subagent-only behind the orchestrator.

| Agent | Mode | Owns |
|---|---|---|
| `product-engineer` | read-only | Product scope, RFCs, feature proposals, trade-offs, scope cuts |
| `project-manager` | read/write | Portfolio board, vertical-slice tickets (`bd` or `TICKETS.md`), PR scope |
| `staff-architect` | read-only | System boundaries, ADRs, schema and API contracts, blast radius |
| `engine-guide` | read-only | End-to-end code traces, Mermaid maps, invariants, security boundaries, debug steps |
| `backend-eng` | read/write | APIs, databases, auth, crypto, CLI tools, core logic |
| `frontend-eng` | read/write | Design tokens, layout responsiveness, motion, accessibility, pixel verification |
| `anti-slop` | read-only | Audits diffs, code, UI, copy, and docs for dead abstractions and AI tropes |
| `code-reviewer` | read-only | Evidence-based PR review (0 to 10 rubric), bug tracing, diff re-review loop |
| `security-auditor` | read-only | STRIDE and OWASP Top 10 audits across auth, crypto, secrets, injection, and supply chain |
| `qa-user-sim` | read-only | End-to-end checks across CLI, API, and UI as a first-time or adversarial user |
| `perf-data-eng` | read-only | DB locks and indexes, N+1 queries, persistence atomicity, races, bundle size |
| `release-sre` | read/write | CI/CD workflows, deploy parity, PR templates, rollback checks, docs sync |
| `small-work` | read/write | Fast-lane fixes with minimal diffs and narrow verification |
| `psych-writer` | read/write | Product copy, READMEs, UX microcopy, mental-model framing, honest error states |

## PR template kit

`resources/pull_request_template.md` tracks the summary, lane, blast radius, exact verification commands, Full Prod Lane gate checkboxes, and rollback plan. `scripts/init_repo_gates.py` installs it into target repos and defaults to dry-run mode.

```bash
# Preview changes (default: dry-run)
python3 ~/.gemini/config/plugins/eng-org/scripts/init_repo_gates.py --repo /path/to/repo

# Write .github/pull_request_template.md
python3 ~/.gemini/config/plugins/eng-org/scripts/init_repo_gates.py --repo /path/to/repo --apply

# Target every repo linked in $PROJECTS_DIR/org-hub/PORTFOLIO.md
python3 ~/.gemini/config/plugins/eng-org/scripts/init_repo_gates.py --portfolio --apply
```

Existing `.github/pull_request_template.md` files are skipped unless you pass `--force`.

## Optional companion skills and repos

Several agent prompts reference local skill files that are not bundled with `eng-org`. All of them are optional, and the agents still run from their own instructions when these paths are missing.

- `~/Projects/gstack/` (referenced by `product-engineer`, `staff-architect`, `frontend-eng`, `code-reviewer`, `security-auditor`, `qa-user-sim`, and `release-sre`)
- `~/Projects/roast/` (`roast` and `roast-diff`, referenced by `code-reviewer`)
- `~/.agents/skills/` (`beads`, `ticket-ledger`, `ego-browser`, `antislop*`, and `plain-writing`)
- `~/.gemini/config/skills/` (`design-taste-frontend`, `unslopovich`, `wcag-accessibility`, and `sss-product-landing-redesign`)
- `~/.agents/skills-disabled/` (`marketing-psychology`, `ste80-humanizer`, and `stylistic-literature-writer`) and `~/.gemini/config/plugins/writing-prose-like-a-human-for-agents/` (referenced by `psych-writer`)
- `$PROJECTS_DIR/org-hub/PORTFOLIO.md` and `repos/<repo>.md` (defaults to `~/Projects/org-hub/`; `portfolio_lane.py` accepts `repos: [...]` and `init_repo_gates.py` accepts `--repo` when you do not use `org-hub`)

## Limitations

- `fast_lane.py` and `prod_lane.py` launch real `agy` subagents and consume model quota. Build mode with fix rounds reruns review, gate agents, and QA on every round before `release-sre`.
- `portfolio_lane.py` uses zero LLM tokens for git, CI, and template scanning. It consumes tokens only when you pass `refresh_maps` to regenerate engine maps via `engine-guide`.
- `install.sh` copies files into `~/.gemini/config/plugins/eng-org` rather than symlinking or auto-updating. Pull updates and rerun `./install.sh` to upgrade, which replaces those copied items in place.
- Read-only agents still have access to `run_command` so they can inspect diffs and run checks. Their read-only restriction is enforced by agent instructions rather than sandboxing.
- Fix rounds in `prod_lane.py` currently dispatch `backend-eng` even when `include_frontend` or `include_copy` is enabled.

## License

MIT. See [LICENSE](LICENSE).
