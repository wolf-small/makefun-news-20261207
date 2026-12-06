#!/usr/bin/env python3
"""Ship the pre-rendered front page to the grader output directory.

Stdlib only. Reads entry.png next to this file and fresh-writes it into
MAKEFUN_OUTPUT_DIR (default /output) as entry.png with mode 0644.
Never touches the output directory itself.
"""
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
