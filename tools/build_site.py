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

import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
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

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site_src"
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
        text = text.replace(label, words)
    if name == "index.md":
        text = re.sub(r"^- Rather watch than read\?.*\n", "- Rather watch than read? Each chapter opens with a short film, one to two minutes long.\n", text, flags=re.M)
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


def progress_pages() -> list[tuple[str, str, int, str]]:
    """Every page a reader can mark or tick: (file name, title, chapter number or 0, text)."""
    files = sorted((ROOT / "docs").glob("[0-9][0-9]-*.md")) + [ROOT / site_progress.SELF_INTERVIEW]
    pages = []
    for file in files:
        text = file.read_text(encoding="utf-8")
        pages.append((file.name, site_share.page_title(text), int(file.name[:2]) if file.name[:2].isdigit() else 0, text))
    return pages


def main() -> int:
    chapters = sorted((ROOT / "docs").glob("[0-9][0-9]-*.md"))
    if not chapters:
        print("No chapters found in docs/", file=sys.stderr)
        return 1
    for old in (OUT, ROOT / "site"):  # the builder does not remove pages that no longer exist
        if old.exists():
            shutil.rmtree(old)
    OUT.mkdir()
    sources = [ROOT / p for p in ROOT_PAGES] + chapters
    numbers = (ROOT / "NUMBERS.md").read_text(encoding="utf-8")
    hints = site_glossary.short_forms((ROOT / "GLOSSARY.md").read_text(encoding="utf-8"))
    for src in sources:
        if not src.is_file():
            print(f"Missing page: {src.name}", file=sys.stderr)
            return 1
        name = target_name(src.name)
        text = src.read_text(encoding="utf-8")
        if name == "index.md":
            text = site_home.build_home(text, material_icons())
        text = site_only_edits(name, rewrite_links(text))
        text = site_chapter.chapter_page(name, text, len(chapters), numbers, hints)
        if name == site_progress.SELF_INTERVIEW:
            text = site_progress.page_marker(name) + site_progress.mark_items(text)
        if name == "GLOSSARY.md":
            text = site_chapter.glossary_page(text)
        if name == "NUMBERS.md":
            text = text.replace("\n\n", '\n\n<span data-foldable></span>\n\n', 1)
        (OUT / name).write_text(site_share.with_meta(name, text), encoding="utf-8", newline="\n")
    (OUT / site_calc.PAGE).write_text(site_share.with_meta(site_calc.PAGE, site_calc.calculators_page()), encoding="utf-8", newline="\n")
    (OUT / site_progress.PAGE).write_text(site_share.with_meta(site_progress.PAGE, site_progress.progress_page(progress_pages(), site_progress.accounts_are_open())), encoding="utf-8", newline="\n")
    (OUT / site_links.PAGE).write_text(site_share.with_meta(site_links.PAGE, site_links.links_page(progress_pages())), encoding="utf-8", newline="\n")
    if site_progress.accounts_are_open():
        (OUT / site_profile.PAGE).write_text(site_share.with_meta(site_profile.PAGE, site_profile.profile_page(progress_pages())), encoding="utf-8", newline="\n")
    policy = site_privacy.privacy_page(site_privacy.owner(), site_progress.accounts_are_open())
    (OUT / site_privacy.PAGE).write_text(site_share.with_meta(site_privacy.PAGE, policy), encoding="utf-8", newline="\n")
    if ASSETS.is_dir():
        shutil.copytree(ASSETS, OUT / "assets", ignore=shutil.ignore_patterns("_redirects", "_headers", "made-from.json"))
        for name in ("_redirects", "_headers"):
            shutil.copy(ASSETS / name, OUT / name)
    films = site_films.copy_films(OUT)
    missing = missing_from_nav([target_name(s.name) for s in sources] + [site_calc.PAGE, site_progress.PAGE, site_links.PAGE, site_privacy.PAGE])
    if missing:
        print("Add these pages to the nav in mkdocs.yml: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Wrote {len(list(OUT.glob('*.md')))} pages and {films} films to {OUT.name}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
