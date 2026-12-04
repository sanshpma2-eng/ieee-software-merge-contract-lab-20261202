# IEEE Software: Targeted scientific-correctness improvement v0.5

This package accompanies a proposed IEEE Software practitioner paper about testing the semantics of pull-request evidence contracts. The contribution is a **provider-backed, explicitly limited contract-test procedure**. It is not a novel algorithm, a general GitHub mergeability oracle, a production benchmark, or a validated LLM-agent study.

## Recommended reading order
1. `qa/V05_EXECUTION_AND_LIMITATIONS.md` — exact faults found, fixes, 45 unit tests and two live synthetic-PR6 validations.
2. `manuscript/IEEE_SOFTWARE_ARTICLE_DRAFT_v0_5.docx` (when present) — revised editable paper, with Markdown source and original figure.
3. `artifact/inspect_merge_evidence_v05.py` — GET-only inspector: `OBSERVED_HEAD_CHECKS_PASS`, `HOLD`, `INCONCLUSIVE`, **never** authorization to merge.
4. `artifact/provider_contract_harness_v05.py` — hardcoded to a single public synthetic repo; **DRY RUN BY DEFAULT**; explicit opt-in to any mutation and separate opt-in to a potentially merging test request.
5. `protocol/` — frozen test specifications and exact live amendments. Original historical v0.3/v0.4 files not overwritten.
6. `tests/` and `qa/` — local tests and executed outcomes, including pre-fix FAILING log (seven failures).

## Run safely
After extracting to an empty local directory (standard Python only):
```
python -m unittest discover -s tests -v
python artifact/provider_contract_harness_v05.py --repo sanshpma2-eng/ieee-software-merge-contract-lab-20261202 --pr 6
```
Second command prints a plan and **does not mutate**. Do not use `--apply` on non-disposable PRs. The hardcoded allowlist prevents use on other repositories, but unexpected merges are still possible if an explicitly enabled merge test is performed. The inspector requires an authorized `gh` login, only GET calls, and prints an annotated read trace.

## Evidence and scientific limits
The current manuscript is based on four adaptive synthetic provider PRs (#1–#4), one prospectively tested independent `pr-status` action and author-injected faulty consumer on PR5, and live reproducibility/inspector tests on PR6. Two additional v0.5 experiments on PR6 verify conservative source checking and specific provider-refusal diagnostics, not independent field defect detection. The external action was not defective; the author built the faulty consumer deliberately. Every real GitHub result is identified separately from unit mocks, synthetic fixtures and reconstructions. The public repository and append-only journals can be used for a follow-up human replication, which has NOT occurred.

## Publication gate
**Conditional GO for manuscript technical review, not automatic GO for IEEE portal submission.** The author must verify the results and overlap with the pending ACCU Overload and DAIS projects, approve AI assistance acknowledgment, supply author photograph, confirm portal metadata, and ideally obtain an independent practitioner review. Do not claim quantitative acceptance probability or novelty not established by evidence.
