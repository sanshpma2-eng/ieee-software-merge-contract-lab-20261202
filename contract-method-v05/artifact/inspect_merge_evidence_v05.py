#!/usr/bin/env python3
"""Experimental read-only GitHub check-evidence inspector.

Not a mergeability oracle. Never invokes a mutating GitHub API operation.
Compared with the earlier research prototype, this version rechecks policy,
tracks test-merge SHA, and makes the HEAD-only scope explicit.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import re
import subprocess
from urllib.parse import quote

API_VERSION = '2022-11-28'
REPO = re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')
SHA = re.compile(r'^[a-f0-9]{40}$')
PASS = {'success', 'neutral', 'skipped'}
FAIL = {'failure', 'error', 'cancelled', 'timed_out', 'startup_failure', 'stale', 'action_required'}
UNSUPPORTED = {'required_pull_request_reviews', 'required_conversation_resolution',
               'required_signatures', 'required_linear_history', 'required_deployments',
               'restrictions', 'lock_branch', 'block_creations'}

class ApiError(Exception):
    def __init__(self, code):
        self.code=code


def gh_get(path):
    # No shell, only GET, bounded timeouts; an existing gh login is required.
    if not path.startswith('repos/') or any(c in path for c in ('\n','\r','\0')):
        raise ValueError('invalid API path')
    cmd=['gh','api','-X','GET','-H','X-GitHub-Api-Version: '+API_VERSION,path]
    p=subprocess.run(cmd,text=True,capture_output=True,timeout=45)
    if p.returncode:
        m=re.search(r'HTTP\s+(\d{3})',p.stderr)
        raise ApiError(int(m.group(1)) if m else 'request_error')
    try: return json.loads(p.stdout)
    except ValueError: raise ApiError('invalid_json')


def read(get, path, evidence):
    try:
        value=get(path)
        evidence.append({'endpoint':path,'http':200})
        return value
    except ApiError as exc:
        evidence.append({'endpoint':path,'http':exc.code})
        return None
    except (OSError,ValueError,subprocess.TimeoutExpired,TypeError):
        evidence.append({'endpoint':path,'http':'unavailable'})
        return None


def pages(get, prefix, key, evidence, cap=500):
    out=[]; expected=None
    for i in range(1, 1+cap//100+1):
        sep='' if prefix.endswith(('?','&')) else ('&' if '?' in prefix else '?')
        q=f'{prefix}{sep}per_page=100&page={i}'
        obj=read(get,q,evidence)
        if obj is None: return None
        if key is None:
            if not isinstance(obj,list): return None
            arr=obj
        else:
            if not isinstance(obj,dict) or not isinstance(obj.get(key),list) or not isinstance(obj.get('total_count'),int):return None
            arr=obj[key]
            if expected is None: expected=obj['total_count']
            elif expected!=obj['total_count']: return None
        out+=arr
        if len(out)>cap: return None
        if expected is not None and len(out)>=expected: return out if len(out)==expected else None
        if len(arr)<100: return out if expected is None or expected==len(out) else None
    return None


def fixture(repo, pr, get=gh_get):
    if not REPO.fullmatch(repo) or repo.startswith('-') or '/..' in repo:raise ValueError('bad repo')
    if not isinstance(pr,int) or pr<=0 or pr>100000000:raise ValueError('bad PR')
    prefix='repos/'+repo+'/'
    trail=[]
    first=read(get,prefix+f'pulls/{pr}',trail)
    snap={'repo':repo,'pr':pr,'first':first,'last':None,'head_status':None,'head_runs':None,
          'classic_pre':None,'classic_post':None,'rules_pre':None,'rules_post':None,
          'merge_status':None,'merge_runs':None,'observed_at_utc':datetime.now(timezone.utc).isoformat(),
          'api_version':API_VERSION,'trace':trail}
    if not isinstance(first,dict): return snap
    try:
        head=first['head']['sha']; base=first['base']['ref']
    except (TypeError,KeyError):return snap
    if not SHA.fullmatch(head) or not isinstance(base,str) or not base:return snap
    snap['sha']=head; snap['base']=base
    branch=prefix+'branches/'+quote(base,safe='')+'/protection'
    rule=prefix+'rules/branches/'+quote(base,safe='')+'?'
    snap['head_status']=read(get,prefix+f'commits/{head}/status?per_page=100',trail)
    snap['head_runs']=pages(get,prefix+f'commits/{head}/check-runs?', 'check_runs',trail)
    snap['classic_pre']=read(get,branch,trail)
    snap['rules_pre']=pages(get,rule,None,trail)
    # Observe the test-merge SHA if provider advertises it. This can be a
    # synthetic merge commit; it need not equal the head.
    merge_sha=first.get('merge_commit_sha')
    if isinstance(merge_sha,str) and SHA.fullmatch(merge_sha) and merge_sha!=head:
        snap['merge_sha']=merge_sha
        snap['merge_status']=read(get,prefix+f'commits/{merge_sha}/status?per_page=100',trail)
        snap['merge_runs']=pages(get,prefix+f'commits/{merge_sha}/check-runs?', 'check_runs',trail)
    snap['last']=read(get,prefix+f'pulls/{pr}',trail)
    snap['classic_post']=read(get,branch,trail)
    snap['rules_post']=pages(get,rule,None,trail)
    return snap


def current_status_map(blob):
    if not isinstance(blob,dict):return None
    rows=blob.get('statuses',[])
    if not isinstance(rows,list) or blob.get('total_count')!=len(rows):return None
    result={}
    for s in rows:
        if not isinstance(s,dict) or not isinstance(s.get('context'),str):return None
        if s['context'] in result:return None
        result[s['context']]=s.get('state')
    return result


def policy(classic,rules):
    requirements=[]; problems=[]
    if not isinstance(classic,dict):
        problems.append('classic_branch_protection_unavailable')
    else:
        checks=classic.get('required_status_checks')
        if not isinstance(checks,dict):problems.append('classic_required_checks_unavailable')
        else:
            if checks.get('strict'):problems.append('strict_policy_outside_scope')
            items=checks.get('checks')
            if isinstance(items,list) and items:
                for r in items:
                    if isinstance(r,dict) and isinstance(r.get('context'),str):requirements.append((r['context'],r.get('app_id')))
                    else:problems.append('malformed_classic_requirement')
            elif isinstance(checks.get('contexts'),list):
                requirements += [(x,None) for x in checks['contexts'] if isinstance(x,str)]
            else:problems.append('required_check_list_unavailable')
        for k in UNSUPPORTED:
            v=classic.get(k)
            if isinstance(v,dict) and v.get('enabled') is False:continue
            if v not in (None,False,{},[], ''):problems.append('unsupported_classic_'+k)
    if not isinstance(rules,list):problems.append('active_rules_unavailable')
    else:
        for r in rules:
            if not isinstance(r,dict):problems.append('invalid_rule');continue
            if r.get('type')!='required_status_checks':
                problems.append('unsupported_rule_'+str(r.get('type')));continue
            x=r.get('parameters')
            if not isinstance(x,dict) or not isinstance(x.get('required_status_checks'),list):
                problems.append('invalid_required_rule');continue
            if x.get('strict_required_status_checks_policy'):problems.append('strict_rule_outside_scope')
            for item in x['required_status_checks']:
                if not isinstance(item,dict) or not isinstance(item.get('context'),str):problems.append('invalid_rule_context');continue
                requirements.append((item['context'],item.get('integration_id',item.get('app_id'))))
    unique=[]
    for name,app in requirements:
        if not name or (app is not None and (not isinstance(app,int) or isinstance(app,bool))):
            problems.append('invalid_check_source');continue
        if (name,app) not in unique:unique.append((name,app))
    return unique,list(dict.fromkeys(problems))


def assess(name,app,statuses,runs,sha):
    if statuses is None or not isinstance(runs,list):return 'UNKNOWN','evidence_missing'
    related=[r for r in runs if isinstance(r,dict) and r.get('name')==name]
    old=statuses.get(name)
    if old is None and not related:return 'HOLD','required_missing'
    if old is not None:
        if old in FAIL:return 'HOLD','required_commit_status_failed'
        if old!='success':return 'HOLD','required_commit_status_pending_or_unknown'
        if app not in (None,-1):return 'UNKNOWN','commit_status_source_unverifiable'
    if related:
        if any(r.get('head_sha') not in (None,sha) for r in related):return 'UNKNOWN','check_run_different_sha'
        if app not in (None,-1):
            related=[r for r in related if isinstance(r.get('app'),dict) and r['app'].get('id')==app]
            if not related:return 'HOLD','check_run_from_unexpected_app'
        conclusions={(r.get('status'),r.get('conclusion')) for r in related}
        if len(conclusions)>1:return 'UNKNOWN','ambiguous_duplicate_check_runs'
        for status,conclusion in conclusions:
            if status!='completed':return 'HOLD','required_check_pending'
            if conclusion in FAIL:return 'HOLD','required_check_failed'
            if conclusion not in PASS:return 'UNKNOWN','unknown_conclusion'
    return 'PASS','observed_head_required_check_pass'


def evaluate(snapshot):
    result={'decision':'INCONCLUSIVE','scope':'covered_head_checks_only',
            'not_merge_authorization':True,'observed_head_sha':snapshot.get('sha'),
            'pr':snapshot.get('pr'),'repo':snapshot.get('repo'),
            'reasons':[],'checks':[],'read_trace':snapshot.get('trace',[])}
    add=result['reasons'].append
    a,b=snapshot.get('first'),snapshot.get('last')
    if not isinstance(a,dict) or not isinstance(b,dict):add('missing_pr_read');return result
    try:
        if a['head']['sha']!=b['head']['sha'] or a['base']['ref']!=b['base']['ref']:
            add('head_or_base_changed');return result
        # A synthetic test-merge ref can be regenerated even while the PR
        # HEAD stays constant. Never validate a previous merge-test SHA and
        # claim positive evidence for a different one observed later.
        first_merge=a.get('merge_commit_sha')
        last_merge=b.get('merge_commit_sha')
        if first_merge!=last_merge:
            add('test_merge_sha_changed_during_reads');return result
        if first_merge is not None and (not isinstance(first_merge,str) or not SHA.fullmatch(first_merge)):
            add('test_merge_sha_malformed');return result
        if first_merge is not None and first_merge!=a['head']['sha'] and snapshot.get('merge_sha')!=first_merge:
            add('test_merge_sha_not_inspected');return result
        if a['state']!='open' or b['state']!='open' or a.get('draft') or b.get('draft'):
            result['decision']='HOLD';add('closed_or_draft');return result
    except (KeyError,TypeError):add('malformed_pr');return result
    p1,s1=policy(snapshot.get('classic_pre'),snapshot.get('rules_pre'))
    p2,s2=policy(snapshot.get('classic_post'),snapshot.get('rules_post'))
    if p1!=p2 or s1!=s2:
        add('policy_changed_during_reads');return result
    # Treat an unknown policy as INCONCLUSIVE even if a known required check fails?
    reasons=s1[:]
    # Optional cross-source evidence supplied by a separate verified GraphQL
    # collector must not silently contradict REST-derived policy. The default
    # CLI does NOT collect GraphQL, so this check is conditional, not a claim
    # that source reconciliation is implemented end-to-end.
    gql=snapshot.get('graphql_is_required')
    if gql is not None:
        if not isinstance(gql,dict):
            reasons.append('graphql_required_source_malformed')
        else:
            rest={name for name,app in p1}
            if any((value is True and name not in rest) or
                   (value is False and name in rest)
                   for name,value in gql.items()):
                reasons.append('graphql_rest_required_policy_disagreement')
    headstat=current_status_map(snapshot.get('head_status'))
    runs=snapshot.get('head_runs')
    if headstat is None or not isinstance(runs,list):reasons.append('head_evidence_incomplete')
    if not p1:reasons.append('no_verifiable_required_checks')
    assessments=[]
    for name,app in p1:
        result_type,why=assess(name,app,headstat,runs,snapshot.get('sha'))
        assessments.append((result_type,why))
        result['checks'].append({'context':name,'app_id':app,'result':result_type,'why':why})
    # Any mismatch between test-merge evidence and passing HEAD blocks a
    # positive result; the inspector is not a full test-merge oracle.
    if snapshot.get('merge_sha'):
        mstat=current_status_map(snapshot.get('merge_status'))
        mruns=snapshot.get('merge_runs')
        if mstat is None or not isinstance(mruns,list):reasons.append('test_merge_evidence_unavailable')
        else:
            for name,app in p1:
                kind,why=assess(name,app,mstat,mruns,snapshot['merge_sha'])
                if kind!='PASS':reasons.append('test_merge_not_verified:'+name+':'+why)
    result['reasons']+=reasons
    if any(kind=='HOLD' for kind,why in assessments):
        result['decision']='HOLD'
        result['reasons'] += [why for kind,why in assessments if kind=='HOLD']
    elif not reasons and assessments and all(kind=='PASS' for kind,why in assessments):
        result['decision']='OBSERVED_HEAD_CHECKS_PASS'
        add('observed_only_never_merge_authorization')
    else:
        result['decision']='INCONCLUSIVE'
        result['reasons'] += [why for kind,why in assessments if kind!='PASS']
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repository');ap.add_argument('pr',type=int)
    args=ap.parse_args()
    print(json.dumps(evaluate(fixture(args.repository,args.pr)),indent=2,sort_keys=True))

if __name__=='__main__':main()
