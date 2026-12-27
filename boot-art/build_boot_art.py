"""Build a 700A01 BIOS with a full-screen background on the self-test screen.

usage: python build_boot_art.py <stock 700a01.bin> <image> <output.bin> [--text OLD=NEW ...]
                                [--patch FILE.bps] [--no-dither] [--keep-checksum]

The image is scaled/cropped to 320x240 and stored as 15-bit colour in the
empty ROM area at 0x52000. The stock file is never modified.
--text replaces every match in the self-test program; both sides must be the same length.
--patch also writes a small shareable patch that contains no stock ROM data.
"""
import hashlib, struct, sys
from PIL import Image, ImageOps
import bps

STOCK_SHA1 = "e1284add4aaddd5337bd7f4e27614460d52b5b48"
ART_ROM = 0x52000                    # FF-filled in the stock ROM
ART_RAM = 0x9FC00000 + ART_ROM       # cached ROM address
EXE_ROM, EXE_RAM = 0x40800, 0x803C0000
CODE_AT = 0x803CA4F4                 # unused flash erase/program routines
CODE_END = 0x803CAF38
LOAD_IMAGE, MOVE_IMAGE = 0x803C4E0C, 0x803C4ECC
DRAW_SYNC, DRAW_OTAG, KICK_WATCHDOG = 0x803C4B60, 0x803C5154, 0x803CA34C
HOOK_LOAD, HOOK_DRAW = 0x803C0978, 0x803C1430   # jal LoadImage / jal DrawOTag
STRIP = 320 * 16 * 2                 # 16 lines at a time through RAM

BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)

