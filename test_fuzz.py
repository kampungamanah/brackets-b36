"""Fuzz main.solve against a naive per-line reference implementation.

Run: python3 test_fuzz.py
"""

import importlib.util
import random
import time

spec = importlib.util.spec_from_file_location("main", "main.py")
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)

PAIRS = {"(": ")", "[": "]", "{": "}"}


def naive_line(line):
    stack = []
    for ch in line:
        if ch in PAIRS:
            stack.append(PAIRS[ch])
        elif ch in ")]}":
            if not stack or stack.pop() != ch:
                return False
    return not stack


def naive(data):
    text = data.decode("utf-8")
    if not text:
        return b""
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()  # nothing follows the final LF
    return "".join(
        "true\n" if naive_line(line) else "false\n" for line in lines
    ).encode()


def build_cases(rng):
    cases = []
    # Hand-picked corners: empty, blanks, separators, BOM, NUL, quotes.
    cases += [
        b"", b"\n", b"\n\n\n", b"   \n\t\n", b"()\n", b"([)]\n",
        b"\xef\xbb\xbf()\n", b"(\x00)\n", b'"("\n', b"\\(\n",
        "  \n".encode(),
        "（［｛）］｝\n".encode(),  # full-width look-alikes: ignored
        b"truex\nfalsey\n", b"a\n\n", b"\n()\n\n",
    ]
    alphabet = list("()[]{}") + list("abc XYZ019<>/\\\"'&#;") + [
        "é", "😀", "（", "）", " ", " ", "", "\x0b", "\x0c",
        "\x00", "﻿", "«", "»", "⟨", "⟩",
    ]
    # Random soup, single- and multi-line.
    for _ in range(4000):
        n_lines = rng.randint(1, 6)
        lines = [
            "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
            for _ in range(n_lines)
        ]
        cases.append(("\n".join(lines) + "\n").encode())
    # Only openers / only closers / mismatched kinds.
    for _ in range(600):
        cases.append(("".join(rng.choice("([{") for _ in range(rng.randint(0, 50))) + "\n").encode())
        cases.append(("".join(rng.choice(")]}") for _ in range(rng.randint(0, 50))) + "\n").encode())
        cases.append(("".join(rng.choice("()[]{}") for _ in range(rng.randint(0, 80))) + "\n").encode())
    # Balanced constructions, then single-fault mutations of them.
    for _ in range(800):
        s = ""
        for _ in range(rng.randint(1, 12)):
            opener = rng.choice("([{")
            inner = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
            s += opener + inner + PAIRS[opener]
            s = opener + s + PAIRS[opener] if rng.random() < 0.4 else s
        cases.append((s + "\n").encode())
        if s:
            pos = rng.randrange(len(s))
            mutated = s[:pos] + rng.choice("()[]{}x") + s[pos + 1:]
            cases.append((mutated + "\n").encode())
            cases.append((s[:pos] + s[pos + 1:] + "\n").encode())  # deletion
    # Deep nesting, including the 10,800 bound and beyond it.
    for depth in (100, 1000, 10000, 10800, 20000):
        cases.append(("(" * depth + ")" * depth + "\n").encode())
        cases.append(("([{" * (depth // 3) + "}])" * (depth // 3) + "\n").encode())
        cases.append(("(" * depth + "]" + ")" * (depth - 1) + "\n").encode())
        cases.append(("(" * depth + "\n").encode())
    # One very long line of prose with sparse brackets.
    cases.append((("word " * 200000) + "()\n").encode())
    return cases


def main_test():
    rng = random.Random(20261228)
    cases = build_cases(rng)
    mismatches = 0
    start = time.perf_counter()
    for i, data in enumerate(cases):
        got, want = main.solve(data), naive(data)
        if got != want:
            mismatches += 1
            print(f"MISMATCH case {i}: input={data[:120]!r} got={got[:60]!r} want={want[:60]!r}")
    elapsed = time.perf_counter() - start
    print(f"{len(cases)} cases, {mismatches} mismatches, {elapsed:.2f}s")
    assert mismatches == 0


if __name__ == "__main__":
    main_test()
