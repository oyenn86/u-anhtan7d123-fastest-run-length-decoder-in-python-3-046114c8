"""Fastest run-length decoder.

Reads one line of run-length encoded pairs (a lowercase ASCII letter a-z
followed by a positive decimal count, e.g. ``a3b2c1``) from standard input
and writes the decoded string (``aaabbc``) to standard output.

The per-pair work runs entirely in C: two ``bytes.translate`` passes split
the input into letter indices and count tokens, then ``map`` drives the
``int`` conversions and byte multiplications.  No regular expressions --
importing ``re`` costs more CPU than decoding a small input.  Very short
inputs take a small manual loop that skips building the translate tables.
"""

import os
import sys

data = sys.stdin.buffer.read()

if len(data) < 28:
    # Short input: scan pairs directly, no tables to build.
    out = []
    append = out.append
    i = 0
    n = len(data)
    while i < n:
        c = data[i]
        if 97 <= c <= 122:
            i += 1
            count = 0
            while i < n and 48 <= data[i] <= 57:
                count = count * 10 + data[i] - 48
                i += 1
            append(bytes((c,)) * count)
        else:
            i += 1
    result = b"".join(out)
else:
    alpha = b"abcdefghijklmnopqrstuvwxyz"
    # Letters become indices 0-25; digits and whitespace are deleted.
    letters = data.translate(
        bytes.maketrans(alpha, bytes(range(26))), b"0123456789 \t\r\n"
    )
    # Letters become spaces, leaving the count tokens to split out.
    counts = data.translate(bytes.maketrans(alpha, b" " * 26)).split()
    letter_bytes = [
        b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
        b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
        b"u", b"v", b"w", b"x", b"y", b"z",
    ]
    result = b"".join(
        map(
            bytes.__mul__,
            map(letter_bytes.__getitem__, letters),
            map(int, counts),
        )
    )

os.write(1, result + b"\n")
