#!/usr/bin/env python3
"""Artificial Analysis Intelligence Index v5.0.2: best score of each lab over time.

Scores: artificialanalysis.ai/leaderboards/models, read 2026-12-17, highest-effort
variant per model; small models (Flash-Lite, Luna, ...) left out. x = release date from each AA model page. AA re-scores models
under v5.0.2 only; most models released before September 2026 have no v5.0.2 score.
"""
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

END = "2026-12-17"

LABS = {
    "Anthropic": ("#d97757", [
        ("2026-09-22", "Claude Opus 5.5", 59),
        ("2026-09-28", "Claude Sonnet 5.5", 55),
        ("2026-10-07", "Claude Haiku 5.5", 37),
        ("2026-11-09", "Claude Fable 5.2", 65)]),
    "OpenAI": ("#10a37f", [
        ("2026-10-26", "GPT-6.1 Terra", 51),
        ("2026-11-17", "GPT-6.2 Sol", 57),
        ("2026-12-11", "GPT-6.3 Astra", 64)]),
    "Google": ("#4285f4", [
        ("2026-09-30", "Gemini 4 Argon", 51),
        ("2026-10-28", "Gemini 4 Carbon", 60),
        ("2026-11-12", "Gemini 4 Hydrogen", 54),
        ("2026-11-18", "Gemini 4 Neon", 62)]),
    "Meta": ("#e0a800", [("2026-10-12", "Muse Wonder", 50)]),
    "Moonshot": ("#1c1c28", [("2026-10-23", "Kimi K3.1 Pro", 47)]),
    "MiniMax": ("#a0a0aa", [("2026-12-03", "MiniMax-M4", 47)]),
    "Alibaba": ("#a0a0aa", [("2026-11-16", "Qwen4 Max", 43)]),
    "Zhipu": ("#a0a0aa", [("2026-12-02", "GLM-5.4", 42)]),
    "DeepSeek": ("#7b3fe4", [("2026-12-14", "DeepSeek V4.1 Flash 1214", 41)]),
    "Mistral": ("#a0a0aa", [("2026-10-29", "Mistral Large 4", 26),
                            ("2026-12-17", "Mistral 5 Flash", 40)]),
    "xAI": ("#a0a0aa", [("2026-09-21", "Grok 4.7", 35)]),
}

# Lead changes, read off the series above.
LEAD = [("2026-09-22", "Anthropic"), ("2026-10-28", "Google passe devant"),
        ("2026-11-09", "Anthropic reprend la tête"), ("2026-12-11", "OpenAI talonne")]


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
    short = top.replace("Claude ", "").replace("DeepSeek V4.1 Flash 1214", "V4.1 Flash").replace("DeepSeek V4 Pro", "V4 Pro")
    ends.append([best, best, lab, short, color, grey])

# Right-hand labels, spread so they do not overlap.
ends.sort(key=lambda e: -e[0])
for i in range(1, len(ends)):
    ends[i][1] = min(ends[i][1], ends[i - 1][1] - 3.4)
for value, y, lab, top, color, grey in ends:
    ax.text(d(END) + timedelta(days=3), y,
            f"{value}  {lab} ({top})",
            color="#5c5c6b" if grey else "#1c1c28", fontsize=16 if grey else 18,
            fontweight="normal" if grey else "bold", va="center", ha="left",
            clip_on=False)

for day, text in LEAD[1:]:
    x = d(day)
    y = {"2026-10-28": 60, "2026-11-09": 65, "2026-12-11": 64}[day]
    ax.plot([x], [y], marker="*", markersize=26, color="#9a2b2b", zorder=6,
            markeredgecolor="white")
    dx, dy, ha = {"2026-10-28": (-16, 9, "center"), "2026-11-09": (-8, 11, "right"),
                  "2026-12-11": (-4, 9.5, "right")}[day]
    ax.annotate(text, (x, y), xytext=(x + timedelta(days=dx), y + dy),
                ha=ha, va="center", fontsize=20,
                color="#9a2b2b", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="#9a2b2b", lw=1.5))

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juill.", "août",
        "sept.", "oct.", "nov.", "déc."]
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(plt.FuncFormatter(
    lambda x, _: MOIS[mdates.num2date(x).month - 1]))
ax.set_xlim(d("2026-09-10"), d(END))
ax.set_ylim(20, 78)
ax.set_yticks([20, 30, 40, 50, 60, 70])
ax.tick_params(axis="y", length=0)
ax.grid(axis="y", color="#e4ded3", linewidth=1.5, zorder=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#5c5c6b")

fig.subplots_adjust(left=0.06, right=0.70, top=0.86, bottom=0.15)
fig.text(0.01, 0.97, "Indice d\u2019intelligence Artificial Analysis : meilleur score par laboratoire",
         fontsize=30, color="#1c1c28", ha="left", va="top")
fig.text(0.01, 0.025,
         "Source : artificialanalysis.ai, indice v5.0.2 (0 à 100), 17 déc. 2026. Axe : date de sortie du modèle. "
         "Points pâles : chaque modèle.\nLes modèles sortis avant septembre n\u2019ont pas de score v5.0.2; petits modèles omis.",
         fontsize=14, color="#5c5c6b", ha="left", va="bottom")
fig.savefig("aa_index.png", facecolor="white")
