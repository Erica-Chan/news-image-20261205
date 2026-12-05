#!/usr/bin/env python3
"""news-image-20261205 entrypoint (Python 3.13, standard library only).

The poster is built by draw_poster.py and shipped in this repository as
entry.png; this program copies it to the grader's output directory.
Running it twice writes the same bytes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    src = os.path.join(HERE, "entry.png")
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "entry.png")
    shutil.copyfile(src, dst)
    sys.stderr.write("copied entry.png to %s\n" % dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
