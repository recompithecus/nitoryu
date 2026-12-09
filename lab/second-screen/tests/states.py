#!/usr/bin/env python3
"""Print the named feed states the tests use, as one JSON object: the session's ideal (23.5 s),
the new day (29 s), the morning (13 s), HP 125/150 (5 s), standby (26.5 s), and every state of
mock/stress.json. Usage: tests/states.py > states.json
       tests/states.py --session > session.json   the state just after each step of the session
                                                  (valid ones), as [[seconds, state], ...]: the
                                                  layout follows the content, so the take's
                                                  checks need the plan at each moment."""
import importlib.util
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('feed', LAB / 'mock/fake-feed.py')
feed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feed)
session = json.loads((LAB / 'mock/session.json').read_text())
stress = json.loads((LAB / 'mock/stress.json').read_text())
if '--session' in sys.argv:
    out = []
    for step in sorted(session['steps'], key=lambda s: s['at']):
        st = feed.state_at(session, step['at'] + 0.001)
        if st.get('valid'):
            out.append([step['at'], st])
    print(json.dumps(out))
    sys.exit(0)
out = {'ideal': feed.state_at(session, 23.5), 'newday': feed.state_at(session, 29.0),
       'morning': feed.state_at(session, 13.0), 'hp125': feed.state_at(session, 5.0),
       'standby': feed.state_at(session, 26.5)}
for step in stress['steps']:
    st = feed.state_at(stress, step['at'])
    if st.get('valid'):
        out[step['label']] = st
print(json.dumps(out))
