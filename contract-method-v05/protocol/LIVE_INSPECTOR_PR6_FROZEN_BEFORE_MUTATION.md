# LIVE PR6 read-only inspector assessment — frozen before mutation
Date: December 3, 2026 (America/Los_Angeles). Work uses only the user's public, synthetic GitHub research repository `sanshpma2-eng/ieee-software-merge-contract-lab-20261202`.

Existing test-only PR #6 is open, draft, not merged, base main, head `fedd29130c15dfe228129be4148badb022d76eb4`. Classic branch protection requires `research/required-ci`, has app_id null, and administrator enforcement enabled. Head's latest legacy commit status for this context is SUCCESS. No active rulesets before this test. Initial merge_commit_sha is `44d466547c9cdfa7b079bffe1da509b112e310fc` (may change as GitHub recomputes it).

## Question and predictions
Does the UPDATED v0.5 **read-only** inspector correctly detect an additional missing required ruleset context, while retaining its 'not merge authorization' caveat? It must never report OBSERVED_HEAD_CHECKS_PASS while this extra policy requirement is missing *if it successfully reads the policy*. It may return HOLD or INCONCLUSIVE depending on current test-merge evidence and API visibility. Provider merge endpoint will NOT be called, so no actual merge authorization outcome will be established by this test.

## Procedure (predefined)
1. Preflight GET /pulls/6, GET branch protection, GET rulesets, GET combined commit status. Abort if baseline changed.
2. Mark PR6 ready for review temporarily. Create exactly one ACTIVE synthetic ruleset named `ieee-software-readonly-inspector-v05`, target refs/heads/main, requiring missing `research/inspector-only-v05`. Verify GET /rulesets and GET /rules/branches/main.
3. Run unchanged byte-verified v0.5 inspector CLI for PR6 and store sanitized JSON as `read_while_required_missing.json` with read trace. No POST/PUT in inspector code; the setup, separate from inspector, uses writes.
4. Separately set `research/inspector-only-v05` SUCCESS on same PR6 head. Run inspector again as `read_when_extra_check_success.json`. Do not assume positive outcome (test-merge SHA and other conditions may yield INCONCLUSIVE).
5. Delete only named ruleset in finally. Restore PR6 to draft and verify original classic policy, zero active rulesets, PR6 not merged. Never send a merge request.
6. If a step fails, preserve results and perform safe cleanup; explicitly mark incomplete.

## Interpretation and stop conditions
One real account/repository and source-aware GET observation, not another independently implemented integration, production error rate, or exact GitHub merge policy oracle. Live results can support the inspector's retrieval/abstention behavior, not proof it predicts authorization. If old/new HEAD changed, report it, do not silently recompute scenarios. No employer data, secrets, or third-party repo writes. Do not overwrite original PR1–PR6 experiments, and do not publish copied credentials.
