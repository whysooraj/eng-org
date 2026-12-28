#!/usr/bin/env python3
"""Install eng-org's .github/pull_request_template.md into one or more repos.

Dry-run by default so no repository is modified without explicit --apply.
Never overwrites an existing pull_request_template.md unless --force is passed.
"""
import argparse
import os
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "resources" / "pull_request_template.md"
PROJECTS = Path(os.environ.get("PROJECTS_DIR") or (Path.home() / "Projects")).expanduser().resolve()
PORTFOLIO = PROJECTS / "org-hub" / "PORTFOLIO.md"


def resolve_repos(explicit: list[str], use_portfolio: bool) -> list[Path]:
    if explicit:
        return [Path(r).expanduser().resolve() for r in explicit]
    if use_portfolio and PORTFOLIO.exists():
        names = re.findall(r"\|\s*\[([^\]]+)\]\(repos/[^)]+\.md\)\s*\|", PORTFOLIO.read_text(encoding="utf-8"))
        return [PROJECTS / n for n in names]
    raise SystemExit("Pass --repo <path> (repeatable) or --portfolio")


def main() -> int:
    ap = argparse.ArgumentParser(description="Install PR template gate into target repos.")
    ap.add_argument("--repo", action="append", default=[], help="Target repo path (repeatable)")
    ap.add_argument("--portfolio", action="store_true", help="Target repos listed in org-hub/PORTFOLIO.md")
    ap.add_argument("--apply", action="store_true", help="Actually write files (default: dry-run)")
    ap.add_argument("--force", action="store_true", help="Overwrite existing pull_request_template.md")
    args = ap.parse_args()

    if not TEMPLATE.exists():
        print(f"Missing template: {TEMPLATE}", file=sys.stderr)
        return 1
    content = TEMPLATE.read_text(encoding="utf-8")
    targets = resolve_repos(args.repo, args.portfolio)

    counts = {"create": 0, "overwrite": 0, "skip_exists": 0, "missing_repo": 0}
    for repo in targets:
        if not (repo / ".git").exists():
            print(f"SKIP (not a git repo): {repo}")
            counts["missing_repo"] += 1
            continue
        dst = repo / ".github" / "pull_request_template.md"
        if dst.exists() and not args.force:
            print(f"SKIP (exists): {dst}")
            counts["skip_exists"] += 1
            continue
        action = "OVERWRITE" if dst.exists() else "CREATE"
        counts["overwrite" if dst.exists() else "create"] += 1
        print(f"{action if args.apply else 'DRY-RUN ' + action}: {dst}")
        if args.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")

    mode = "APPLIED" if args.apply else "DRY-RUN"
    print(f"{mode}: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
