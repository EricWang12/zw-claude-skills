#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=10.1"]
# ///
"""Stage what a sync plan sends to the artifact, packing each page's still figures.

The artifact's asset store takes 5000 files and 1 GiB, and a page has about 16 figures.
So the stills a page sends go up as one file, a pack: a JSON object that maps each
still's path in the library to a data: URI, with JPG and PNG re-encoded as WebP (about
half the bytes). library.js sets each <img> from it. Videos go up one by one, as they
are. The library keeps every original: a pack is only this copy's rendition.

Reads PLAN (the lines sync_plan.py printed) and fills STAGE, emptied first:
  index.html, library.js                  always
  <Project>/artifact/<name>.html          each `upload` page
  <Project>/artifact/<name>/<video>       each `asset` video
  <Project>/artifact/<name>.figs.json     the pack of a page's `asset` stills

Prints `send <file>` for every staged video and pack, which are the files to upload as
assets, then `packed <n> stills into <m> packs: <original> -> <packed> MB`.

Usage: uv run stage_plan.py LIBRARY PLAN.txt STAGE
"""
import base64
import io
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

VIDEO = (".mp4", ".webm")
PACK = ".figs.json"
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
        ".gif": "image/gif", ".svg": "image/svg+xml", ".avif": "image/avif"}
LIMIT = 16 << 20  # a JSON asset holds 20 MiB


def still(path):
    """A still as a data: URI: WebP when that is smaller, else the file itself."""
    data, ext = path.read_bytes(), path.suffix.lower()
    mime = MIME.get(ext, "application/octet-stream")
    if ext in (".jpg", ".jpeg", ".png"):
        out = io.BytesIO()
        ImageOps.exif_transpose(Image.open(io.BytesIO(data))).save(out, "WEBP", quality=80)
        if out.tell() < len(data):
            mime, data = "image/webp", out.getvalue()
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__.strip().splitlines()[-1])
    root, plan, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[3]).resolve()
    if stage == root or root in stage.parents:
        sys.exit("STAGE must be outside the library")
    copies, packs = ["index.html", "library.js"], {}  # packs: {figure folder: its stills to send}
    for line in plan.read_text().splitlines():
        action, _, path = line.partition(" ")
        if action == "asset" and not path.lower().endswith(VIDEO):
            packs.setdefault("/".join(path.split("/")[:3]), []).append(path)
        elif action in ("upload", "asset") and path not in copies:
            copies.append(path)
    shutil.rmtree(stage, ignore_errors=True)
    for path in copies:
        (stage / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / path, stage / path)
        if path.lower().endswith(VIDEO):
            print("send", stage / path)
    before = after = 0
    for folder, stills in packs.items():
        data = json.dumps({s: still(root / s) for s in stills}, separators=(",", ":")).encode()
        if len(data) > LIMIT:
            sys.exit(f"{folder}: its stills pack to {len(data) >> 20} MiB, over the {LIMIT >> 20} MiB "
                     "one asset holds; drop or shrink some of its figures")
        out = stage / (folder + PACK)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        before, after = before + sum((root / s).stat().st_size for s in stills), after + len(data)
        print("send", out)
    print(f"packed {sum(map(len, packs.values()))} stills into {len(packs)} packs: "
          f"{before / 1e6:.1f} -> {after / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
