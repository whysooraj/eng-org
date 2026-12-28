## Summary
- What changed and why (link spec/RFC/ticket or `bd` ID).

## Lane
- [ ] Fast Lane (`small-work`)
- [ ] Full Prod Lane (`eng-org` gated)

## Blast Radius & Invariants
- Files/modules affected:
- Unchanged dirty/unrelated files left alone: [ ] yes

## Verification (exact commands + results)
- Command:
- Result:

## Team Gates (Full Prod Lane)
- [ ] `code-reviewer`: score `___ / 10` (`>= 8.0`, `0 CRITICAL/HIGH`)
- [ ] `anti-slop`: PASS
- [ ] `security-auditor`: PASS
- [ ] `qa-user-sim`: PASS (note EXECUTED vs INSPECTED)
- [ ] `perf-data-eng`: PASS / N/A
- [ ] `release-sre` (CI, deploy parity, docs/README sync): PASS / N/A

## Rollback Plan
- How to revert safely if this regresses in production.
