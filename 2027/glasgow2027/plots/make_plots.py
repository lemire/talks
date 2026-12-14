#!/usr/bin/env python3
"""Charts for the HiPEAC 2027 base64 talk.

Data sources
- php_*: phpcliff.php on big4 (Intel Xeon Gold 6548N), 1 MB random payload, pinned to one core,
  PHP 8.5.12 release vs PHP 8.7-dev with php-src PR #25476 (December 2026).
- node_versions: mimebench/bench.mjs on big4, mime.txt (1 MB decoded, 76-col CRLF lines), best of 10.
- languages: ranking_big4.md (blog post of 2026-11-20), same machine and input.
- systems, competitors, width: tables of the TACO paper (generated/tab_*.tex).
"""

import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.size": 22, "axes.titlesize": 25, "axes.labelsize": 22,
    "xtick.labelsize": 20, "ytick.labelsize": 20,
    "font.family": "sans-serif", "figure.facecolor": "white", "axes.facecolor": "white",
    "svg.fonttype": "path",
})
BLUE, ORANGE, GRAY, AQUA, VIOLET = "#2a78d6", "#eb6834", "#a3a29e", "#1baf7a", "#4a3aa7"


def tidy(ax, grid="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    (ax.yaxis if grid == "y" else ax.xaxis).grid(True, linestyle="--", linewidth=0.8, alpha=0.5)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{name}.svg", bbox_inches="tight")
    fig.savefig(f"{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- PHP: one newline
cases = ["clean", "one \\n\nat the end", "one \\n\nat the front", "e-mail\n(76-col lines)"]
php85 = [26.08, 26.09, 0.59, 0.61]
phppr = [26.20, 26.16, 17.41, 17.51]


def php_chart(name, with_pr):
    fig, ax = plt.subplots(figsize=(12, 6.6))
    x = np.arange(len(cases))
    series = [("PHP 8.5.12", php85, ORANGE)] + ([("PHP + PR #25476", phppr, BLUE)] if with_pr else [])
    w = 0.38 if with_pr else 0.6
    for i, (lab, vals, col) in enumerate(series):
        off = (i - (len(series) - 1) / 2) * w
        bars = ax.bar(x + off, vals, w, color=col, label=lab)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.2g}" if v < 1 else f"{v:.0f}",
                    ha="center", va="bottom", fontsize=21, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cases)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("GB/s")
    ax.set_ylim(0, 30)
    ax.set_title("PHP base64_decode, 1 MB, Intel Xeon Gold 6548N", pad=14)
    if with_pr:
        ax.legend(frameon=False, loc="upper right", fontsize=20)
    tidy(ax)
    save(fig, name)


php_chart("php_cliff", False)
php_chart("php_fixed", True)

# ---------------------------------------------------------------- Node.js 19 vs 26
fig, ax = plt.subplots(figsize=(12, 5.6))
labels = ["Node.js 19.9\nBuffer.from", "Node.js 26.13\nBuffer.from", "Node.js 26.13\nUint8Array.fromBase64"]
vals = [1.31, 13.18, 7.46]
cols = [ORANGE, BLUE, BLUE]
bars = ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.6)
for b, v in zip(bars, vals[::-1]):
    ax.text(v + 0.2, b.get_y() + b.get_height() / 2, f"{v:.1f} GB/s", va="center", fontsize=21, fontweight="bold")
ax.set_xlim(0, 16)
ax.set_xlabel("GB/s (e-mail attachment, 1 MB, 76-col lines)")
ax.set_title("Same JavaScript, Intel Xeon Gold 6548N", pad=14)
tidy(ax, "x")
save(fig, "node_versions")

# ---------------------------------------------------------------- languages ranking
langs = [
    ("C++ (simdutf)", 18.4, True),
    ("PHP + PR #25476", 17.1, True),
    ("Python (fastpybase64)", 16.4, True),
    ("Bun", 14.2, True),
    ("Node.js 26", 13.3, True),
    ("Deno", 8.4, True),
    (".NET 11", 4.9, False),
    ("Go 1.27", 1.6, False),
    ("Java 27", 1.2, False),
    ("Zig 0.17", 0.85, False),
    ("PHP 8.5.12", 0.61, False),
]
fig, ax = plt.subplots(figsize=(12.5, 7.4))
names = [l[0] for l in langs][::-1]
v = [l[1] for l in langs][::-1]
c = [BLUE if l[2] else GRAY for l in langs][::-1]
c[0] = ORANGE  # PHP 8.5.12
bars = ax.barh(names, v, color=c, height=0.7)
for b, val in zip(bars, v):
    ax.text(val + 0.2, b.get_y() + b.get_height() / 2, f"{val:.2g}" if val < 1 else f"{val:.1f}",
            va="center", fontsize=19, fontweight="bold")
ax.set_xlim(0, 21)
ax.set_xlabel("GB/s, decoding a 1 MB e-mail attachment (76-col lines)")
ax.tick_params(axis="y", length=0, labelsize=19)
tidy(ax, "x")
save(fig, "languages")

# ---------------------------------------------------------------- seven systems
systems = ["Loongson 3A6000\nLASX", "AWS Graviton4\nNEON", "AWS Graviton5\nNEON", "Apple M4 Max\nNEON",
           "Intel Xeon 6548N\nAVX-512", "Intel Xeon 6975P-C\nAVX-512", "AMD EPYC 9R45 (Zen 5)\nAVX-512"]
