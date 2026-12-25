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
    out = build_site.site_chapter.chapter_page("03-first-salary.md", text, 19)
    assert out.startswith('---\ntitle: "Your first salary"\n---')
    assert "Chapter 3 of 19" in out
    assert "Back to the guide" not in out


def test_non_chapter_page_untouched():
    assert build_site.site_chapter.chapter_page("NUMBERS.md", "# The numbers", 19) == "# The numbers"


def test_every_chapter_has_art_facts_and_matching_proofs():
    root = build_site.ROOT
    numbers = (root / "NUMBERS.md").read_text(encoding="utf-8")
    for path in sorted((root / "docs").glob("[0-9][0-9]-*.md")):
        number = int(path.name[:2])
        text = path.read_text(encoding="utf-8")
        assert build_site.site_chapter.site_art.scene(number), path.name
        assert len(build_site.site_chapter.site_figures.FACTS[number]) == 3, path.name
        assert build_site.site_chapter.site_figures.missing_proofs(number, text, numbers) == [], path.name


def test_lead_is_lifted_only_when_it_ends_a_phrase():
    lift = build_site.site_chapter.lift_leads
    assert lift("- **Pay on time.** A missed") == "- **Pay on time**{ .sm-lead } A missed"
    assert lift("- **Start, then raise** with") == "- **Start, then raise** with"


def test_calendar_table_becomes_timeline():
    table = "| When | What |\n|---|---|\n| 31 July | File the return |\n\nAfter."
    out = build_site.site_chapter.timeline(table)
    assert "sm-step__when\">31 July<" in out and "File the return" in out and "| When |" not in out


def test_glossary_hints_mark_first_use_per_section_only():
    glossary = build_site.site_glossary
    hints = glossary.short_forms("- **CTC (cost to company).** All an employer spends. See [Pay](docs/03-first-salary.md).")
    assert hints == {"CTC": "Cost to company. All an employer spends."}
    out = glossary.add_hints("## CTC here\nCTC and CTC, [CTC](x.md).\n## Next\nCTC again", hints)
    assert out.count("<abbr") == 2 and "## CTC here" in out and "[CTC](x.md)" in out


def test_glossary_covers_short_forms_used_in_chapters():
    root = build_site.ROOT
    hints = build_site.site_glossary.short_forms((root / "GLOSSARY.md").read_text(encoding="utf-8"))
    used = {"AIS", "CTC", "EMI", "EPF", "EPFO", "ESI", "FSSAI", "GST", "HRA", "HUID", "IPO", "IRDAI", "KYC", "LLP", "LRS",
            "NPS", "PAN", "PMEGP", "PPF", "RERA", "SEBI", "TCS", "TDS", "UAN", "ULIP", "UPI", "F&O", "EDLI", "RBI", "OTP", "BIS"}
    assert used - set(hints) == set()


def test_pages_the_tools_write_link_to_files_so_the_site_builder_can_check_them():
    import site_calc
    import site_links
    import site_privacy
    import site_profile
    import site_progress

    pages = build_site.progress_pages()
    written = [site_calc.calculators_page(), site_links.links_page(pages), site_privacy.privacy_page("A Books", True),
               site_profile.profile_page(pages), site_progress.progress_page(pages, has_accounts=True).split('<script type="application/json"')[0]]
    for page in written:
        assert 'href="../' not in page and 'src="../' not in page
