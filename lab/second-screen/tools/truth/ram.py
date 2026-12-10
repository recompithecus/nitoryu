#!/usr/bin/env python3
"""ram.py: read-only PS1 RAM probes over the psxrecomp debug TCP server (PSX_DEBUG_TOOLS builds).

  ram.py PORT fields [LABEL]        one JSON line: every lead field decoded, plus the frame
  ram.py PORT snap PATH             the whole 2 MB of main RAM (read_ram 0x80000000, 0x200000) to PATH
  ram.py PORT bytes ADDR LEN        hex of LEN bytes at ADDR
  ram.py diff A.bin B.bin [LO HI]   offline: changed bytes between two snapshots (addresses as 0x80xxxxxx)

Only read_ram and frame are sent. The server is never asked to write.
"""
import json
import socket
import struct
import sys

BASE = 0x80000000
SIZE = 0x200000


def req(port, obj, timeout=30.0):
    obj.setdefault("id", 1)
    with socket.create_connection(("127.0.0.1", port), timeout=timeout) as s:
        s.sendall((json.dumps(obj) + "\n").encode())
        buf = bytearray()
        while not buf.endswith(b"\n"):
            chunk = s.recv(1 << 22)
            if not chunk:
                break
            buf += chunk
    reply = json.loads(buf)
    if not reply.get("ok"):
        raise SystemExit(f"ram.py: {obj['cmd']} failed: {reply}")
    return reply


def read(port, addr, length):
    reply = req(port, {"cmd": "read_ram", "addr": f"0x{addr:08X}", "len": length})
    for key in ("hex", "data", "bytes"):
        if key in reply:
            return bytes.fromhex(reply[key])
    raise SystemExit(f"ram.py: read_ram reply has no data field: {sorted(reply)}")


# (name, address, kind): u8/u16/u32 little endian, or bN for N raw bytes. Leads only; ADDRESSES.md says
# which ones this build confirmed.
FIELDS = [
    ("gameClock_u32", 0x80078E7C, "u32"),
    ("story_u16", 0x80078E80, "u16"),
    ("drans_div10_u32", 0x80078E8C, "u32"),
    ("e90_u16", 0x80078E90, "u16"),
    ("e92_u16", 0x80078E92, "u16"),
    ("status_e97_u8", 0x80078E97, "u8"),
    ("tired_u16", 0x80078EA4, "u16"),
    ("tired_ea6_u16", 0x80078EA6, "u16"),
    ("day_u16", 0x80078EAC, "u16"),
    ("hour_u8", 0x80078EB1, "u8"),
    ("hp_max", 0x80078EB2, "u16"),
    ("hp_cur", 0x80078EB4, "u16"),
    ("bp_max", 0x80078EB6, "u16"),
    ("bp_cur", 0x80078EB8, "u16"),
    ("dow_u8", 0x80078EBA, "u8"),
    ("ec0_u8", 0x80078EC0, "u8"),
    ("ec1_u8", 0x80078EC1, "u8"),
    ("scrolls_armor", 0x800AE64A, "b3"),
    ("minku", 0x800AE650, "b2"),
    ("chests", 0x800AE651, "b5"),
    ("techs", 0x800AE658, "b2"),
    ("bincho", 0x800AE671, "b9"),
    ("gameMode_u8", 0x800B99DE, "u8"),
    ("b99e4_u8", 0x800B99E4, "u8"),
    ("location_u16", 0x800B9A08, "u16"),
    ("inventory", 0x800BA1E7, "b12"),
    ("toys", 0x800BA21B, "b43"),
    ("zone_75400", 0x80075400, "u8"),
    ("assim_state_126b9c", 0x80126B9C, "u8"),
    ("char_state_126b58", 0x80126B58, "u8"),
    ("assim_val_126cdc", 0x80126CDC, "u8"),
]


def decode(blob, lo):
    out = {}
    for name, addr, kind in FIELDS:
        o = addr - lo
        if kind == "u8":
            out[name] = blob[o]
        elif kind == "u16":
            out[name] = struct.unpack_from("<H", blob, o)[0]
        elif kind == "u32":
            out[name] = struct.unpack_from("<I", blob, o)[0]
        else:
            n = int(kind[1:])
            out[name] = blob[o:o + n].hex()
    return out


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "diff":
        x = open(a[1], "rb").read()
        y = open(a[2], "rb").read()
        lo = int(a[3], 0) - BASE if len(a) > 3 else 0
        hi = int(a[4], 0) - BASE if len(a) > 4 else SIZE
        for i in range(lo, hi):
            if x[i] != y[i]:
                print(f"{BASE + i:08X} {x[i]:02X} -> {y[i]:02X}")
        return
    if a and a[0] == "segments":
        # segments FILE [KEYS]: runs of equal values in a watch file, with their frame ranges
        keys = a[2].split(",") if len(a) > 2 else ["mode", "e4", "a13", "a15", "a17", "loc"]
        prev, start, last = None, None, None
        for line in open(a[1]):
            r = json.loads(line)
            v = tuple(r[k] for k in keys)
            if v != prev:
                if prev is not None:
                    print(f"{start:6d}-{last:6d} " + " ".join(f"{k}={x}" for k, x in zip(keys, prev)))
                prev, start = v, r["frame"]
            last = r["frame"]
        print(f"{start:6d}-{last:6d} " + " ".join(f"{k}={x}" for k, x in zip(keys, prev)))
        return
    port, cmd = int(a[0]), a[1]
    if cmd == "fields":
        frame = req(port, {"cmd": "frame"}).get("frame")
        blob = read(port, BASE, SIZE)
        rec = {"label": a[2] if len(a) > 2 else "", "frame": frame}
        rec.update(decode(blob, BASE))
        print(json.dumps(rec))
    elif cmd == "snap":
        frame = req(port, {"cmd": "frame"}).get("frame")
        blob = read(port, BASE, SIZE)
        assert len(blob) == SIZE, len(blob)
        open(a[2], "wb").write(blob)
        print(json.dumps({"snap": a[2], "frame": frame, "fields": decode(blob, BASE)}))
    elif cmd == "watch":
        # watch OUT: every ~100 ms append one line of the scene candidates until killed
        import time
        with open(a[2], "a") as fh:
            while True:
                try:
                    f = req(port, {"cmd": "frame"}).get("frame")
                    m = read(port, 0x800B99DE, 0x40)
                    p = read(port, 0x80078E8C, 0x40)
                except (OSError, SystemExit, ValueError):
                    time.sleep(0.2)
                    continue
                rec = {"frame": f, "mode": m[0], "e4": m[6], "loc": m[0x2A] | m[0x2B] << 8,
                       "a13": m[0x35], "a15": m[0x37], "a17": m[0x39],
                       "hp": struct.unpack_from("<H", p, 0x28)[0], "min": struct.unpack_from("<H", p, 6)[0]}
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                time.sleep(0.1)
    elif cmd == "bytes":
        print(read(port, int(a[2], 0), int(a[3], 0)).hex())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
