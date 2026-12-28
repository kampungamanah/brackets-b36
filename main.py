"""Balanced brackets checker.

Reads the single file in /input/<id>.in and writes /output/<id>.out with
one lowercase ``true``/``false`` line per input line.

Only the six ASCII bracket bytes ()[]{} count; every other byte is
ignored. Working on raw bytes is exact for UTF-8 input because no byte
of a multi-byte UTF-8 sequence is an ASCII byte, so look-alike brackets,
emoji, a byte-order mark and NUL bytes are all simply ignored. A line
ends at LF (0x0A) and nowhere else, so vertical tabs, form feeds and
Unicode line separators never split a line.
"""

import os

# Opener byte -> the closer byte that must match it.
CLOSER_FOR = {40: 41, 91: 93, 123: 125}  # ( -> )   [ -> ]   { -> }
LF = 10
# Every byte except the six brackets and LF. Deleting these with
# bytes.translate (implemented in C) leaves a compact stream holding
# exactly the bytes that can affect a verdict, so prose, code, emoji
# and control characters cost no Python-level loop iterations.
DELETE = bytes(b for b in range(256) if b not in (10, 40, 41, 91, 93, 123, 125))


def solve(data):
    """Return the output bytes for the whole input file content."""
    out = []
    append_out = out.append
    stack = bytearray()  # closer bytes expected, innermost last
    bad = False  # current line already known unbalanced
    closer_for = CLOSER_FOR.get
    for byte in data.translate(None, delete=DELETE):
        if byte == LF:
            append_out(b"false\n" if (bad or stack) else b"true\n")
            del stack[:]
            bad = False
        elif bad:
            # Verdict for this line is already false; only its LF,
            # handled above, still matters.
            continue
        else:
            closer = closer_for(byte)
            if closer is not None:
                stack.append(closer)
            elif stack and stack[-1] == byte:
                stack.pop()
            else:
                bad = True
    # The input ends with a trailing LF, so nothing is left over. If a
    # final line ever lacked its LF, still answer for it. An empty
    # file holds no lines and yields no output.
    if data and not data.endswith(b"\n"):
        append_out(b"false\n" if (bad or stack) else b"true\n")
    return b"".join(out)


def main():
    names = os.listdir("/input")
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join("/input", name), "rb") as handle:
        data = handle.read()
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "wb") as handle:
        handle.write(solve(data))


if __name__ == "__main__":
    main()
