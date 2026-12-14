Benchmarks behind the talk's charts (run on big4, Intel Xeon Gold 6548N, pinned with `taskset -c 2`, December 2026).

- `phpcliff.php`: 1 MB random payload; clean, one `\n` in front, one `\n` at the end, MIME 76 CRLF, PEM 64.
  - PHP 8.5.12 (`~/mimebench_tools/php85`): 26.08, 0.59, 26.09, 0.61, 0.60 GB/s
  - PHP 8.7-dev + PR #25476 (`~/mimebench_tools/phppr`): 26.20, 17.41, 26.16, 17.51, 17.42 GB/s
- Node.js: `~/mimebench/bench.mjs` on `mime.txt` (best of 10)
  - v19.9.0 Buffer.from 1.31 GB/s; v26.13.1 Buffer.from 13.18 GB/s, Uint8Array.fromBase64 7.46 GB/s
- Language ranking: `~/mimebench/ranking_big4.md` (blog post, 2026-11-20).
- Other charts: tables of the TACO paper (cleanarxiv/papers/2610.17406/generated).
