"""Every page needs its own description and an up-to-date share picture."""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import share_cards  # noqa: E402
import site_calc  # noqa: E402
import site_share  # noqa: E402


def test_every_page_has_a_description_and_picture():
    titles = share_cards.titles()
    assert set(titles) == set(site_share.DESCRIPTIONS)
    assert site_share.missing_pictures(titles) == []


def test_descriptions_are_unique_and_fit_a_search_result():
    texts = list(site_share.DESCRIPTIONS.values())
    assert len(set(texts)) == len(texts)
    assert [t for t in texts if not 80 <= len(t) <= 160] == []


def test_front_matter_is_added_or_extended():
    fresh = site_share.with_meta("SOURCES.md", "# Sources\n\nText")
    assert fresh.startswith("---\ndescription: ") and 'share_title: "Sources"' in fresh and fresh.endswith("# Sources\n\nText")
    joined = site_share.with_meta("09-tax.md", '---\ntitle: "Tax planning"\n---\n\n# Tax planning\n')
    assert joined.count("---\n") == 2 and 'title: "Tax planning"\n' in joined and 'share: "09-tax"' in joined


def test_calculators_are_placed_in_real_chapters():
    for calc in site_calc.CALCULATORS.values():
        assert (ROOT / "docs" / f"{calc.chapter}.md").is_file()
    assert {p.kind for p in site_calc.IN_CHAPTERS.values()} == set(site_calc.CALCULATORS)
    page = site_calc.calculators_page()
    assert all(page.count(f'data-calc="{kind}"') == 1 for kind in site_calc.CALCULATORS)
