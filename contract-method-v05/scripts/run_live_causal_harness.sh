#!/usr/bin/env bash
set -euo pipefail
R="sanshpma2-eng/ieee-software-merge-contract-lab-20261202"
PR="6"
SHA="fedd29130c15dfe228129be4148badb022d76eb4"
D="/Users/sankalpshukla/Projects/ieee-software-merge-evidence-contract-20261202/ieee_v05_live_20261203"
cd "$D"
ready_changed=0
cleanup() {
  local saved=$?
  trap - EXIT
  if [ "$ready_changed" = 1 ]; then
    if gh api "repos/$R/pulls/$PR" --jq .merged | grep -qx false; then
      gh pr ready "$PR" --undo -R "$R" >/dev/null || echo "DRAFT_RESTORE_FAILED" >&2
    fi
  fi
  echo FINAL_RULESETS
  gh api "repos/$R/rulesets" --jq '[.[]|{name,id}]' > after_causal_rulesets.json || true
  echo FINAL_CLASSIC
  gh api "repos/$R/branches/main/protection" --jq '{required:.required_status_checks.contexts,admin:.enforce_admins.enabled}' > after_causal_classic.json || true
  echo FINAL_PR6
  gh api "repos/$R/pulls/$PR" --jq '{state,draft,merged,head:.head.sha}' > after_causal_pr6.json || true
  cat after_causal_rulesets.json after_causal_classic.json after_causal_pr6.json
  exit "$saved"
}
trap cleanup EXIT
echo PREFLIGHT
gh api "repos/$R/pulls/$PR" --jq '{title,state,draft,merged,head:.head.sha}' > causal_before_pr6.json
gh api "repos/$R/branches/main/protection" --jq '{required:.required_status_checks.contexts,checks:.required_status_checks.checks,admin:.enforce_admins.enabled}' > causal_before_classic.json
gh api "repos/$R/rulesets" --jq '[.[]|{id,name}]' > causal_before_rulesets.json
gh api "repos/$R/commits/$SHA/status" --jq '{state,total_count,statuses:[.statuses[]|{context,state}]}' > causal_before_statuses.json
jq -e '.state=="open" and .draft==true and .merged==false and .head=="fedd29130c15dfe228129be4148badb022d76eb4" and (.title|startswith("TEST ONLY:"))' causal_before_pr6.json >/dev/null
jq -e '.admin==true and (.required|index("research/required-ci")!=null)' causal_before_classic.json >/dev/null
jq -e 'length==0' causal_before_rulesets.json >/dev/null
jq -e '.statuses|any(.context=="research/required-ci" and .state=="success")' causal_before_statuses.json >/dev/null
echo PRECONDITIONS_OK
gh pr ready "$PR" -R "$R" >/dev/null
ready_changed=1
echo HARNESS_RUN_BEGIN
/opt/homebrew/bin/python3.12 artifact/provider_contract_harness_v05.py --repo "$R" --pr "$PR" --apply --allow-merge-attempt --confirm I_CONFIRM_SYNTHETIC_MUTATIONS --journal v05_causal_provider_journal.jsonl > v05_causal_result.json
cat v05_causal_result.json
echo HARNESS_COMPLETED
