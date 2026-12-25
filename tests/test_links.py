"""The 'Where to do this' links must follow one shape and go to safe, clean addresses."""

import pathlib
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402
import site_links  # noqa: E402

SAMPLE = """# T

## Where to do this

**Open an account**

Have your PAN ready.

- [Bank: plain account](https://www.bank.example/open?type=1): No minimum balance
- [Other](https://other.example/)

## Next

- [Not a job](https://no.example/)
"""
TRACKING = {"utm_source", "utm_medium", "utm_campaign", "gclid", "fbclid", "ref", "referral", "affid", "aff_id"}


def all_jobs():
    return [(name, job) for name, _, number, text in build_site.progress_pages() if number for job in site_links.read_jobs(text)]


def test_a_section_is_read_and_shown_with_the_site_address():
    [job] = site_links.read_jobs(SAMPLE)
    assert (job.title, job.note, len(job.links)) == ("Open an account", "Have your PAN ready.", 2)
    shown = site_links.show_section(SAMPLE)
    assert 'rel="noopener"' in shown and ">bank.example<" in shown and "## Next" in shown and "- [Not a job]" in shown


@pytest.mark.parametrize("bad", ["- [Bank](http://plain.example/)", "- Bank without a link", "Two\n\nnotes\n\n- [A](https://a.example/)"])
def test_a_line_that_does_not_fit_is_an_error(bad):
    with pytest.raises(ValueError):
        site_links.read_jobs(f"## Where to do this\n\n**Job**\n\n{bad}\n")


def test_links_are_clean():
    for name, job in all_jobs():
        for link in job.links:
            query = {key.lower() for key in parse_qs(urlsplit(link.url).query)}
            assert not query & TRACKING, (name, link.url)


def test_job_anchors_are_unique_on_the_page_that_gathers_them():
    anchors = [job.anchor for _, job in all_jobs()]
    assert len(set(anchors)) == len(anchors)
