# IEEE Software continuation — adversarial/consumer/artifact protocol v1
Date: 2026-12-03 Pacific. Established BEFORE executing additional inspector adversarial cases and new GitHub consumer workflow.

## Aim
Falsify whether a provider-policy contract-testing workflow prevents incorrectly upgrading narrow GitHub status signals into full merge authorization. Preserve failures and misleading positive observations. The contribution is an engineering test method, not a new GitHub behavior, model accuracy result, or third-party defect claim.

## Dataset/scope
- Only account-owned disposable synthetic repository `sanshpma2-eng/ieee-software-merge-contract-lab-20261202` may be mutated. Keep PR #5 draft and unmerged after tests. Restore original classic check requirement `research/required-ci`; delete temporary rulesets. Do not write employer or third-party repositories.
- Existing GitHub action `GrantBirki/pr-status` at pinned `288da82caa6983f9d2d642b49666ab0bdb5d36ab` is trusted to implement *its own* documented narrower outputs; do not assert a defect if consumers misinterpret them.
- Use recorded live outputs as empirical observations, not retrospective accuracy statistics.

## A1-A6 falsification (existing read-only inspector)
A1. Required expected app. Same-name GitHub statuses and runs from inconsistent app/sources: never positive full authorization; test uncertain source and source conflict.
A2. Test-merge versus head SHA: a current-head PASS cannot certify required test-merge-commit status. Explicitly label HEAD-only or return INCONCLUSIVE when observed test-merge evidence contradicts it.
A3. Classic branch protection unreadable (HTTP 404) even with active ruleset readable: must return INCONCLUSIVE, not PASS.
A4. GraphQL isRequired disagrees with REST configuration: without authoritative reconciliation, must not claim full policy completeness; document as limitation and test an injected mismatch if GraphQL data available.
A5. >100 check runs, duplicate/stale app IDs and head SHAs, failed last page: never silently omit or turn partial evidence into PASS.
A6. Policy changes between independent reads while head remains unchanged: must detect or mark INCONCLUSIVE; fixed-head observation is not a policy lock. Perform negative control for status change after final read—cannot guarantee future authorization.
Each case records baseline outcome before fix, failure if any, and revised outcome. Any amended expectations documented rather than deleted.

## Prospective consumer test
C1. A deliberately misconfigured *author-written* consumer (not third-party code) will translate two independent narrow outputs (`checks:required` PASS and `mergeable` PASS) into `READY_TO_MERGE`, while an active ruleset-only required status is missing. Record generated claim and actual GitHub merge refusal; label it an intentional fault injection in the consumer. (This test cannot demonstrate a defect in `pr-status` or production incidence.)
C2. Corrected consumer reads mergeStateStatus and/or effective rules and must withhold READY when provider BLOCKED or policy unknown. Capture controlled positive/negative cases.
C3. Change HEAD and retain previous PASS recommendation to test binding to observed SHA; do not assume 409 if another provider refusal is evaluated first.

## Reproducibility
Release a *read-only-by-default* and *no-mutation-by-default* library/test harness with explicit allowlist of synthetic repo for writes, opt-in flag, instructions for setup and cleanup, pre/post policy snapshots, bounded JSONL, response labels. Negative controls and failures must be reproducible locally with mocks; a live GitHub run is optional because credentials and branch protection entitlements vary. Never publish tokens or PII. Clean-room install and run from archive or fresh branch, compare SHA and test counts.

## Manuscript
Keep core claim limited to contract-method evaluation; no third-party bug, measured model reliability, universal mergeability predicate or production defect rate. Include section-specific AI-use disclosure, overlap table with ACCU/DAIS, source links, 4,200 IEEE Software word-equivalent max, 150-word abstract, three actionable insights. Render and inspect DOCX pages. Do NOT submit.

## Stop / honest-report rule
If new tests only reproduce known safe behavior, record as negative contribution and do not inflate acceptance odds. If evidence-artifact mismatch remains, NO-GO portal. Simulated senior PE and DE reviews are not external peer review.
