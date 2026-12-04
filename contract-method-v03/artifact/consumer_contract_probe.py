#!/usr/bin/env python3
"""Purposefully flawed and safer consumers for a GitHub action output contract.

This is a *fault-injection demonstration authored by the researchers*, not an
independently discovered bug in the `GrantBirki/pr-status` action.
"""
import argparse
import json
from pathlib import Path


def naive_consumer(inputs):
    # Deliberately incorrect interpretation of two truthful narrow predicates.
    return 'READY_TO_MERGE' if (inputs.get('required_eval')=='PASS' and
                                inputs.get('mergeable_eval')=='PASS') else 'HOLD'


def bounded_consumer(inputs):
    if inputs.get('head_sha')!=inputs.get('expected_sha'):
        return 'INCONCLUSIVE_CHANGED_HEAD'
    if inputs.get('merge_state_status') in ('BLOCKED','DIRTY','UNKNOWN'):
        return 'HOLD_OR_UNKNOWN_PROVIDER_RULES'
    if inputs.get('required_eval')!='PASS':
        return 'HOLD_OR_UNKNOWN_REQUIRED_CHECKS'
    # We can report the scoped signal, not authorize the mutation.
    return 'CHECKS_PASS_BUT_MERGE_NOT_AUTHORIZED'


def assess(observation):
    return {'source':observation['source'],
            'fault_injected_consumer':naive_consumer(observation),
            'bounded_consumer':bounded_consumer(observation),
            'recorded_provider_merge_http':observation.get('provider_merge_http'),
            'note':'This tests a deliberately flawed consumer, not a third-party tool defect.'}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('observation_json')
    args=p.parse_args()
    print(json.dumps(assess(json.loads(Path(args.observation_json).read_text())),indent=2))

if __name__=='__main__':main()
