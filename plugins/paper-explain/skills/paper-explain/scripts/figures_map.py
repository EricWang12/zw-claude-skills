#!/usr/bin/env python3
"""Write this copy's figures.js after figures went up to the artifact's asset store.

After each upload, append the tool's result to UPLOADS.txt as it is. An upload is read
in any of these forms:
  {"opaque_id": "853e…", "url": "/_blob/853e…", "size_bytes": 209570, "sha256": "07fc…", …}
  - "/…/lib/Proj/artifact/2026-11-16-ARSTAG/fig1.jpg" (209570 bytes, image/jpeg) → "/_blob/853e…" (id 853e…)
  <path> <id>
The first form names no file: its sha256 is matched to the files under STAGE. A file is
a figure of its own, or a pack (<Project>/artifact/<name>.figs.json, by stage_plan.py),
which stores every still it holds. An upload whose two ids differ, whose size is not
the file's, or that matches no staged file is reported as `bad` and left out, so a
copying slip cannot point a figure at the wrong asset.

Writes OUT: the copy's old map (--figures, read from the artifact), plus the uploads,
minus the figures no longer in the library. Then prints:
  bad <upload>      an upload that failed the checks: upload that file again
  missing <path>    a figure of a page here that the map does not cover: upload it (a
                    still: the pack that holds it) and run this again
  remove <path>     a figure file the artifact's version still holds, which the map now
                    covers: remove it from the version to free its room
  stored <n>        figures the map covers

Usage: figures_map.py LIBRARY LISTING.txt --uploads UPLOADS.txt [--stage STAGE] [--figures FIGURES.js] --out OUT.js
"""
import argparse
import json
import re
from pathlib import Path

from sync_plan import FIGURE, figures, listing, sha, stored

ID = "[0-9a-f]{32}"
LINE = re.compile(rf'"([^"]+)"\s*\((\d+) bytes.*?/_blob/({ID})(?:.*?\(id ({ID})\))?')
PLAIN = re.compile(rf"^\s*(\S+)\s+({ID})\s*$")
PACK = ".figs.json"
HEAD = ("/* This copy's figures in the artifact's asset store, by their path in the library:\n"
        "   the figure's own asset (id), or the pack that holds a still (pack). Written by\n"
        "   figures_map.py (paper-explain); library.js reads it. Each account's copy has its own. */\n")


def uploads(text, stage):
    """(file, size or None, the ids named, the source text) of each upload in the pasted
    results; the file is None when the upload matches none."""
    staged = {sha(f.read_bytes()): f for f in stage.rglob("*") if f.is_file()} if stage else {}
    found = []
    for source in re.findall(r"\{[^{}]*\}", text):  # JSON results: one flat object per asset
        try:
            o = json.loads(source)
            ids, digest = {o["opaque_id"], o.get("url", "/_blob/" + o["opaque_id"]).rpartition("/_blob/")[2]}, o["sha256"]
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        found.append((staged.get(digest), o.get("size_bytes"), ids, source))
    for line in text.splitlines():
        m, plain = LINE.search(line), PLAIN.match(line)
        if m and "{" not in line:
            found.append((Path(m.group(1)), int(m.group(2)), set(m.groups()[2:]) - {None}, line.strip()))
        elif plain:
            found.append((Path(plain.group(1)), None, {plain.group(2)}, line.strip()))
    return found


def library_path(path):
    """<Project>/artifact/<page>… from a staged file's path, wherever it was staged."""
    head, sep, tail = path.rpartition("/artifact/")
    return head.rsplit("/", 1)[-1] + sep + tail if sep else path


def merge(root, store, text, stage):
    """Add the checked uploads to `store`; return the uploads that failed the checks."""
    bad = []
    for staged, size, ids, source in uploads(text, stage):
        rel = library_path(staged.as_posix()) if staged else ""
        f = staged if rel.endswith(PACK) else root / rel  # a pack exists only where it was staged
        asset = next(iter(ids))
        if len(ids) != 1 or not re.fullmatch(ID, asset) or not rel or not f.is_file() \
                or (size and int(size) != f.stat().st_size):
            bad.append(source)
        elif rel.endswith(PACK):
            for still in json.loads(f.read_text()):
                if (root / still).is_file():
                    store[still] = {"pack": asset, "sha": sha((root / still).read_bytes())[:32]}
        elif FIGURE.match(rel):
            store[rel] = {"id": asset, "sha": sha(f.read_bytes())[:32]}
        else:
            bad.append(source)
    return bad


def main():
    args = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    args.add_argument("library")
    args.add_argument("listing")
    args.add_argument("--uploads", help="the upload results, appended as they are")
    args.add_argument("--stage", help="the folder stage_plan.py filled")
    args.add_argument("--figures", help="the copy's figures.js, read from the artifact")
    args.add_argument("--out", required=True)
    a = args.parse_args()
    root = Path(a.library).resolve()
    store = stored(a.figures)
    pasted = Path(a.uploads) if a.uploads else None
    bad = merge(root, store, pasted.read_text() if pasted and pasted.is_file() else "",
                Path(a.stage).resolve() if a.stage else None)
    store = {p: v for p, v in sorted(store.items()) if (root / p).is_file()}
    Path(a.out).write_text(HEAD + "window.FIGURES = {\n" + ",\n".join(
        f"{json.dumps(p, ensure_ascii=False)}: {json.dumps(v)}" for p, v in store.items()) + "\n};\n")

    for source in bad:
        print("bad", source)
    for page in sorted(p.relative_to(root).as_posix() for p in root.glob("*/artifact/*.html")):
        for f in figures(root, page):
            if f not in store or not sha((root / f).read_bytes()).startswith(store[f]["sha"]):
                print("missing", f)
    for path in sorted(listing(Path(a.listing).read_text())):
        if FIGURE.match(path) and path in store:
            print("remove", path)
    print("stored", len(store))


if __name__ == "__main__":
    main()
