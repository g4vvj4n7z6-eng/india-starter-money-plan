"""Assemble the guide's Markdown into one flat folder for Zensical, the site builder.

The repository keeps README.md and the supporting pages at the root and the
chapters in docs/. Zensical needs them in one folder, so this script copies them
into site_src/ and rewrites the internal links to match:

- README.md becomes index.md (the home page);
- "docs/NN-name.md" links on root pages lose the "docs/" prefix;
- "../X.md" links in chapters lose the "../" prefix;
- the LICENSE link points at the licence's own page.

Links in the HTML these tools write are relative to site_src/, like Markdown links
("NUMBERS.md#tax"). Zensical turns them into the right address for each page.

Run from the repository root:  python tools/build_site.py
"""

import json
import os
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_hindi  # noqa: E402
import site_calc  # noqa: E402
import site_chapter  # noqa: E402
import site_films  # noqa: E402
import site_glossary  # noqa: E402
import site_home  # noqa: E402
import site_links  # noqa: E402
import site_privacy  # noqa: E402
import site_profile  # noqa: E402
import site_progress  # noqa: E402
import site_share  # noqa: E402
import site_words  # noqa: E402
from site_words import t  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site_src"
HINDI_OUT = ROOT / "site_src_hi"
HINDI_CONFIG = ROOT / "mkdocs.hi.yml"
ROOT_PAGES = ["README.md", "GLOSSARY.md", "NUMBERS.md", "SELF-INTERVIEW.md", "SOURCES.md"]
ASSETS = ROOT / "site-assets"
LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"
LINK = re.compile(r"\]\(([^)\s#]*)(#[^)\s]*)?\)")


def target_name(path: str) -> str:
    """Map a link target in the repository to its name in site_src/."""
    name = path.split("/")[-1]
    return "index.md" if name == "README.md" else name


def rewrite_links(text: str) -> str:
    def fix(match: re.Match) -> str:
        path, anchor = match.group(1), match.group(2) or ""
        if path == "LICENSE":
            return f"]({LICENCE_URL})"
        if path.endswith(".md") and "://" not in path:
            return f"]({target_name(path)}{anchor})"
        return match.group(0)

    return LINK.sub(fix, text)


FILE_LABELS = {
    "[NUMBERS.md]": "[The numbers]",
    "[GLOSSARY.md]": "[Glossary]",
    "[SOURCES.md]": "[Sources]",
    "[SELF-INTERVIEW.md]": "[Self-interview]",
}


def site_only_edits(name: str, text: str) -> str:
    """Wording that only makes sense on GitHub is changed for the site."""
    for label, words in FILE_LABELS.items():
        text = text.replace(label, f"[{t(words[1:-1])}]")
    if name == "index.md":
        film = t("Rather watch than read? Each chapter opens with a short film, one to two minutes long.")
        text = re.sub(rf"^- {re.escape(t('Rather watch than read?'))}.*\n", lambda _: f"- {film}\n", text, flags=re.M)
        text = text.replace(" Corrections are welcome through issues and pull requests.", "")
    return text


def material_icons() -> pathlib.Path:
    """Folder of Material Design icons that ships with Zensical."""
    try:
        import zensical_ui
    except ImportError:
        return pathlib.Path("missing")
    return pathlib.Path(zensical_ui.__file__).parent / "templates" / ".icons" / "material"


def missing_from_nav(names: list[str]) -> list[str]:
    """Pages that exist but are not listed in mkdocs.yml, so they would be unreachable."""
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    return [n for n in names if n not in config]


def progress_pages(language: str = "en") -> list[tuple[str, str, int, str]]:
    """Every page a reader can mark or tick: (file name, title, chapter number or 0, text)."""
    home = ROOT if language == "en" else ROOT / language
    files = [home / "docs" / p.name for p in sorted((ROOT / "docs").glob("[0-9][0-9]-*.md"))] + [home / site_progress.SELF_INTERVIEW]
    pages = []
    for file in files:
        text = file.read_text(encoding="utf-8")
        pages.append((file.name, site_share.page_title(text), int(file.name[:2]) if file.name[:2].isdigit() else 0, text))
    return pages


