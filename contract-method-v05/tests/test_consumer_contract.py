import copy, importlib.util,json,pathlib,unittest
root=pathlib.Path(__file__).resolve().parents[1]/'artifact'
spec=importlib.util.spec_from_file_location('consumer',root/'consumer_contract_probe.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
x=json.loads((root/'PR5_E3_OBSERVATION.json').read_text())

class ConsumerContract(unittest.TestCase):
    def test_fault_injected_consumer_claims_ready_on_PR5_E3(self):
        self.assertEqual(m.naive_consumer(x),'READY_TO_MERGE')
        self.assertEqual(x['provider_merge_http'],405)
    def test_bounded_consumer_withholds_on_actual_block(self):
        self.assertEqual(m.bounded_consumer(x),'HOLD_OR_UNKNOWN_PROVIDER_RULES')
    def test_changed_head_never_reuses_old_positive(self):
        y=copy.deepcopy(x);y['head_sha']='f'*40
        self.assertEqual(m.bounded_consumer(y),'INCONCLUSIVE_CHANGED_HEAD')
    def test_required_check_failure_prevents_scoped_positive(self):
        y=copy.deepcopy(x);y['required_eval']='FAIL';y['merge_state_status']='UNSTABLE'
        self.assertEqual(m.bounded_consumer(y),'HOLD_OR_UNKNOWN_REQUIRED_CHECKS')
    def test_positive_covered_checks_still_not_authorization(self):
        y=copy.deepcopy(x);y['merge_state_status']='CLEAN'
        self.assertEqual(m.bounded_consumer(y),'CHECKS_PASS_BUT_MERGE_NOT_AUTHORIZED')
    def test_missing_head_provenance_is_not_ready(self):
        y=copy.deepcopy(x);y.pop('head_sha')
        self.assertEqual(m.bounded_consumer(y),'INCONCLUSIVE_CHANGED_HEAD')
if __name__=='__main__':unittest.main()
