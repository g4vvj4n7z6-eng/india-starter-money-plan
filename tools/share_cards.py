"""Draw the picture shown when a page is shared: site-assets/share/<page>.jpg.

Needs Playwright with Chromium (pip install playwright; playwright install
chromium), which the site build itself does not. Run from the repository root
after changing a title or a drawing:  python tools/share_cards.py [page ...]
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402
import site_art  # noqa: E402
import site_share  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SIZE = {"width": 1200, "height": 630}
STYLE = """
* { box-sizing: border-box; margin: 0; }
body { width: 1200px; height: 630px; display: grid; grid-template-columns: 600px 600px; background: var(--sm-panel); color: #1f2a2e;
  font-family: "Segoe UI Variable Display", "Segoe UI", system-ui, sans-serif; overflow: hidden; }
.words { display: flex; flex-direction: column; justify-content: center; padding: 0 0 0 72px; }
.brand { position: absolute; left: 72px; top: 52px; display: flex; align-items: center; gap: 16px; font-size: 30px; font-weight: 800; color: #0f5c4d; }
.brand svg { width: 52px; height: 52px; }
.eyebrow { font-size: 26px; font-weight: 700; color: #0f5c4d; margin-bottom: 14px; }
h1 { font-size: var(--size); line-height: 1.04; letter-spacing: -0.035em; font-weight: 800; text-wrap: balance; }
.foot { position: absolute; left: 72px; bottom: 52px; font-size: 26px; font-weight: 600; color: #35474b; }
.art { align-self: end; padding: 0 44px 34px 10px; } .art.home { padding: 0; margin-right: -30px; }
"""


def titles() -> dict[str, str]:
    """Each page's title, as with_meta gives it."""
    found = {"index": site_share.HOME_TITLE, "calculators": "Calculators", "progress": "My progress", "links": "Do it now", "privacy": "Privacy policy", "profile": "My profile"}
    for path in [ROOT / p for p in build_site.ROOT_PAGES if p != "README.md"] + sorted((ROOT / "docs").glob("[0-9][0-9]-*.md")):
        found[path.stem] = site_share.page_title(path.read_text(encoding="utf-8"))
    return found


def art(stem: str) -> str:
    if stem == "index":
        return site_art.hero_scene()
    if stem[:2].isdigit():
        return site_art.scene(int(stem[:2]))
    if stem == "profile":
        return site_art.profile_scene()
    if stem in ("progress", "links", "privacy"):
        return site_art.scene({"progress": 24, "links": 4, "privacy": 22}[stem])
    return site_art.calculator_scene() if stem in ("calculators", "NUMBERS") else site_art.glossary_scene()


def card(stem: str, title: str) -> str:
    number = int(stem[:2]) if stem[:2].isdigit() else 0
    tint = (number - 1) % 4 if number else {"index": 3, "calculators": 1, "profile": 1, "progress": 0, "links": 3}.get(stem, 2)
    size = 84 if len(title) <= 18 else 72 if len(title) <= 30 else 62
    logo = (ROOT / "site-assets" / "logo.svg").read_text(encoding="utf-8")
    colours = (ROOT / "site-assets" / "visuals.css").read_text(encoding="utf-8")
    eyebrow = f'<p class="eyebrow">Chapter {number}</p>' if number else ""
    return (
        f'<!doctype html><meta charset="utf-8"><style>{colours}{STYLE}</style><body class="sm-tint-{tint}" style="--size:{size}px">'
        f'<div class="brand">{logo}Starter Money</div><div class="words">{eyebrow}<h1>{html.escape(title)}</h1></div>'
        f'<div class="art{" home" if stem == "index" else ""}">{art(stem)}</div><p class="foot">A free money guide for India</p>'
    )


def main(only: list[str]) -> int:
    from playwright.sync_api import sync_playwright

    pages = titles()
    chosen = {stem: title for stem, title in pages.items() if not only or stem in only}
    site_share.PICTURES.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=SIZE)
        for stem, title in chosen.items():
            page.set_content(card(stem, title))
            page.screenshot(path=str(site_share.PICTURES / f"{stem}.jpg"), type="jpeg", quality=86)
        browser.close()
    made = json.loads(site_share.MADE_FROM.read_text(encoding="utf-8")) if site_share.MADE_FROM.is_file() else {}
    kept = {stem: title for stem, title in {**made, **chosen}.items() if stem in pages}
    site_share.MADE_FROM.write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Drew {len(chosen)} pictures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
