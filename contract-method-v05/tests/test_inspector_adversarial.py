import copy
import importlib.util
import pathlib
import unittest

P=pathlib.Path(__file__).resolve().parents[1]/'artifact'/'inspect_merge_evidence_v05.py'
spec=importlib.util.spec_from_file_location('m',P)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
H='a'*40; M='b'*40

def pr(sha=H,draft=False):
    return {'state':'open','draft':draft,'head':{'sha':sha},'base':{'ref':'main'},'merge_commit_sha':None}

def protection(context='required', app=None):
    return {'enforce_admins':{'enabled':True},'required_status_checks':{'strict':False,'checks':[{'context':context,'app_id':app}], 'contexts':[context]},'required_pull_request_reviews':None}

def combined(values):
    rows=[{'context':k,'state':v} for k,v in values.items()]
    return {'state':'failure' if any(v=='failure' for v in values.values()) else 'success','total_count':len(rows),'statuses':rows}

def run(name='required',app=15368,conclusion='success',sha=H,status='completed'):
    return {'name':name,'app':{'id':app},'status':status,'conclusion':conclusion,'head_sha':sha}

def snap(*, pre=None, post=None, rules=None, head_status=None, head_runs=None, **kw):
    x={'repo':'example/research','pr':1,'sha':H,'base':'main','first':pr(),'last':pr(),
       'classic_pre':protection(),'classic_post':protection(),
       'rules_pre':[],'rules_post':[], 'head_status':combined({'required':'success'}),
       'head_runs':[], 'merge_status':None, 'merge_runs':None,'trace':[]}
    if pre is not None:x['classic_pre']=pre
    if post is not None:x['classic_post']=post
    if rules is not None:x['rules_pre']=x['rules_post']=rules
    if head_status is not None:x['head_status']=head_status
    if head_runs is not None:x['head_runs']=head_runs
    x.update(kw)
    return x

class Attacks(unittest.TestCase):
    def test_A1_limited_status_expected_app_unverifiable(self):
        x=snap(pre=protection(app=999),post=protection(app=999),head_runs=[run(app=999)])
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A1_wrong_app_when_only_runs(self):
        x=snap(pre=protection(app=999),post=protection(app=999),head_status=combined({}),head_runs=[run(app=888)])
        self.assertEqual(m.evaluate(x)['decision'],'HOLD')
    def test_A2_test_merge_sha_failing(self):
        x=snap(merge_sha=M,merge_status=combined({'required':'failure'}),merge_runs=[])
        res=m.evaluate(x)
        self.assertEqual(res['decision'],'INCONCLUSIVE')
        self.assertTrue(any('test_merge' in y for y in res['reasons']))
    def test_A2_test_merge_unavailable(self):
        x=snap(merge_sha=M)
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A3_classic_404_ruleset_visible(self):
        rules=[{'type':'required_status_checks','parameters':{'required_status_checks':[{'context':'more'}]}}]
        x=snap(pre={},post={},rules=rules,head_status=combined({'required':'success','more':'success'}))
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A4_graphql_required_disagrees_with_rest(self):
        x=snap(graphql_is_required={'new-extra-check':True},head_status=combined({'required':'success'}))
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A5_duplicate_job_conflict(self):
        x=snap(head_runs=[run(),run(conclusion='failure')])
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A5_old_run_sha(self):
        x=snap(head_runs=[run(sha=M)])
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A5_later_page_missing(self):
        def get(q):
            if '&page=1' in q:return {'total_count':101,'check_runs':[run() for _ in range(100)]}
            raise m.ApiError(404)
        self.assertIsNone(m.pages(get,'repos/o/r/commits/'+H+'/check-runs?','check_runs',[],cap=500))
    def test_A5_pagination_101_complete(self):
        def get(q):
            if '&page=1' in q:return {'total_count':101,'check_runs':[run() for _ in range(100)]}
            if '&page=2' in q:return {'total_count':101,'check_runs':[run()]}
            raise RuntimeError(q)
        self.assertEqual(len(m.pages(get,'repos/o/r/commits/'+H+'/check-runs?','check_runs',[],cap=500)),101)
    def test_A6_policy_changes_with_same_head(self):
        a=protection();b=protection(context='changed')
        x=snap(pre=a,post=b)
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A6_active_rule_changes_with_same_head(self):
        x=snap();x['rules_post']=[{'type':'required_status_checks','parameters':{'required_status_checks':[{'context':'changed'}]}}]
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_A6_same_head_late_status_change_unpreventable(self):
        x=snap()
        self.assertEqual(m.evaluate(x)['decision'],'OBSERVED_HEAD_CHECKS_PASS')
        # A later, independent provider failure is outside this snapshot.
        self.assertTrue(m.evaluate(x)['not_merge_authorization'])
    def test_controls_optional_fail_does_not_block_scope(self):
        x=snap(head_status=combined({'required':'success','optional':'failure'}),head_runs=[run('optional','222','failure')])
        self.assertEqual(m.evaluate(x)['decision'],'OBSERVED_HEAD_CHECKS_PASS')
    def test_controls_required_fail_blocks(self):
        x=snap(head_status=combined({'required':'failure'}))
        self.assertEqual(m.evaluate(x)['decision'],'HOLD')
    def test_controls_draft_hold(self):
        x=snap();x['first']['draft']=x['last']['draft']=True
        self.assertEqual(m.evaluate(x)['decision'],'HOLD')
    def test_controls_head_change_unknown(self):
        x=snap();x['last']['head']['sha']=M
        self.assertEqual(m.evaluate(x)['decision'],'INCONCLUSIVE')
    def test_GH_transport_GET_only(self):
        src=P.read_text()
        self.assertIn("'gh','api','-X','GET'",src)
        self.assertNotIn("'gh','api','-X','PUT'",src)
        self.assertNotIn("'gh','api','-X','POST'",src)

if __name__=='__main__':unittest.main(verbosity=2)
