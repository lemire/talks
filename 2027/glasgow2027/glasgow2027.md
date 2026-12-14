---
marp: true
inlineSVG: true
theme: base
math: mathjax
title: Fast Forgiving Base64 Decoding with SIMD Instructions
description: Every e-mail attachment, every TLS certificate and many images on the web travel as base64 text, broken into lines. Prior SIMD decoders assumed clean input, so a single line break sent them back to a byte-at-a-time loop. We present a block-oriented decoder that removes whitespace inside the SIMD loop. It reaches 94 GB/s on AMD Zen 5 and now ships in Chrome, Safari, Node.js, Bun and Deno. HiPEAC 2027, ACM TACO 24(1).
paginate: true
_paginate: false
---

<style>
.center-table { display: flex; justify-content: center; }
section.fig { padding: 24px 36px; }
section.fig h1 { font-size: 1.35em; margin: 0 0 10px 0; }
section.fig img { max-height: 560px; max-width: 100%; display: block; margin: 0 auto; }
section.fig svg.dg { width: 100%; max-height: 560px; display: block; margin: 0 auto; }
section.fig p { margin: 8px 0 0 0; font-size: 0.85em; text-align: center; }
.big { font-size: 2.2em; font-weight: bold; line-height: 1.15; }
</style>

![bg right](images/highperf.png)

<style scoped>
h2 { font-size: 1.7em; line-height: 1.1; }
.affil { font-size: 0.6em; }
</style>

## Fast Forgiving Base64 Decoding with SIMD Instructions

Daniel Lemire, professor
<span class="affil">Université du Québec (TÉLUQ)</span>
Montréal :canada:

<span class="affil">ACM TACO 24 (1), 2027 · HiPEAC 2027</span>

