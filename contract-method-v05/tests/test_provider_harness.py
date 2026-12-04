import importlib.util,pathlib,tempfile,unittest,contextlib
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('h',root/'artifact'/'provider_contract_harness_v05.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

class Fake:
    def __init__(self, *, deny=405, corrupt_policy=False, after_sha=False):
        self.events=[];self.ruleset=False;self.deny=deny
        self.corrupt_policy=corrupt_policy;self.after_sha=after_sha
    def request(self,method,path,payload=None):
        self.events.append((method,path,payload))
        if path=='repos/'+h.ALLOW:return 200,{'full_name':h.ALLOW,'private':False,'archived':False}
        if path.endswith('/pulls/5') and method=='GET':
            sha=('f'*40 if self.after_sha and self.ruleset else 'a'*40)
            return 200,{'title':'TEST ONLY: fixture','state':'open','draft':False,'head':{'sha':sha}}
        if path.endswith('/branches/main/protection'):
            if self.corrupt_policy:return 404,{}
            return 200,{'enforce_admins':{'enabled':True},'required_status_checks':{'contexts':[h.NEED_CONTEXT]}}
        if path.endswith('/commits/'+('a'*40)+'/status'):
            return 200,{'total_count':1,'state':'success','statuses':[{'context':h.NEED_CONTEXT,'state':'success'}]}
        if path.endswith('/rulesets'):
            if method=='GET':return 200,([{'id':123,'name':h.RULE_NAME}] if self.ruleset else [])
            if method=='POST':self.ruleset=True;return 201,{'id':123}
        if path.endswith('/rulesets/123'):
            if method=='GET':return 200,{'enforcement':'active'}
            if method=='DELETE':self.ruleset=False;return 204,{}
        if path.endswith('/rules/branches/main'):
            return 200,[{'type':'required_status_checks','parameters':{'required_status_checks':[{'context':h.EXTRA_CONTEXT}]}}]
        if path.endswith('/pulls/5/merge') and method=='PUT':
            return self.deny,{'message':f'Required status check "{h.EXTRA_CONTEXT}" is expected.' if self.deny!=200 else 'merged'}
        raise AssertionError((method,path,payload))

class Safety(unittest.TestCase):
    def test_dry_run_no_external_mutation(self):
        data=h.plan(h.ALLOW,5)
        self.assertFalse(data['mutations_default'])
    def test_wrong_repo_rejected(self):
        with self.assertRaises(h.ProviderError):h.plan('some-real-org/production',1)
    def test_test_repo_only_and_cleanup_when_no_merge_attempt(self):
        with tempfile.TemporaryDirectory() as t:
            fake=Fake()
            result=h.trial(fake,h.ALLOW,5,pathlib.Path(t)/'j.jsonl')
            self.assertEqual(result['status'],'RULE_ACTIVE_MERGE_NOT_ATTEMPTED')
            self.assertFalse(fake.ruleset)
            self.assertFalse(any(a=='PUT' for a,_,_ in fake.events))
    def test_expected_provider_refusal_and_cleanup(self):
        with tempfile.TemporaryDirectory() as t:
            fake=Fake()
            result=h.trial(fake,h.ALLOW,5,pathlib.Path(t)/'j.jsonl',True)
            self.assertEqual(result['merge_http'],405)
            self.assertFalse(fake.ruleset)
    def test_unexpected_merge_is_error_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as t:
            fake=Fake(deny=200)
            with self.assertRaisesRegex(h.ProviderError,'UNEXPECTED MERGE'):
                h.trial(fake,h.ALLOW,5,pathlib.Path(t)/'j.jsonl',True)
            self.assertFalse(fake.ruleset)
    def test_head_changed_aborts_before_merge_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as t:
            fake=Fake(after_sha=True)
            with self.assertRaisesRegex(h.ProviderError,'head changed'):
                h.trial(fake,h.ALLOW,5,pathlib.Path(t)/'j.jsonl',True)
            self.assertFalse(fake.ruleset)
            self.assertFalse(any(a=='PUT' for a,_,_ in fake.events))
    def test_unverified_classic_fails_before_writes(self):
        with tempfile.TemporaryDirectory() as t:
            fake=Fake(corrupt_policy=True)
            with self.assertRaisesRegex(h.ProviderError,'branch protection'):
                h.trial(fake,h.ALLOW,5,pathlib.Path(t)/'j.jsonl')
            self.assertEqual([a for a,_,_ in fake.events if a in ('POST','DELETE','PUT')],[])
    def test_existing_journal_not_overwritten(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'j.jsonl';p.write_text('original')
            with self.assertRaisesRegex(h.ProviderError,'overwrite'):
                h.trial(Fake(),h.ALLOW,5,p)
            self.assertEqual(p.read_text(),'original')
if __name__=='__main__':unittest.main()