R = {n: i for i, n in enumerate(
    "zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 "
    "s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}

def imm(op, rt, rs, v): return op << 26 | R[rs] << 21 | R[rt] << 16 | v & 0xFFFF
def addiu(rt, rs, v): return imm(9, rt, rs, v)
def slti(rt, rs, v): return imm(10, rt, rs, v)
def ori(rt, rs, v): return imm(13, rt, rs, v)
def lui(rt, v): return imm(15, rt, "zero", v)
def lw(rt, off, rs): return imm(35, rt, rs, off)
def sh(rt, off, rs): return imm(41, rt, rs, off)
def sw(rt, off, rs): return imm(43, rt, rs, off)
def bne(rs, rt, words): return imm(5, rt, rs, words)
def sll(rd, rt, n): return R[rt] << 16 | R[rd] << 11 | n << 6
def subu(rd, rs, rt): return R[rs] << 21 | R[rt] << 16 | R[rd] << 11 | 0x23
def move(rd, rs): return R[rs] << 21 | R[rd] << 11 | 0x21
def jal(a): return 3 << 26 | (a & 0x0FFFFFFF) >> 2
NOP, JR_RA = 0, 0x03E00008

def load_art():
    """Finish the original upload, then copy the art ROM -> RAM -> VRAM (320,0)."""
    c = [addiu("sp", "sp", -40), sw("ra", 36, "sp"), sw("s0", 32, "sp"), sw("s1", 28, "sp"),
         jal(LOAD_IMAGE), NOP,
         jal(DRAW_SYNC), move("a0", "zero"),
         lui("s0", ART_RAM >> 16), ori("s0", "s0", ART_RAM), move("s1", "zero")]
    loop = len(c)
    c += [lui("a1", 0x8001), move("t1", "a1"), addiu("t2", "s0", STRIP)]
    copy = len(c)
    c += [lw("t3", 0, "s0"), addiu("s0", "s0", 4), sw("t3", 0, "t1")]
    c += [bne("s0", "t2", copy - len(c) - 1), addiu("t1", "t1", 4)]
    c += [addiu("t0", "zero", 320), sh("t0", 16, "sp"), sh("s1", 18, "sp"),
          sh("t0", 20, "sp"), addiu("t0", "zero", 16), sh("t0", 22, "sp"),
          jal(LOAD_IMAGE), addiu("a0", "sp", 16),
          jal(DRAW_SYNC), move("a0", "zero"),
          jal(KICK_WATCHDOG), NOP,
          addiu("s1", "s1", 16), slti("t0", "s1", 240)]
    c += [bne("t0", "zero", loop - len(c) - 1), NOP]
    c += [lw("ra", 36, "sp"), lw("s0", 32, "sp"), lw("s1", 28, "sp"), JR_RA, addiu("sp", "sp", 40)]
    return c

def draw_art():
    """Copy the art into the back buffer, then draw the text as usual."""
    return [addiu("sp", "sp", -40), sw("ra", 36, "sp"), sw("a0", 32, "sp"),
            addiu("t0", "zero", 320), sh("t0", 16, "sp"), sh("zero", 18, "sp"),
            sh("t0", 20, "sp"), addiu("t0", "zero", 240), sh("t0", 22, "sp"),
            lui("t0", 0x803D), lw("t0", 0x3470, "t0"), move("a1", "zero"),
            sll("t1", "t0", 8), sll("t2", "t0", 4), subu("a2", "t1", "t2"),
            jal(MOVE_IMAGE), addiu("a0", "sp", 16),
            lw("a0", 32, "sp"), NOP, jal(DRAW_OTAG), NOP,
            lw("ra", 36, "sp"), NOP, JR_RA, addiu("sp", "sp", 40)]

def main():
    args, texts, patch, rest = [], [], None, iter(sys.argv[1:])
    for a in rest:
        if a == "--text":
            texts.append(next(rest).encode("ascii").split(b"=", 1))
        elif a == "--patch":
            patch = next(rest)
        elif not a.startswith("--"):
            args.append(a)
    stock = open(args[0], "rb").read()
    rom = bytearray(stock)
    if hashlib.sha1(rom).hexdigest() != STOCK_SHA1:
        sys.exit("Input is not the stock 700A01 BIOS.")
    exe = lambda a: a - EXE_RAM + EXE_ROM

    img = ImageOps.fit(Image.open(args[1]).convert("RGB"), (320, 240))
    dither = "--no-dither" not in sys.argv
    def level(v, n):                 # 8 -> 5 bits, ordered dither
        if not dither:
            return v >> 3
        return min(31, int(v * 31 / 255 + (BAYER[(n // 320 & 3) * 4 + (n & 3)] + .5) / 16))
    art = b"".join(struct.pack("<H", level(r, n) | level(g, n) << 5 | level(b, n) << 10)
                   for n, (r, g, b) in enumerate(zip(*[iter(img.tobytes())] * 3)))
    assert set(rom[ART_ROM:ART_ROM + len(art)]) == {0xFF}
    rom[ART_ROM:ART_ROM + len(art)] = art

    a, b = load_art(), draw_art()
    at_a, at_b = CODE_AT, CODE_AT + len(a) * 4
    assert at_b + len(b) * 4 <= CODE_END
    struct.pack_into("<%dI" % len(a + b), rom, exe(CODE_AT), *(a + b))
    for hook, old, new in ((HOOK_LOAD, LOAD_IMAGE, at_a), (HOOK_DRAW, DRAW_OTAG, at_b)):
        assert struct.unpack_from("<I", rom, exe(hook))[0] == jal(old)
        struct.pack_into("<I", rom, exe(hook), jal(new))

    for old, new in texts:
        if len(old) != len(new):
            sys.exit("--text needs both sides the same length: %r %r" % (old, new))
        body = bytes(rom[EXE_ROM:0x51800])
        if old not in body:
            sys.exit("Text not found: %r" % old)
        print("replaced %r x%d" % (old, body.count(old)))
        rom[EXE_ROM:0x51800] = body.replace(old, new)

    if "--keep-checksum" not in sys.argv:
        struct.pack_into("<I", rom, 0x7FFFC, sum(struct.unpack("<131071I", rom[:-4])) & 0xFFFFFFFF)
    open(args[2], "wb").write(rom)
    print("wrote", args[2], hashlib.sha1(rom).hexdigest())
    if patch:
        data = bps.make(stock, bytes(rom))
        assert bps.apply(data, stock) == rom
        open(patch, "wb").write(data)
        print("wrote", patch, len(data), "bytes, verified")

main()
