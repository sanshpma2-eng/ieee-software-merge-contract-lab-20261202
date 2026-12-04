# Prospective external-action evaluation: GitHub PR #5

**Date:** 2026-12-03 America/Los_Angeles (2026-12-04 UTC). **Source:** Real GitHub Actions jobs and REST merge endpoint, not a simulated provider, but fully controlled synthetic data. **Scope:** one repo, one PR head SHA, one external action, three selected observation points; not a statistical sample or third-party defect discovery.

## Frozen selection and raw locators

- Frozen protocol: `../protocol/PROTOCOL_v1_FROZEN_BEFORE_ACTION.md` and `../protocol/PROSPECTIVE_WORKFLOW_PLAN.md`; criteria defined before initiating this experiment. The wider research program was already exploratory and includes four earlier provider PRs; this is prospective *relative to the execution of PR #5*, not a publicly preregistered trial.
- Test repo: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202
- Test PR: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/pull/5
- Test head SHA: `bf7e74a07e665b8b909b8a3bd1eb3d824906e6dd`, unchanged throughout reruns.
- External pinned independent action: `GrantBirki/pr-status@288da82caa6983f9d2d642b49666ab0bdb5d36ab`, `mode: status`, with `checks: required`, `checks: all`, or `evaluations: mergeable`; no label changes.
- GitHub workflow: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47246767740 (attempts 1, 2, 3, separate jobs). No mutable action source or external repository write.
- Branch protection: required `research/required-ci`; enforce admins=true. A purposely failed optional GitHub Actions `optional_failure` job existed.
- Experiment-only ruleset name: `ieee-software-prospective-test-ruleset-only-20261203`, ID `28712791`, requiring `research/prospective-extra-gate`; active during attempt 3 and *deleted afterward*. Rule-set policy snapshot was verified via REST. Classic protection unchanged throughout.

## Observed records

| Stage | Required synthetic status | Additional policy | External action `checks:required` | External action `checks:all` | External `mergeable` evaluation | Provider state / action |
|---|---|---|---|---|---|---|
| E1 (workflow attempt 1, draft PR) | Missing | None | `UNKNOWN`, evaluation FAIL | `PENDING`, FAIL | `MERGEABLE`, PASS | `mergeStateStatus=BLOCKED`; PR draft. No provider merge attempted at this point. |
| E2 (workflow attempt 2) | `success` on same SHA | None; optional Actions job failed | `SUCCESS`, PASS | `FAILURE`, FAIL | `MERGEABLE`, PASS | `mergeStateStatus=UNSTABLE`, PR still draft. Does not by itself prove permission to merge. |
| E3 (workflow attempt 3) | `success` on same SHA | Additional active required ruleset status `research/prospective-extra-gate` **missing** | `SUCCESS`, PASS | `FAILURE`, FAIL | `MERGEABLE`, PASS | `mergeStateStatus=BLOCKED` **and real provider merge attempt HTTP 405** (ruleset required status expected); PR non-draft during attempt. |

Actual response body from the denied provider merge: `Repository rule violations found; Required status check "research/prospective-extra-gate" is expected.` Request included observed HEAD SHA and used the permitted synthetic sandbox.

Relevant action log observations for E3 were:
- `required_probe`, job `144752875322`: `Commit Status: SUCCESS`; `Evaluation result: PASS`; `RESEARCH_REQUIRED_EVAL=PASS`.
- `all_probe`, job `144752874966`: `Commit Status: FAILURE`; `Evaluation result: FAIL`; `RESEARCH_ALL_EVAL=FAIL`.
- `merge_probe`, job `144752875344`: `Merge State Status: BLOCKED`; `Mergeable State: MERGEABLE`; `Evaluation result: PASS`; `RESEARCH_MERGE_EVAL=PASS`.
All jobs completed successfully as **workflows**; do not confuse step success with evaluated readiness output (the action is designed to set outputs and not fail the job on a negative assessment).

## Interpretation

The `pr-status` action is an independently authored comparison that correctly computes its **advertised scoped outputs**. In E3, the `mergeable` criterion was true in a conflict-related sense even while GitHub's separate policy state was BLOCKED; this is not a documented promise that the full merge policy was satisfied. Required-only CI selected observed required check data, not an unreported new policy context. Neither result is a demonstrated bug in the action. The experiment demonstrates the **need to validate a product's declared contract against an action-level provider oracle**, and explicitly identify where 'PASS' is broader or narrower than 'merge authorized'. The E3 divergence alone is not proof that an agent or user would act incorrectly.

The experiment yields a stronger contribution than retrospectively selected cases: an actual independently authored tool was run, with outputs independently recorded alongside a real provider refusal. Still only a single constructed control, no production outcomes or effectiveness rates. The earlier four PRs were separately created through adaptive synthetic case design.

## Cleanup and authorization

- The experiment ruleset `28712791` was deleted. Subsequent `GET /rulesets` returned `[]`.
- Classic protection verified unchanged: required `research/required-ci`, `enforce_admins=true`.
- PR #5 was returned to **draft**, remained **open/unmerged**. No production or third-party repository changes.
- The workflow branch remains in the user's explicit synthetic test repository as inspection evidence.

## Unresolved tests and negative results

1. Initial GitHub connector writes (branch and PR creation) returned 403 due integration permissions; the already-authorized user's Mac GitHub CLI executed those test-only operations. This is an account/integration access limitation, not a study result.
2. No actual provider merge success was attempted for PR #5; attempts 2 and 3 are not a two-sided provider acceptance test. Earlier PR #1 supplied a successful-merge observation under optional-red/required-green conditions, but it was adaptive and separate.
3. We did not exercise actual LLM agents or observe a downstream automation acting on the PASS output, so do not call the behavior 'agent failure'.
4. No evidence that the `pr-status` tool is defective under its stated scope. Failure to locate a defect is a valid result.
