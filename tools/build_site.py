"""Assemble the guide's Markdown into one flat folder for MkDocs.

The repository keeps README.md and the supporting pages at the root and the
chapters in docs/. MkDocs needs them in one folder, so this script copies them
into site_src/ and rewrites the internal links to match:

- README.md becomes index.md (the home page);
- "docs/NN-name.md" links on root pages lose the "docs/" prefix;
- "../X.md" links in chapters lose the "../" prefix;
- the LICENSE link points at the licence's own page.

Run from the repository root:  python tools/build_site.py
"""

import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_home  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site_src"
ROOT_PAGES = ["README.md", "NUMBERS.md", "SELF-INTERVIEW.md", "SOURCES.md"]
ASSETS = ROOT / "site-assets"
BACK_LINK = "[Back to the guide](index.md)\n\n"
CHAPTER_FILE = re.compile(r"^(\d\d)-")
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
    "[SOURCES.md]": "[Sources]",
    "[SELF-INTERVIEW.md]": "[Self-interview]",
}


def site_only_edits(name: str, text: str) -> str:
    """Wording that only makes sense on GitHub is changed for the site."""
    for label, words in FILE_LABELS.items():
        text = text.replace(label, words)
    if name == "index.md":
        text = text.replace(" Corrections are welcome through issues and pull requests.", "")
    return text


def material_icons() -> pathlib.Path:
    """Folder of Material Design icons that ships with mkdocs-material."""
    try:
        import material
    except ImportError:
        return pathlib.Path("missing")
    return pathlib.Path(material.__file__).parent / "templates" / ".icons" / "material"


def chapter_page(name: str, text: str, total: int) -> str:
    """Drop the GitHub-only back link and label the page with its chapter number."""
    match = CHAPTER_FILE.match(name)
    if not match:
        return text
    text = text.replace(BACK_LINK, "", 1)
    heading = re.search(r"^# (.+)$", text, re.M)
    title = heading.group(1).strip().replace('"', "'") if heading else name
    front = f'---\ntitle: "{title}"\n---\n\n'
    label = f'<p class="sm-eyebrow">Chapter {int(match.group(1))} of {total}</p>\n\n'
    return front + label + text


def missing_from_nav(names: list[str]) -> list[str]:
    """Pages that exist but are not listed in mkdocs.yml, so they would be unreachable."""
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    return [n for n in names if n not in config]


def main() -> int:
    chapters = sorted((ROOT / "docs").glob("[0-9][0-9]-*.md"))
    if not chapters:
        print("No chapters found in docs/", file=sys.stderr)
        return 1
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    sources = [ROOT / p for p in ROOT_PAGES] + chapters
    for src in sources:
        if not src.is_file():
            print(f"Missing page: {src.name}", file=sys.stderr)
            return 1
        name = target_name(src.name)
        text = src.read_text(encoding="utf-8")
        if name == "index.md":
            text = site_home.build_home(text, material_icons())
        text = site_only_edits(name, rewrite_links(text))
        text = chapter_page(name, text, len(chapters))
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    if ASSETS.is_dir():
        shutil.copytree(ASSETS, OUT / "assets")
    missing = missing_from_nav([target_name(s.name) for s in sources])
    if missing:
        print("Add these pages to the nav in mkdocs.yml: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Wrote {len(sources)} pages to {OUT.name}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
