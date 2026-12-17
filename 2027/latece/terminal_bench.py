#!/usr/bin/env python3
"""Terminal-Bench 4.1: best score of each lab over time (step lines).

Scores: Snorkel Terminal-Bench 4.1 board (snorkel.ai/leaderboard/terminal-bench/),
read 2026-12-17; best agent per model; x = model release date (Snorkel column).
4.1 regrades the 4.0 trials with hardened verifiers (tbench.ai, 2026-11-09).
Copilot Fusion (71.2, GitHub Copilot) is left out: its model is not stated.
"""
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

END = "2026-12-17"

# lab: (color, [(release date, model, score), ...])
LABS = {
    "Anthropic": ("#d97757", [
        ("2026-05-28", "Claude Opus 4.8", 23.6),
        ("2026-06-09", "Claude Fable 5", 44.8),
        ("2026-06-30", "Claude Sonnet 5", 12.1),
        ("2026-07-24", "Claude Opus 5", 53.3),
        ("2026-09-01", "Claude Fable 5.1", 57.6),
        ("2026-09-22", "Claude Opus 5.5", 65.8),
        ("2026-09-28", "Claude Sonnet 5.5", 63.9),
        ("2026-10-07", "Claude Haiku 5.5", 40.0),
        ("2026-11-09", "Claude Fable 5.2", 65.8)]),
    "OpenAI": ("#10a37f", [
        ("2026-09-03", "GPT-6 Astra", 60.3),
        ("2026-09-29", "GPT-6.1 Sol", 60.9),
        ("2026-11-17", "GPT-6.2 Astra", 62.1),
        ("2026-12-11", "GPT-6.3 Astra", 68.2)]),
    "Google": ("#4285f4", [
        ("2026-09-30", "Gemini 4 Argon", 55.5),
        ("2026-10-28", "Gemini 4 Carbon", 64.5),
        ("2026-11-18", "Gemini 4 Neon", 61.2)]),
    "Moonshot": ("#1c1c28", [
        ("2026-10-24", "Kimi K3.1 Pro", 59.7)]),
    "DeepSeek": ("#7b3fe4", [
        ("2026-10-17", "DeepSeek V4.1 Flash", 38.5),
        ("2026-12-14", "DeepSeek V4.1 Flash 1214", 57.0)]),
    "Meta": ("#e0a800", [
        ("2026-10-12", "Muse Wonder", 47.0),
        ("2026-12-07", "Muse Ember 1.1", 47.3)]),
    "Alibaba": ("#a0a0aa", [("2026-11-16", "Qwen4 Max", 45.2)]),
    "Zhipu": ("#a0a0aa", [("2026-08-14", "GLM-5.3", 41.2),
                          ("2026-12-02", "GLM 5.4", 44.2)]),
    "xAI": ("#a0a0aa", [("2026-09-21", "Grok 4.7", 38.8)]),
}

# Lead changes, read off the series above.
LEAD = [("2026-06-09", "Anthropic"), ("2026-09-03", "OpenAI passe devant"),
        ("2026-09-22", "Anthropic reprend la tête"), ("2026-12-11", "OpenAI repasse devant")]


def d(s):
    return datetime.strptime(s, "%Y-%m-%d")


plt.rcParams.update({"font.size": 24, "figure.facecolor": "white",
                     "axes.facecolor": "white"})
fig, ax = plt.subplots(figsize=(16.0, 9.0), dpi=150)

ends = []
for lab, (color, models) in LABS.items():
    best, xs, ys, top = -1, [], [], None
    for day, model, score in models:
        ax.plot([d(day)], [score], "o", color=color, markersize=8, alpha=.45,
                zorder=3)
        if score > best:
            best, top = score, model
            xs.append(d(day))
            ys.append(score)
    xs.append(d(END))
    ys.append(best)
    grey = color == "#a0a0aa"
    ax.step(xs, ys, where="post", color=color, linewidth=3 if grey else 5,
            zorder=2 if grey else 4, solid_joinstyle="miter")
    short = top.replace("Claude ", "").replace("DeepSeek V4.1 Flash 1214", "V4.1 Flash")
    ends.append([best, best, lab, short, color, grey])

# Right-hand labels, spread so they do not overlap.
ends.sort(key=lambda e: -e[0])
for i in range(1, len(ends)):
    ends[i][1] = min(ends[i][1], ends[i - 1][1] - 3.4)
for value, y, lab, top, color, grey in ends:
    ax.text(d(END) + timedelta(days=3), y,
            f"{value:.1f}".replace(".", ",") + f"  {lab} ({top})",
            color="#5c5c6b" if grey else "#1c1c28", fontsize=16 if grey else 18,
            fontweight="normal" if grey else "bold", va="center", ha="left",
            clip_on=False)

for day, text in LEAD[1:]:
    x = d(day)
    y = {"2026-09-03": 60.3, "2026-09-22": 65.8, "2026-12-11": 68.2}[day]
    ax.plot([x], [y], marker="*", markersize=26, color="#9a2b2b", zorder=6,
            markeredgecolor="white")
    dx, dy, ha = {"2026-09-03": (-12, -24, "right"), "2026-09-22": (-8, 9, "right"),
                  "2026-12-11": (-8, 9, "right")}[day]
    ax.annotate(text, (x, y), xytext=(x + timedelta(days=dx), y + dy),
                ha=ha, va="center", fontsize=20,
                color="#9a2b2b", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="#9a2b2b", lw=1.5))

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juill.", "août",
        "sept.", "oct.", "nov.", "déc."]
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(plt.FuncFormatter(
    lambda x, _: MOIS[mdates.num2date(x).month - 1]))
ax.set_xlim(d("2026-05-15"), d(END))
ax.set_ylim(0, 82)
ax.set_yticks([0, 20, 40, 60, 80])
ax.set_yticklabels(["0", "20 %", "40 %", "60 %", "80 %"])
ax.tick_params(axis="y", length=0)
ax.grid(axis="y", color="#e4ded3", linewidth=1.5, zorder=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#5c5c6b")

fig.subplots_adjust(left=0.06, right=0.70, top=0.86, bottom=0.15)
fig.text(0.01, 0.97, "Terminal-Bench 4.1 : meilleur score de chaque laboratoire (2026)",
         fontsize=30, color="#1c1c28", ha="left", va="top")
fig.text(0.01, 0.025,
         "Source : snorkel.ai, Terminal-Bench 4.1, 17 déc. 2026. Axe : date de sortie du modèle. "
         "Points pâles : chaque modèle.\nCopilot Fusion (GitHub, 71,2 %) exclu : modèle sous-jacent non précisé.",
         fontsize=14, color="#5c5c6b", ha="left", va="bottom")
fig.savefig("terminal_bench.png", facecolor="white")
