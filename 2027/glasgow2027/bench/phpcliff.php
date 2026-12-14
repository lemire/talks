<?php
// 1 MB of random bytes, base64: clean, one newline at the front, MIME 76 CRLF
mt_srand(42);
$raw = ""; for ($i = 0; $i < 1000000; $i += 4) $raw .= pack("V", mt_rand());
$e = base64_encode($raw);
$cases = [
  "clean" => $e,
  "one newline (front)" => "\n" . $e,
  "one newline (end)" => $e . "\n",
  "MIME 76 CRLF" => chunk_split($e, 76, "\r\n"),
  "PEM 64 LF" => chunk_split($e, 64, "\n"),
];
foreach ($cases as $name => $s) {
  if (base64_decode($s, true) !== $raw) { echo "MISMATCH $name\n"; }
  $n = max(20, intdiv(2000000000, strlen($s)));
  $best = INF;
  for ($r = 0; $r < 5; $r++) { $t = hrtime(true); for ($i = 0; $i < $n; $i++) base64_decode($s); $best = min($best, hrtime(true) - $t); }
  printf("%s,%.2f\n", $name, strlen($s) * $n / $best);
}
