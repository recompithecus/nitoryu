#!/usr/bin/env -S nix shell --builders '' nixpkgs#python3 nixpkgs#grim nixpkgs#tesseract nixpkgs#imagemagick --command python3
"""drive.py: interactive probe of the live.sh headless run on unzen (this stage's own run only).

  drive.py f [LABEL]                key fields (one JSON line); LABEL also appends it to EV/drive.jsonl
  drive.py hold FRAMES BTN[+BTN]    hold pad buttons for FRAMES guest frames, then release, then fields
  drive.py stick FRAMES LX LY [BTN+BTN]   left stick (0..255, 128 centre) and optional buttons
  drive.py seq "F:BTN F:BTN ..."     several holds in a row ("30:up+square 10:none")
  drive.py wait FRAMES              wait FRAMES guest frames, then fields
  drive.py shot NAME [GEOM]         grim picture EV/NAME.png (stays on unzen) + its OCR words
  drive.py ocr NAME GEOM [SCALE]    OCR words of a crop of EV/NAME.png
  drive.py sketch NAME GEOM [C R]   coarse character sketch of a crop (shapes only)
  drive.py save NAME                recomp savestate (slot 8) copied to saves/NAME.{pst,slot,png}
  drive.py load NAME                load saves/NAME.pst through slot 8
  drive.py card NAME                copy the game's own memory card(s) to saves/NAME.mcd
  drive.py snap NAME                2 MB RAM to EV/ram/NAME.bin
  drive.py diff A B [LO HI]         changed bytes between EV/ram/A.bin and B.bin
  drive.py turbo 0|1                frontend fast-forward (TCP turbo), for passing game time
  drive.py stop                     end the live run (touches live.stop)

Input goes only to this run's pad override (set_input/clear_input). Memory is only read (read_ram).
"""
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import time

T = os.path.expanduser("~/build/musashi-truth")
ENV = {}
for line in open(os.path.join(T, "live.env")):
    k, _, v = line.strip().partition("=")
    ENV[k] = v
PORT = int(ENV["PORT"])
EV = ENV["EV"]
BTN = dict(select=0, l3=1, r3=2, start=3, up=4, right=5, down=6, left=7, l2=8, r2=9, l1=10, r1=11,
           triangle=12, circle=13, cross=14, square=15)


def req(obj, timeout=60.0):
    obj.setdefault("id", 1)
    with socket.create_connection(("127.0.0.1", PORT), timeout=timeout) as s:
        s.sendall((json.dumps(obj) + "\n").encode())
        buf = bytearray()
        while not buf.endswith(b"\n"):
            c = s.recv(1 << 22)
            if not c:
                break
            buf += c
    r = json.loads(buf)
    if not r.get("ok"):
        raise SystemExit(f"drive: {obj['cmd']} failed: {r}")
    return r


def read(addr, n):
    return bytes.fromhex(req({"cmd": "read_ram", "addr": f"0x{addr:08X}", "len": n})["hex"])


def frame():
    return req({"cmd": "frame"})["frame"]


def wait_frames(n):
    target = frame() + n
    last, same = None, 0
    while True:
        f = frame()
        if f >= target:
            return
        same = same + 1 if f == last else 0
        if same > 200:
            raise SystemExit(f"drive: frame stuck at {f}")
        last = f
        time.sleep(0.05)


def mask(spec):
    m = 0xFFFF
    if spec and spec != "none":
        for b in spec.split("+"):
            m &= ~(1 << BTN[b])
    return m & 0xFFFF


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def s16(b, o):
    return struct.unpack_from("<h", b, o)[0]