blog: https://lemire.me
GitHub: [https://github.com/lemire/](https://github.com/lemire/)

<!--
Hook: by the end you will know why one invisible character made PHP 44 times slower, and how we fixed it in every browser.
-->

---

# Text is everywhere

* E-mail (SMTP, 1982): 7-bit text, lines of at most 1000 characters
* JSON, XML, HTML, YAML, CSV: text
* Configuration files, logs, URLs: text

**How do you put a photo in an e-mail? A cryptographic key in JSON? An image inside a web page?**

Arbitrary bytes contain control characters, quotes, `<`, `\0`, and invalid UTF-8.

---

# Enter base64

* Pick **64 safe characters**: `A`–`Z`, `a`–`z`, `0`–`9`, `+`, `/`
* 64 = 2⁶: each character carries **6 arbitrary bits**
* 3 bytes (24 bits) → 4 characters: 33% larger, but safe anywhere

You use it every day:

* every e-mail attachment, `data:image/png;base64,iVBORw0K…` in web pages
* login tokens (JWT), TLS certificates and SSH keys (PEM), binary blobs in JSON

---

<!-- _class: fig -->

# 3 bytes → 4 characters

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="bits" viewBox="0 0 1520 640" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="bits-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<g class="a" style="animation-delay:0.20s;">
<text x="20" y="74" font-size="26" fill="#0b0b0b" text-anchor="start" font-weight="bold" >3 bytes</text>
<rect x="172" y="40" width="380" height="56" rx="10" fill="#f3f3f1" stroke="#eb6834" stroke-width="3" />
<text x="362.0" y="78" font-size="26" fill="#eb6834" text-anchor="middle" font-weight="bold" >'H'  =  72</text>
<rect x="556" y="40" width="380" height="56" rx="10" fill="#f3f3f1" stroke="#eda100" stroke-width="3" />
<text x="746.0" y="78" font-size="26" fill="#eb6834" text-anchor="middle" font-weight="bold" >'i'  =  105</text>
<rect x="940" y="40" width="380" height="56" rx="10" fill="#f3f3f1" stroke="#e87ba4" stroke-width="3" />
<text x="1130.0" y="78" font-size="26" fill="#eb6834" text-anchor="middle" font-weight="bold" >'!'  =  33</text>
</g>
<g class="a" style="animation-delay:1.00s;">
<text x="20" y="172" font-size="26" fill="#0b0b0b" text-anchor="start" font-weight="bold" >24 bits</text>
</g>
<g class="a" style="animation-delay:1.00s;">
<rect x="172" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="194.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="220" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="242.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="268" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="290.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="316" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="338.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="364" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="386.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="412" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="434.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="460" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="482.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="508" y="140" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="530.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
</g>
<g class="a" style="animation-delay:1.30s;">
<rect x="556" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="578.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="604" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="626.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="652" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="674.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="700" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="722.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="748" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="770.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="796" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="818.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="844" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="866.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="892" y="140" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="914.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
</g>
<g class="a" style="animation-delay:1.60s;">
<rect x="940" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="962.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="988" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1010.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1036" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1058.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="1084" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1106.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1132" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1154.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1180" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1202.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1228" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1250.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1276" y="140" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1298.0" y="173.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
</g>
<g class="a" style="animation-delay:2.40s;">
<text x="20" y="292" font-size="26" fill="#0b0b0b" text-anchor="start" font-weight="bold" >4 × 6 bits</text>
</g>
<g class="a" style="animation-delay:2.40s;">
<rect x="172" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="194.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="220" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="242.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="268" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="290.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="316" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="338.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="364" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="386.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="412" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="434.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<path d="M172,322 v10 h284 v-10" stroke="#2a78d6" stroke-width="3" fill="none"/>
<text x="314.0" y="364" font-size="28" fill="#2a78d6" text-anchor="middle" font-weight="bold" >18</text>
</g>
<g class="a" style="animation-delay:2.75s;">
<rect x="460" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="482.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="508" y="260" width="44" height="50" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="530.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="556" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="578.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="604" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="626.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="652" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="674.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="700" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="722.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<path d="M460,322 v10 h284 v-10" stroke="#2a78d6" stroke-width="3" fill="none"/>
<text x="602.0" y="364" font-size="28" fill="#2a78d6" text-anchor="middle" font-weight="bold" >6</text>
<line x1="458.0" y1="252" x2="458.0" y2="318" stroke="#0b0b0b" stroke-width="3" stroke-dasharray="5,4"/>
</g>
<g class="a" style="animation-delay:3.10s;">
<rect x="748" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="770.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="796" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="818.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="844" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="866.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="892" y="260" width="44" height="50" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="914.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="940" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="962.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="988" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1010.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<path d="M748,322 v10 h284 v-10" stroke="#2a78d6" stroke-width="3" fill="none"/>
<text x="890.0" y="364" font-size="28" fill="#2a78d6" text-anchor="middle" font-weight="bold" >36</text>
<line x1="746.0" y1="252" x2="746.0" y2="318" stroke="#0b0b0b" stroke-width="3" stroke-dasharray="5,4"/>
</g>
<g class="a" style="animation-delay:3.45s;">
<rect x="1036" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1058.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="1084" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1106.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1132" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1154.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1180" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1202.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1228" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1250.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1276" y="260" width="44" height="50" rx="6" fill="#e87ba4" stroke="white" stroke-width="1.5" />
<text x="1298.0" y="293.64" font-size="24" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<path d="M1036,322 v10 h284 v-10" stroke="#2a78d6" stroke-width="3" fill="none"/>
<text x="1178.0" y="364" font-size="28" fill="#2a78d6" text-anchor="middle" font-weight="bold" >33</text>
<line x1="1034.0" y1="252" x2="1034.0" y2="318" stroke="#0b0b0b" stroke-width="3" stroke-dasharray="5,4"/>
</g>
<g class="a" style="animation-delay:4.00s;">
<text x="20" y="460" font-size="26" fill="#0b0b0b" text-anchor="start" font-weight="bold" >4 characters</text>
</g>
<g class="pop" style="animation-delay:4.00s;">
<rect x="172" y="420" width="284" height="64" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="314.0" y="466.4" font-size="40" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >S</text>
</g>
<g class="pop" style="animation-delay:4.30s;">
<rect x="460" y="420" width="284" height="64" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="602.0" y="466.4" font-size="40" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
</g>
<g class="pop" style="animation-delay:4.60s;">
<rect x="748" y="420" width="284" height="64" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="890.0" y="466.4" font-size="40" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >k</text>
</g>
<g class="pop" style="animation-delay:4.90s;">
<rect x="1036" y="420" width="284" height="64" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1178.0" y="466.4" font-size="40" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >h</text>
</g>
<g class="a" style="animation-delay:5.40s;">
<text x="1344" y="464" font-size="34" fill="#2a78d6" text-anchor="start" font-weight="bold" font-family="Menlo, Consolas, monospace" >"SGkh"</text>
<text x="172" y="560" font-size="24" fill="#0b0b0b" text-anchor="start" font-family="Menlo, Consolas, monospace" >alphabet:  A–Z = 0–25,  a–z = 26–51,  0–9 = 52–61,  + = 62,  / = 63</text>
<text x="172" y="600" font-size="24" fill="#8a8985" text-anchor="start" >every 3 bytes become 4 printable characters: +33%</text>
</g>
</svg>

---

<!-- _class: fig -->

# Decoding is slow, disks are fast

<img src="plots/slow_vs_disk.svg">

Conventional decoders: **about half a gigabyte per second**, one character at a time. A fast SSD reads 30× faster.

---

<!-- _class: fig -->

# Enter SIMD: Single Instruction, Multiple Data

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="simd" viewBox="0 0 1400 600" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="simd-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<text x="20" y="60" font-size="32" fill="#0b0b0b" text-anchor="start" font-weight="bold" >Scalar</text>
<text x="20" y="96" font-size="22" fill="#8a8985" text-anchor="start" >1 instruction → 1 result</text>
<rect x="330" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="362.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
<rect x="402" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="434.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="474" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="506.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >4</text>
<rect x="546" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="578.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="618" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="650.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="690" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="722.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
<rect x="762" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="794.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="834" y="30" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="866.0" y="67.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >6</text>
<rect x="330" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="362.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="402" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="434.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
<rect x="474" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="506.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="546" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="578.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="618" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="650.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="690" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="722.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="762" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="794.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="834" y="100" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="866.0" y="137.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<line x1="330" y1="172" x2="898" y2="172" stroke="#0b0b0b" stroke-width="3"/>
<g class="pop" style="animation-delay:0.60s;">
<rect x="330" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="362.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
</g>
<g class="a" style="animation-delay:0.60s;">
</g>
<g class="pop" style="animation-delay:1.15s;">
<rect x="402" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="434.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
</g>
<g class="a" style="animation-delay:1.15s;">
</g>
<g class="pop" style="animation-delay:1.70s;">
<rect x="474" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="506.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
</g>
<g class="a" style="animation-delay:1.70s;">
</g>
<g class="pop" style="animation-delay:2.25s;">
<rect x="546" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="578.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
</g>
<g class="a" style="animation-delay:2.25s;">
</g>
<g class="pop" style="animation-delay:2.80s;">
<rect x="618" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="650.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
</g>
<g class="a" style="animation-delay:2.80s;">
</g>
<g class="pop" style="animation-delay:3.35s;">
<rect x="690" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="722.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >17</text>
</g>
<g class="a" style="animation-delay:3.35s;">
</g>
<g class="pop" style="animation-delay:3.90s;">
<rect x="762" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="794.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
</g>
<g class="a" style="animation-delay:3.90s;">
</g>
<g class="pop" style="animation-delay:4.45s;">
<rect x="834" y="186" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="866.0" y="223.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >14</text>
</g>
<g class="a" style="animation-delay:4.45s;">
<text x="926" y="224" font-size="26" fill="#eb6834" text-anchor="start" font-weight="bold" >8 instructions</text>
</g>
<text x="20" y="350" font-size="32" fill="#0b0b0b" text-anchor="start" font-weight="bold" >SIMD</text>
<text x="20" y="386" font-size="22" fill="#8a8985" text-anchor="start" >1 instruction → 8 results</text>
<rect x="320" y="310" width="588" height="76" rx="10" fill="none" stroke="#2a78d6" stroke-width="3" />
<rect x="330" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="362.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
<rect x="402" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="434.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="474" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="506.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >4</text>
<rect x="546" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="578.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="618" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="650.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="690" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="722.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
<rect x="762" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="794.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="834" y="320" width="64" height="56" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="866.0" y="357.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >6</text>
<rect x="320" y="380" width="588" height="76" rx="10" fill="none" stroke="#eb6834" stroke-width="3" />
<rect x="330" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="362.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="402" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="434.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
<rect x="474" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="506.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="546" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="578.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="618" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="650.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="690" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="722.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="762" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="794.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="834" y="390" width="64" height="56" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="866.0" y="427.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<line x1="330" y1="462" x2="898" y2="462" stroke="#0b0b0b" stroke-width="3"/>
<g class="pop" style="animation-delay:0.60s;">
<rect x="320" y="466" width="588" height="76" rx="10" fill="none" stroke="#008300" stroke-width="3" />
<rect x="330" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="362.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="402" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="434.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="474" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="506.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="546" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="578.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
<rect x="618" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="650.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
<rect x="690" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="722.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >17</text>
<rect x="762" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="794.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
<rect x="834" y="476" width="64" height="56" rx="6" fill="#008300" stroke="white" stroke-width="1.5" />
<text x="866.0" y="513.36" font-size="26" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >14</text>
</g>
<g class="a" style="animation-delay:0.90s;">
<text x="926" y="514" font-size="26" fill="#008300" text-anchor="start" font-weight="bold" >1 instruction</text>
</g>
<g class="a" style="animation-delay:5.00s;">
<text x="330" y="580" font-size="24" fill="#8a8985" text-anchor="start" >one 512-bit register = 64 bytes: up to 64 operations at once</text>
</g>
</svg>

x64 (SSE, AVX2, AVX-512), ARM (NEON, SVE), RISC-V (RVV), LoongArch: every modern processor.
Base64 is bit shuffling on a fixed schedule: **an ideal SIMD problem**.

---

<!-- _class: fig -->

# SIMD base64: a short history

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="hist" viewBox="0 0 1400 600" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="hist-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<line x1="60" y1="300" x2="1350" y2="300" stroke="#0b0b0b" stroke-width="4" marker-end="url(#hist-arrow)"/>
<line x1="90.0" y1="292" x2="90.0" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="90.0" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2017</text>
<line x1="267.1428571428571" y1="292" x2="267.1428571428571" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="267.1428571428571" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2018</text>
<line x1="444.2857142857143" y1="292" x2="444.2857142857143" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="444.2857142857143" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2019</text>
<line x1="621.4285714285714" y1="292" x2="621.4285714285714" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="621.4285714285714" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2020</text>
<line x1="798.5714285714286" y1="292" x2="798.5714285714286" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="798.5714285714286" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2021</text>
<line x1="975.7142857142858" y1="292" x2="975.7142857142858" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="975.7142857142858" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2022</text>
<line x1="1152.857142857143" y1="292" x2="1152.857142857143" y2="308" stroke="#0b0b0b" stroke-width="3"/>
<text x="1152.857142857143" y="336" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" >2023</text>
<g class="pop" style="animation-delay:0.40s;">
<circle cx="143.1" cy="300" r="11" fill="#2a78d6" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:0.55s;">
<line x1="143.1428571428491" y1="286" x2="143.1428571428491" y2="198" stroke="#2a78d6" stroke-width="3"/>
<text x="143.1428571428491" y="162" font-size="24" fill="#2a78d6" text-anchor="middle" font-weight="bold" >Muła &amp; Lemire</text>
<text x="143.1428571428491" y="190" font-size="21" fill="#0b0b0b" text-anchor="middle" >AVX2 decoding</text>
</g>
<g class="pop" style="animation-delay:1.15s;">
<circle cx="284.9" cy="300" r="11" fill="#4a3aa7" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:1.30s;">
<line x1="284.85714285712675" y1="350" x2="284.85714285712675" y2="380" stroke="#4a3aa7" stroke-width="3"/>
<text x="284.85714285712675" y="410" font-size="24" fill="#4a3aa7" text-anchor="middle" font-weight="bold" >PHP</text>
<text x="284.85714285712675" y="438" font-size="21" fill="#0b0b0b" text-anchor="middle" >SSSE3, AVX2</text>
</g>
<g class="pop" style="animation-delay:1.90s;">
<circle cx="355.7" cy="300" r="11" fill="#008300" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:2.05s;">
<line x1="355.7142857142857" y1="286" x2="355.7142857142857" y2="118" stroke="#008300" stroke-width="3"/>
<text x="355.7142857142857" y="82" font-size="24" fill="#008300" text-anchor="middle" font-weight="bold" >Java</text>
<text x="355.7142857142857" y="110" font-size="21" fill="#0b0b0b" text-anchor="middle" >AVX-512 encoding</text>
</g>
<g class="pop" style="animation-delay:2.65s;">
<circle cx="532.9" cy="300" r="11" fill="#4a3aa7" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:2.80s;">
<line x1="532.8571428571429" y1="350" x2="532.8571428571429" y2="460" stroke="#4a3aa7" stroke-width="3"/>
<text x="532.8571428571429" y="490" font-size="24" fill="#4a3aa7" text-anchor="middle" font-weight="bold" >PHP</text>
<text x="532.8571428571429" y="518" font-size="21" fill="#0b0b0b" text-anchor="middle" >ARM NEON</text>
</g>
<g class="pop" style="animation-delay:3.40s;">
<circle cx="639.1" cy="300" r="11" fill="#2a78d6" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:3.55s;">
<line x1="639.142857142841" y1="286" x2="639.142857142841" y2="198" stroke="#2a78d6" stroke-width="3"/>
<text x="639.142857142841" y="162" font-size="24" fill="#2a78d6" text-anchor="middle" font-weight="bold" >Muła &amp; Lemire</text>
<text x="639.142857142841" y="190" font-size="21" fill="#0b0b0b" text-anchor="middle" >AVX-512: ~memcpy speed</text>
</g>
<g class="pop" style="animation-delay:4.15s;">
<circle cx="772.0" cy="300" r="11" fill="#008300" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:4.30s;">
<line x1="771.999999999984" y1="350" x2="771.999999999984" y2="380" stroke="#008300" stroke-width="3"/>
<text x="771.999999999984" y="410" font-size="24" fill="#008300" text-anchor="middle" font-weight="bold" >Java</text>
<text x="771.999999999984" y="438" font-size="21" fill="#0b0b0b" text-anchor="middle" >POWER, ARM decoding</text>
</g>
<g class="pop" style="animation-delay:4.90s;">
<circle cx="887.1" cy="300" r="11" fill="#008300" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:5.05s;">
<line x1="887.1428571428572" y1="286" x2="887.1428571428572" y2="118" stroke="#008300" stroke-width="3"/>
<text x="887.1428571428572" y="82" font-size="24" fill="#008300" text-anchor="middle" font-weight="bold" >Java</text>
<text x="887.1428571428572" y="110" font-size="21" fill="#0b0b0b" text-anchor="middle" >AVX-512 decoding</text>
</g>
<g class="pop" style="animation-delay:5.65s;">
<circle cx="1170.6" cy="300" r="11" fill="#4a3aa7" stroke="white" stroke-width="3"/>
</g>
<g class="a" style="animation-delay:5.80s;">
<line x1="1170.5714285714125" y1="350" x2="1170.5714285714125" y2="460" stroke="#4a3aa7" stroke-width="3"/>
<text x="1170.5714285714125" y="490" font-size="24" fill="#4a3aa7" text-anchor="middle" font-weight="bold" >PHP</text>
<text x="1170.5714285714125" y="518" font-size="21" fill="#0b0b0b" text-anchor="middle" >AVX-512 VBMI</text>
</g>
<g class="a" style="animation-delay:6.70s;">
<circle cx="90" cy="575" r="9" fill="#2a78d6"/>
<text x="108" y="583" font-size="21" fill="#0b0b0b" text-anchor="start" >papers</text>
<circle cx="228" cy="575" r="9" fill="#4a3aa7"/>
<text x="246" y="583" font-size="21" fill="#0b0b0b" text-anchor="start" >PHP</text>
<circle cx="327" cy="575" r="9" fill="#008300"/>
<text x="345" y="583" font-size="21" fill="#0b0b0b" text-anchor="start" >Java (OpenJDK)</text>
</g>
</svg>

**Gigabytes per second, in production, for years.**

---

# Java4Shell (2026)

```java
byte[] src = ("A".repeat(128) + "=").getBytes(StandardCharsets.US_ASCII);
Base64.getDecoder().decode(src);   // invalid input...
```

* The JDK's AVX-512 decoder (since June 2021) sizes the output to 98 bytes
* The tail length works out to −1; `bzhi` reads only 8 bits, so −1 becomes 255 and the mask keeps every lane
* A 64-byte masked store writes **62 bytes past the end of the array**, *then* the exception is thrown
* CVE-2026-114938

**SIMD code is easy to get right in the middle and hard at the edges.**

---

# But real base64 comes in lines

E-mail (MIME, 1996): at most 76 characters per line.

```text
Content-Type: image/png; name="highperf.png"
Content-Transfer-Encoding: base64

iVBORw0KGgoAAAANSUhEUgAAB0wAAAZcCAYAAACOqnMJAAAMTmlDQ1BJQ0MgUHJvZmlsZQAASImV
VwdYU8kWnltSIQQIhCIl9CYISAkgJYQWQHoRRCUkAUKJMSGo2NFFBdcuIljRVRDFtgKy2FBXXVkU
u2tZLKisrIsFu/ImBNBlX/nefN/c+e8/Z/4558zcMgDQO/lSaR6qCUC+pEAWFxrImpCSyiJ1AzJg
```

PEM certificates: 64 per line. DNS zone files: spaces every 50 characters.

---

# JavaScript made it the rule: *forgiving* base64

* ES2026: `Uint8Array.fromBase64(s)`, following the WHATWG Infra standard
* **Ignore** ASCII whitespace (space, tab, `\n`, `\r`, form feed)
* **Reject** every other character outside the alphabet, and report where
* Same rules for `data:` URLs in every browser

```javascript
Uint8Array.fromBase64("SGVs\nbG8=")   // Uint8Array [72, 101, 108, 108, 111]
Uint8Array.fromBase64("SGVs!bG8=")    // SyntaxError
```

---

<!-- _class: fig -->

# PHP: one invisible character

<img src="plots/php_cliff.svg">

PHP 8.5 `base64_decode`: one `\n` in front of 1.3 MB of base64 makes it **44× slower**.

---

# SIMD loves regular data

* Fast SIMD decoders: 64 characters in, 48 bytes out, no branches, **every time**
* A line break breaks the rhythm:
  * 76-character lines and 64-character blocks: **83%** of blocks contain a `\n`
  * Four characters make three bytes: drop one, and the block no longer splits into groups of four
* Strip the whitespace in a separate pass first? A second pass over memory costs about as much as decoding

**We need to remove the irregular bytes *inside* the SIMD loop.**

---

<!-- _class: fig -->

# Compress, then buffer

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="comp" viewBox="0 0 1400 600" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="comp-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<g class="a" style="animation-delay:0.20s;">
<text x="20" y="64" font-size="28" fill="#0b0b0b" text-anchor="start" font-weight="bold" >64 characters</text>
<rect x="300" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="328.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >S</text>
<rect x="362" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="390.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="424" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="452.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >V</text>
<rect x="486" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="514.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="548" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="576.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >b</text>
<rect x="610" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="638.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="672" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="700.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="734" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="762.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="796" y="30" width="56" height="52" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="824.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >\n</text>
<rect x="858" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="886.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >I</text>
<rect x="920" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="948.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >F</text>
<rect x="982" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1010.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >d</text>
<rect x="1044" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1072.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >v</text>
<rect x="1106" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1134.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >c</text>
<rect x="1168" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1196.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >m</text>
<rect x="1230" y="30" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1258.0" y="63.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >x</text>
<text x="1296" y="64" font-size="28" fill="#8a8985" text-anchor="start" >…</text>
</g>
<g class="a" style="animation-delay:1.20s;">
<text x="20" y="154" font-size="28" fill="#0b0b0b" text-anchor="start" font-weight="bold" >mask</text>
<text x="20" y="184" font-size="20" fill="#8a8985" text-anchor="start" >1 = not in the alphabet</text>
<rect x="300" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="328.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="362" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="390.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="424" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="452.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="486" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="514.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="548" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="576.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="610" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="638.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="672" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="700.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="734" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="762.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="796" y="120" width="56" height="48" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="824.0" y="151.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="858" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="886.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="920" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="948.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="982" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1010.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1044" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1072.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1106" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1134.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1168" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1196.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="1230" y="120" width="56" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1258.0" y="151.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<text x="20" y="264" font-size="28" fill="#0b0b0b" text-anchor="start" font-weight="bold" >compress</text>
<text x="20" y="294" font-size="20" fill="#8a8985" text-anchor="start" >drop the \n, close the gap</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="300" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="328.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >S</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="362" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="390.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="424" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="452.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >V</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="486" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="514.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="548" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="576.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >b</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="610" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="638.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="672" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="700.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="734" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="762.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="796" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="824.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >I</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="858" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="886.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >F</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="920" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="948.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >d</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="982" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1010.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >v</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="1044" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1072.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >c</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="1106" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1134.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >m</text>
</g>
<g class="mv" style="animation-delay:2.20s;--dx:62px;">
<rect x="1168" y="230" width="56" height="52" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1196.0" y="263.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >x</text>
</g>
<g class="a" style="animation-delay:2.20s;">
<rect x="1230" y="230" width="56" height="52" rx="6" fill="#e6e6e3" stroke="white" stroke-width="1.5" />
</g>
<g class="a" style="animation-delay:3.80s;">
<text x="20" y="384" font-size="28" fill="#0b0b0b" text-anchor="start" font-weight="bold" >stack buffer</text>
<text x="20" y="414" font-size="20" fill="#8a8985" text-anchor="start" >a few hundred bytes</text>
<rect x="300" y="350" width="986" height="60" rx="8" fill="#f3f3f1" stroke="#8a8985" stroke-width="2" />
<rect x="300" y="350" width="310" height="60" rx="8" fill="#1baf7a" />
<text x="455.0" y="389" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >earlier blocks</text>
</g>
<g class="mv" style="animation-delay:3.80s;--dx:-200px;">
<rect x="614" y="350" width="496" height="60" rx="8" fill="#2a78d6" />
<text x="858" y="389" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >+ 63 characters</text>
</g>
<g class="a" style="animation-delay:5.40s;">
<line x1="1044" y1="336" x2="1044" y2="424" stroke="#0b0b0b" stroke-width="4" stroke-dasharray="6,5"/>
<text x="1044" y="454" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" >64 characters ready</text>
</g>
<g class="a" style="animation-delay:6.20s;">
<path d="M672,410 C672,520 792,520 872,520" stroke="#8a8985" stroke-width="3" fill="none" marker-end="url(#comp-arrow)"/>
<rect x="882" y="490" width="430" height="60" rx="10" fill="#008300" />
<text x="1097" y="530" font-size="24" fill="white" text-anchor="middle" font-weight="bold" >decode: 64 characters → 48 bytes</text>
</g>
</svg>

Clean block, empty buffer: decode directly. Otherwise compress into the buffer and decode 64 at a time.

---

<!-- _class: fig -->

# Compression across instruction sets

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="isa" viewBox="0 0 1400 600" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="isa-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<g class="a" style="animation-delay:0.30s;">
<rect x="20" y="20" width="1360" height="104" rx="12" fill="#f3f3f1" stroke="#008300" stroke-width="3" />
<text x="44" y="62" font-size="27" fill="#0b0b0b" text-anchor="start" font-weight="bold" >AVX-512 VBMI2</text>
<text x="255" y="62" font-size="20" fill="#8a8985" text-anchor="start" >Intel Ice Lake+, AMD Zen 4+</text>
<text x="44" y="102" font-size="23" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >vpcompressb</text>
</g>
<g class="pop" style="animation-delay:0.60s;">
<rect x="1130" y="46" width="230" height="52" rx="26" fill="#008300" />
<text x="1245" y="80" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >1 instruction</text>
</g>
<g class="a" style="animation-delay:1.10s;">
<rect x="20" y="142" width="1360" height="104" rx="12" fill="#f3f3f1" stroke="#008300" stroke-width="3" />
<text x="44" y="184" font-size="27" fill="#0b0b0b" text-anchor="start" font-weight="bold" >RISC-V vector</text>
<text x="255" y="184" font-size="20" fill="#8a8985" text-anchor="start" >RVV 1.0</text>
<text x="44" y="224" font-size="23" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >vcompress.vm</text>
</g>
<g class="pop" style="animation-delay:1.40s;">
<rect x="1130" y="168" width="230" height="52" rx="26" fill="#008300" />
<text x="1245" y="202" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >1 instruction</text>
</g>
<g class="a" style="animation-delay:1.90s;">
<rect x="20" y="264" width="1360" height="104" rx="12" fill="#f3f3f1" stroke="#eb6834" stroke-width="3" />
<text x="44" y="306" font-size="27" fill="#0b0b0b" text-anchor="start" font-weight="bold" >ARM NEON, x64 SSSE3/AVX2, LoongArch</text>
<text x="44" y="346" font-size="23" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >256-entry shuffle table, 8 bytes at a time: tbl, pshufb, vshuf</text>
</g>
<g class="pop" style="animation-delay:2.20s;">
<rect x="1130" y="290" width="230" height="52" rx="26" fill="#eb6834" />
<text x="1245" y="324" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >a few instructions</text>
</g>
<g class="a" style="animation-delay:2.70s;">
<rect x="20" y="386" width="1360" height="104" rx="12" fill="#f3f3f1" stroke="#8a8985" stroke-width="3" />
<text x="44" y="428" font-size="27" fill="#0b0b0b" text-anchor="start" font-weight="bold" >ARM SVE2</text>
<text x="44" y="468" font-size="23" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >COMPACT: 32/64-bit lanes only (bytes in SVE2.2)</text>
</g>
<g class="pop" style="animation-delay:3.00s;">
<rect x="1130" y="412" width="230" height="52" rx="26" fill="#8a8985" />
<text x="1245" y="446" font-size="22" fill="white" text-anchor="middle" font-weight="bold" >workaround</text>
</g>
<g class="a" style="animation-delay:3.80s;">
<text x="20" y="548" font-size="26" fill="#0b0b0b" text-anchor="start" font-weight="bold" >The mask has one bit per character: 64 characters fit one 64-bit register.</text>
</g>
</svg>

---

<!-- _class: fig -->

# The common case: exactly one line break

<svg xmlns="http://www.w3.org/2000/svg" class="dg" data-dg="ws" viewBox="0 0 1400 560" font-family="Helvetica, Arial, sans-serif">
<style>
.bespoke-marp-active .a { animation: dgIn .55s ease-out both; }
.bespoke-marp-active .pop { animation: dgPop .45s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
.bespoke-marp-active .mv { animation: dgMove 1.5s ease-in-out both; }
.bespoke-marp-active .out { animation: dgOut .5s ease-in both; }
@keyframes dgIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes dgPop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
@keyframes dgMove { 0% { opacity: 0; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 25%, 55% { opacity: 1; transform: translate(var(--dx, 0px), var(--dy, 0px)); } 100% { opacity: 1; transform: none; } }
@keyframes dgOut { from { opacity: 1; } to { opacity: 0; } }
</style>
<defs><marker id="ws-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a8985"/></marker></defs>
<g class="a" style="animation-delay:0.20s;">
<text x="20" y="56" font-size="24" fill="#0b0b0b" text-anchor="start" font-weight="bold" >block</text>
<rect x="330" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="359.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >S</text>
<rect x="392" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="421.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="454" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="483.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >V</text>
<rect x="516" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="545.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="578" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="607.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >b</text>
<rect x="640" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="669.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="702" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="731.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="764" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="793.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="826" y="30" width="58" height="48" rx="6" fill="#eb6834" stroke="white" stroke-width="1.5" />
<text x="855.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >\n</text>
<rect x="888" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="917.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >I</text>
<rect x="950" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="979.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >F</text>
<rect x="1012" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1041.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >d</text>
<rect x="1074" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1103.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >v</text>
<rect x="1136" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1165.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >c</text>
<rect x="1198" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1227.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >m</text>
<rect x="1260" y="30" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1289.0" y="61.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >x</text>
</g>
<g class="a" style="animation-delay:1.10s;">
<text x="20" y="136" font-size="24" fill="#0b0b0b" text-anchor="start" font-weight="bold" >identity ι</text>
<text x="20" y="164" font-size="18" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >0, 1, 2, …</text>
<rect x="330" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="359.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="392" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="421.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="454" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="483.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="516" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="545.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
<rect x="578" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="607.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >4</text>
<rect x="640" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="669.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="702" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="731.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >6</text>
<rect x="764" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="793.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
<rect x="826" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="855.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="888" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="917.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
<rect x="950" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="979.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >10</text>
<rect x="1012" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1041.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >11</text>
<rect x="1074" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1103.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >12</text>
<rect x="1136" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1165.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >13</text>
<rect x="1198" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1227.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >14</text>
<rect x="1260" y="110" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="1289.0" y="141.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >15</text>
</g>
<g class="a" style="animation-delay:2.00s;">
<text x="20" y="216" font-size="24" fill="#0b0b0b" text-anchor="start" font-weight="bold" >g = (ι ≥ j)</text>
<text x="20" y="244" font-size="18" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >j = 8: one compare</text>
<rect x="330" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="359.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="392" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="421.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="454" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="483.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="516" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="545.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="578" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="607.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="640" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="669.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="702" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="731.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="764" y="190" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="793.0" y="221.92" font-size="22" fill="#8a8985" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="826" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="855.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="888" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="917.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="950" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="979.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="1012" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1041.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="1074" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1103.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="1136" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1165.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="1198" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1227.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
<rect x="1260" y="190" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1289.0" y="221.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >-1</text>
</g>
<g class="a" style="animation-delay:2.90s;">
<text x="20" y="296" font-size="24" fill="#0b0b0b" text-anchor="start" font-weight="bold" >ι − g</text>
<text x="20" y="324" font-size="18" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >one subtract</text>
<rect x="330" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="359.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >0</text>
<rect x="392" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="421.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >1</text>
<rect x="454" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="483.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >2</text>
<rect x="516" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="545.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >3</text>
<rect x="578" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="607.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >4</text>
<rect x="640" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="669.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >5</text>
<rect x="702" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="731.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >6</text>
<rect x="764" y="270" width="58" height="48" rx="6" fill="#f3f3f1" stroke="white" stroke-width="1.5" />
<text x="793.0" y="301.92" font-size="22" fill="#0b0b0b" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >7</text>
<rect x="826" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="855.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >9</text>
<rect x="888" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="917.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >10</text>
<rect x="950" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="979.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >11</text>
<rect x="1012" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1041.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >12</text>
<rect x="1074" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1103.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >13</text>
<rect x="1136" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1165.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >14</text>
<rect x="1198" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1227.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >15</text>
<rect x="1260" y="270" width="58" height="48" rx="6" fill="#eda100" stroke="white" stroke-width="1.5" />
<text x="1289.0" y="301.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >16</text>
</g>
<g class="a" style="animation-delay:3.80s;">
<text x="20" y="376" font-size="24" fill="#0b0b0b" text-anchor="start" font-weight="bold" >shuffle(block, ι − g)</text>
<text x="20" y="404" font-size="18" fill="#2a78d6" text-anchor="start" font-family="Menlo, Consolas, monospace" >one permute</text>
<rect x="330" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="359.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >S</text>
<rect x="392" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="421.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="454" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="483.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >V</text>
<rect x="516" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="545.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="578" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="607.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >b</text>
<rect x="640" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="669.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >G</text>
<rect x="702" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="731.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >8</text>
<rect x="764" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="793.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >s</text>
<rect x="1260" y="350" width="58" height="48" rx="6" fill="#e6e6e3" stroke="white" stroke-width="1.5" />
</g>
<g class="mv" style="animation-delay:3.80s;--dx:62px;">
<rect x="826" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="855.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >I</text>
<rect x="888" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="917.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >F</text>
<rect x="950" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="979.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >d</text>
<rect x="1012" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1041.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >v</text>
<rect x="1074" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1103.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >c</text>
<rect x="1136" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1165.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >m</text>
<rect x="1198" y="350" width="58" height="48" rx="6" fill="#2a78d6" stroke="white" stroke-width="1.5" />
<text x="1227.0" y="381.92" font-size="22" fill="white" text-anchor="middle" font-weight="bold" font-family="Menlo, Consolas, monospace" >x</text>
</g>
<g class="a" style="animation-delay:5.30s;">
<text x="330" y="470" font-size="22" fill="#0b0b0b" text-anchor="start" >one line break per block is the common case (76-column e-mail):</text>
<text x="330" y="504" font-size="22" fill="#0b0b0b" text-anchor="start" font-weight="bold" >compute the shuffle instead of loading it from a table → 30% faster on Apple M4</text>
</g>
</svg>

---

<!-- _class: fig -->

# One algorithm, seven processors (C++)

<img src="plots/systems.svg">

Up to **94 GB/s** on AMD Zen 5. On x64 servers, faster than a PCIe 5.0 SSD even with line breaks.

---

<!-- _class: fig -->

# Shipped: every browser engine but one

<img src="images/base64_deploy.svg">

---

<!-- _class: fig -->

# Node.js: same JavaScript code, newer runtime

<img src="plots/node_versions.svg">

Decoding a 1 MB e-mail attachment: **10×** faster, with no change to the application.

---

<!-- _class: fig -->

# In your browser

<img src="plots/browsers.svg">

Try it: [simdutf.github.io/browserbase64](https://simdutf.github.io/browserbase64/)

---

<!-- _class: fig -->

# Back to PHP: a pull request (php-src #25476)

<img src="plots/php_fixed.svg">

Ported to C: SSSE3, AVX2, AVX-512 and NEON share one loop. **28× faster on e-mail.**

---

<!-- _class: fig -->

# Decoding an e-mail attachment, by language

<img src="plots/languages.svg">

Blue: built on this algorithm. Intel Xeon Gold 6548N, one core.

---

## <!--fit--> Questions?

Paper: *Fast Forgiving Base64 Decoding with SIMD Instructions*, ACM TACO 24 (1), 2027 — [arXiv:2610.17406](https://arxiv.org/abs/2610.17406)

Code: [github.com/simdutf/simdutf](https://github.com/simdutf/simdutf) · Data: [github.com/lemire/base64data](https://github.com/lemire/base64data)

Thanks to Wojciech Muła, Yagiz Nizipli, Paul Dreik, and the WebKit and V8 engineers.

Daniel Lemire — [lemire.me](https://lemire.me) · [github.com/lemire](https://github.com/lemire/) :canada:

---

# Backup slides

---

<!-- _class: fig -->

# Wider registers pay off

<img src="plots/width.svg">

Same algorithm, three kernels picked at runtime: Zen 5 gains **6×** going from 128 to 512 bits.

---

<!-- _class: fig -->

# Against the fastest SIMD libraries (e-mail input)

<img src="plots/competitors.svg">

The others reject whitespace, so they need a removal pass: we give them **our own** SIMD one.

---

# Where the time goes (76-column e-mail)

* ARM NEON: whitespace costs **18%** of decoding time (the table-driven compaction)
* AVX-512: compaction costs **6%**, since `vpcompressb` is nearly free
* What remains on AVX-512 is the round trip through the stack buffer: the direct path is lost after the first `\n`
* Intel 6548N: shuffles go to **port 5 only**, which is busy every cycle on clean input

**On wide machines, data movement is the bottleneck, not the compaction.**
