#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3
"""Serve a scripted fake session as JSON lines on a Unix socket, as the real reader will.

Usage: fake-feed.py <session.json> <sock> [--freeze SECONDS] [--once] [--from SECONDS] [--stop-at SECONDS]
                    [--scene field|standby]
  --freeze S   serve the state at S seconds of the script, still (for screenshots).
  --once       play the script once and then hold its last state (default: loop).
  --from S     start the script at S seconds.
  --stop-at S  stop serving after S real seconds and close the socket (the feed stops: §11 error).
  --scene X    send every state with this scene (the live twin of a standby still: check A22).
The schema is docs/FEED.md. A line goes out only when its content changes (the real reader
repeats nothing either), checked 30 times a second; 't' is the feed's clock in seconds.
A null 'clock' or 'bag' in a step removes the field (a partial state). Game time goes out in
whole 15-minute steps, as the game keeps it."""
import copy
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

WEEK = ['Mon', 'Tue', 'Wed', 'Thu', 'Skyday', 'Sat', 'Sun']  # the manual's week; Skyday in full (§10)


STEP = 15   # the game clock moves in 15-minute jumps (decomp notes; UI-CRITIQUE.md round 2, §14 item 8)


def jumps(minutes):
    """Game minutes as the game holds them: whole 15-minute steps."""
    return int(minutes // STEP) * STEP


def state_at(session, s):
    """The state at s seconds of the script: the start, every step up to s, and the clock run
    forward at each span's clock_rate (game minutes per second). The clock the feed sends moves
    in whole 15-minute steps; the rate decides how often a step comes. A food's next_min counts
    down with the game clock (in the same steps) from the step that set the bag."""
    st = copy.deepcopy(session['start'])
    clock, rate, since = st.pop('clock', None), st.pop('clock_rate', 0), 0.0
    run = 0.0          # game minutes the clock has run since the bag was last set
    bag_at = None      # the clock (in minutes, not yet in steps) when the bag was last set
    for step in sorted(session['steps'], key=lambda x: x['at']):
        if step['at'] > s:
            break
        if clock is not None:
            clock['min'] += rate * (step['at'] - since)
        run += rate * (step['at'] - since)
        since = step['at']
        new = copy.deepcopy(step['set'])
        rate = new.pop('clock_rate', rate)
        if 'clock' in new:
            clock = new.pop('clock')
        if 'bag' in new:
            run = 0.0
            bag_at = None if clock is None else clock['min']
        st.update(new)
    if clock is not None:
        clock['min'] += rate * (s - since)
    run += rate * (s - since)
    if clock is not None:
        day_shift, minute = divmod(jumps(clock['min']), 1440)
        dow = WEEK[(WEEK.index(clock['dow']) + day_shift) % 7]
        st['clock'] = {'day': clock['day'] + day_shift, 'dow': dow, 'min': minute}
    if st.get('bag') is None:
        st.pop('bag', None)
    else:
        for it in st['bag']:
            if it.get('next_min') is not None:
                # the food's time steps when the clock steps (same phase); without a clock, in its own steps
                gone = jumps(clock['min']) - jumps(bag_at) if clock is not None and bag_at is not None else jumps(run)
                it['next_min'] = max(0, jumps(it['next_min'] - gone))
    return st


def serve(session, sock_path, freeze, once, start_at, stop_at, scene=None):
    latest = {'line': b'null\n'}
    cond = threading.Condition()

    def producer():
        start = time.monotonic()
        last = None
        while True:
            now = time.monotonic() - start + start_at
            s = freeze if freeze is not None else (min(now, session['loop']) if once else now % session['loop'])
            st = state_at(session, s)
            if scene and st.get('valid'):
                st['scene'] = scene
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
    if stop_at is not None:
        threading.Timer(stop_at, lambda: os._exit(0)).start()   # every connection closes with it
    print(f'fake feed on {sock_path}' + (f', frozen at {freeze} s' if freeze is not None else ''), flush=True)
    try:
        while True:
            conn, _ = server.accept()
            threading.Thread(target=client, args=(conn,), daemon=True).start()
    finally:
        sock_path.unlink(missing_ok=True)


def main():
    args = sys.argv[1:]
    opt = lambda k: float(args[args.index(k) + 1]) if k in args else None
    serve(json.loads(Path(args[0]).read_text()), Path(args[1]), opt('--freeze'), '--once' in args,
          opt('--from') or 0.0, opt('--stop-at'), args[args.index('--scene') + 1] if '--scene' in args else None)


if __name__ == '__main__':
    main()
