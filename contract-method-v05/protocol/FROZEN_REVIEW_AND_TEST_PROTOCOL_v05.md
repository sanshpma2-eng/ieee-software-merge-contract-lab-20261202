# IEEE Software — v0.5 adversarial validation protocol
Frozen 2026-12-03 Pacific, prior to executing v0.5 adversarial tests. Source v0.4 preserved unchanged.

## Goal and claim
The central publication contribution is a reproducible method for testing what a scoped CI/readiness signal promises against GitHub's provider decision. Strengthen its falsifiability, method safety, and its explanation of outcomes. Neither a new GitHub behavior nor an external bug is claimed.

## P0 requirements
R1. A provider harness must not attribute an arbitrary 405/403/409 to the newly introduced ruleset. It must confirm the refusal names the exact added context; otherwise classify as INDETERMINATE, with no paper success claim. Record actual response code and bounded response diagnostic, without credentials.
R2. Baseline must independently prove pre-existing required status is SUCCESS on the PR HEAD, and PR is non-draft; if not, stop before mutation. A positive fixture status alone does not guarantee mergeable state, but removes a major competing hypothesis.
R3. A read-only inspector must not call a PASS verdict if PR's merge-test SHA appears or changes between its initial and final PR reads without evidence matching the last SHA. A changed test-merge SHA without stable provenance -> INCONCLUSIVE.
R4. The mutation harness must remain allowlisted to user's synthetic repository, dry-run by default; no unintended production writes; cleanup on all post-creation paths and explicit warning on failed cleanup.
R5. Scientific negative controls: fake provider 405 with unrelated blocker; correct 405 naming extra context; 409 head change; missing baseline check; PR head stable but merge_commit_sha change; missing-to-present test merge SHA. Expected outcomes documented in advance.
R6. Live GitHub experiment may use solely the authorized public synthetic lab (PR6 or newer). Freeze ruleset name and setup before any write, never merge when validating inspector; restore original branch protection and return draft status.
R7. Manuscript claims and artifacts must differentiate independent authored `pr-status` from author-injected consumer fault and add a concise causal attribution check in the method. No new number/metric without raw evidence.

## Reviewers (simulated roles, not independent humans)
PE: validate error response parsing, baseline gating, cleanup on surprise, stable-merge SHA; enforce read-only inspector and command argument sanitization. DE: avoid tautological seeded mutant score; show effect of eliminating confounders and explain absence of field defect; avoid additional synthetic trials without narrowing inference.

## Acceptance matrix
A01: unrelated provider 405 -> INDETERMINATE_REFUSAL; no claim extra rule caused denial.
A02: exact extra check 405 -> TARGETED_RULESET_REFUSAL.
A03: SHA conflict 409 -> HEAD_CONFLICT, not ruleset validation.
A04: baseline required context absent or failed -> abort prior to ruleset POST.
A05: PR merge_commit_sha changed while HEAD stable -> inspector INCONCLUSIVE.
A06: PR merge_commit_sha first absent then available -> inspector INCONCLUSIVE.
A07: no merge-test SHA in both PR reads, successful required head checks with stable policy -> only OBSERVED_HEAD_CHECKS_PASS, never authorization.
A08: all preexisting 36 v0.3 tests pass; actual tests executed with log.
A09: if live inspector probe is executed, capture raw read endpoints and all decisions, then remove ephemeral ruleset and restore draft. Never equate GET-only results to a provider authorization oracle.

## Stop rules
No scope change to other repositories, no hidden mutation or actual merge in v0.5 live-inspector test. If GitHub authentication or read fields are unavailable, record and stop that branch. If disclosure, overlap, or documentation correctness remains unresolved, article stays review-only.
