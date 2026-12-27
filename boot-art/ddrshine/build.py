"""Build the animated DDR Shine BIOS and a shareable patch.

usage: python build.py <stock 700a01.bin> <output rom> [--gcc PATH] [--patch FILE.bps]
                       [--keep-bars] [--keep-checksum]
"""
import argparse, hashlib, json, math, os, struct, subprocess, sys, tempfile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bps

GCC = "H:/Github/Konami573-Skill/tools/psn00bsdk/gcc/bin/mipsel-none-elf-gcc.exe"
STOCK_SHA1 = "e1284add4aaddd5337bd7f4e27614460d52b5b48"
EXE = lambda a: a - 0x803C0000 + 0x40800
CODE_ROM, ART_ROM, FREE_END = 0x52000, 0x56000, 0x7FFFC
STUB = 0x803CA4F4                      # unused flash programming routines
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
bgr = lambda h: int(h[4:6] + h[2:4] + h[0:2], 16)

def atlas():
    """Both words as one 256-colour texture plus its three palettes."""
    info = json.load(open(os.path.join(HERE, "layers.json")))
    layers = [Image.open(os.path.join(HERE, n + ".png")).convert("RGBA") for n in ("ddr", "shine")]
    H = sum(l.height for l in layers)
    assert max(l.width for l in layers) <= 255 and H + 3 <= 255
    px, y0 = {}, 0
    for l in layers:
        for y in range(l.height):
            for x in range(l.width):
                r, g, b, a = l.getpixel((x, y))
                if a:                                  # ordered dither down to 5 bits
                    d = (BAYER[y & 3][x & 3] + .5) / 16
                    px[x, y0 + y] = tuple(min(31, int(c * 31 / 255 + d)) for c in (r, g, b))
        y0 += l.height
    img = Image.new("RGB", (256, H)); count = {}
    for v in px.values(): count[v] = count.get(v, 0) + 1
    pal = [c for c, _ in sorted(count.items(), key=lambda kv: -kv[1])]
    near = lambda c: min(range(min(255, len(pal))), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, pal[i])))
    idx = {c: (i if i < 255 else near(c)) + 1 for i, c in enumerate(pal)}
    lost = sum(count[c] for c in pal[255:])
    pal = pal[:255]
    tex = bytearray(256 * H)
    for (x, y), c in px.items(): tex[y * 256 + x] = idx[c]
    w15 = lambda c: c[0] | c[1] << 5 | c[2] << 10
    normal, mask, blend = [0] * 256, [0] * 256, [0] * 256
    for i, c in enumerate(pal, 1):
        normal[i] = w15(c) or 0x0400
        if sum(c) > 40: mask[i] = 0xFFFF; blend[i] = w15(c) | 0x8000
    print("texture 256x%d, %d colours, %d pixels approximated" % (H, len(pal), lost))
    data = bytes(tex) + struct.pack("<768H", *normal, *mask, *blend)
    return data, info, H

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stock"); ap.add_argument("out"); ap.add_argument("--gcc", default=GCC)
    ap.add_argument("--patch"); ap.add_argument("--keep-bars", action="store_true")
    ap.add_argument("--keep-checksum", action="store_true")
    o = ap.parse_args()
    stock = open(o.stock, "rb").read(); rom = bytearray(stock)
    if hashlib.sha1(rom).hexdigest() != STOCK_SHA1: sys.exit("Input is not the stock 700A01 BIOS.")
    art, L, H = atlas()

    d = dict(ART_X=320, ART_H=H, ART_CLUT_Y=H, ART_TPAGE=320 // 64 | 1 << 7, ART_WORDS=len(art) // 4,
             ART_ROM="0x%X" % (0x9FC00000 + ART_ROM), DDR_V=0, SHINE_V=L["ddr"][3],
             COL_BG="0x%06X" % bgr("0b0420"), COL_RAY_IN="0x%06X" % bgr("2e1468"),
             COL_RAY_OUT="0x%06X" % bgr("1a0a3f"), COL_INK="0x%06X" % bgr("14082e"),
             SINE_QUARTER=",".join(str(round(4096 * math.sin(i * math.pi / 128))) for i in range(65)))
    for n in ("ddr", "shine"):
        for k, v in zip("XYWH", L[n]): d["%s_%s" % (n.upper(), k)] = v
    d["STAR_X"], d["STAR_Y"], d["STAR_R"] = L["star"]
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "layout.h"), "w").write("".join("#define %s %s\n" % kv for kv in d.items()))
        elf, raw = os.path.join(tmp, "a.elf"), os.path.join(tmp, "a.bin")
        env = dict(os.environ, PATH=os.path.dirname(o.gcc) + os.pathsep + os.environ["PATH"])
        tool = lambda n: o.gcc.replace("gcc.exe", n + ".exe") if o.gcc.endswith(".exe") else o.gcc[:-3] + n
        subprocess.run([o.gcc, "-O2", "-march=r3000", "-mabi=32", "-msoft-float", "-G0", "-mno-abicalls", "-fno-pic",
                        "-ffreestanding", "-fno-builtin", "-nostdlib", "-Wall", "-Wno-misleading-indentation",
                        "-fno-tree-loop-distribute-patterns", "-I", tmp, "-T", os.path.join(HERE, "anim.ld"),
                        os.path.join(HERE, "anim.c"), "-o", elf, "-lgcc"], check=True, env=env)
        subprocess.run([tool("objcopy"), "-O", "binary", "-j", ".text", elf, raw], check=True, env=env)
        sym = {l.split()[2]: int(l.split()[0], 16) & 0xFFFFFFFF for l in
               subprocess.run([tool("nm"), elf], check=True, env=env, capture_output=True, text=True).stdout.splitlines()
               if len(l.split()) == 3}
        code = open(raw, "rb").read()
    code += bytes(-len(code) % 4)
    print("code %d bytes, RAM 803F0000-%08X" % (len(code), sym["_end"]))

    def put(at, data):
        assert set(rom[at:at + len(data)]) == {0xFF} and at + len(data) <= FREE_END, "ROM area not free"
        rom[at:at + len(data)] = data
    assert len(code) <= ART_ROM - CODE_ROM
    put(CODE_ROM, code); put(ART_ROM, art)

    word = lambda a: struct.unpack_from("<I", rom, EXE(a))[0]
    jal = lambda a: 3 << 26 | (a & 0x0FFFFFFF) >> 2
    def patch(at, old, new):
        assert word(at) == old, "unexpected code at %08X" % at
        struct.pack_into("<I", rom, EXE(at), new)

    # stub: copy the program to RAM, flush the instruction cache, run it
    src, end = 0x9FC00000 + CODE_ROM, 0x9FC00000 + CODE_ROM + len(code)
    hi, lo = (lambda a: a >> 16), (lambda a: a & 0xFFFF)
    stub = [0x3C080000 | hi(src), 0x35080000 | lo(src), 0x3C090000 | hi(end), 0x35290000 | lo(end),
            0x3C0A803F, 0x8D0B0000, 0x25080004, 0xAD4B0000, 0x1509FFFC, 0x254A0004,
            0x27BDFFE8, 0xAFBF0014, jal(0x803C29B4), 0, 0x8FBF0014, 0x27BD0018,
            2 << 26 | (sym["hook_init"] & 0x0FFFFFFF) >> 2, 0]
    struct.pack_into("<%dI" % len(stub), rom, EXE(STUB), *stub)

    patch(0x803C0A78, jal(0x803C08D0), jal(STUB))                      # init_display
    patch(0x803C1404, jal(0x803C51C4), 0)                              # begin_frame: PutDrawEnv
    patch(0x803C1424, jal(0x803C5390), 0)                              #              PutDispEnv
    patch(0x803C1430, jal(0x803C5154), jal(sym["hook_text"]))          #              DrawOTag
    for a in (0x803C1B54, 0x803C1BBC): patch(a, jal(0x803C4E0C), jal(sym["hook_test_load"]))
    for a in (0x803C1B70, 0x803C1BD8): patch(a, jal(0x803C4E6C), jal(sym["hook_test_store"]))
    for a in (0x803C1C08, 0x803C1C24): patch(a, jal(0x803C08D0), jal(sym["hook_test_done"]))
    patch(0x803C1E8C, 0x2402000F, 0x24020014)                          # status text: line 15 -> 20
    if not o.keep_bars:                                                # power-on colour bars -> black
        assert struct.unpack_from("<I", rom, 0xA48)[0] == 0x2404007F
        struct.pack_into("<I", rom, 0xA48, 0x24040000)
    body = bytes(rom[0x40800:0x51800]); assert body.count(b"1997 KONAMI") == 2
    rom[0x40800:0x51800] = body.replace(b"1997 KONAMI", b"2027 KONMAI")
    if not o.keep_checksum:
        struct.pack_into("<I", rom, 0x7FFFC, sum(struct.unpack("<131071I", rom[:-4])) & 0xFFFFFFFF)

    open(o.out, "wb").write(rom); print("wrote", o.out, hashlib.sha1(rom).hexdigest())
    if o.patch:
        data = bps.make(stock, bytes(rom)); assert bps.apply(data, stock) == rom
        open(o.patch, "wb").write(data); print("wrote", o.patch, len(data), "bytes, verified")

main()
