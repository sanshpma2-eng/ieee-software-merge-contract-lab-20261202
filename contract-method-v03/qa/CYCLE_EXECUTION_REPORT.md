# IEEE Software acceptance-focused improvement cycle — execution register
Date: 2026-12-03 Pacific. AI-assisted evaluation, not independent human review. This is an author-controlled prospective *consumer* experiment building on previous exploratory provider tests.

## Test outputs (only what was executed)
1. A1–A6 adversarial tests against `inspect_merge_evidence_v03.py`: first run 17/18 pass, failure on an injected GraphQL-versus-REST policy discrepancy; corrected version 18/18 pass. The GraphQL evidence is synthetic/injected, not fetched by the CLI. Original failing log retained.
2. Read-only snapshot integration with mocked GET sequence: 4 tests pass, demonstrating separate policy reread and test-merge SHA check under controlled responses; not a live provider validation.
3. Deliberately flawed consumer versus bounded consumer: six tests pass, using a *posthoc reconstructed* PR #5 E3 snapshot; this is not independent validation and not an external integration defect.
4. Opt-in mutation harness safety tests: eight tests pass, including default dry run, wrong repository rejection, branch protection gate, cleanup on unexpected merge HTTP 200, refusal with 405, and changed head preventing merge. This is local mocking only; live harness NOT run in this cycle because the GitHub provider can merge an authorized synthetic PR unexpectedly and has no isolated second account. Treat live opt-in execution as unverified.
5. Overall portable suite: **36 tests pass**. Counts are software QA, not independent experimental observations or measured defect incidence.

## New LIVE consumer experiment (same owned GitHub repository)
- Repo: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202
- Synthetic PR #5: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/pull/5
- Workflow run: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47252429260 (attempt 2, job 144771434690).
- Third-party action pinned at `GrantBirki/pr-status@288da82caa6983f9d2d642b49666ab0bdb5d36ab`; **the third-party tool was not modified and no defect was found**.
- New HEAD SHA `6fd3365db94101913c08193b953469682f7d699b`, classic required synthetic check `research/required-ci` SUCCESS.
- Additional temporary active ruleset ID `28715165` required missing `research/consumer-extra-gate`, with admin enforcement and original classic policy verified. This is a repeat of the earlier *known ruleset mechanism*, but the new element is **an executable downstream consumer** interpreting an independent action's output.
- Actual GitHub Actions consumer output at this HEAD and active ruleset: `RESEARCH_CONTRACT_EVAL=PASS`, `RESEARCH_PROVIDER_MERGE_STATE=BLOCKED`, `FAULT_INJECTED_CONSUMER=READY_TO_MERGE`, `BOUNDED_CONSUMER=HOLD_POLICY`, `RESEARCH_OBSERVED_SHA=6fd3365db94101913c08193b953469682f7d699b`.
- Real provider HEAD-bound merge attempted with active ruleset returned HTTP **405** and named missing `research/consumer-extra-gate`. **No merge performed.**
- Explicitly *not* a production agent failure. The wrong consumer is a deliberate fault-injection fixture the author built. No independent third-party integration error was discovered. Output from the third-party action was consistent with its documented scoped contract.
- Subsequent old-SHA attempt using previous HEAD `bf7e74a07e665b8b909b8a3bd1eb3d824906e6dd` returned **409** with current HEAD and original check passing (without experiment ruleset).
- Cleanup verified via GitHub API: experiment ruleset deleted, `rulesets=[]`, classic protection still requires `research/required-ci` with administrator enforcement; PR #5 remains **open/draft/unmerged**.

## Publication-impact judgment
- **Retain**: live consumer fault-injection and corrected consumer output, not a claim of existing software bug. This converts a hypothesized consumer misinterpretation into a test executed in a real GitHub Actions workflow; useful example of contract-test methodology.
- **Retain with caveats**: 36 portable tests and safe harness improve teachability and reproducibility; none measure field defect rates.
- **Discard superiority claim**: the independent action behaved as documented, and the author deliberately injected the wrong mapping.
- **Open**: full clean-room provider API live run from a second authorized repo; production workflow effectiveness; outside practitioner replication; automated GraphQL reconciliation; universal GitHub merge rules.

## Evidence limitations
The raw GitHub workflow job log and active policy can be independently inspected at the run URL and recorded response labels. Deleted temporary rulesets cannot be re-queried; policy JSON and observed readback are retained in project notes and research source. This report captures manual transcriptions of live responses rather than their full server-side JSON payloads. The CLI cannot atomically capture statuses and policy; even a successful double read does not authorize a later merge. This work used one repository/one actor, and the v0.3 tools are author-built.

## Editorial GO/NO-GO
GO for a carefully bounded IEEE Software practitioner draft with the live consumer test and portable artifact. NO-GO for claiming a new algorithm, a discovered external bug, statistically established effectiveness, or a general readiness oracle. Portal submission remains gated on verification of public artifact availability, related-work disclosures, manuscript layout, author approval, and preferably independent human review.
