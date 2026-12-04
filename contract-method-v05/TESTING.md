# Running v0.5 locally
Standard Python 3.12+; no dependencies for the tests. From the `contract-method-v05` folder:

```
python3 -m unittest discover -s tests -v
python3 artifact/provider_contract_harness_v05.py --repo sanshpma2-eng/ieee-software-merge-contract-lab-20261202 --pr 6
```

The provider command above is DRY RUN; it changes nothing. Live GitHub tests require an authorized `gh` CLI installation and are intentionally not part of local test QA. `artifact/inspect_merge_evidence_v05.py` is read-only, returning advisory evidence rather than merge authorization. The harness `--apply` option creates a temporary ruleset in a *single hardcoded synthetic repository*, and a separate `--allow-merge-attempt` flag can cause a real merge if the provider allows it. Never run mutation mode against production.

`qa/PRE_FIX_FAILING_TESTS.log` documents seven actual failures against the unpatched v0.3 logic copied into the v0.5 test target; `qa/ALL_V05_45_TESTS.log` documents 45 passing tests after surgical fixes. These do NOT estimate production failure rates.

`live/` holds author-controlled synthetic PR6 read-only and provider-refusal evidence captured during 2026-12-03 Pacific after the separate frozen protocols. `scripts/` holds the exact test wrappers used on the authorized Mac; scripts contain no credentials, but execute external GitHub operations when invoked; inspect before using.
