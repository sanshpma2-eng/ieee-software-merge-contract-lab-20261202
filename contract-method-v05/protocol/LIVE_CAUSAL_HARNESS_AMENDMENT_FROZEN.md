# Amendment C — v0.5 live causal-attribution harness validation
Frozen December 3 2026 Pacific, after completing the separate GET-only inspector probe, before any new harness mutation.

## Motivation and specific falsifiable question
The earlier v0.3 harness mislabeled any 405/403/409 as provider evidence supporting its added ruleset. Nine frozen v0.5 adversarial tests caught seven deficiencies in the pre-fix version; all 45 tests now pass. The fixed v0.5 harness requires the pre-existing required context to be SUCCESS on the observed HEAD, and requires an actual 405 body naming the newly introduced missing ruleset context before it reports TARGETED_RULESET_REFUSAL. Live test checks whether GitHub CLI surfaces that response text as expected. No production rates or novel GitHub semantics are tested.

## Environment, authorization and exact scope
Only user's synthetic public test repository `sanshpma2-eng/ieee-software-merge-contract-lab-20261202`. Exact existing PR #6, title starting `TEST ONLY:`, currently open, draft, unmerged; expected head `fedd29130c15dfe228129be4148badb022d76eb4`. Initial classic protection required `research/required-ci` with admin enforcement and app_id null; required commit status currently SUCCESS; no active rulesets. Recent optional synthetic `research/inspector-only-v05` status SUCCESS, irrelevant to classic required rules.

## Steps/expected
1. Reverify PR head and classic policy and no active rulesets before writing. Temporarily mark PR6 ready-for-review. Never touch another PR or repo.
2. Execute byte-verified v0.5 `provider_contract_harness_v05.py` with `--repo ... --pr 6 --apply --allow-merge-attempt --confirm I_CONFIRM_SYNTHETIC_MUTATIONS --journal unique.jsonl`; no debug token prints.
3. Harness preflights the required context on current HEAD; creates temporary ruleset `ieee-software-rerunable-contract-lab-v03` requiring missing `research/replay-extra-v03`, checks effect, rechecks head, attempts one SHA-bound merge; **expected** GitHub `405` and message naming missing `research/replay-extra-v03` => status TARGETED_RULESET_REFUSAL. Any other rejection => INDETERMINATE or HEAD_CONFLICT; unexpected 200 would MERGE THIS SYNTHETIC PR and must be recorded honestly; no retry to manufacture result.
4. Harness removes rule in finally. Independently verify zero active rulesets and original classic protection. Restore PR6 to draft if unmerged. Preserve journaling even on failure.
5. This one-case test is not independent provider replication or an algorithm improvement. It verifies one causal-attribution guard and the v0.5 harness operation under live GitHub API.

## Stop / safety
Stop before ruleset creation if baseline status missing/failing, head different, PR not a TEST ONLY fixture, classic policy different, or existing rulesets. If cleanup fails, attempt only safe deletion of the uniquely named test rule; report clearly. No GitHub account changes, no employer data, no public release until test QA is reconciled.
