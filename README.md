# fastest-run-length-encoder-python

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/taufanriztiananwari/fastest-run-length-encoder-python/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/taufanriztiananwari/fastest-run-length-encoder-python/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the make.fun bounty
[Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
($2 pot, one paid place, deadline Dec 24 2026 02:00 UTC).

`main.py` (Python 3.13, standard library only) reads `/input/<id>.in`
(or `$MAKEFUN_INPUT_DIR`): one line of 1 to 900,000 lowercase letters
a-z ending in a line feed. It writes `/output/<id>.out` (or
`$MAKEFUN_OUTPUT_DIR`) with the run-length encoding as one line:
every maximal run becomes its letter followed by its length in
decimal, so `aaabbc` becomes `a3b2c1` and a run of length one is
still written with a count of 1.

## Method

The method was chosen by benchmarking against `itertools.groupby`
(the reference approach), regex `finditer`/`sub`, a plain loop, and
translate/replace collapsing on lines shaped like the large tests
(many short runs, very long runs, two letters, all 26). Three paths,
picked by cheap C-level probes of the line itself:

1. **Large lines (≥ 800,000 letters)** are scanned in 512-byte
   blocks. A block holding one repeated letter is absorbed with a
   single C-level comparison instead of 512 loop iterations, so the
   long runs these lines contain are skipped almost for free; mixed
   blocks fall through to the byte loop.
2. **Lines with no repeated neighbour** (every run has length 1)
   are detected without a Python loop: a sample check first, then
   the line read as one big integer XORed with itself shifted by
   one byte, whose zero bytes mark exactly where runs continue.
   Counting run starts in C confirms the shape, and the answer is
   the letters interleaved with `1`s by slice assignment.
3. **Everything else** is a tight loop over the bytes that appends
   each finished run's letter and count — a single digit appended
   directly, counts 10–63 from a small table, larger counts
   formatted — keeping the common count-of-1 case cheapest.

No regex is imported (its import alone costs more than the whole
encoding on short-run lines) and no group objects are allocated.
Fully deterministic: two runs write identical bytes.

## Local check

```sh
printf 'aaabbc\n' | python3 -P -s main.py
# a3b2c1
```

(The stdin path is only a local fallback; the grader mounts
`/input/<id>.in` and closes stdin. Badge links above point to the
competition page and its leaderboard.)
