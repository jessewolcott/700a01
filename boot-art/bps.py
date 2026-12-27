"""Minimal BPS patch writer and reader (same-size files)."""
import zlib

def _num(n):
    out = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n == 0:
            out.append(0x80 | x); return bytes(out)
        out.append(x); n -= 1

def make(src, dst):
    assert len(src) == len(dst)
    out = bytearray(b"BPS1" + _num(len(src)) + _num(len(dst)) + _num(0))
    i, n = 0, len(src)
    while i < n:
        same = src[i] == dst[i]; j = i
        if same:
            while j < n and src[j] == dst[j]: j += 1
            out += _num((j - i - 1) << 2)
        else:                                   # absorb short runs of equal bytes
            gap = 0
            while j < n and gap < 4:
                gap = gap + 1 if src[j] == dst[j] else 0; j += 1
            if gap: j -= gap
            out += _num((j - i - 1) << 2 | 1) + dst[i:j]
        i = j
    out += zlib.crc32(src).to_bytes(4, "little") + zlib.crc32(dst).to_bytes(4, "little")
    return bytes(out + zlib.crc32(out).to_bytes(4, "little"))

def apply(patch, src):
    assert patch[:4] == b"BPS1" and zlib.crc32(patch[:-4]) == int.from_bytes(patch[-4:], "little"), "damaged patch"
    assert zlib.crc32(src) == int.from_bytes(patch[-12:-8], "little"), "wrong input ROM"
    pos = 4
    def num():
        nonlocal pos
        v, s = 0, 1
        while True:
            x = patch[pos]; pos += 1; v += (x & 0x7F) * s
            if x & 0x80: return v
            s <<= 7; v += s
    num(); num(); skip = num(); pos += skip; out = bytearray()
    while pos < len(patch) - 12:
        a = num(); n = (a >> 2) + 1
        if a & 3 == 0: out += src[len(out):len(out) + n]
        elif a & 3 == 1: out += patch[pos:pos + n]; pos += n
        else: raise ValueError("copy actions are not used by this writer")
    assert zlib.crc32(out) == int.from_bytes(patch[-8:-4], "little"), "patch result mismatch"
    return bytes(out)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4: sys.exit("usage: python bps.py <patch.bps> <stock 700a01.bin> <output>")
    p, s = (open(f, "rb").read() for f in sys.argv[1:3])
    open(sys.argv[3], "wb").write(apply(p, s)); print("wrote", sys.argv[3])
