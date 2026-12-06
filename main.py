"""Best One Line of Python -- entry writer.

The competition asks for a single line of Python, sent as plain text,
that surprises, amuses, or does something genuinely useful. A judge
compares lines pairwise on, in order: surprising-and-useful first,
then surprise, usefulness beyond novelty, whether it would run as
written, and tightness.

Candidates weighed while building this entry:

* Serving the current folder over HTTP from the standard library.
  Genuinely handy, but it is the first trick most people reach for,
  so it is unlikely to surprise a judge who has seen the field.
* Drawing a Mandelbrot set in ASCII. Pretty, and a classic, but it
  does no real job once the novelty fades.
* Printing pi from a series expansion. A neat insight, yet nobody
  pastes it into a terminal when they actually need pi.
* Generating a strong password with the secrets module. Useful,
  but the approach is the obvious one and reads like a tutorial.
* Hunting the files that are eating a disk. Everyone has asked
  "where did my space go?", the answer normally needs a GUI tool
  or a pipeline of shell commands, and Python can do the whole
  job -- walk the tree, size every file, rank them, print the
  worst ten -- in one readable line. That is the entry below.

Why the chosen line works, piece by piece:

* Path('.').rglob('*') descends the whole tree under the current
  folder, so the line runs as written anywhere, with no filename
  to fill in and nothing half finished.
* The inner generator keeps only p.is_file(), which drops
  directories and broken symlinks before anything stats them --
  that guard is what keeps the line from crashing on odd trees.
* sorted(..., key=lambda p: -p.stat().st_size) ranks biggest
  first; negating the size in the key replaces reverse=True and
  the ten largest files fall out of a single slice.
* The outer list comprehension formats sizes as megabytes with
  one decimal, and print(*..., sep='\\n') puts one file per line.

An earlier draft used os.walk with a walrus to build each path
once. The compile check in this file rejected it twice over:
Python forbids an assignment expression anywhere inside a
comprehension's iterable, which is exactly where a sorted(...)
feeding a formatting comprehension puts it. The pathlib form
above is shorter, needs no walrus, and reads better.

Every character earns its place: one import, no helper
functions, no placeholder, and the trick -- a full disk audit
as a single statement -- is visible on a first read.
"""

import os
from pathlib import Path

# The entry: one physical line of Python, exactly as judged.
LINE = (
    "from pathlib import Path;print(*[f'{p.stat().st_size/1e6:.1f} MB {p}' "
    "for p in sorted((p for p in Path('.').rglob('*') if p.is_file()),"
    "key=lambda p:-p.stat().st_size)[:10]],sep='\\n')"
)

# Gate from the rules: entry.txt is UTF-8 text of 1 to 500 chars.
MAX_CHARS = 500


def check(line):
    """Return a list of problems with the entry line (empty is good)."""
    problems = []
    if not 1 <= len(line) <= MAX_CHARS:
        problems.append(f"length {len(line)} outside 1-{MAX_CHARS}")
    if "\n" in line or "\r" in line:
        problems.append("contains a line break")
    if line != line.strip() or not line.strip():
        problems.append("blank or padded with whitespace")
    try:
        compile(line, "<entry>", "exec")
    except SyntaxError as error:
        problems.append(f"does not compile: {error}")
    return problems


def main():
    problems = check(LINE)
    if problems:
        raise SystemExit("entry line invalid: " + "; ".join(problems))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(LINE, encoding="utf-8")
    print(f"wrote {len(LINE)}-character entry to {target}")


if __name__ == "__main__":
    main()
