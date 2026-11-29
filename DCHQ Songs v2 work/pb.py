"""A tiny protobuf wire-format reader and writer (no schema needed), for ProPresenter 7 files."""
import struct


def varint(b, i):
    n = s = 0
    while True:
        x = b[i]; i += 1
        n |= (x & 0x7F) << s; s += 7
        if x < 0x80:
            return n, i


def parse(b):
    """bytes -> list of [field, wiretype, value]; value is int (0/1/5) or bytes (2)."""
    out, i = [], 0
    while i < len(b):
        k, i = varint(b, i)
        f, w = k >> 3, k & 7
        if w == 0:
            v, i = varint(b, i)
        elif w == 1:
            v = b[i:i + 8]; i += 8
        elif w == 5:
            v = b[i:i + 4]; i += 4
        elif w == 2:
            n, i = varint(b, i)
            v = b[i:i + n]; i += n
            if len(v) != n:
                raise ValueError("short")
        else:
            raise ValueError(f"wiretype {w}")
        out.append([f, w, v])
    return out


def enc_varint(n):
    o = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n:
            o.append(x | 0x80)
        else:
            o.append(x); return bytes(o)


def build(fields):
    o = bytearray()
    for f, w, v in fields:
        o += enc_varint((f << 3) | w)
        if w == 0:
            o += enc_varint(v)
        elif w in (1, 5):
            o += v
        elif w == 2:
            o += enc_varint(len(v)) + v
    return bytes(o)


def looks_msg(v):
    try:
        p = parse(v)
        return bool(p) and all(0 < f < 2000 for f, _, _ in p) and build(p) == v
    except Exception:
        return False


def dump(b, depth=0, maxd=12, path=""):
    for f, w, v in parse(b):
        pad = "  " * depth
        if w == 2:
            if looks_msg(v) and depth < maxd and not (len(v) > 3 and all(32 <= c < 127 for c in v[:40])):
                print(f"{pad}{path}{f}: {{")
                dump(v, depth + 1, maxd, "")
                print(f"{pad}}}")
            else:
                t = v.decode("utf-8", "replace")
                print(f"{pad}{path}{f}: {t[:160]!r}{'…' if len(t) > 160 else ''} ({len(v)}b)")
        elif w in (1, 5):
            fmt = "<d" if w == 1 else "<f"
            print(f"{pad}{f}: {struct.unpack(fmt, v)[0]}")
        else:
            print(f"{pad}{f}: {v}")


def get(fields, f):
    return [v for ff, _, v in fields if ff == f]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    dump(open(sys.argv[1], "rb").read(), maxd=int(sys.argv[2]) if len(sys.argv) > 2 else 12)
