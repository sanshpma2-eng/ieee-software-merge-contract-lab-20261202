# IEEE Software v0.5 — executed research/tooling improvement register
Date: 2026-12-03 Pacific (2026-12-04 UTC). Source code and prior v0.4 artifacts preserved separately. This is AI-assisted, author-controlled validation, NOT independent human peer review.

## A. Adversarial falsification and corrective work
Protocol frozen before adding new v0.5 tests: `protocol/FROZEN_REVIEW_AND_TEST_PROTOCOL_v05.md`. Nine new tests were designed for the **pre-existing** v0.3 code (copied as v0.5 without fixes). First valid baseline run: **7 failures, 2 passes**, preserved verbatim in `qa/PRE_FIX_FAILING_TESTS.log`. Concrete defects:
- `provider_contract_harness.py` classified any merge refusal (including a 405 for unrelated review failure or 409 changed SHA) as `PROVIDER_REFUSAL`, falsely making a ruleset test appear confirmed.
- The harness did not check that the pre-existing `research/required-ci` context was successfully reported for the observed HEAD, so a refusal could result from an unrelated missing/failed required context.
- The inspector could emit `OBSERVED_HEAD_CHECKS_PASS` while the pull request's test-merge SHA changed or appeared between first and last reads.

Corrected v0.5 implementation: baseline legacy required context must be uniquely SUCCESS with complete returned status rows and no unverified expected source; provider refusal is classified as `TARGETED_RULESET_REFUSAL` **only** for HTTP 405 with an error naming the added context, `HEAD_CONFLICT` for 409, and `INDETERMINATE_REFUSAL` otherwise. This does **not** establish the extra rule was the only cause of a refusal. Inspector abstains on changed/missing merge-test-SHA provenance. CLI stderr is sanitized and retained in the journal when an HTTP error has no JSON on stdout. Rerun new nine tests: **9/9 pass**. All 36 prior unit tests ported to v0.5 and rerun: **45/45 pass**. These are local deterministic QA scenarios, not field defect observations.

## B. Live read-only inspector validation — PR6
Protocol: `protocol/LIVE_INSPECTOR_PR6_FROZEN_BEFORE_MUTATION.md`, frozen before external writes. Repository is the user's public synthetic-only lab `sanshpma2-eng/ieee-software-merge-contract-lab-20261202`; PR6 HEAD `fedd29130c15dfe228129be4148badb022d76eb4` unchanged. Classic required context `research/required-ci` SUCCESS and admin enforcement true; no existing rulesets. A temporary active ruleset ID **28717370** required missing `research/inspector-only-v05`.
- **While extra required context missing:** inspector read 10 GET endpoints including head check runs, classic and active rule policies, test-merge SHA evidence, rechecked PR and policy. Returned **HOLD** due required check missing.
- **After reporting that extra head status SUCCESS:** same inspector returned **INCONCLUSIVE**, not a positive verdict: the separate test-merge SHA `44d466547c9cdfa7b079bffe1da509b112e310fc` lacked the required-context evidence. This is a conservative implementation outcome, **not** proof GitHub would deny or permit a merge.
- **No merge request in this inspector phase.** Active ruleset removed, original classic protection unchanged, PR6 restored to draft and verified open/unmerged. CLI logs and exact read trace captured on the authorized Mac (see `~/Projects/ieee-software-merge-evidence-contract-20261202/ieee_v05_live_20261203`).

## C. Live causal-harness validation — PR6
Separate prospective amendment: `protocol/LIVE_CAUSAL_HARNESS_AMENDMENT_FROZEN.md` frozen before the test. Only same public synthetic lab. PR6 temporarily ready, HEAD unchanged; original required status SUCCESS and original branch protection checked; no active rulesets. Executed the unchanged, byte-verified v0.5 harness with explicit `--apply --allow-merge-attempt --confirm I_CONFIRM_SYNTHETIC_MUTATIONS` and a unique journal.
- Harness performed 12 logged requests: baseline policy and exact HEAD required status checked before mutation, created active temporary ruleset ID **28717436**, required missing `research/replay-extra-v03`, verified active rule, attempted exactly one SHA-bound merge.
- GitHub's merge endpoint returned **HTTP 405** and an explicit provider error naming **`research/replay-extra-v03`**. The harness returned **`TARGETED_RULESET_REFUSAL`** with `causal_check_matched=true` rather than generic refusal. It did **not** merge PR6.
- Harness deleted its own rule in `finally`, then independent outside-harness verification returned **zero active rulesets**, unchanged classic required context/admin enforcement and draft/open/unmerged PR6.
- This proves v0.5 GitHub error-message capture and classification worked on ONE real provider operation. It does **not** prove unique causality if other undiscovered blockers coexist, independence across providers/accounts, or any original GitHub algorithm.

## D. Scientific and editorial status
**Real improvement:** an actual failure in the research test method was discovered and fixed, preventing false causal claims. A controlled real-provider negative/positive contrast verified inspector abstention and specific refusal attribution. This is an engineering-method contribution (controls and diagnostic traceability), not discovery of a production GitHub defect or real LLM agent failure.

**Still open / P0:** no independent outside practitioner validation, no naturally occurring integration defect, originality vs existing GraphQL/isRequired tools and ACCU/DAIS, author verification and correct AI/disclosure statements; portal photo and associated metadata. The low acceptance risk from documented GitHub behavior remains. The live tests all use one author account and the same lab repository; no statistical inference or population error rates allowed. 

**Citation anchors:**
- GitHub PR6: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/pull/6
- Original pinned external action PR5: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47246767740
- Consumer fault injection: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47252429260
- New v0.5 published revision: to be filled only after a successful public GitHub commit is independently verified. Do not invent immutable commit SHA.
