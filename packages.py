"""Collections: old and new stories on one subject, gathered on one page.

New stories join by themselves when they match. To add a collection, add an entry here.
  match   words to look for in the headline (and summary, when "summary" is True)
  skip    headlines to leave out
  since / until   optional dates
  start   parts of headlines to show first, under "Start here"
The Bhote Koshi flood collection uses the tag stored in each story, so it has no "match".
"""
import re
from datetime import date

ROUTINE = r"likely|forecast (in|for|across)|threat shifts|rain alert|(remains|stays) active|heavy rain possible|risk shrinks|monsoon (persists|holds|focus)|stays south|adds to nepal|unsettles|keeps nepal|monsoon influence|terai heat|face 36|gusty winds to hit|as monsoon (intensifies across|persists)|next three days|nepal and china|tunnel|missing loved|earthquakes|climate crisis"

COLLECTIONS = [
    dict(name="Bhote Koshi flood", title="Bhote Koshi flood",
         intro="The August 2026 disaster on the Nepal-Tibet border and its aftermath.", start=[]),
    dict(name="COP31 and climate justice", title="COP31 and climate justice",
         intro="What Nepal asked for at the UN climate talks, what it got, and the wider argument over who pays for climate damage. Includes COP30.",
         match=r"cop[- ]?3\d|climate (justice|finance|funding|compensation|summit|talks|diplomacy)|loss[- ]and[- ]damage", skip=r"newsletter",
         start=["The deal didn", "five key messages", "only covers 0.7%"]),
    dict(name="Monsoon 2026", title="Monsoon 2026",
         intro="The season from its late start to its late end: forecasts, floods and landslides. Daily weather bulletins are left out.",
         match=r"monsoon(?!\s+session)|landslides?|heavy rain|rainy|cyclone|flash floods?|kaligandaki|budhi gandaki|lalbakaiya|flood risk|flood and erosion", skip=ROUTINE, since=date(2026, 5, 15), until=date(2026, 10, 31),
         without="Bhote Koshi flood", start=["12 days later than average", "Resulting in 21 Deaths", "unusually rainy spring"]),
    dict(name="Glaciers and glacial lakes", title="Glaciers and glacial lakes",
         intro="Shrinking ice, growing lakes and the floods they can cause across the Himalaya.",
         match=r"glaci\w*|glofs?|cryosphere", start=["$49.94 million", "growing glacier risks", "probably weakened glacier"]),
    dict(name="Hydropower and dams", title="Hydropower and dams",
         intro="Nepal's bet on its rivers: the projects, the people and wildlife in their path, and what the flood changed.",
         match=r"hydropower|dams?|mega-dams?|power (export|cuts)|energy", skip=r"AI or the climate crisis|bhutan",
         start=["future of mega-dams", "hydropower-first strategy", "want it on the ballot"]),
    dict(name="Living with wildlife", title="Living with wildlife",
         intro="Tigers, elephants and monkeys near farms and villages, and the ideas being tried to keep both sides safe.",
         match=r"human-wildlife|attacks?|trample|monkeys?|macaques?|problem.? tigers|scent marking|tiger-warning|monkey-damage", topic="Wildlife & Parks",
         start=["monkey-damage claims", "help prevent tiger attacks", "park for ‘problem’ tigers as"]),
    dict(name="Tigers, rhinos and elephants", title="Tigers, rhinos and elephants",
         intro="How Nepal's best-known animals are doing, and what protecting them involves.",
         match=r"tigers?|rhinos?|elephants?", topic="Wildlife & Parks",
         start=["drive tiger recovery, but new", "save a species", "better lives for captive"]),
]
BY_NAME = {c["name"]: c for c in COLLECTIONS}


def belongs(article, c):
    if "match" not in c or not getattr(article, "source", ""):
        return False
    title, day = str(article.title), article.date.date()
    if c.get("since") and day < c["since"] or c.get("until") and day > c["until"]:
        return False
    if c.get("topic") and str(article.category) != c["topic"]:
        return False
    if c.get("without") in [str(t) for t in getattr(article, "tags", [])]:
        return False
    if c.get("skip") and re.search(c["skip"], title, re.I):
        return False
    return bool(re.search(rf"(?<!\w)(?:{c['match']})(?!\w)", title, re.I))


def arrange(articles, c):
    """(stories to start with, the rest newest first)"""
    articles = sorted(articles, key=lambda a: a.date, reverse=True)
    for a in articles:
        a.month_key = a.date.strftime("%Y-%m")
    first = []
    for part in c["start"]:
        first += [a for a in articles if part.lower() in str(a.title).replace("’", "'").lower() or part.lower() in str(a.title).lower()][:1]
    return first, [a for a in articles if a not in first]


def add_to(generator):
    """Give each collection a page, by adding it to the site's tags while building."""
    from pelican.urlwrappers import Tag
    for c in COLLECTIONS:
        stories = [a for a in generator.articles if belongs(a, c)]
        if stories:
            generator.tags[Tag(c["name"], generator.settings)] = stories
    generator.context["tags"] = sorted(generator.tags.items(), key=lambda t: t[0].name)


def register():
    from pelican import signals
    signals.article_generator_finalized.connect(add_to)
