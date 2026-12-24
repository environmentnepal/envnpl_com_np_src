import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from classify import CATEGORIES, decide  # noqa: E402
from snippets import clean_snippet  # noqa: E402

LABELS = [l.split("\t") for l in (ROOT / "tests/labels.tsv").read_text(encoding="utf-8").splitlines() if l]


@pytest.mark.parametrize("want,source,title", LABELS)
def test_labelled_story(want, source, title):
    d = decide(title, "", source)
    if want == "drop":
        assert d.status == "drop", d
    else:
        assert (d.status, d.category) == ("keep", want)


def test_place_name_never_sets_topic():
    assert decide("Chitwan mayor meets residents", "", "Ratopati English").category is None


def test_policy_is_a_tag():
    d = decide("Government amends forest laws", "Kathmandu.", "Ratopati English")
    assert d.category in CATEGORIES and "Policy" in d.tags


@pytest.mark.parametrize("raw,want", [
    ("Speed up sharing and deepen cooperationThe postQ&A: China and Nepalappeared ", "Speed up sharing and deepen cooperation."),
    ("At least 39 people were killed in China&amp;#39;s north-west, BBC&amp;nbsp;reported.&amp;nbsp;", "At least 39 people were killed in China's north-west, BBC reported."),
    ("Kathmandu. Four months have passed since the flood.But housing is not yet complete.", "Four months have passed since the flood. But housing is not yet complete."),
    ("Too short", ""),
    ("Scientists say global heating was a destabilising factor in collapse of glacier in AugustClimate breakdown probably",
     "Scientists say global heating was a destabilising factor in collapse of glacier in August."),
])
def test_snippet_cleaning(raw, want):
    assert clean_snippet(raw) == want


def test_long_snippet_never_cut_mid_word():
    out = clean_snippet("word " * 80)
    assert len(out) <= 200 and out.endswith("word…")


def test_snippet_same_as_title_is_dropped():
    assert clean_snippet("A headline about the forest", "A headline about the forest") == ""


def test_missing_document_is_not_a_disaster():
    assert decide("Morang Investigation Widens in Missing Land Title Deed Case", "", "Ratopati English").category != "Disasters"


def test_digest_uses_last_full_week():
    from datetime import date, datetime
    from types import SimpleNamespace as Story
    sys.path.insert(0, str(ROOT))
    from digest import weekly
    make = lambda day, cat: Story(date=datetime(2026, 12, day), category=cat, source="X", snippet="s")
    week = weekly([make(22, "Climate"), make(19, "Weather"), make(13, "Weather"), make(12, "Climate"), make(14, "Parks")], date(2026, 12, 24))
    assert week["label"] == "13 to 19 December 2026" and len(week["stories"]) == 2
    assert weekly([]) is None
