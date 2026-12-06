#!/usr/bin/env python3
"""The World Today - Monday 7 December 2026 (entrypoint).

The front page was rendered at build time and ships in this repo as
entry.png (1024x1024 PNG; see render.py for how it was drawn). This
entrypoint is stdlib-only: it copies that finished image to
<output dir>/entry.png with a fresh write, so the bytes are identical on
every run. The output directory comes from MAKEFUN_OUTPUT_DIR and
defaults to /output. The source image is located next to this file, so
the working directory does not matter.
"""
import os
import sys

CHUNK = 65536
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # competition cap: entry.png must stay under 1 MiB


def source_image():
    """Find the shipped entry.png: next to this file first, then the bot dir."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.path.join(here, "entry.png")]
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, "entry.png"))
    candidates.append("/bot/entry.png")
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("entry.png not found next to main.py or in the bot dir")


def check_source(path):
    """Fail loudly if the shipped image is missing, not a PNG, or oversized."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, outside the allowed range")
    with open(path, "rb") as fh:
        if fh.read(len(PNG_MAGIC)) != PNG_MAGIC:
            raise ValueError("entry.png does not start with the PNG signature")


def copy_fresh(src, dst):
    """Copy src to dst as a brand-new file (mode 0644), never in place."""
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            block = fin.read(CHUNK)
            if not block:
                break
            fout.write(block)
    os.chmod(dst, 0o644)


def main():
    src = source_image()
    check_source(src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    copy_fresh(src, dst)
    print(f"wrote {dst} {os.path.getsize(dst)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
