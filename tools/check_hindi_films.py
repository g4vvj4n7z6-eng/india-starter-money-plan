"""Check the Hindi film scripts in hi/videos/ against the English ones in videos/.

    python tools/check_hindi_films.py            # every script
    python tools/check_hindi_films.py 09 21      # some, by number

A Hindi script mirrors its English script scene by scene: same pictures, same figures, Hindi words.
The rules for writing one are in hi/videos/README.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from video import hindi, script  # noqa: E402

HINDI_SCRIPTS = ROOT / "hi" / "videos"


def check(wanted: list[str] | None = None) -> dict[str, list[str]]:
    """Problems for every Hindi script, by file name. A script that is missing is a problem too."""
    result = {}
    for path in script.all_scripts():
        if wanted and path.stem[:2] not in wanted:
            continue
        ours = HINDI_SCRIPTS / path.name
        if not ours.is_file():
            result[path.name] = ["has no Hindi script yet"]
            continue
        try:
            found = hindi.problems(json.loads(ours.read_text(encoding="utf-8")), script.load(path))
        except json.JSONDecodeError as fault:
            found = [f"is not valid JSON: {fault}"]
        if found:
            result[path.name] = found
    return result


def is_complete() -> bool:
    return all((HINDI_SCRIPTS / path.name).is_file() for path in script.all_scripts())


def main(args: list[str]) -> int:
    report = check(args)
    for name, found in report.items():
        print(f"hi/videos/{name}")
        for problem in found:
            print(f"  {problem}")
    count = len([p for p in script.all_scripts() if not args or p.stem[:2] in args])
    print(f"{len(report)} of {count} Hindi film scripts need fixing" if report else f"{count} Hindi film scripts match their English scripts")
    return 1 if report else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
