"""Open every "Where to do this" link and report the ones that no longer work.

Run from the repository root:  python tools/check_links.py
Some banks and government sites refuse automatic visits. Those are listed as
"look by hand", which is not the same as broken.
"""

from __future__ import annotations

import pathlib
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_links  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36"
GONE = {404, 410}
WAIT_SECONDS = 25


def visit(url: str) -> tuple[str, str]:
    """Return (ok | broken | look by hand, detail)."""
    request = urllib.request.Request(url, headers={"User-Agent": BROWSER, "Accept": "text/html,*/*", "Accept-Language": "en-IN,en"})
    try:
        with urllib.request.urlopen(request, timeout=WAIT_SECONDS) as answer:
            return "ok", answer.geturl()
    except urllib.error.HTTPError as error:
        return ("broken" if error.code in GONE else "look by hand"), str(error.code)
    except (OSError, ValueError) as error:
        return "look by hand", str(error)[:80]


def main() -> int:
    where: dict[str, list[str]] = {}
    for path in sorted((ROOT / "docs").glob("[0-9][0-9]-*.md")):
        for job in site_links.read_jobs(path.read_text(encoding="utf-8")):
            for link in job.links:
                where.setdefault(link.url, []).append(path.stem)
    with ThreadPoolExecutor(12) as pool:
        results = dict(zip(where, pool.map(visit, where)))
    for url, (state, detail) in results.items():
        if state != "ok":
            print(f"{state}: {url} ({', '.join(where[url])}) {detail}")
    broken = sum(state == "broken" for state, _ in results.values())
    print(f"{len(results)} links, {broken} broken, {sum(s == 'look by hand' for s, _ in results.values())} to look at by hand")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
