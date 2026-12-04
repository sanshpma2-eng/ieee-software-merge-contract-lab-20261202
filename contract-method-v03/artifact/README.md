# Merge evidence contracts — v0.3 research artifact

This is an **experimental educational test harness**, not a production GitHub mergeability oracle. It was developed for a practitioner article about testing the boundaries between observed CI signals and provider authorization. There is no general-purpose security guarantee.

## Default: no GitHub writes

The inspector performs `gh api -X GET` requests only, and prints a JSON report. It intentionally returns `INCONCLUSIVE` when important policy, required check, source, test-merge commit or time-consistency details are unsupported.

```bash
python artifact/inspect_merge_evidence_v03.py OWNER/REPO PR_NUMBER
python -m unittest discover -s tests -v
python artifact/consumer_contract_probe.py artifact/PR5_E3_OBSERVATION.json
python artifact/provider_contract_harness.py --repo sanshpma2-eng/ieee-software-merge-contract-lab-20261202 --pr 5
```

The last command prints a **dry-run plan**. It never mutates unless `--apply --confirm I_CONFIRM_SYNTHETIC_MUTATIONS` is specified; attempting even a presumed refusal additionally requires `--allow-merge-attempt`. A merge attempt can unexpectedly **merge the disposable PR** if GitHub's rules are not enforced as anticipated. Do not use this on production repositories; the repository is hardcoded in the allowlist and all mutations are opt-in. Underlying GH CLI must already be authenticated in an authorized account.

## Evidence

- Earlier controlled provider PRs #1–#4 and a real third-party action on PR #5: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/pulls
- Third-party action job and three modes: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47246767740
- Author-injected downstream consumer and provider denial: https://github.com/sanshpma2-eng/ieee-software-merge-contract-lab-20261202/actions/runs/47252429260
- `qa/CYCLE_EXECUTION_REPORT.md` distinguishes real GitHub results, mock tests, retrospective reconstruction, and unexecuted experiments. Tests are not population statistics.
- `protocol/PROTOCOL_v1_FROZEN.md` states tests and stop rules; the consumer run was performed after the prior PR #5 exploration, so it is *not an entirely independent novelty confirmation*.

## Exact limitations

* `OBSERVED_HEAD_CHECKS_PASS` means selected HEAD status evidence passed **only at the observed time**. It is never permission to merge.
* The inspector uses REST for classic protection and active rules; optional GraphQL discrepancy checks operate only on injected data. It cannot claim to detect GraphQL mismatches automatically.
* It checks a reported test-merge SHA and rereads policy but cannot atomically lock provider state or reconstruct every GitHub merge policy. Even a second successful policy read can become stale.
* Several requirement types (review approvals, merge queues, deployment gates, signed commits) are outside scope, producing INCONCLUSIVE under detected unsupported rules. A missing policy endpoint is not evidence of no rules.
* Different REST check-run entries with the same name can include prior suites: conservative abstention is not an exact replica of GitHub's selection semantics.
* The `PR5_E3_OBSERVATION.json` file is a manual reconstruction from observed GitHub job logs, not a byte-for-byte raw provider response.
* The author-injected faulty consumer intentionally conflates PASS and merge authorization. The externally authored `pr-status` action behaved according to its documented, narrower output semantics.

## Clean-room validation

Only Python standard library needed for local tests. Extract archive to a new directory and run `python -m unittest discover -s tests -v`, then inspect `qa` logs. A new live GitHub provider experiment is *not* a condition for the local clean-room test and is deliberately opt-in.

## Publication integrity

The adjacent project also contains separate ACCU and DAIS research. This artifact addresses GitHub CI-policy API testing only; it does not establish a new concurrency algorithm or LLM reliability benchmark. AI tools assisted in code and manuscript creation; the author is responsible for technical verification and publication disclosure.
