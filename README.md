[![make.fun · u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/kampungamanah/brackets-b36/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/kampungamanah/brackets-b36/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)

# Balanced brackets checker

For each line of the input file, report whether its brackets `()[]{}` are
balanced and properly nested. Every other character is ignored.

## How it runs

`main.py` (Python 3, standard library only) is the entrypoint. It takes no
arguments: it reads the single file in `/input/<id>.in` and writes
`/output/<id>.out` with one lowercase `true` or `false` line per input
line, in order, each ending in LF.

## Method

- A line ends at LF and nowhere else. Empty lines (including a trailing
  empty line, i.e. a file ending in two LFs) are balanced.
- Only the six ASCII bracket bytes count, wherever they stand — inside
  quotes, after a backslash, in comments or tags. Angle brackets and
  look-alike brackets from other scripts are ignored.
- The scan works on raw bytes, which is exact for UTF-8: no byte of a
  multi-byte UTF-8 sequence is an ASCII byte, so emoji, other scripts, a
  byte-order mark and NUL bytes are ignored automatically, and Unicode
  line separators (U+2028, U+2029, U+0085) never split a line.
- A C-implemented `bytes.translate` first deletes every byte except the
  six brackets and LF, leaving a compact stream; a single pass over it
  keeps a stack (`bytearray`) of the closer each open bracket expects.
  A closer that does not match the innermost opener, a closer with
  nothing open, or openers left at end of line make the line `false`.
  Once a line is known false, the rest of it is skipped. The stack is a
  list, not recursion, so nesting depth is unbounded (tested to 20,000,
  past the 10,800 bound).

## Verification

- All 5 public examples from the kit (`ex1-brief`, `ex2-brief`,
  `ex3-corners`, `p1-practice`, `p2-lines`) reproduce the reference
  output byte for byte (`cmp` clean), including in grader mode
  (`python3 -P -s main.py` reading `/input`, writing `/output`, run
  twice with identical SHA-256).
- `test_fuzz.py` compares against a naive per-line reference on 8,236
  seeded cases — empty files and lines, blanks, only-openers,
  only-closers, mismatched/crossed kinds, balanced constructions and
  single-fault mutations, other characters mixed in (quotes, backslashes,
  angle brackets, control characters, BOM, NUL), Unicode look-alike
  brackets and separators, emoji, nesting to 20,000 deep, and a
  1,000,000-byte prose line: **0 mismatches**.

## Timing

Measured locally (Python 3.12, `solve()` only):

| Input | Time |
| --- | --- |
| `p1-practice` (4.7 MB, 7,019 lines, 1 MB lines, 10,800-deep nests) | 0.12 s |
| `p2-lines` (500,000 lines) | 0.34 s |
| Synthetic 11.5 MB file (prose lines, 10,800-deep nest, ~40,000-bracket line) | 0.15 s |
| Synthetic 500,000 short lines | 0.27 s |

Well inside the 3 s / 10 s per-test limits.

## Licence

MIT — see `LICENSE`.
