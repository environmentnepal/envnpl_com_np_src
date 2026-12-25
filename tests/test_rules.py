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


def test_monsoon_session_is_not_weather():
    # "Monsoon session" is a sitting of parliament, not the rainy season; the rest of the headline still sorts it.
    d = decide("Monsoon session passes forest bill", "", "Ratopati English")
    assert d.category == "Forests & Land" and d.category != "Weather"
    assert decide("Five Bills Registered in Federal Parliament After Monsoon Session End", "", "Ratopati English").status == "drop"


sys.path.insert(0, str(ROOT))
from datetime import date, datetime  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from digest import weekly  # noqa: E402

TODAY = date(2026, 12, 24)


def story(day, topic, title="", source="X", month=12, **extra):
    return SimpleNamespace(date=datetime(2026, month, day), category=topic, title=title, source=source, snippet="s", **extra)


def test_digest_uses_last_full_week():
    week = weekly([story(22, "Climate"), story(19, "Weather"), story(13, "Weather"), story(12, "Climate"), story(14, "Parks")], TODAY)
    assert week["label"] == "13 to 19 December 2026" and len(week["stories"]) == 2
    assert weekly([]) is None


def test_digest_marked_story_wins():
    week = weekly([story(19, "Weather"), story(18, "Weather"), story(14, "Climate", "Pick me", top_story="yes")], TODAY)
    assert week["lead"].title == "Pick me" and [t for t, _ in week["groups"]] == ["Weather"]


def test_digest_prefers_story_covered_by_most_publishers():
    week = weekly([story(19, "Weather", "Light rain"), story(18, "Weather", "Cold wave"),
                   story(15, "Wildlife & Parks", "Tiger census finds record numbers in Bardiya", "A"),
                   story(14, "Wildlife & Parks", "Record tiger numbers found by Bardiya census", "B")], TODAY)
    assert week["lead"].category == "Wildlife & Parks"


def test_digest_topic_does_not_lead_three_weeks_running():
    old = [story(1, "Disasters"), story(8, "Disasters")]
    week = [story(14, "Disasters"), story(15, "Disasters"), story(16, "Disasters"), story(14, "Climate"), story(15, "Climate")]
    assert weekly(old + week, TODAY)["lead"].category == "Climate"
    assert weekly(old + week[:4], TODAY)["lead"].category == "Disasters"


def test_banner_follows_topic_and_can_be_chosen():
    from classify import CATEGORIES as topics
    from photos import BY_TOPIC, PHOTOS, banner
    assert set(BY_TOPIC) == set(topics)
    for names in BY_TOPIC.values():
        for name in names:
            assert (ROOT / f"themes/environmentnepal/static/img/{name}.jpg").exists()
            assert PHOTOS[name]["by"] and PHOTOS[name]["licence"].startswith("CC BY-SA")
    assert banner(weekly([story(14, "Pollution")], TODAY))["name"] == "kiln"
    assert banner(weekly([story(14, "Pollution", banner="rara")], TODAY))["name"] == "rara"
    pair = [banner(weekly([story(d, "Disasters")], TODAY))["name"] for d in (8, 15)]
    assert len(set(pair)) == 2


def test_general_politics_is_not_sent_for_review():
    assert decide("Foreign Minister Khanal meets injured Nepali peacekeepers in Israel", "", "The Annapurna Express").status == "drop"
    assert decide("Nepal urges global action to connect mountain-to-sea early warning system", "", "The Annapurna Express").status == "review"


def test_snippet_never_over_limit():
    raw = "Families gathered at the edge of the forest to say goodbye while officials read out names " * 3 + "in AugustThe next part"
    assert 0 < len(clean_snippet(raw)) <= 200


def test_daily_checks(tmp_path):
    from daily import problem
    good = "---\nTitle: T\nDate: 2026-12-01 10:00\nCategory: Climate\nSource: X\nSource_URL: https://x.org/a\nSlug: t\nSnippet: s\n---\n"
    f = tmp_path / "a.md"
    for text, ok in [(good, True), (good + "\nWhole article", False), (good.replace("Climate", "climate"), False), (good.replace("https://x.org/a", ""), False)]:
        f.write_text(text)
        assert (problem(f) is None) == ok


@pytest.mark.parametrize("raw,want", [("December 24, 2026", "2026-12-24"), ("Oct. 17, 2026, 4:55 a.m.", "2026-10-17"),
                                      ("2026-11-25T18:36:31+05:45", "2026-11-25"), ("Thu, 24 Dec 2026 11:22:33 +0000", "2026-12-24")])
def test_dates(raw, want):
    from scraper import parse_date
    assert parse_date(raw).strftime("%Y-%m-%d") == want


def test_collections():
    from packages import BY_NAME, arrange, belongs
    monsoon, cop = BY_NAME["Monsoon 2026"], BY_NAME["COP31 and climate justice"]
    good = story(27, "Disasters", "Monsoon Causes Floods and Landslides Across Nepal, Resulting in 21 Deaths", month=9)
    assert belongs(good, monsoon)
    assert not belongs(story(3, "Weather", "Heavy rain likely in six provinces as monsoon persists in Nepal", month=9), monsoon)
    assert not belongs(story(3, "Weather", "Monsoon returns", month=12), monsoon)
    assert not belongs(story(20, "Forests & Land", "Monsoon session passes forest bill", month=9), monsoon)
    assert belongs(story(23, "Climate", "COP31 concludes without agreement", month=11), cop)
    first, rest = arrange([good, story(28, "Disasters", "10 dead, 1 missing in Baglung landslide", month=9)], monsoon)
    assert first == [good] and len(rest) == 1


def test_report_names_current_and_next_digest():
    from daily import digest_report
    lines = "\n".join(digest_report(date(2026, 12, 24)))
    assert "13 to 19 December 2026" in lines and "Flood Victims' Resettlement" in lines
    assert "Next digest" in lines


def test_new_top_story_replaces_the_old_one(tmp_path, monkeypatch):
    import review
    from news_files import read, write
    for name, day in (("Old pick", "2026-12-20"), ("New pick", "2026-12-26"), ("Last week", "2026-12-19")):
        write(tmp_path / f"{name}.md", {"Title": name, "Date": f"{day} 08:00", "Top_Story": "yes"}, "")
    monkeypatch.setattr(review, "NEWS", tmp_path)
    review.top("New pick")
    marked = {p.stem for p in tmp_path.glob("*.md") if read(p)[0].get("Top_Story")}
    assert marked == {"New pick", "Last week"}


def test_headline_search_ignores_odd_spaces_and_quotes():
    from review import plain
    assert plain("Minister Gurung seeks") in plain("Home Minister\u00a0Gurung  seeks updates")
    assert plain("Nepal's \"new\" plan") == plain("Nepal’s “new” plan")
