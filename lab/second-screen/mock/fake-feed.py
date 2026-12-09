#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3
"""Serve a scripted fake session as JSON lines on a Unix socket, as the real reader will.

Usage: fake-feed.py <session.json> <sock> [--freeze SECONDS] [--once] [--from SECONDS]
  --freeze S  serve the state at S seconds of the script, still (for screenshots).
  --once      play the script once and then hold its last state (default: loop).
  --from S    start the script at S seconds.
The schema is docs/FEED.md. A line goes out only when its content changes (the real reader
repeats nothing either), checked 30 times a second; 't' is the feed's clock in seconds."""
import copy
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

args = sys.argv[1:]
session = json.loads(Path(args[0]).read_text())
sock_path = Path(args[1])
freeze = float(args[args.index('--freeze') + 1]) if '--freeze' in args else None
once = '--once' in args
start_at = float(args[args.index('--from') + 1]) if '--from' in args else 0.0
STEPS = sorted(session['steps'], key=lambda s: s['at'])


def state_at(s):
    """The state at s seconds of the script: the start, every step up to s, and the clock run
    forward at each span's clock_rate (game minutes per second)."""
    st = copy.deepcopy(session['start'])
    clock, rate, since = st['clock'], st.pop('clock_rate', 0), 0.0
    for step in STEPS:
        if step['at'] > s:
            break
        clock['min'] += rate * (step['at'] - since)
        since = step['at']
        new = copy.deepcopy(step['set'])
        rate = new.pop('clock_rate', rate)
        if 'clock' in new:
            clock = new.pop('clock')
        st.update(new)
    clock['min'] += rate * (s - since)
    day_shift, minute = divmod(int(clock['min']), 1440)
    week = ['Mon', 'Tue', 'Wed', 'Thu', 'Sky', 'Sat', 'Sun']  # Skyday replaces Friday (manual); the HUD's short form is unknown
    dow = week[(week.index(clock['dow']) + day_shift) % 7]
    st['clock'] = {'day': clock['day'] + day_shift, 'dow': dow, 'min': minute}
    return st


latest = {'line': b'null\n'}
cond = threading.Condition()


def producer():
    start = time.monotonic()
    last = None
    while True:
        now = time.monotonic() - start + start_at
        s = freeze if freeze is not None else (min(now, session['loop']) if once else now % session['loop'])
        st = state_at(s)
        body = json.dumps(st, separators=(',', ':'), sort_keys=True)
        if body != last:
            last = body
            st['t'] = round(now, 3)
            with cond:
                latest['line'] = (json.dumps(st, separators=(',', ':'), sort_keys=True) + '\n').encode()
                cond.notify_all()
        time.sleep(1 / 30)


def client(conn):
    sent = None
    with conn:
        try:
            while True:
                with cond:
                    while latest['line'] is sent:
                        cond.wait()
                    sent = latest['line']
                conn.sendall(sent)
        except OSError:
            pass


sock_path.unlink(missing_ok=True)
server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
os.chdir(sock_path.parent)
server.bind(sock_path.name)
server.listen(4)
threading.Thread(target=producer, daemon=True).start()
print(f'fake feed on {sock_path}' + (f', frozen at {freeze} s' if freeze is not None else ''), flush=True)
try:
    while True:
        conn, _ = server.accept()
        threading.Thread(target=client, args=(conn,), daemon=True).start()
finally:
    sock_path.unlink(missing_ok=True)