def behind_note(name: str) -> str:
    """Shown on a Hindi page whose English page has changed since it was translated."""
    words = t("The English page has been updated since this page was translated. Until this page catches up, please check any figure on the English page.")
    address = "../" if name == "index.md" else f"../{name.removesuffix('.md')}/"
    return f'<div class="sm-note">{words} <a href="{address}" lang="en" hreflang="en">Read this page in English</a></div>\n\n'


def after_front_matter(page: str, extra: str) -> str:
    if not page.startswith("---\n"):
        return extra + page
    end = page.index("\n---\n", 4) + 5
    return page[:end] + "\n" + extra + page[end:].lstrip("\n")


def build(language: str = "en", english: dict[str, str] | None = None) -> dict[str, str]:
    """Write one language's pages into its folder. Returns them by name.

    A translation is given the English pages, so that its headings, checklist
    items and links keep the English ids and one reader's progress fits both.
    """
    site_words.use(language)
    out = OUT if language == "en" else HINDI_OUT
    home = ROOT if language == "en" else ROOT / language
    chapters = sorted((ROOT / "docs").glob("[0-9][0-9]-*.md"))
    paths = ROOT_PAGES + [f"docs/{c.name}" for c in chapters]
    numbers = (home / "NUMBERS.md").read_text(encoding="utf-8")
    hints = site_glossary.short_forms((home / "GLOSSARY.md").read_text(encoding="utf-8"))
    pages: dict[str, str] = {}
    for path in paths:
        name = target_name(path)
        text = (home / path).read_text(encoding="utf-8")
        same = site_only_edits(name, rewrite_links((ROOT / path).read_text(encoding="utf-8"))) if english is not None else ""
        if name == "index.md":
            text = site_home.build_home(text, material_icons())
        text = site_only_edits(name, rewrite_links(text))
        text = site_chapter.chapter_page(name, text, len(chapters), numbers, hints, same)
        if name == site_progress.SELF_INTERVIEW:
            text = site_progress.page_marker(name) + site_progress.mark_items(text, site_progress.item_ids(same) if same else None)
        if name == "GLOSSARY.md":
            text = site_chapter.glossary_page(text)
        if name == "NUMBERS.md":
            text = text.replace("\n\n", '\n\n<span data-foldable></span>\n\n', 1)
        pages[name] = text
    ticked = progress_pages(language)
    same_ticked = progress_pages() if english is not None else None
    pages[site_calc.PAGE] = site_calc.calculators_page()
    pages[site_progress.PAGE] = site_progress.progress_page(ticked, site_progress.accounts_are_open(), same_ticked)
    pages[site_links.PAGE] = site_links.links_page(ticked, same_ticked)
    if site_progress.accounts_are_open():
        pages[site_profile.PAGE] = site_profile.profile_page(ticked, same_ticked)
    pages[site_privacy.PAGE] = site_privacy.privacy_page(site_privacy.owner(), site_progress.accounts_are_open())

    late = {target_name(path) for path in check_hindi.behind()} if english is not None else set()
    out.mkdir()
    for name, text in pages.items():
        page = site_share.with_meta(name, text)
        if english is not None:
            page = site_words.pin_ids(english[name], page)
        if name in late:
            page = after_front_matter(page, behind_note(name))
        (out / name).write_text(page, encoding="utf-8", newline="\n")
    if ASSETS.is_dir():
        skipped = ["_redirects", "_headers", "made-from.json"] + (["hi"] if language == "en" else [])
        shutil.copytree(ASSETS, out / "assets", ignore=shutil.ignore_patterns(*skipped))
        if language == "en":
            for name in ("_redirects", "_headers"):
                shutil.copy(ASSETS / name, out / name)
        else:  # the Hindi site shows its own share pictures, and its scripts speak Hindi
            share = out / "assets" / "share"
            for picture in share.glob("*.jpg"):
                picture.unlink()
            for picture in (share / language).glob("*.jpg"):
                picture.replace(share / picture.name)
            if (share / language).is_dir():
                (share / language).rmdir()
            words = json.dumps(site_words.scripts(), ensure_ascii=False, indent=0)
            (out / "assets" / "words-hi.js").write_text(f"/* Made by tools/build_site.py from hi/words.json. */\nwindow.StarterHindi = {words};\n", encoding="utf-8", newline="\n")
    return pages