def fields():
    p = read(0x80078E7C, 0x90)       # player block 0x80078E7C..0x80078F0C
    w = read(0x800B99DE, 0x30)       # mode .. location
    inv = read(0x800BA1E7, 12)
    pos = read(0x80126BF0, 6)
    fl = read(0x800AE64A, 0x30)      # flags 0x800AE64A..0x800AE67A
    o = lambda a: a - 0x80078E7C
    rec = {
        "frame": frame(),
        "mode": w[0], "e4": w[6], "loc": f"{u16(w, 0x800B9A08 - 0x800B99DE):04x}",
        "min": u16(p, o(0x80078E92)), "e90": u16(p, o(0x80078E90)), "hour": p[o(0x80078EB1)],
        "day": u16(p, o(0x80078EAC)), "dow": p[o(0x80078EBA)],
        "hp": [u16(p, o(0x80078EB4)), u16(p, o(0x80078EB2))], "bp": [u16(p, o(0x80078EB8)), u16(p, o(0x80078EB6))],
        "tired": u16(p, o(0x80078EA4)), "ea6": u16(p, o(0x80078EA6)),
        "drans10": struct.unpack_from("<I", p, o(0x80078E8C))[0],
        "ec0": p[o(0x80078EC0)], "ec1": p[o(0x80078EC1)], "e97": p[o(0x80078E97)],
        "story": u16(p, o(0x80078E80)), "clk": struct.unpack_from("<I", p, 0)[0],
        "inv": inv.hex(), "pos": [s16(pos, 0), s16(pos, 2), s16(pos, 4)],
        "scr": fl[0:3].hex(), "minku": fl[6:8].hex(), "tech": fl[14:16].hex(), "bincho": fl[0x27:0x30].hex(),
    }
    return rec


def emit(label=None):
    rec = fields()
    if label:
        rec = {"label": label, **rec}
        with open(os.path.join(EV, "drive.jsonl"), "a") as fh:
            fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec, separators=(",", ":")))


def hold(frames, spec, lx=None, ly=None):
    obj = {"cmd": "set_input", "buttons": mask(spec)}
    if lx is not None:
        obj.update(lx=lx, ly=ly, rx=128, ry=128)
    req(obj)
    try:
        wait_frames(frames)
    finally:
        req({"cmd": "clear_input"})


def grim(path):
    env = dict(os.environ, WAYLAND_DISPLAY=ENV["WAYLAND_DISPLAY"], XDG_RUNTIME_DIR=ENV["XDG_RUNTIME_DIR"])
    subprocess.run(["grim", path], check=True, env=env)


def ocr(path, geom=None, scale=200):
    tmp = "/tmp/truth-drive-ocr.png"
    args = ["magick", path] + (["-crop", geom, "+repage"] if geom else []) + ["-resize", f"{scale}%"] + \
        (["-colorspace", "gray", "-threshold", os.environ.get("THR", "50%")] if os.environ.get("THR") else []) + \
        (["-negate"] if os.environ.get("NEG") else []) + [tmp]
    subprocess.run(args, check=True)
    out = subprocess.run(["tesseract", tmp, "-", "--psm", os.environ.get("PSM", "11")], capture_output=True, text=True).stdout
    os.unlink(tmp)
    return " | ".join(w for w in out.split("\n") if w.strip())


