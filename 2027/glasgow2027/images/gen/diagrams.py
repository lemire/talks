#!/usr/bin/env python3
"""Diagrams for the HiPEAC 2027 base64 talk (run from images/gen).

Animated diagrams are written to ../<name>.svg and also inlined into ../../glasgow2027.md,
replacing the <svg ... data-dg="<name>" ...>...</svg> element already there. Inlining lets the
animation start when the slide is shown (Marp adds .bespoke-marp-active to the active slide);
the PDF shows the final state."""
import re
from svgkit import *

MD = "../../glasgow2027.md"
inline = {}


def done(svg, name):
    svg.save(f"../{name}.svg")
    inline[name] = svg.markup


# ================================================================== "Hi!" -> "SGkh"
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
data = b"Hi!"
bits = "".join(f"{b:08b}" for b in data)
six = [int(bits[i:i + 6], 2) for i in range(0, 24, 6)]
enc = "".join(ALPHA[v] for v in six)
assert enc == "SGkh"

svg = SVG(1520, 640, "bits")
bw, x0, gap = 44, 172, 4
step = bw + gap
bitx = lambda i: x0 + i * step
BYTECOL = [ORANGE, YELLOW, MAGENTA]

y = 40
svg.begin(0.2)
svg.text(20, y + 34, "3 bytes", size=26, weight="bold")
for k, ch in enumerate("Hi!"):
    x1, x2 = bitx(8 * k), bitx(8 * k + 8) - gap
    svg.rect(x1, y, x2 - x1, 56, PALE, rx=10, stroke=BYTECOL[k], sw=3)
    svg.text((x1 + x2) / 2, y + 38, f"'{ch}'  =  {data[k]}", size=26, anchor="middle", weight="bold", fill=ORANGE)
svg.end()