def replace_once(text: str, pattern: str, new: str) -> str:
    made, count = re.subn(pattern, lambda _: new, text, count=1, flags=re.M)
    if count != 1:
        raise ValueError(f"mkdocs.yml no longer has a line matching: {pattern}")
    return made


def hindi_config() -> str:
    """The Hindi site's settings: the English ones with the folders, language and labels changed."""
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    site = os.environ.get("SITE_URL", "")
    for key in ("site_description", "copyright"):
        value = re.search(rf"^{key}: (.+)$", config, re.M).group(1)
        config = replace_once(config, rf"^{key}: .+$", f"{key}: {json.dumps(t(value), ensure_ascii=False)}")
    config = replace_once(config, r"^site_url: .+$", f"site_url: {json.dumps(site + 'hi/' if site else '')}")
    config = replace_once(config, r"^docs_dir: .+$", f"docs_dir: {HINDI_OUT.name}")
    config = replace_once(config, r"^site_dir: .+$", "site_dir: site/hi")
    config = replace_once(config, r"^  language: en$", "  language: hi")
    config = replace_once(config, r"^  - assets/words\.js$", "  - assets/words-hi.js\n  - assets/words.js")
    for label in ("Home", "Chapters", "Supporting pages", "Self-interview"):
        config = replace_once(config, rf"^(\s+- ){re.escape(label)}:", re.search(rf"^(\s+- ){re.escape(label)}:", config, re.M).group(1) + t(label) + ":")
    return "# Made by tools/build_site.py from mkdocs.yml. Do not edit: change mkdocs.yml or hi/words.json.\n" + config


def main() -> int:
    SITE = os.environ.get("SITE_URL", "")
    HINDI = check_hindi.HINDI
    if not list((ROOT / "docs").glob("[0-9][0-9]-*.md")):
        print("No chapters found in docs/", file=sys.stderr)
        return 1
    for old in (OUT, HINDI_OUT, ROOT / "site"):  # the builder does not remove pages that no longer exist
        if old.exists():
            shutil.rmtree(old)
    HINDI_CONFIG.unlink(missing_ok=True)
    english = build()
    films = site_films.copy_films(OUT)
    missing = missing_from_nav([name for name in english if name != site_profile.PAGE])
    if missing:
        print("Add these pages to the nav in mkdocs.yml: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Wrote {len(english)} pages and {films} films to {OUT.name}/")
    if SITE:
        both = (HINDI / "README.md").is_file()
        maps = [f"Sitemap: {SITE}sitemap.xml"] + ([f"Sitemap: {SITE}hi/sitemap.xml"] if both else [])
        (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n" + "\n".join(maps) + "\n", encoding="utf-8", newline="\n")
    if not (HINDI / "README.md").is_file():
        print("No Hindi site: there is no hi/ folder")
        return 0
    if not check_hindi.is_complete():
        print("hi/ does not have every page. Run: python tools/check_hindi.py", file=sys.stderr)
        return 1
    report = check_hindi.check(check_hindi.pages())
    if report:
        print("The Hindi pages no longer match the English ones. Run: python tools/check_hindi.py", file=sys.stderr)
        return 1
    build("hi", english)
    if site_words.missing:
        print("hi/words.json has no Hindi for:\n  " + "\n  ".join(json.dumps(m, ensure_ascii=False) for m in site_words.missing), file=sys.stderr)
        return 1
    HINDI_CONFIG.write_text(hindi_config(), encoding="utf-8", newline="\n")
    late = check_hindi.behind()
    print(f"Wrote the Hindi pages and {site_films.copy_films(HINDI_OUT)} Hindi films to {HINDI_OUT.name}/" + (f". Behind the English text, and marked so: {', '.join(late)}" if late else ""))
    site_words.use("en")
    return 0


if __name__ == "__main__":
    sys.exit(main())
