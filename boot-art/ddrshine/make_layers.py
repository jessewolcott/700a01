"""Render the DDR Shine lettering as two flat layers for the animated boot screen.

usage: python make_layers.py <path to DDRSN2Shine/art/logo/build.py>

Reads the logo geometry from the DDRSN2Shine project and writes ddr.png, shine.png
and layers.json here. Only needed when the logo itself changes.
"""
import importlib.util, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("logo", sys.argv[1])
sys.dont_write_bytecode = True
logo = importlib.util.module_from_spec(spec); spec.loader.exec_module(logo)
L = logo.layout()
SCALE = 0.58            # logo units -> 320x240 pixels
SS = 8                  # supersampling
INK = (0x14, 0x08, 0x2E)
HOT = [(0, (255, 243, 107)), (.45, (255, 154, 31)), (1, (255, 46, 136))]
ICE = [(0, (255, 255, 255)), (.5, (191, 246, 255)), (1, (39, 200, 255))]
K = SCALE * SS

def polys(path):
    return [[tuple(map(float, p.split(","))) for p in part.replace("L", " ").split()]
            for part in re.findall(r"M(.*?)Z", path)]

def ramp(stops, t):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            f = max(0, (t - a) / (b - a)); return tuple(round(x + (y - x) * f) for x, y in zip(ca, cb))
    return stops[-1][1]

def word(path, stops, name):
    ps = polys(path)
    xs, ys = [x for p in ps for x, _ in p], [y for p in ps for _, y in p]
    stroke, ex = L["u"] * .5, L["u"] * .28
    x0, y0 = min(xs) - stroke, min(ys) - stroke
    W = int((max(xs) + stroke + ex - x0) * SCALE) + 2; H = int((max(ys) + stroke + ex - y0) * SCALE) + 2
    at = lambda p, d=0: [((x - x0 + d) * K, (y - y0 + d) * K) for x, y in p]
    outline = Image.new("L", (W * SS, H * SS)); d = ImageDraw.Draw(outline)
    r = stroke / 2 * K
    for off in (0, ex / 2, ex):
        for p in ps:
            q = at(p, off); d.line(q + q[:2], fill=255, width=round(r * 2), joint="curve")
            for x, y in q: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    face = Image.new("1", outline.size)
    for off, target in ((0, "face"), (ex, "drop"), (ex / 2, "drop")):
        m = Image.new("1", outline.size)
        for p in ps:                      # even-odd fill
            one = Image.new("1", outline.size); ImageDraw.Draw(one).polygon(at(p, off), fill=1)
            m = ImageChops.logical_xor(m, one)
        if target == "face": face = m
        outline.paste(255, (0, 0), m)
    grad = Image.new("RGB", outline.size, INK); g = ImageDraw.Draw(grad)
    top, bot = (min(ys) - y0) * K, (max(ys) - y0) * K
    col = Image.new("RGB", outline.size); c = ImageDraw.Draw(col)
    for y in range(outline.size[1]):
        c.line((0, y, outline.size[0], y), fill=ramp(stops, min(1, max(0, (y - top) / (bot - top)))))
    grad.paste(col, (0, 0), face)
    rgb = grad.resize((W, H), Image.BOX)
    alpha = outline.resize((W, H), Image.BOX).point(lambda v: 255 if v >= 128 else 0)
    out = rgb.convert("RGBA"); out.putalpha(alpha); out.save(os.path.join(HERE, name + ".png"))
    return dict(x=x0 * SCALE, y=y0 * SCALE, w=W, h=H)

ddr, shine = word(L["ddr"], HOT, "ddr"), word(L["shine"], ICE, "shine")
sx, sy = L["spark"]
# place the lettering: centred on x, between the chip list (ends y 56) and the status line (y 208)
left = min(ddr["x"], shine["x"]); right = max(ddr["x"] + ddr["w"], shine["x"] + shine["w"])
ox, oy = 164 - (left + right) / 2, 73 - ddr["y"]
info = {k: [round(v["x"] + ox), round(v["y"] + oy), v["w"], v["h"]] for k, v in (("ddr", ddr), ("shine", shine))}
info["star"] = [round(sx * SCALE + ox), round(sy * SCALE + oy), round(L["u"] * 1.9 * SCALE)]
json.dump(info, open(os.path.join(HERE, "layers.json"), "w"), indent=1); print(info)
