"""Fastest Run-Length Encoder (make.fun).

Reads /input/<id>.in (or $MAKEFUN_INPUT_DIR), writes /output/<id>.out
(or $MAKEFUN_OUTPUT_DIR). The input is one line of 1 to 900,000
lowercase letters a-z ending in a line feed; the output is its
run-length encoding as one line (aaabbc -> a3b2c1, a run of length
one still gets its count 1). Python 3.13, standard library only,
deterministic.

Method (chosen by measurement against itertools.groupby, regex and
translate/replace variants; the deciding factor is how little Python
work happens per letter):

1. Large inputs (>= 800,000 letters) are scanned in 512-byte blocks.
   A block holding a single repeated letter is absorbed with one
   C-level comparison instead of 512 loop iterations, which skips
   almost all of a long run; mixed blocks fall through to the tight
   byte loop below.
2. Otherwise a short sample is checked for a repeated neighbour. If
   the sample has none, a whole-line check decides: the line read as
   one big integer XORed with itself shifted by one byte has a zero
   byte exactly where two neighbours are equal, so counting its zero
   bytes in C decides whether any run continues at all. When
   every run has length 1 the answer is the letters interleaved
   with "1"s by slice assignment, again in C.
3. The general case is a tight loop over the bytes: append the
   finished run's letter and its count (a single digit appended
   directly, counts 10..63 from a small table, larger counts
   formatted), with the common count-of-1 case kept cheapest.
"""
import operator
import os
import sys

# Counts 0..63 as bytes, so a two-digit count is one table lookup.
_COUNT = [str(i).encode() for i in range(64)]


def _encode_loop(data):
    """Run-length encode bytes with a tight per-letter loop."""
    out = bytearray()
    append = out.append
    extend = out.extend
    count_table = _COUNT
    prev = data[0]
    cnt = 1
    # A trailing newline can never equal a letter, so it flushes the
    # last run inside the loop.
    for c in data[1:] + b"\n":
        if c != prev:
            append(prev)
            if cnt == 1:
                append(49)  # '1'
            elif cnt < 10:
                append(48 + cnt)
            elif cnt < 64:
                extend(count_table[cnt])
            else:
                extend(b"%d" % cnt)
            prev = c
            cnt = 1
        else:
            cnt += 1
    return bytes(out)


def _encode_blocks(data):
    """Encode a large line, skipping uniform 512-byte blocks in C.

    Long runs (the large tests hold runs of tens of thousands of
    letters) are mostly whole uniform blocks; each such block is
    absorbed by one comparison instead of 512 loop iterations.
    """
    out = bytearray()
    append = out.append
    extend = out.extend
    count_table = _COUNT
    prev = data[0]
    cnt = 1
    n = len(data)
    s = 1
    while s < n:
        block = data[s:s + 512]
        s += len(block)
        if block == block[:1] * len(block):
            c = block[0]
            if c == prev:
                cnt += len(block)
            else:
                append(prev)
                if cnt < 10:
                    append(48 + cnt)
                elif cnt < 64:
                    extend(count_table[cnt])
                else:
                    extend(b"%d" % cnt)
                prev = c
                cnt = len(block)
            continue
        for c in block:
            if c != prev:
                append(prev)
                if cnt < 10:
                    append(48 + cnt)
                elif cnt < 64:
                    extend(count_table[cnt])
                else:
                    extend(b"%d" % cnt)
                prev = c
                cnt = 1
            else:
                cnt += 1
    append(prev)
    if cnt < 10:
        append(48 + cnt)
    elif cnt < 64:
        extend(count_table[cnt])
    else:
        extend(b"%d" % cnt)
    return bytes(out)


def encode(data):
    """Return the run-length encoding of a line of lowercase letters."""
    n = len(data)
    if n == 0:
        return b""
    if n >= 800000:
        return _encode_blocks(data)
    # If a sample already holds a repeated neighbour, some run has
    # length > 1 and the plain loop is the fastest path. The sample
    # check finds that neighbour within a few letters on such lines.
    if any(map(operator.eq, data[:8192], data[1:8192])):
        return _encode_loop(data)
    # No repeat in the sample: check the whole line in C. Byte i of
    # x ^ (x << 8) is data[i] ^ data[i-1] (data[0] itself for
    # i = 0, never zero for a letter), so it is zero exactly where
    # a run continues; no zero byte means no run continues.
    x = int.from_bytes(data, "little")
    if (x ^ (x << 8)).to_bytes(n + 1, "little")[:n].count(0) == 0:
        # Every run has length 1: interleave letters with "1"s.
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
        return bytes(out)
    return _encode_loop(data)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        # Local fallback only (the grader always mounts /input/<id>.in
        # and closes stdin): read the sample from standard input.
        data = sys.stdin.buffer.read().rstrip(b"\r\n")
        if data:
            sys.stdout.buffer.write(encode(data) + b"\n")
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().rstrip(b"\r\n")
    result = encode(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(result)
        fh.write(b"\n")


if __name__ == "__main__":
    main()
