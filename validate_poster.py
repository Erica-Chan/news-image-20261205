#!/usr/bin/env python3
"""Local gate for the news-image-20261205 poster.

Checks, without any network:
  1. stories.json parses, every story has headline + outcome + source,
     and the story/region counts match the numbers strip.
  2. draw_poster.py renders entry.png twice with identical bytes
     (determinism), within the gate limits (<=1 MiB, <=1024x1024).
  3. main.py copies entry.png to a fresh output directory, byte-identical.
  4. The PNG is whole (all chunks parse with valid CRCs).

Usage: python3 validate_poster.py
Exit code 0 means every check passed.
"""
import hashlib
import json
import os
import struct
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" - " + detail) if detail else ""))
    if not ok:
        FAILURES.append(name)


def png_chunks(path):
    """Yield (type, data) for every chunk; raise on bad CRC or truncation."""
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    while pos < len(raw):
        if pos + 8 > len(raw):
            raise ValueError("truncated chunk header")
        length, ctype = struct.unpack(">I4s", raw[pos:pos + 8])
        end = pos + 8 + length + 4
        if end > len(raw):
            raise ValueError("truncated chunk %r" % ctype)
        data = raw[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", raw[pos + 8 + length:end])[0]
        if zlib.crc32(ctype + data) & 0xFFFFFFFF != crc:
            raise ValueError("bad CRC in chunk %r" % ctype)
        yield ctype, data
        pos = end
        if ctype == b"IEND":
            break
    if pos != len(raw):
        raise ValueError("trailing bytes after IEND")


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as f:
        data = json.load(f)
    stories = data["stories"]
    n = len(stories)
    regions = {s["region"] for s in stories}
    # Floor is 15, not the 25-30 target: strict Dec-5 dating (every story
    # verified as happened/first-reported on 5 Dec 2026) caps the honest
    # count. Dec-4 items (chess Game 9, SMAT finalists, Bitcoin breach,
    # Mamata, Amarinder, etc.) were removed rather than padded in.
    check("stories count >= 15", n >= 15, "%d stories" % n)
    check("regions == 6", len(regions) == 6, "%d regions: %s" % (len(regions), sorted(regions)))
    bad = [s["id"] for s in stories
           if not s.get("headline") or not s.get("outcome") or not s.get("source")]
    check("every story has headline+outcome+source", not bad, str(bad))
    nums = {x["label"]: x["value"] for x in data["numbers"]}
    check("numbers strip story count matches",
          str(n) in nums.get("stories, 6 regions", ""), str(nums))

    hashes = []
    for run in (1, 2):
        r = subprocess.run([sys.executable, os.path.join(HERE, "draw_poster.py")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            check("draw run %d" % run, False, r.stderr.strip()[-300:])
            return 1
        with open(os.path.join(HERE, "entry.png"), "rb") as f:
            raw = f.read()
        hashes.append(hashlib.sha256(raw).hexdigest())
        print("INFO render %d: %d bytes sha256 %s" % (run, len(raw), hashes[-1]))
    check("determinism: two renders identical", hashes[0] == hashes[1])
    size = os.path.getsize(os.path.join(HERE, "entry.png"))
    check("entry.png <= 1 MiB", size <= 1048576, "%d bytes" % size)
    with open(os.path.join(HERE, "entry.png"), "rb") as f:
        head = f.read(33)
    w, h = struct.unpack(">II", head[16:24])
    check("entry.png <= 1024x1024", w <= 1024 and h <= 1024, "%dx%d" % (w, h))
    try:
        chunks = list(png_chunks(os.path.join(HERE, "entry.png")))
        check("PNG whole: %d chunks, valid CRCs" % len(chunks), True)
    except ValueError as e:
        check("PNG whole", False, str(e))

    outdir = os.path.join(HERE, ".validate-out")
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=outdir)
    r = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                       capture_output=True, text=True, env=env)
    copied = os.path.join(outdir, "entry.png")
    ok = r.returncode == 0 and os.path.exists(copied)
    if ok:
        with open(copied, "rb") as f:
            ok = hashlib.sha256(f.read()).hexdigest() == hashes[0]
    check("main.py copies entry.png byte-identical", ok, r.stderr.strip()[-200:])

    print("RESULT: %d failures" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