y = 140
svg.begin(1.0)
svg.text(20, y + 32, "24 bits", size=26, weight="bold")
svg.end()
for k in range(3):
    svg.begin(1.0 + 0.3 * k)
    for i in range(8 * k, 8 * k + 8):
        svg.cell(bitx(i), y, bw, 50, bits[i], BYTECOL[i // 8], size=24)
    svg.end()

y = 260
svg.begin(2.4)
svg.text(20, y + 32, "4 × 6 bits", size=26, weight="bold")
svg.end()
for g in range(4):
    svg.begin(2.4 + 0.35 * g, "a")
    for j in range(6):
        i = 6 * g + j
        svg.cell(bitx(i), y, bw, 50, bits[i], BYTECOL[i // 8], size=24)
    x1, x2 = bitx(6 * g), bitx(6 * g + 6) - gap
    svg.path(f"M{x1},{y + 62} v10 h{x2 - x1} v-10", stroke=BLUE, sw=3)
    svg.text((x1 + x2) / 2, y + 104, str(six[g]), size=28, anchor="middle", weight="bold", fill=BLUE)
    if g:
        xs = bitx(6 * g) - gap / 2
        svg.line(xs, y - 8, xs, y + 58, stroke=INK, sw=3, dash="5,4")
    svg.end()

y = 420
svg.begin(4.0)
svg.text(20, y + 40, "4 characters", size=26, weight="bold")
svg.end()
for g in range(4):
    x1, x2 = bitx(6 * g), bitx(6 * g + 6) - gap
    svg.begin(4.0 + 0.3 * g, "pop")
    svg.cell(x1, y, x2 - x1, 64, enc[g], BLUE, size=40)
    svg.end()
svg.begin(5.4)
svg.text(bitx(24) + 20, y + 44, "\"SGkh\"", size=34, weight="bold", mono=True, fill=BLUE)
svg.text(x0, 560, "alphabet:  A–Z = 0–25,  a–z = 26–51,  0–9 = 52–61,  + = 62,  / = 63", size=24, fill=INK, mono=True)
svg.text(x0, 600, "every 3 bytes become 4 printable characters: +33%", size=24, fill=GRAY)
svg.end()
done(svg, "base64_bits")

# ================================================================== scalar vs SIMD
svg = SVG(1400, 600, "simd")
A = [3, 1, 4, 1, 5, 9, 2, 6]
B = [2, 7, 1, 8, 2, 8, 1, 8]
C = [a + b for a, b in zip(A, B)]
cw, cg = 64, 8
sx = 330


def lanes(x, y, vals, col, size=26):
    for i, v in enumerate(vals):
        svg.cell(x + i * (cw + cg), y, cw, 56, str(v), col, size=size)


# scalar: one result per instruction
svg.text(20, 60, "Scalar", size=32, weight="bold")
svg.text(20, 96, "1 instruction → 1 result", size=22, fill=GRAY)
lanes(sx, 30, A, BLUE)
lanes(sx, 100, B, ORANGE)
svg.line(sx, 172, sx + 8 * (cw + cg) - cg, 172, stroke=INK, sw=3)
for i, v in enumerate(C):
    svg.begin(0.6 + 0.55 * i, "pop")
    svg.cell(sx + i * (cw + cg), 186, cw, 56, str(v), GREEN, size=26)
    svg.end()
    svg.begin(0.6 + 0.55 * i)
    if i == 7:
        svg.text(sx + 8 * (cw + cg) + 20, 224, "8 instructions", size=26, fill=ORANGE, weight="bold")
    svg.end()

# SIMD: all at once
y0 = 320
svg.text(20, y0 + 30, "SIMD", size=32, weight="bold")
svg.text(20, y0 + 66, "1 instruction → 8 results", size=22, fill=GRAY)
svg.rect(sx - 10, y0 - 10, 8 * (cw + cg) - cg + 20, 76, "none", rx=10, stroke=BLUE, sw=3)
lanes(sx, y0, A, BLUE)
svg.rect(sx - 10, y0 + 60, 8 * (cw + cg) - cg + 20, 76, "none", rx=10, stroke=ORANGE, sw=3)
lanes(sx, y0 + 70, B, ORANGE)
svg.line(sx, y0 + 142, sx + 8 * (cw + cg) - cg, y0 + 142, stroke=INK, sw=3)
svg.begin(0.6, "pop")
svg.rect(sx - 10, y0 + 146, 8 * (cw + cg) - cg + 20, 76, "none", rx=10, stroke=GREEN, sw=3)
lanes(sx, y0 + 156, C, GREEN)
svg.end()
svg.begin(0.9)
svg.text(sx + 8 * (cw + cg) + 20, y0 + 194, "1 instruction", size=26, fill=GREEN, weight="bold")
svg.end()
svg.begin(5.0)
svg.text(sx, 580, "one 512-bit register = 64 bytes: up to 64 operations at once", size=24, fill=GRAY)
svg.end()
done(svg, "simd_lanes")

# ================================================================== history timeline
svg = SVG(1400, 600, "hist")
X0, X1, Y = 90, 1330, 300
yr0, yr1 = 2017, 2024
X = lambda yr: X0 + (yr - yr0) / (yr1 - yr0) * (X1 - X0)
svg.line(X0 - 30, Y, X1 + 20, Y, stroke=INK, sw=4, arrow=True)
for yr in range(yr0, yr1):
    svg.line(X(yr), Y - 8, X(yr), Y + 8, stroke=INK, sw=3)
    svg.text(X(yr), Y + 36, str(yr), size=22, anchor="middle", fill=GRAY, weight="bold")
PAPER, PHP, JAVA = BLUE, VIOLET, GREEN
events = [
    (2017.3, "Muła & Lemire", "AVX2 decoding", PAPER, -1),
    (2018.1, "PHP", "SSSE3, AVX2", PHP, 1),
    (2018.5, "Java", "AVX-512 encoding", JAVA, -1),
    (2019.5, "PHP", "ARM NEON", PHP, 1),
    (2020.1, "Muła & Lemire", "AVX-512: ~memcpy speed", PAPER, -1),
    (2020.85, "Java", "POWER, ARM decoding", JAVA, 1),
    (2021.5, "Java", "AVX-512 decoding", JAVA, -1),
    (2023.1, "PHP", "AVX-512 VBMI", PHP, 1),
]
lvl = {}
for k, (yr, who, what, col, side) in enumerate(events):
    d = 0.4 + 0.75 * k
    x = X(yr)
    h = 110 if k % 4 < 2 else 190
    ty = Y + side * h
    svg.begin(d, "pop")
    svg.raw(f'<circle cx="{x:.1f}" cy="{Y}" r="11" fill="{col}" stroke="white" stroke-width="3"/>')
    svg.end()
    svg.begin(d + 0.15)
    svg.line(x, Y - 14 if side < 0 else Y + 50, x, ty - side * (8 if side < 0 else 30), stroke=col, sw=3)
    by = ty - 50 if side < 0 else ty - 22
    svg.text(x, by + 22, who, size=24, anchor="middle", weight="bold", fill=col)
    svg.text(x, by + 50, what, size=21, anchor="middle", fill=INK)
    svg.end()
svg.begin(0.4 + 0.75 * len(events) + 0.3)
lx = 90
for lab, col in (("papers", PAPER), ("PHP", PHP), ("Java (OpenJDK)", JAVA)):
    svg.raw(f'<circle cx="{lx}" cy="575" r="9" fill="{col}"/>')
    svg.text(lx + 18, 583, lab, size=21, fill=INK)
    lx += 60 + 13 * len(lab)
svg.end()
done(svg, "history")

# ================================================================== compress, then buffer (simple)
svg = SVG(1400, 600, "comp")
chars = list("SGVsbG8s\nIFdvcmx")
n = len(chars)
j = chars.index("\n")
lane, gap, x0 = 56, 6, 300
step = lane + gap
show = lambda c: "\\n" if c == "\n" else c


def label(y, t, sub=None, d=0):
    svg.text(20, y + 34, t, size=28, weight="bold")
    if sub:
        svg.text(20, y + 64, sub, size=20, fill=GRAY)


y = 30
svg.begin(0.2)
label(y, "64 characters")
for i, c in enumerate(chars):
    svg.cell(x0 + i * step, y, lane, 52, show(c), ORANGE if c == "\n" else BLUE, size=22)
svg.text(x0 + n * step + 4, y + 34, "…", size=28, fill=GRAY)
svg.end()

y = 120
svg.begin(1.2)
label(y, "mask", "1 = not in the alphabet")
for i, c in enumerate(chars):
    b = c == "\n"
    svg.cell(x0 + i * step, y, lane, 48, "1" if b else "0", ORANGE if b else PALE, tcolor="white" if b else GRAY, size=22)
svg.end()

y = 230
svg.begin(2.2)
label(y, "compress", "drop the \\n, close the gap")
svg.end()
kept = [c for c in chars if c != "\n"]
for i, c in enumerate(kept):
    if i < j:
        svg.begin(2.2)
        svg.cell(x0 + i * step, y, lane, 52, c, BLUE, size=22)
    else:
        svg.begin(2.2, "mv", dx=step)
        svg.cell(x0 + i * step, y, lane, 52, c, BLUE, size=22)
    svg.end()
svg.begin(2.2)
svg.cell(x0 + (n - 1) * step, y, lane, 52, "", LIGHT, size=22)
svg.end()

y = 350
bx, bw_, bh = x0, 16 * step - gap, 60
svg.begin(3.8)
label(y, "stack buffer", "a few hundred bytes")
svg.rect(bx, y, bw_, bh, PALE, rx=8, stroke=GRAY, sw=2)
svg.rect(bx, y, 5 * step, bh, AQUA, rx=8)
svg.text(bx + 2.5 * step, y + 39, "earlier blocks", size=22, fill="white", anchor="middle", weight="bold")
svg.end()
svg.begin(3.8, "mv", dx=-200)
svg.rect(bx + 5 * step + 4, y, 8 * step, bh, BLUE, rx=8)
svg.text(bx + 9 * step, y + 39, "+ 63 characters", size=22, fill="white", anchor="middle", weight="bold")
svg.end()
svg.begin(5.4)
xc = bx + 12 * step
svg.line(xc, y - 14, xc, y + bh + 14, stroke=INK, sw=4, dash="6,5")
svg.text(xc, y + bh + 44, "64 characters ready", size=22, anchor="middle", fill=INK, weight="bold")
svg.end()
svg.begin(6.2)
svg.path(f"M{bx + 6 * step},{y + bh} C{bx + 6 * step},{y + bh + 110} {bx + 6 * step + 120},{y + bh + 110} {bx + 6 * step + 200},{y + bh + 110}",
         stroke=GRAY, sw=3, arrow=True)
svg.rect(bx + 6 * step + 210, y + bh + 80, 430, 60, GREEN, rx=10)
svg.text(bx + 6 * step + 425, y + bh + 120, "decode: 64 characters → 48 bytes", size=24, fill="white", anchor="middle", weight="bold")
svg.end()
done(svg, "base64_blocks")

# ================================================================== single-whitespace shuffle
svg = SVG(1400, 560, "ws")
lane, gap, x0 = 58, 4, 330
step = lane + gap


def row(y, title, sub, vals, fills, tcol="white", size=22, d=0.0, kind="a"):
    svg.begin(d, kind)
    svg.text(20, y + 26, title, size=24, weight="bold")
    if sub:
        svg.text(20, y + 54, sub, size=18, fill=BLUE, mono=True)
    for i, (v, f) in enumerate(zip(vals, fills)):
        t = tcol if not isinstance(tcol, list) else tcol[i]
        svg.cell(x0 + i * step, y, lane, 48, v, f, tcolor=t, size=size)
    svg.end()


row(30, "block", "", [show(c) for c in chars], [ORANGE if c == "\n" else BLUE for c in chars], d=0.2)
row(110, "identity ι", "0, 1, 2, …", [str(i) for i in range(n)], [PALE] * n, tcol=INK, d=1.1)
g = [-1 if i >= j else 0 for i in range(n)]
row(190, "g = (ι ≥ j)", f"j = {j}: one compare", [str(v) for v in g], [YELLOW if v else PALE for v in g],
    tcol=["white" if v else GRAY for v in g], d=2.0)
idx = [i - v for i, v in enumerate(g)]
row(270, "ι − g", "one subtract", [str(v) for v in idx], [YELLOW if g[i] else PALE for i in range(n)],
    tcol=["white" if g[i] else INK for i in range(n)], d=2.9)
# shuffle: lanes after j slide in from the right
svg.begin(3.8)
svg.text(20, 376, "shuffle(block, ι − g)", size=24, weight="bold")
svg.text(20, 404, "one permute", size=18, fill=BLUE, mono=True)
for i in range(j):
    svg.cell(x0 + i * step, 350, lane, 48, show(chars[i]), BLUE, size=22)
svg.cell(x0 + (n - 1) * step, 350, lane, 48, "", LIGHT, size=22)
svg.end()
svg.begin(3.8, "mv", dx=step)
for i in range(j, n - 1):
    svg.cell(x0 + i * step, 350, lane, 48, show(chars[i + 1]), BLUE, size=22)
svg.end()
svg.begin(5.3)
svg.text(x0, 470, "one line break per block is the common case (76-column e-mail):", size=22, fill=INK)
svg.text(x0, 504, "compute the shuffle instead of loading it from a table → 30% faster on Apple M4", size=22, fill=INK, weight="bold")
svg.end()
done(svg, "single_ws")

# ================================================================== compression across instruction sets
svg = SVG(1400, 600, "isa")
rows = [
    ("AVX-512 VBMI2", "Intel Ice Lake+, AMD Zen 4+", "vpcompressb", "1 instruction", GREEN),
    ("RISC-V vector", "RVV 1.0", "vcompress.vm", "1 instruction", GREEN),
    ("ARM NEON, x64 SSSE3/AVX2, LoongArch", "", "256-entry shuffle table, 8 bytes at a time: tbl, pshufb, vshuf", "a few instructions", ORANGE),
    ("ARM SVE2", "", "COMPACT: 32/64-bit lanes only (bytes in SVE2.2)", "workaround", GRAY),
]
rh, rg = 104, 18
for k, (isa, sub, how, cost, col) in enumerate(rows):
    y = 20 + k * (rh + rg)
    svg.begin(0.3 + 0.8 * k)
    svg.rect(20, y, 1360, rh, PALE, rx=12, stroke=col, sw=3)
    svg.text(44, y + 42, isa, size=27, weight="bold", fill=INK)
    if sub:
        svg.text(60 + 15 * len(isa), y + 42, sub, size=20, fill=GRAY)
    svg.text(44, y + 82, how, size=23, mono=True, fill=BLUE)
    svg.end()
    svg.begin(0.6 + 0.8 * k, "pop")
    svg.rect(1130, y + 26, 230, 52, col, rx=26)
    svg.text(1245, y + 60, cost, size=22, fill="white", anchor="middle", weight="bold")
    svg.end()
svg.begin(0.3 + 0.8 * len(rows) + 0.3)
svg.text(20, 548, "The mask has one bit per character: 64 characters fit one 64-bit register.", size=26, fill=INK, weight="bold")
svg.end()
done(svg, "compress_isa")

# ================================================================== deployment fan-out (static, <img>)
W, H = 1300, 560
svg = SVG(W, H, "deploy")
rx, ry, rw, rh = 40, 175, 300, 150
svg.rect(rx, ry, rw, rh, BLUE, rx=16)
svg.text(rx + rw / 2, ry + 62, "simdutf", size=36, fill="white", anchor="middle", weight="bold")
svg.text(rx + rw / 2, ry + 100, "base64_to_binary_safe", size=20, fill="white", anchor="middle")
engines = [("V8", "JavaScript engine", BLUE, "Chrome, Edge, Brave, Opera, Electron, Deno"),
           ("JavaScriptCore", "WebKit", VIOLET, "Safari, Bun"),
           ("Node.js 25+", "Buffer.from, fromBase64", GREEN, "10× faster than Node.js 19"),
           ("PHP (PR #25476)", "base64_decode, C port", ORANGE, "28× faster on e-mail")]
eh, egap = 96, 24
total = len(engines) * eh + (len(engines) - 1) * egap
ey0 = (H - 50 - total) / 2
ex, ew = 470, 310
for i, (name, sub, color, prod) in enumerate(engines):
    ey = ey0 + i * (eh + egap)
    svg.path(f"M{rx + rw},{ry + rh / 2} C{rx + rw + 70},{ry + rh / 2} {ex - 70},{ey + eh / 2} {ex - 6},{ey + eh / 2}",
             stroke=GRAY, sw=3, arrow=True, dash="8,6" if i == 3 else None)
    svg.rect(ex, ey, ew, eh, PALE, rx=12, stroke=color, sw=4)
    svg.text(ex + ew / 2, ey + 42, name, size=26, anchor="middle", weight="bold", fill=color)
    svg.text(ex + ew / 2, ey + 72, sub, size=18, anchor="middle", fill=GRAY)
    px = ex + ew + 50
    svg.line(ex + ew, ey + eh / 2, px - 8, ey + eh / 2, stroke=GRAY, sw=3, arrow=True)
    svg.text(px, ey + eh / 2 + 8, prod, size=21, fill=INK)
svg.text(W / 2, H - 14, "ES2026 Uint8Array.fromBase64 everywhere; dashed: pull request under review", size=20, fill=GRAY, anchor="middle")
svg.save("../base64_deploy.svg")

# ================================================================== inline into the deck
md = open(MD).read()
for name, markup in inline.items():
    assert "\n\n" not in markup  # an HTML block in markdown ends at a blank line
    dg = re.search(r'data-dg="([^"]+)"', markup).group(1)
    pat = re.compile(r'<svg[^\n]*data-dg="' + dg + r'".*?</svg>', re.S)
    if pat.search(md):
        md = pat.sub(lambda m: markup, md, count=1)
        print("inlined", name)
    else:
        print("NOT IN DECK", name)
open(MD, "w").write(md)
