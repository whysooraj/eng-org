"""Portfolio health check workflow (read-only).

Runs fast stdlib git/CI/dirty checks across ~/Projects/org-hub portfolio repos
(zero LLM tokens unless refresh_maps lists specific repos for engine-guide refresh).

Args (via run_workflow Args dict):
  projects_dir (str, optional): Defaults to $PROJECTS_DIR or ~/Projects.
  repos (list[str], optional): Repo names to scan; defaults to repos linked in org-hub/PORTFOLIO.md.
  refresh_maps (list[str], optional): Subset of repos to regenerate via engine-guide (SPEC v2).
"""
import json
import os
import re
import subprocess
from pathlib import Path

projects_dir = Path(args.get("projects_dir") or os.environ.get("PROJECTS_DIR") or (Path.home() / "Projects")).expanduser().resolve()
hub_dir = projects_dir / "org-hub"
portfolio_md = hub_dir / "PORTFOLIO.md"

def ro(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=15)
    return r.stdout.strip()

repos = args.get("repos")
if not repos:
    if portfolio_md.exists():
        repos = re.findall(r"\|\s*\[([^\]]+)\]\(repos/[^)]+\.md\)\s*\|", portfolio_md.read_text(encoding="utf-8"))
    else:
        repos = []

phase("Scan Portfolio Health (Read-Only)")
rows = []
for name in repos:
    p = projects_dir / name
    if not (p / ".git").exists():
        rows.append({"repo": name, "exists": False})
        continue
    branch = ro(["git", "rev-parse", "--abbrev-ref", "HEAD"], p)
    head = ro(["git", "log", "-1", "--format=%h %cs %s"], p)
    dirty = len([l for l in ro(["git", "status", "--short"], p).splitlines() if l.strip()])
    wf_dir = p / ".github" / "workflows"
    ci = sorted(f.name for f in wf_dir.iterdir() if f.is_file()) if wf_dir.exists() else []
    pr_tpl = (p / ".github" / "pull_request_template.md").exists()
    beads = (p / ".beads").is_dir()
    rows.append({
        "repo": name,
        "branch": branch,
        "head": head,
        "dirty": dirty,
        "ci": ci,
        "pr_template": pr_tpl,
        "beads": beads,
    })

refresh_list = args.get("refresh_maps") or []
refreshed = []
if refresh_list:
    phase(f"Refresh {len(refresh_list)} Engine Map(s) (SPEC v2)")
    maps = await parallel(
        refresh_list,
        lambda name: agent(
            (
                f"Repo: {name}\nPath: {projects_dir / name}\n"
                f"HEAD: {ro(['git', 'log', '-1', '--format=%h %cs %s'], projects_dir / name)}\n\n"
                "Generate a full SPEC v2 Coworker E2E Engine Map following your engine-guide contract. "
                "Read-only. Cite exact path:line. Zero emojis. Valid Mermaid only."
            ),
            schema={"type": "string"},
            role=f"Explain {name}",
            type_name="engine-guide",
            workspace="inherit",
        ),
    )
    repos_out = hub_dir / "repos"
    repos_out.mkdir(parents=True, exist_ok=True)
    for name, md in zip(refresh_list, maps):
        (repos_out / f"{name}.md").write_text(md.rstrip() + "\n", encoding="utf-8")
        refreshed.append(name)
        log(f"refreshed org-hub/repos/{name}.md ({len(md)} chars)")

summary = {
    "scanned": len(rows),
    "missing_ci": [r["repo"] for r in rows if r.get("ci") == []],
    "missing_pr_template": [r["repo"] for r in rows if r.get("pr_template") is False],
    "dirty_repos": [{"repo": r["repo"], "dirty": r["dirty"]} for r in rows if r.get("dirty", 0) > 0],
    "refreshed_maps": refreshed,
    "repos": rows,
}
print(json.dumps(summary, indent=2))
