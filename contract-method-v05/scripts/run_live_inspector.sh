#!/usr/bin/env bash
set -euo pipefail
R="sanshpma2-eng/ieee-software-merge-contract-lab-20261202"
PR="6"
HEAD_EXPECTED="fedd29130c15dfe228129be4148badb022d76eb4"
RULE_NAME="ieee-software-readonly-inspector-v05"
EXTRA_CONTEXT="research/inspector-only-v05"
HERE="/Users/sankalpshukla/Projects/ieee-software-merge-evidence-contract-20261202/ieee_v05_live_20261203"
cd "$HERE"
rule_id=""
ready_changed=0
cleanup() {
  local prev=$?
  trap - EXIT
  if [ -n "$rule_id" ]; then
    if gh api -X DELETE "repos/$R/rulesets/$rule_id" --silent; then
      echo "CLEANUP_RULESET_DELETED=$rule_id"
    else
      echo "CLEANUP_RULESET_FAILED=$rule_id" >&2
    fi
  fi
  if [ "$ready_changed" = 1 ]; then
    if gh pr ready "$PR" --undo -R "$R" >/dev/null; then
      echo "CLEANUP_PR6_DRAFT_RESTORED"
    else
      echo "CLEANUP_PR6_DRAFT_FAILED" >&2
    fi
  fi
  gh api "repos/$R/rulesets" --jq '[.[]|{id,name,enforcement}]' > remaining_rulesets.json || true
  gh api "repos/$R/branches/main/protection" --jq '{required:.required_status_checks.contexts,admin:.enforce_admins.enabled}' > final_protection.json || true
  gh api "repos/$R/pulls/6" --jq '{state,draft,merged,head:.head.sha,merge_commit_sha}' > final_pr.json || true
  echo "CLEANUP_VERIFICATION"
  cat remaining_rulesets.json final_protection.json final_pr.json
  exit "$prev"
}
trap cleanup EXIT
echo "PREFLIGHT"
gh api "repos/$R/pulls/$PR" --jq '{number,title,state,draft,merged,head_sha:.head.sha,merge_commit_sha}' > initial_pr.json
gh api "repos/$R/branches/main/protection" --jq '{required:.required_status_checks.contexts,admin:.enforce_admins.enabled}' > initial_protection.json
gh api "repos/$R/rulesets" --jq '[.[]|{id,name}]' > initial_rulesets.json
gh api "repos/$R/commits/$HEAD_EXPECTED/status" --jq '{state,total_count,statuses:[.statuses[]|{context,state}]}' > initial_commit_status.json
jq -e '.state=="open" and .draft==true and .merged==false and .head_sha=="fedd29130c15dfe228129be4148badb022d76eb4" and (.title|startswith("TEST ONLY:"))' initial_pr.json >/dev/null
jq -e '.admin==true and (.required|index("research/required-ci")!=null)' initial_protection.json >/dev/null
jq -e 'length==0' initial_rulesets.json >/dev/null
jq -e '.statuses|any(.context=="research/required-ci" and .state=="success")' initial_commit_status.json >/dev/null
echo "PREFLIGHT_PASS"
gh pr ready "$PR" -R "$R" >/dev/null
ready_changed=1
cat > rule_payload.json <<'JSON'
{
  "name":"ieee-software-readonly-inspector-v05",
  "target":"branch",
  "enforcement":"active",
  "bypass_actors":[],
  "conditions":{"ref_name":{"include":["refs/heads/main"],"exclude":[]}},
  "rules":[{"type":"required_status_checks","parameters":{"required_status_checks":[{"context":"research/inspector-only-v05"}],"strict_required_status_checks_policy":false}}]
}
JSON
rule_id="$(gh api -X POST "repos/$R/rulesets" --input rule_payload.json --jq .id)"
echo "RULESET_CREATED=$rule_id"
gh api "repos/$R/rules/branches/main" --jq '[.[]|{type,parameters}]' > effective_rules_during.json
jq -e '.|any(.type=="required_status_checks" and (.parameters.required_status_checks|any(.context=="research/inspector-only-v05")))' effective_rules_during.json >/dev/null
echo "READ1_MISSING_REQUIRED"
(/opt/homebrew/bin/python3.12 artifact/inspect_merge_evidence_v05.py "$R" "$PR") > read_while_required_missing.json
jq '{decision,reasons,checks,observed_head_sha,scope,not_merge_authorization}' read_while_required_missing.json
echo "REPORT_EXTRA_SUCCESS"
gh api -X POST "repos/$R/statuses/$HEAD_EXPECTED" -f context="$EXTRA_CONTEXT" -f state=success -f description="Synthetic inspector v05 positive control" --jq '{state,context}' > extra_status_response.json
echo "READ2_EXTRA_SUCCESS"
(/opt/homebrew/bin/python3.12 artifact/inspect_merge_evidence_v05.py "$R" "$PR") > read_when_extra_check_success.json
jq '{decision,reasons,checks,observed_head_sha,scope,not_merge_authorization}' read_when_extra_check_success.json
echo "LIVE_PROBE_COMPLETED_NO_MERGE_REQUEST"
