"""In-process fake GET responses exercise the entire read sequence, not just evaluate()."""
import importlib.util,pathlib,unittest
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m',root/'artifact'/'inspect_merge_evidence_v03.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
H='a'*40; T='b'*40

def protection(extra=False):
    return {'required_status_checks':{'checks':[{'context':'needed','app_id':None}],
                                     'contexts':['needed'],'strict':False},
            'enforce_admins':{'enabled':True}}
def pull(merge=None):
    return {'state':'open','draft':False,'head':{'sha':H},'base':{'ref':'main'},
            'merge_commit_sha':merge}
def state(v='success'):
    return {'state':v,'total_count':1,'statuses':[{'context':'needed','state':v}]}
def runs():return {'total_count':0,'check_runs':[]}

class FakeProvider:
    def __init__(self, *, changed_policy=False, test_merge=False, test_merge_bad=False):
        self.call=[];self.changed_policy=changed_policy;self.test_merge=test_merge;self.test_merge_bad=test_merge_bad;self.classic_calls=0
    def __call__(self,path):
        self.call.append(path)
        if '/pulls/' in path:return pull(T if self.test_merge else None)
        if path.endswith('/protection'):
            self.classic_calls+=1
            if self.changed_policy and self.classic_calls==2:
                return {'required_status_checks':{'checks':[{'context':'new','app_id':None}],
                          'contexts':['new'],'strict':False},'enforce_admins':{'enabled':True}}
            return protection()
        if '/rules/branches/' in path:return []
        if '/commits/' in path and '/status?' in path:
            return state('failure' if T in path and self.test_merge_bad else 'success')
        if '/check-runs?' in path:return runs()
        raise RuntimeError(path)

class LiveSequence(unittest.TestCase):
    def test_read_rechecks_classic_policy(self):
        g=FakeProvider(changed_policy=True)
        r=m.evaluate(m.fixture('sample/repo',1,get=g))
        self.assertEqual(r['decision'],'INCONCLUSIVE')
        self.assertIn('policy_changed_during_reads',r['reasons'])
        self.assertEqual(g.classic_calls,2)
    def test_test_merge_failure_not_promoted_to_head_pass(self):
        g=FakeProvider(test_merge=True,test_merge_bad=True)
        r=m.evaluate(m.fixture('sample/repo',1,get=g))
        self.assertEqual(r['decision'],'INCONCLUSIVE')
        self.assertTrue(any('test_merge' in x for x in r['reasons']))
        self.assertEqual(sum('/commits/' in x and '/status?' in x for x in g.call),2)
    def test_full_read_with_no_unknown_evidence_is_scoped_only(self):
        g=FakeProvider()
        r=m.evaluate(m.fixture('sample/repo',1,get=g))
        self.assertEqual(r['decision'],'OBSERVED_HEAD_CHECKS_PASS')
        self.assertTrue(r['not_merge_authorization'])
    def test_no_mutating_requests_collected(self):
        g=FakeProvider()
        m.fixture('sample/repo',1,get=g)
        self.assertTrue(all(x.startswith('repos/sample/repo/') for x in g.call))
        self.assertEqual(len([x for x in g.call if '/pulls/' in x]),2)
if __name__=='__main__':unittest.main()