clean = [6.0, 7.6, 11.0, 18.4, 39.2, 48.9, 94.0]
email = [5.2, 6.2, 8.4, 14.7, 18.4, 17.5, 29.7]
fig, ax = plt.subplots(figsize=(13, 7.2))
y = np.arange(len(systems))
h = 0.38
b1 = ax.barh(y + h / 2, clean, h, color=BLUE, label="clean (3 KB logo)")
b2 = ax.barh(y - h / 2, email, h, color=AQUA, label="e-mail (76-col lines)")
for bars in (b1, b2):
    for b in bars:
        val = b.get_width()
        ax.text(val + 0.8, b.get_y() + b.get_height() / 2, f"{val:.0f}" if val >= 10 else f"{val:.1f}",
                va="center", fontsize=18, fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels(systems, fontsize=17)
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 105)
ax.set_xlabel("GB/s, one core, C++")
ax.legend(frameon=False, loc="lower right", fontsize=19)
tidy(ax, "x")
save(fig, "systems")

# ---------------------------------------------------------------- competitors (e-mail)
rows = ["this work (fused)", "Turbo-Base64\n+ our SIMD strip", "aklomp/base64\n+ our SIMD strip",
        "Turbo-Base64\n+ scalar strip", "base64-simd\n(forgiving, Rust)"]
m4 = [14.8, 7.6, 6.8, 2.1, 2.0]
xeon = [17.8, 12.1, 9.9, 1.4, 1.3]
fig, axes = plt.subplots(1, 2, figsize=(14, 6.6), sharey=True)
for ax, vals, title in ((axes[0], m4, "Apple M4 Max (NEON)"), (axes[1], xeon, "Intel Xeon 6548N (AVX-512)")):
    cols = [BLUE] + [GRAY] * (len(rows) - 1)
    bars = ax.barh(rows[::-1], vals[::-1], color=cols[::-1], height=0.65)
    for b, val in zip(bars, vals[::-1]):
        ax.text(val + 0.3, b.get_y() + b.get_height() / 2, f"{val:.1f}", va="center", fontsize=19, fontweight="bold")
    ax.set_xlim(0, 21)
    ax.set_title(title, fontsize=22, pad=10)
    ax.set_xlabel("GB/s, e-mail dataset")
    ax.tick_params(axis="y", length=0, labelsize=17)
    tidy(ax, "x")
save(fig, "competitors")

# ---------------------------------------------------------------- register width
fig, ax = plt.subplots(figsize=(11, 6.2))
widths = ["128-bit\n(SSSE3)", "256-bit\n(AVX2)", "512-bit\n(AVX-512)"]
procs = [("Intel Xeon 6548N", [10.8, 20.1, 39.2], GRAY), ("Intel Xeon 6975P-C", [12.2, 22.8, 48.9], AQUA),
         ("AMD Zen 5 (EPYC 9R45)", [15.6, 29.6, 94.0], BLUE)]
x = np.arange(3)
w = 0.27
for i, (lab, vals, col) in enumerate(procs):
    bars = ax.bar(x + (i - 1) * w, vals, w, color=col, label=lab)
    for b, val in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, val + 1, f"{val:.0f}", ha="center", va="bottom", fontsize=17, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(widths)
ax.tick_params(axis="x", length=0)
ax.set_ylabel("GB/s (clean input)")
ax.set_ylim(0, 105)
ax.legend(frameon=False, loc="upper left", fontsize=18)
tidy(ax)
save(fig, "width")

# ---------------------------------------------------------------- conventional decoding vs a fast disk
fig, ax = plt.subplots(figsize=(12, 5.8))
rows = [("PCIe 5.0 SSD (WD Black SN8100)\nsequential read", 14.9, AQUA),
        ("Node.js 19\nBuffer.from", 1.31, ORANGE),
        ("PHP 8.5, scalar path\nbase64_decode", 0.61, ORANGE),
        ("OpenSSL 3.3\ndecoder", 0.47, ORANGE)]
names = [r[0] for r in rows][::-1]
vals = [r[1] for r in rows][::-1]
cols = [r[2] for r in rows][::-1]
bars = ax.barh(names, vals, color=cols, height=0.6)
for b, val in zip(bars, vals):
    ax.text(val + 0.2, b.get_y() + b.get_height() / 2, f"{val:.2g} GB/s", va="center", fontsize=21, fontweight="bold")
ax.set_xlim(0, 18)
ax.set_xlabel("GB/s")
ax.tick_params(axis="y", length=0, labelsize=18)
tidy(ax, "x")
save(fig, "slow_vs_disk")

# ---------------------------------------------------------------- browsers (paper, Apple M4 Max, Enron e-mail)
fig, ax = plt.subplots(figsize=(12, 5.4))
rows = [("Safari (WebKit)\nour decoder", 10.2, BLUE), ("Chrome (V8)\nour decoder", 6.6, BLUE),
        ("Firefox (SpiderMonkey)\nindependent", 3.3, GRAY)]
names = [r[0] for r in rows][::-1]
vals = [r[1] for r in rows][::-1]
cols = [r[2] for r in rows][::-1]
bars = ax.barh(names, vals, color=cols, height=0.6)
for b, val in zip(bars, vals):
    ax.text(val + 0.15, b.get_y() + b.get_height() / 2, f"{val:.1f} GB/s", va="center", fontsize=21, fontweight="bold")
ax.set_xlim(0, 12.5)
ax.set_xlabel("GB/s, Uint8Array.fromBase64, e-mail data, Apple M4 Max")
ax.tick_params(axis="y", length=0, labelsize=19)
tidy(ax, "x")
save(fig, "browsers")