def sketch(path, geom, cols=80, rows=24):
    out = subprocess.run(["magick", path, "-crop", geom, "+repage", "-resize", f"{cols}x{rows}!",
                          "-colorspace", "gray", "-depth", "8", "gray:-"], capture_output=True, check=True).stdout
    ramp = " .:-=+*#%@"
    for y in range(rows):
        print("|" + "".join(ramp[min(9, out[y * cols + x] * 10 // 256)] for x in range(cols)) + "|")


DIRS = [("n", "up"), ("ne", "up+right"), ("e", "right"), ("se", "down+right"),
        ("s", "down"), ("sw", "down+left"), ("w", "left"), ("nw", "up+left")]


def silent_load(name):
    src = os.path.join(T, "saves", name)
    rel = open(src + ".slot").read().strip()
    dst = os.path.join(ENV["RUN"], "game", rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(src + ".pst", dst)
    slot = int(os.path.basename(rel).split("slot")[1].split(".")[0])
    g0 = req({"cmd": "savestate_status"})["generation"]
    req({"cmd": "savestate", "op": "load", "slot": slot})
    for _ in range(200):
        st = req({"cmd": "savestate_status"})
        if st["generation"] > g0 and st.get("pending") == 0:
            break
        time.sleep(0.1)
    wait_frames(20)


DISP_FILE = os.path.join(T, "disp.json")


def goto(tx, tz, steps, extra, quiet=False):
    """Steer toward world (tx, tz): each 20-frame step takes the pad direction whose last seen displacement
    points closest to the target; jump (cross) after two blocked steps. extra: buttons added to every step."""
    import math
    try:
        disp = json.load(open(DISP_FILE))
    except (OSError, ValueError):
        disp = {"n": [-70, 0, 70], "ne": [0, 0, 100], "e": [70, 0, 70], "se": [100, 0, 0],
                "s": [70, 0, -70], "sw": [0, 0, -100], "w": [-70, 0, -70], "nw": [-100, 0, 0]}
    now = fields()
    blocked = 0
    for i in range(steps):
        p = now["pos"]
        vx, vz = tx - p[0], tz - p[2]
        dist = math.hypot(vx, vz)
        if dist < 60:
            print(f"arrived pos={p}")
            break
        best, bs = None, -9
        for name, spec in DIRS:
            d = disp[name]
            m = math.hypot(d[0], d[2]) or 1
            s = (d[0] * vx + d[2] * vz) / (m * dist)
            if s > bs:
                best, bs = (name, spec), s
        name, spec = best
        btn = spec + ("+cross" if blocked >= 2 else "") + ("+" + extra if extra else "")
        hold(20, btn)
        new = fields()
        d = [new["pos"][k] - p[k] for k in range(3)]
        if math.hypot(d[0], d[2]) >= 30 and new["hp"][0] == now["hp"][0] and abs(d[1]) < 20 and "cross" not in btn:
            disp[name] = d
            blocked = 0
        elif math.hypot(d[0], d[2]) < 30:
            blocked += 1
        else:
            blocked = 0
        quiet or print(f"{i:3d} {btn:16s} d={d} pos={new['pos']} loc={new['loc']} mode={new['mode']} hp={new['hp']}")
        now = new
        if new["loc"] != fields()["loc"]:
            break
    json.dump(disp, open(DISP_FILE, "w"))


def advance(axis, sign, rounds, keep):
    """Push along one world axis (0 = x, 2 = z) in direction sign, in 10-step goto chunks; fight back when hit;
    keep the best progress as test save KEEP (only with HP over half) and reload it after a death or a loss."""
    import math
    cur = fields()
    loc0 = cur["loc"]
    best = cur["pos"][axis] * sign
    hp_best = cur["hp"][0]
    for r in range(rounds):
        p = cur["pos"]
        tgt = list(p)
        tgt[axis] += sign * 3000
        before = cur["hp"][0]
        goto(tgt[0], tgt[2], 8, "", quiet=True)
        cur = fields()
        if cur["hp"][0] < before:
            for _ in range(3):
                hold(5, "square"); hold(8, "none")
            cur = fields()
        prog = cur["pos"][axis] * sign
        died = cur["hp"][0] == 0 or prog < best - 1200
        if cur["loc"] != loc0 or cur["mode"] != 11:
            print("LOCATION CHANGE", cur["loc"]); return
        if died or (cur["hp"][0] < 30):
            print(f"round {r}: died/low hp {cur['hp']} at {cur['pos']}; reload {keep} (best {best})")
            silent_load(keep); cur = fields(); continue
        if prog > best + 100 and cur["hp"][0] * 2 > cur["hp"][1]:
            best = prog
            save_quiet(keep)
            print(f"round {r}: progress {prog} hp {cur['hp']} pos {cur['pos']} loc {cur['loc']} mode {cur['mode']}: saved")
        else:
            print(f"round {r}: at {prog} (best {best}) hp {cur['hp']} pos {cur['pos']} mode {cur['mode']}")


def save_quiet(name):
    g0 = req({"cmd": "savestate_status"})["generation"]
    mark = time.time()
    req({"cmd": "savestate", "op": "save", "slot": 8})
    for _ in range(200):
        st = req({"cmd": "savestate_status"})
        if st["generation"] > g0 and st.get("pending") == 0:
            break
        time.sleep(0.1)
    game = os.path.join(ENV["RUN"], "game")
    new = [os.path.join(d, f) for d, _, fs in os.walk(game) for f in fs
           if f.endswith(".pst") and os.path.getmtime(os.path.join(d, f)) >= mark - 1]
    dst = os.path.join(T, "saves", name)
    shutil.copy(new[0], dst + ".pst")
    open(dst + ".slot", "w").write(os.path.relpath(new[0], game) + "\n")
    grim(dst + ".png")


def explore(steps, step_frames):
    """Greedy explorer: walk toward the least-visited neighbouring 400-unit cell (x, z), learning each stick
    direction's world displacement as it goes; jump when blocked. Stops on a location, mode or HP change."""
    import math
    cell = lambda p: (p[0] // 400, p[2] // 400)
    visits = {}
    disp = {}
    start = fields()
    last = start
    blocked = 0
    for i in range(steps):
        p = last["pos"]
        visits[cell(p)] = visits.get(cell(p), 0) + 1
        best, best_score = None, None
        for name, spec in DIRS:
            d = disp.get(name)
            if d is None:
                score = -0.5
            else:
                mag = math.hypot(d[0], d[2])
                if mag < 40:
                    score = 50
                else:
                    q = (p[0] + d[0] * 400 / mag, 0, p[2] + d[2] * 400 / mag)
                    score = visits.get(cell(q), 0)
            if best_score is None or score < best_score:
                best, best_score = (name, spec), score
        name, spec = best
        btn = "+cross" if blocked >= 2 else ""
        hold(step_frames, spec + btn)
        now = fields()
        d = [now["pos"][k] - p[k] for k in range(3)]
        disp[name] = d
        moved = math.hypot(d[0], d[2])
        blocked = blocked + 1 if moved < 40 else 0
        print(f"{i:3d} {name:2s} {btn:6s} d={d} pos={now['pos']} loc={now['loc']} mode={now['mode']} hp={now['hp']}")
        if now["hp"][0] < last["hp"][0]:
            for _ in range(4):
                hold(6, "square"); hold(10, "none")
        if now["loc"] != start["loc"] or now["mode"] != start["mode"] or now["hp"][0] == 0:
            print("STOP: change", {k: (start[k], now[k]) for k in ("loc", "mode", "hp")})
            break
        if blocked >= 6:
            disp = {}
            blocked = 0
        last = now


def main():
    a = sys.argv[1:]
    c = a[0] if a else "f"
    if c == "f":
        emit(a[1] if len(a) > 1 else None)
    elif c == "hold":
        hold(int(a[1]), a[2]); emit()
    elif c == "stick":
        hold(int(a[1]), a[4] if len(a) > 4 else "none", int(a[2]), int(a[3])); emit()
    elif c == "seq":
        for step in " ".join(a[1:]).split():
            f, _, b = step.partition(":")
            hold(int(f), b)
        emit()
    elif c == "wait":
        wait_frames(int(a[1])); emit()
    elif c == "shot":
        p = os.path.join(EV, a[1] + ".png")
        grim(p)
        print(f"{p} frame={frame()} ocr: {ocr(p, a[2] if len(a) > 2 else None, 100)}")
    elif c == "ocr":
        print(ocr(os.path.join(EV, a[1] + ".png"), a[2], int(a[3]) if len(a) > 3 else 300))
    elif c == "sketch":
        sketch(os.path.join(EV, a[1] + ".png"), a[2], int(a[3]) if len(a) > 3 else 80, int(a[4]) if len(a) > 4 else 24)
    elif c == "save":
        g0 = req({"cmd": "savestate_status"})["generation"]
        mark = time.time()
        req({"cmd": "savestate", "op": "save", "slot": 8})
        for _ in range(200):
            st = req({"cmd": "savestate_status"})
            if st["generation"] > g0 and st.get("pending") == 0:
                break
            time.sleep(0.1)
        if not (st.get("last_ok") == 1 and st.get("last_op") == "save"):
            raise SystemExit(f"drive: save failed: {st}")
        game = os.path.join(ENV["RUN"], "game")
        new = [os.path.join(d, f) for d, _, fs in os.walk(game) for f in fs
               if f.endswith(".pst") and os.path.getmtime(os.path.join(d, f)) >= mark - 1]
        if not new:
            raise SystemExit("drive: save receipt ok but no new .pst")
        dst = os.path.join(T, "saves", a[1])
        shutil.copy(new[0], dst + ".pst")
        open(dst + ".slot", "w").write(os.path.relpath(new[0], game) + "\n")
        grim(dst + ".png")
        print(f"saved {dst}.pst ({os.path.getsize(dst + '.pst')} bytes) slot {os.path.relpath(new[0], game)}")
    elif c == "load":
        src = os.path.join(T, "saves", a[1])
        rel = open(src + ".slot").read().strip()
        dst = os.path.join(ENV["RUN"], "game", rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(src + ".pst", dst)
        slot = int(os.path.basename(rel).split("slot")[1].split(".")[0])
        g0 = req({"cmd": "savestate_status"})["generation"]
        req({"cmd": "savestate", "op": "load", "slot": slot})
        for _ in range(200):
            st = req({"cmd": "savestate_status"})
            if st["generation"] > g0 and st.get("pending") == 0:
                break
            time.sleep(0.1)
        print(f"load {a[1]}: {st}")
        wait_frames(30); emit()
    elif c == "card":
        d = os.path.join(ENV["RUN"], "game", "saves")
        for f in sorted(os.listdir(d)):
            if f.endswith(".mcd"):
                shutil.copy(os.path.join(d, f), os.path.join(T, "saves", f"{a[1]}-{f}"))
                print("copied", f, "->", f"{a[1]}-{f}")
    elif c == "snap":
        os.makedirs(os.path.join(EV, "ram"), exist_ok=True)
        open(os.path.join(EV, "ram", a[1] + ".bin"), "wb").write(read(0x80000000, 0x200000))
        emit(a[1])
    elif c == "diff":
        x = open(os.path.join(EV, "ram", a[1] + ".bin"), "rb").read()
        y = open(os.path.join(EV, "ram", a[2] + ".bin"), "rb").read()
        lo = int(a[3], 0) - 0x80000000 if len(a) > 3 else 0
        hi = int(a[4], 0) - 0x80000000 if len(a) > 4 else 0x200000
        n = 0
        for i in range(lo, hi):
            if x[i] != y[i]:
                n += 1
                if n <= 400:
                    print(f"{0x80000000 + i:08X} {x[i]:02X} -> {y[i]:02X}")
        print(f"{n} bytes changed")
    elif c == "probe":
        # probe SAVE FRAMES: from SAVE, hold each of 8 stick directions for FRAMES; print the movement.
        for name, spec in DIRS:
            silent_load(a[1])
            p0 = fields()
            hold(int(a[2]), spec)
            p1 = fields()
            print(name, [p1["pos"][i] - p0["pos"][i] for i in range(3)], p1["loc"], p1["mode"], p1["hp"])
    elif c == "trace":
        # trace "F:BTN ..." EVERY: run holds, printing pos every EVERY frames (input held across reads)
        steps = " ".join(a[1:]).split()
        every = int(steps.pop(0)) if steps[0].isdigit() else 5
        for step in steps:
            f, _, b = step.partition(":")
            req({"cmd": "set_input", "buttons": mask(b)})
            left = int(f)
            while left > 0:
                n = min(every, left)
                wait_frames(n)
                left -= n
                r = fields()
                print(f"{b:12s} pos={r['pos']} hp={r['hp'][0]}")
        req({"cmd": "clear_input"})
    elif c == "press_hold":
        # press_hold BTN: set the pad and leave it held (release with "press_hold none")
        if a[1] == "none":
            req({"cmd": "clear_input"})
        else:
            req({"cmd": "set_input", "buttons": mask(a[1])})
        emit()
    elif c == "flag3":
        # flag3 A B C [LO HI]: bytes equal in A and C but different in B (a state that came and went)
        x, y, z = (open(os.path.join(EV, "ram", n + ".bin"), "rb").read() for n in a[1:4])
        lo = int(a[4], 0) - 0x80000000 if len(a) > 4 else 0
        hi = int(a[5], 0) - 0x80000000 if len(a) > 5 else 0x200000
        hits = [i for i in range(lo, hi) if x[i] == z[i] != y[i]]
        for i in hits[:200]:
            print(f"{0x80000000 + i:08X} {x[i]:02X} -> {y[i]:02X} -> {z[i]:02X}")
        print(f"{len(hits)} bytes")
    elif c == "bytes":
        print(read(int(a[1], 0), int(a[2], 0)).hex())
    elif c == "advance":
        advance(int(a[1]), int(a[2]), int(a[3]), a[4])
    elif c == "goto":
        goto(int(a[1]), int(a[2]), int(a[3]) if len(a) > 3 else 60, a[4] if len(a) > 4 else "")
    elif c == "explore":
        explore(int(a[1]), int(a[2]) if len(a) > 2 else 30)
    elif c == "turbo":
        print(req({"cmd": "turbo", "enabled": int(a[1])}))
    elif c == "stop":
        open(os.path.join(T, "live.stop"), "w").close()
        print("stop requested")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
