"""Checks the film scripts in videos/ against the chapters.

    python tools/check_scripts.py [01 02 ...]
"""

from __future__ import annotations

import sys

from video.script import SCRIPTS, all_scripts, check_all, load


def main() -> int:
    wanted = sys.argv[1:]
    found = {name: rows for name, rows in check_all().items() if not wanted or name[:2] in wanted}
    for path in all_scripts():
        if wanted and path.stem[:2] not in wanted:
            continue
        scenes = load(path)["scenes"]
        said = sum(len(s["say"].split()) for s in scenes)
        print(f"{path.name}: {len(scenes)} scenes, {said} words said, {'READY' if path.name not in found else 'NOT READY'}")
        for row in found.get(path.name, []):
            print(f"  - {row}")
    if not list(SCRIPTS.glob("*.json")):
        print("no scripts yet")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
