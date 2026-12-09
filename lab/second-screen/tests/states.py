#!/usr/bin/env python3
"""Print the named feed states the tests use, as one JSON object: the session's ideal (23.5 s),
the new day (29 s), and every state of mock/stress.json. Usage: tests/states.py > states.json"""
import importlib.util
import json
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('feed', LAB / 'mock/fake-feed.py')
feed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feed)
session = json.loads((LAB / 'mock/session.json').read_text())
stress = json.loads((LAB / 'mock/stress.json').read_text())
out = {'ideal': feed.state_at(session, 23.5), 'newday': feed.state_at(session, 29.0)}
for step in stress['steps']:
    st = feed.state_at(stress, step['at'])
    if st.get('valid'):
        out[step['label']] = st
print(json.dumps(out))
