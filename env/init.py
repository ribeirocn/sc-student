#!/usr/bin/env python3
"""sc-init: put the lab files in your folder, or bring them up to date.

Runs inside the lab environment, which carries the latest released labs in
/opt/sc-student. Your folder is mounted at /work.

- Files that are ours (README, handouts, client, scripts) are always updated.
- Your code is never overwritten: a skeleton (L1/l1.py, ...) is copied only if
  it does not exist yet, and nothing you created is touched.
- New labs appear as new folders.
"""

import filecmp
import os
import re
import shutil
import sys
from pathlib import Path

SRC = Path(os.environ.get("SC_INIT_SRC", "/opt/sc-student"))
DST = Path(sys.argv[1] if len(sys.argv) > 1 else "/work")
SKELETON = re.compile(r"^L\d+/l\d+\.py$")  # the student's own working files

if not SRC.is_dir():
    sys.exit("sc-init: no lab files in this image (/opt/sc-student missing)")

new, updated, kept = [], [], []
for src in sorted(SRC.rglob("*")):
    if src.is_dir():
        continue
    rel = src.relative_to(SRC).as_posix()
    dst = DST / rel
    if dst.exists():
        if SKELETON.match(rel):
            kept.append(rel)
            continue
        if filecmp.cmp(src, dst, shallow=False):
            continue
        updated.append(rel)
    else:
        new.append(rel)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    if rel.endswith(".sh"):
        dst.chmod(0o755)

labs = (SRC / "RELEASED").read_text().split() if (SRC / "RELEASED").exists() else []
print(f"Lab files in {DST if len(sys.argv) > 1 else 'your folder'}: labs {', '.join(labs) or '?'}")
for title, items in (("new", new), ("updated", updated)):
    if items:
        print(f"  {title}: " + ", ".join(items))
if not new and not updated:
    print("  everything was already up to date")
if kept:
    print(f"  your code was left untouched ({len(kept)} skeleton file(s) you already have)")
if not (DST / "sc.env").exists():
    print("\nNext: copy sc.env.example to sc.env and fill in your group's values (README.md, 'Setup').")
