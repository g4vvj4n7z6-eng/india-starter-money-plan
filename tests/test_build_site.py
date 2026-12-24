import importlib.util
import pathlib

SPEC = importlib.util.spec_from_file_location(
    "build_site", pathlib.Path(__file__).resolve().parent.parent / "tools" / "build_site.py"
)
build_site = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_site)


def test_root_page_chapter_link_loses_docs_prefix():
    assert build_site.rewrite_links("[Tax](docs/09-tax.md)") == "[Tax](09-tax.md)"


def test_chapter_link_to_readme_becomes_index():
    assert build_site.rewrite_links("[Back](../README.md)") == "[Back](index.md)"


def test_anchor_is_kept():
    text = "[Worked](../NUMBERS.md#travel-and-foreign-money)"
    assert build_site.rewrite_links(text) == "[Worked](NUMBERS.md#travel-and-foreign-money)"


def test_same_page_anchor_and_web_links_untouched():
    text = "[Up](#children) and [RBI](https://www.rbi.org.in/)"
    assert build_site.rewrite_links(text) == text


def test_licence_link_points_to_licence_page():
    assert build_site.rewrite_links("[CC BY 4.0](LICENSE)") == f"[CC BY 4.0]({build_site.LICENCE_URL})"


def test_github_only_wording_dropped_from_home():
    text = "Text is released under CC BY 4.0. Corrections are welcome through issues and pull requests."
    assert build_site.site_only_edits("index.md", text) == "Text is released under CC BY 4.0."


def test_file_name_labels_become_words():
    text = "Worked figures are in [NUMBERS.md](NUMBERS.md#x)."
    assert build_site.site_only_edits("09-tax.md", text) == "Worked figures are in [The numbers](NUMBERS.md#x)."


def test_chapter_page_keeps_title_and_gets_label():
    text = "# Your first salary\n\n[Back to the guide](index.md)\n\nBody."
    out = build_site.chapter_page("03-first-salary.md", text, 19)
    assert out.startswith('---\ntitle: "Your first salary"\n---')
    assert "Chapter 3 of 19" in out
    assert "Back to the guide" not in out


def test_non_chapter_page_untouched():
    assert build_site.chapter_page("NUMBERS.md", "# The numbers", 19) == "# The numbers"
