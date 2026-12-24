"""Clean publisher snippets: readable, never cut mid-word, at most 200 characters."""
import html
import re

LIMIT = 200


def clean_snippet(raw, title="", limit=LIMIT):
    text = raw or ""
    for _ in range(3):  # some feeds escape entities twice
        text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[\u200b\u200e\ufeff]", "", text).replace("\xa0", " ")
    text = re.split(r"The post\s*(?=\S.*(?:appeared|$))", text)[0] if re.search(r"The post.*(appeared|$)", text) and "The post" in text else text
    text = re.sub(r"^\s*[A-Z][\w ,]{2,40}\s+—\s+", "", text)                 # KATHMANDU — 
    text = re.sub(r"^\s*[A-Z][a-z]+\.\s*(?=[A-Z])", "", text)                    # Kathmandu. 
    text = re.sub(r"(?<=[a-z]{2})([.!?])(?=[A-Z])", r"\1 ", text)                 # "end.Next"
    text = re.sub(r"\s+", " ", text).strip()
    glued = re.search(r"(?<=[a-z0-9])(?<!Mc)(?<!Mac)(?=[A-Z][a-z])", text[60:])     # "...in AugustClimate..."
    if glued:
        text = text[:60 + glued.start()] + "."  # the Guardian runs its standfirst into the article text
        if len(text) <= limit:
            return text
    if not text or text.lower() == title.strip().lower() or len(text) < 25:
        return ""
    complete = len(raw or "") < limit - 2 and text[-1] in ".!?’”\"'"
    if complete and len(text) <= limit:
        return text
    if len(text) <= limit and len(raw or "") < 145 and text[-1].isalnum():
        return text + "."
    cut = text[:limit]
    ends = [m.end() for m in re.finditer(r"[a-z)’”%0-9]{2}[.!?][’”\"]?(?=\s|$)", cut)]
    if ends and ends[-1] >= 70:
        return cut[:ends[-1]].strip()
    if len(cut) == limit:
        cut = cut[:limit - 1]
    cut = cut.rsplit(" ", 1)[0].rstrip(" ,;:—–-(")
    return cut + "…" if len(cut) >= 25 else ""
