import importlib.util, pathlib, tempfile, unittest, json
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'artifact'/(name+'.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
h=load('provider_contract_harness_v05'); m=load('inspect_merge_evidence_v05')
H='a'*40; M='b'*40; NEW='c'*40

class Fake:
    def __init__(self, *, refuse=405, refusal_message=None, baseline='success'):
        self.posted=False; self.operations=[]; self.baseline=baseline; self.refuse=refuse
        self.refusal_message=refusal_message if refusal_message is not None else f'Repository rule violations found; Required status check "{h.EXTRA_CONTEXT}" is expected.'
    def request(self,method,path,payload=None):
        self.operations.append((method,path,payload))
        p='repos/'+h.ALLOW
        if method=='GET' and path==p:return 200,{'full_name':h.ALLOW,'archived':False,'private':False}
        if method=='GET' and path==p+'/pulls/6':return 200,{'title':'TEST ONLY: fixture','state':'open','draft':False,'head':{'sha':H}}
        if method=='GET' and path==p+'/branches/main/protection':return 200,{'enforce_admins':{'enabled':True},'required_status_checks':{'contexts':[h.NEED_CONTEXT]}}
        if method=='GET' and path==p+'/commits/'+H+'/status':
            if self.baseline=='missing': return 200,{'total_count':0,'state':'pending','statuses':[]}
            return 200,{'total_count':1,'state':self.baseline,'statuses':[{'context':h.NEED_CONTEXT,'state':self.baseline}]}
        if path==p+'/rulesets':
            if method=='GET':return 200,[{'name':h.RULE_NAME,'id':1}] if self.posted else []
            if method=='POST':self.posted=True;return 201,{'id':1}
        if path==p+'/rulesets/1':
            if method=='GET':return 200,{'id':1,'enforcement':'active'}
            if method=='DELETE':self.posted=False;return 204,{}
        if method=='GET' and path==p+'/rules/branches/main':return 200,[{'type':'required_status_checks','parameters':{'required_status_checks':[{'context':h.EXTRA_CONTEXT}]}}]
        if method=='PUT' and path==p+'/pulls/6/merge':return self.refuse,{'message':self.refusal_message}
        raise AssertionError(('unexpected api',method,path))

def make_snap():
    pr=lambda merge: {'state':'open','draft':False,'head':{'sha':H},'base':{'ref':'main'},'merge_commit_sha':merge}
    prot={'enforce_admins':{'enabled':True},'required_status_checks':{'strict':False,'checks':[{'context':'required','app_id':None}],'contexts':['required']},'required_pull_request_reviews':None}
    combined=lambda v:{'state':v,'total_count':1,'statuses':[{'context':'required','state':v}]}
    return {'first':pr(None),'last':pr(None),'sha':H,'repo':'owned/synthetic','pr':6,'base':'main',
            'classic_pre':prot,'classic_post':prot,'rules_pre':[],'rules_post':[],
            'head_status':combined('success'),'head_runs':[],
            'merge_status':None,'merge_runs':None,'trace':[]}

class ProspectiveGuardTests(unittest.TestCase):
    def test_targeted_refusal_is_identified(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fake();r=h.trial(f,h.ALLOW,6,pathlib.Path(d)/'log.jsonl',True)
            self.assertEqual(r['status'],'TARGETED_RULESET_REFUSAL')
            self.assertEqual(r['merge_http'],405)
            self.assertFalse(f.posted)
    def test_unrelated_405_does_not_pass_causal_test(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fake(refusal_message='Pull request is not mergeable: awaiting approving review')
            r=h.trial(f,h.ALLOW,6,pathlib.Path(d)/'log.jsonl',True)
            self.assertEqual(r['status'],'INDETERMINATE_REFUSAL')
            self.assertFalse(f.posted)
    def test_409_is_head_conflict_not_ruleset_deny(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fake(refuse=409,refusal_message='Head branch was modified.')
            r=h.trial(f,h.ALLOW,6,pathlib.Path(d)/'log.jsonl',True)
            self.assertEqual(r['status'],'HEAD_CONFLICT')
            self.assertFalse(f.posted)
    def test_missing_baseline_check_prevents_rule_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fake(baseline='missing')
            with self.assertRaises(h.ProviderError):h.trial(f,h.ALLOW,6,pathlib.Path(d)/'log.jsonl',True)
            self.assertFalse(f.posted)
            self.assertFalse(any(op=='POST' for op,_,_ in f.operations))
    def test_failed_baseline_check_prevents_rule_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fake(baseline='failure')
            with self.assertRaises(h.ProviderError):h.trial(f,h.ALLOW,6,pathlib.Path(d)/'log.jsonl',True)
            self.assertFalse(f.posted)
            self.assertFalse(any(op=='POST' for op,_,_ in f.operations))
    def test_dry_run_still_default(self):
        self.assertFalse(h.plan(h.ALLOW,6)['mutations_default'])
    def test_changed_test_merge_sha_is_unknown(self):
        s=make_snap();s['first']['merge_commit_sha']=M;s['last']['merge_commit_sha']=NEW
        s['merge_sha']=M;s['merge_status']={'state':'success','total_count':1,'statuses':[{'context':'required','state':'success'}]};s['merge_runs']=[]
        self.assertEqual(m.evaluate(s)['decision'],'INCONCLUSIVE')
    def test_late_appearing_test_merge_sha_is_unknown(self):
        s=make_snap();s['last']['merge_commit_sha']=M
        self.assertEqual(m.evaluate(s)['decision'],'INCONCLUSIVE')
    def test_stable_no_merge_sha_only_observed_check_scope(self):
        s=make_snap()
        r=m.evaluate(s)
        self.assertEqual(r['decision'],'OBSERVED_HEAD_CHECKS_PASS')
        self.assertTrue(r['not_merge_authorization'])

if __name__=='__main__':unittest.main(verbosity=2)
