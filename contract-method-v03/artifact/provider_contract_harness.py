#!/usr/bin/env python3
"""Small, narrowly allowlisted provider-backed contract test for GitHub.

DEFAULT: DRY RUN. Only one exact public synthetic repository is permitted.
Even `--apply` never attempts a merge unless a second dangerous flag is set.
A negative merge test can unexpectedly succeed and merge the synthetic PR!
Never run this against real work or a non-disposable PR.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import subprocess
from datetime import datetime, timezone

ALLOW='sanshpma2-eng/ieee-software-merge-contract-lab-20261202'
RULE_NAME='ieee-software-rerunable-contract-lab-v03'
NEED_CONTEXT='research/required-ci'
EXTRA_CONTEXT='research/replay-extra-v03'
VALID_SHA=re.compile(r'^[0-9a-f]{40}$')

class ProviderError(RuntimeError):pass

class GitHubCLI:
    def request(self,method,path,payload=None):
        cmd=['gh','api','-X',method,'-H','X-GitHub-Api-Version: 2022-11-28',path]
        if payload is not None:
            cmd+=['--input','-']
        p=subprocess.run(cmd,input=(json.dumps(payload) if payload is not None else None),
                         text=True,capture_output=True,timeout=45)
        code=200
        if p.returncode:
            match=re.search(r'HTTP\s+(\d{3})',p.stderr)
            code=int(match.group(1)) if match else 0
        try:result=json.loads(p.stdout) if p.stdout else {}
        except json.JSONDecodeError:result={'message':'malformed JSON'}
        if not p.returncode and method=='POST':code=201
        if not p.returncode and method=='DELETE':code=204
        return code,result


def plan(repo,pr,allow_merge_attempt=False):
    if repo!=ALLOW:raise ProviderError('repo not allowlisted')
    if not isinstance(pr,int) or pr<1:raise ProviderError('invalid PR')
    return {'allowlisted_repo':repo,'pr':pr,'mutations_default':False,
            'operations':['GET repo and PR metadata','GET branch protection and rulesets',
                          'POST temporary test-only ruleset','GET effective branch rules',
                          'optionally attempt HEAD-bound merge (CAN unexpectedly merge)',
                          'DELETE temporary ruleset and verify cleanup'],
            'merge_attempt_enabled':bool(allow_merge_attempt),
            'must_be_test_only':True}


def trial(api,repo,pr,log_path,allow_merge_attempt=False):
    plan(repo,pr)
    log_path=pathlib.Path(log_path)
    if log_path.exists():raise ProviderError('refusing to overwrite journal')
    log=[]
    def call(method,path,payload=None):
        http,body=api.request(method,path,payload)
        item={'time_utc':datetime.now(timezone.utc).isoformat(),'method':method,
              'path':path,'http':http,'message':str(body.get('message',''))[:260] if isinstance(body,dict) else ''}
        log.append(item)
        with log_path.open('a') as f:f.write(json.dumps(item,sort_keys=True)+'\n')
        return http,body
    root=f'repos/{repo}'
    rc,r=call('GET',root)
    if rc!=200 or r.get('full_name')!=ALLOW or r.get('private') or r.get('archived'):
        raise ProviderError('not permitted synthetic public repo')
    rc,p=call('GET',root+f'/pulls/{pr}')
    if rc!=200 or not p.get('title','').startswith('TEST ONLY:') or p.get('state')!='open' or p.get('draft'):
        raise ProviderError('PR is not an open nondraft TEST ONLY fixture')
    head=p.get('head',{}).get('sha')
    if not isinstance(head,str) or not VALID_SHA.fullmatch(head):raise ProviderError('bad head')
    rc,b=call('GET',root+'/branches/main/protection')
    if rc!=200 or not b.get('enforce_admins',{}).get('enabled') or NEED_CONTEXT not in b.get('required_status_checks',{}).get('contexts',[]):
        raise ProviderError('original branch protection not verified')
    rc,old=call('GET',root+'/rulesets')
    if rc!=200 or not isinstance(old,list) or any(x.get('name')==RULE_NAME for x in old):
        raise ProviderError('ruleset conflict or unavailable')
    new_id=None
    try:
        payload={'name':RULE_NAME,'target':'branch','enforcement':'active','bypass_actors':[],
                 'conditions':{'ref_name':{'include':['refs/heads/main'],'exclude':[]}},
                 'rules':[{'type':'required_status_checks','parameters':{
                    'required_status_checks':[{'context':EXTRA_CONTEXT}],
                    'strict_required_status_checks_policy':False}}]}
        rc,new=call('POST',root+'/rulesets',payload)
        if rc!=201 or not isinstance(new.get('id'),int):raise ProviderError('create ruleset failed')
        new_id=new['id']
        rc,current=call('GET',root+f'/rulesets/{new_id}')
        if rc!=200 or current.get('enforcement')!='active':raise ProviderError('not active')
        rc,effective=call('GET',root+'/rules/branches/main')
        if rc!=200 or not isinstance(effective,list) or not any(
           x.get('type')=='required_status_checks' and EXTRA_CONTEXT in str(x.get('parameters',{})) for x in effective):
           raise ProviderError('effective rules not verified')
        rc,p2=call('GET',root+f'/pulls/{pr}')
        if rc!=200 or p2.get('head',{}).get('sha')!=head:
            raise ProviderError('head changed')
        if not allow_merge_attempt:
            return {'status':'RULE_ACTIVE_MERGE_NOT_ATTEMPTED','head_sha':head,'ruleset_id':new_id}
        # IMPORTANT: this PUT could merge if GitHub misapplies the ruleset.
        rc,merged=call('PUT',root+f'/pulls/{pr}/merge',{'sha':head,'merge_method':'squash'})
        if rc==200:raise ProviderError('UNEXPECTED MERGE! Preserve evidence, no more writes except cleanup')
        if rc not in (403,405,409,422):raise ProviderError('unclassified provider response')
        return {'status':'PROVIDER_REFUSAL','merge_http':rc,'message':merged.get('message',''),
                'head_sha':head,'ruleset_id':new_id}
    finally:
        if new_id is not None:
            rc,_=call('DELETE',root+f'/rulesets/{new_id}')
            if rc!=204:raise ProviderError('CLEANUP FAILED: ruleset removal requires attention')
            rc,after=call('GET',root+'/rulesets')
            if rc!=200 or any(x.get('id')==new_id for x in after):
                raise ProviderError('CLEANUP UNVERIFIED')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True)
    p.add_argument('--pr',required=True,type=int)
    p.add_argument('--apply',action='store_true')
    p.add_argument('--allow-merge-attempt',action='store_true',help='DANGER: even a negative test may MERGE the synthetic PR')
    p.add_argument('--confirm',default='')
    p.add_argument('--journal',default='provider_mutation_journal.jsonl')
    x=p.parse_args()
    parsed=plan(x.repo,x.pr,x.allow_merge_attempt)
    if not x.apply:
        print(json.dumps({'mode':'DRY_RUN',**parsed},indent=2));return
    if x.confirm!='I_CONFIRM_SYNTHETIC_MUTATIONS':
        p.error('requires explicit confirmation; no write was performed')
    if x.allow_merge_attempt and x.confirm!='I_CONFIRM_SYNTHETIC_MUTATIONS':
        p.error('merge attempt requires explicit confirmation')
    print(json.dumps(trial(GitHubCLI(),x.repo,x.pr,x.journal,x.allow_merge_attempt),indent=2))

if __name__=='__main__':main()
