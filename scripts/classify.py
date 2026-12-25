"""Shared relevance and topic rules for every source.

decide(title, snippet, source, url) -> Decision(status, category, tags, reason)
  status: "keep", "drop" (not about Nepal / off-topic) or "review" (a person should look)

Topics are scored: a pattern in the title counts three times one in the snippet.
Place names never influence the topic; they only decide relevance and tags.
"""
import re
from collections import namedtuple

Decision = namedtuple("Decision", "status category tags reason")

CATEGORIES = ["Disasters", "Weather", "Climate", "Wildlife & Parks",
              "Forests & Land", "Water & Energy", "Pollution"]

# International outlets: a story must name Nepal (or the Himalaya) to be kept.
GLOBAL_SOURCES = {"Stimson", "UNESCO", "Dialogue Earth", "The Guardian Environment", "Carbon Brief"}

# These send us environment stories only, so an unclear one is worth a look. From general news sites it is not,
# unless the text has at least one of the GREEN words.
GREEN_SOURCES = {"Mongabay Nepal", "Kathmandu Post", "OnlineKhabar", "Nepali Times"} | GLOBAL_SOURCES
GREEN = r"environment\w*|early warning|mountains?|nature|natural|green|sustainab\w+|agricultur\w+|tourism|trek\w*|infrastructure"

# (pattern, weight). Each pattern counts once per field. Order of topics breaks ties.
TOPICS = {
    "Disasters": [
        (r"floods?|flooding|flooded|flash[- ]floods?", 2), (r"landslides?|avalanches?|rock-ice", 3),
        (r"earthquakes?|seismolog\w+", 3), (r"glacial lakes?|glofs?|outburst", 3),
        (r"disasters?|catastroph\w+", 2), (r"bodies|death toll|dead|killed|missing|morgue|victims?|survivors?|deaths?|claims lives|mourning", 2),
        (r"rescue\w*|relief|resettlement|reconstruction|rebuild|recovery|stranded|displace\w+|early warning|evacuat\w+", 2),
        (r"washe[sd]|swept|swe+ps|devastat\w+", 1), (r"wildfires?|massive fire|lightning", 2),
        (r"bridges?|highways?|roads?", 1), (r"bhote\s?koshi|bhoteskoshi", 2)],
    "Weather": [
        (r"cold wave|snowfall", 4), (r"heavy rain\w*|light rain|rainfall|rain|rainy|drizzle", 3), (r"monsoon(?!\s+session)", 3), (r"weather|forecast\w*|dhm|precipitation|outlooks?", 3),
        (r"thunderstorms?|gusty|cyclones?|snowstorms?|low-pressure|winds?", 2), (r"heat|°c|winter", 1), (r"dry spell|parched|drought", 3)],
    "Climate": [
        (r"climate change|climate crisis|global warming|climate breakdown", 4), (r"climate", 3), (r"climate (justice|finance|funding|compensation)", 3), (r"cop[- ]?\d\d", 5),
        (r"loss[- ]and[- ]damage", 4), (r"warming|temperatures?|hottest", 2), (r"emissions?|carbon|net[- ]zero|fossil fuels?", 3),
        (r"el ni(n|ñ)o|la ni(n|ñ)a", 5), (r"glaciers?|mountain agenda", 2), (r"adaptation|adapting", 2)],
    "Wildlife & Parks": [
        (r"tigers?|rhinos?|elephants?|leopards?|wolves|pangolins?|blackbucks?|macaques?|monkeys?|yaks?|hyenas?|big cats?|crows?|kingfisher", 4),
        (r"birds?|birdwatchers?|butterfl\w+|insects?|fish sanctuary|animals?|species|zoos?", 3),
        (r"wildlife|biodiversity|habitats?|poaching|conservation\w*|national parks?|ecosystems?|protected areas?|buffer zones?|wwf", 3),
        (r"invasives?|native (plant|species)|flora", 3)],
    "Forests & Land": [
        (r"forests?|forestry|timber|deforestation|logging|firewood", 4), (r"rhododendron|national flower|jimbu|herbs?", 4),
        (r"land rights?|lands? they|ownership rights|farmers?|natural capital|nature-based|livelihoods", 2),
        (r"excavation|mining|quarr\w+|cable car", 4)],
    "Water & Energy": [
        (r"hydropower|dams?|mega-dams?", 4), (r"power export|energy|electricity", 3), (r"water crisis|drinking water|water resources|water sharing|irrigation", 4),
        (r"rivers?|lakes?|ponds?|wetlands?", 2), (r"water", 1)],
    "Pollution": [
        (r"pollution|polluted|polluting|pollutants?|air quality|smog|haze|brick kilns?", 5), (r"fog", 3), (r"plastic|sewage|wastewater|industrial waste|waste|toxic\w*", 4),
        (r"diesel", 2)],
}

NEPAL = (r"nepal\w*|himalayas?|himalayan|kathmandu|pokhara|tarai|terai|madhesh|bagmati|gandaki|koshi|karnali|lumbini|sudurpaschim|"
         r"everest|sagarmatha|khumbu|sherpas?|annapurna|langtang|bhote\s?koshi|bhoteskoshi|trishuli|narayani|kaligandaki|mahakali|seti|"
         r"prithvi highway|bp highway|bhairahawa|nepalgunj|birgunj|biratnagar|butwal|bharatpur|hetauda|dharan|timure|betrawati|syaprubesi|"
         r"devghat|devighat|guheshwori|panchakund|tinkar|lalbakaiya|budhi gandaki|shuklaphanta|shivapuri|dhm|rsp|pm shah|pm balen|minister khanal")
DISTRICTS = ("Achham|Arghakhanchi|Baglung|Baitadi|Bajhang|Bajura|Banke|Bara|Bardiya|Bhaktapur|Bhojpur|Chitwan|Dadeldhura|Dailekh|Dang|"
             "Darchula|Dhading|Dhankuta|Dhanusha|Dolakha|Dolpa|Dolpo|Doti|Gorkha|Gulmi|Humla|Ilam|Jajarkot|Jhapa|Jumla|Kailali|Kalikot|"
             "Kanchanpur|Kapilvastu|Kaski|Kavre\\w*|Khotang|Lalitpur|Lamjung|Mahottari|Makwanpur|Manang|Morang|Mugu|Mustang|Myagdi|"
             "Nawalparasi|Nuwakot|Okhaldhunga|Palpa|Panchthar|Parbat|Parsa|Pyuthan|Ramechhap|Rasuwa\\w*|Rautahat|Rolpa|Rukum|Rupandehi|Salyan|"
             "Sankhuwasabha|Saptari|Sarlahi|Sindhuli|Sindhupalchowk|Siraha|Solukhumbu|Sunsari|Surkhet|Syangja|Tanahun|Taplejung|Terhathum|Udayapur")
FOREIGN = (r"indian?s?|delhi|mumbai|kolkata|kashmir\w*|china|chinese|pakistan\w*|bangladesh\w*|bhutan\w*|sri lanka\w*|afghanistan\w*|myanmar|"
           r"indonesia\w*|romania|greek|bolivia|brazil|chile\w*|serbian?|europe\w*|eu|us|britain\w*|cairo|egypt|peru\w*|patagonia|indiana|"
           r"botswana|germany|danube|pacific|southern hemisphere|indian ocean|new york")
OFF_TOPIC = (r"weekly photo|daily news briefing|newsletter|member updates|suicide|jumped into|electric car catches fire|setting fire to vehicle|"
             r"catches fire|defen[cs]e priorities|octopuses|banking|body temperature")
WORLD = r"un|global|world"
LOCAL = r"nationwide|buffer zones?|government|provinces?|municipality"
POLICY = r"polic(y|ies)|laws?|ordinance|government|ministry|minister|parliament\w*|committee|treaty|regulations?|tax|budget|buffer zones?"
PLACES = {"Kathmandu": r"kathmandu|guheshwori", "Chitwan": r"chitwan|narayani", "Bardiya": r"bardiya", "Parsa": r"parsa national park|parsa",
          "Langtang": r"langtang", "Rasuwa": r"rasuwa\w*|timure|syaprubesi", "Karnali": r"karnali", "Koshi": r"(?<!bhote )koshi",
          "Everest region": r"everest|khumbu|sagarmatha", "Shuklaphanta": r"shuklaphanta"}
# "flood victims" and similar mean this flood for now. Remove those words before the 2027 monsoon.
FLOOD_EVENT = r"flood[- ](?:victims?|survivors?|affected|hit)|devastating floods?|post-flood|bhote\s?koshi|bhoteskoshi|rasuwa\w*|trishuli|nepal[- ]tibet|betrawati|timure|devighat|august.s flood"


HAZARD = (r"floods?|flooding|flooded|landslides?|avalanches?|rock-ice|earthquakes?|quake|seismolog\w+|glacial lakes?|glofs?|outburst|disasters?|"
          r"catastroph\w+|bhote\s?koshi|bhoteskoshi|rasuwa\w*|\w*fires?|lightning|storms?|devastat\w+|swept|washe[sd]|parched|monsoon(?!\s+session)|morgue")


def _has(pattern, text, flags=re.I):
    return re.search(rf"(?<!\w)(?:{pattern})(?!\w)", text, flags)


def score(title, snippet):
    out = {}
    for topic, rules in TOPICS.items():
        out[topic] = sum(w * (3 if _has(p, title) else 1 if _has(p, snippet) else 0) for p, w in rules)
    if not _has(HAZARD, f"{title} {snippet}"):
        out["Disasters"] = 0  # "missing" or "dead" alone is not a disaster story
    return out


def is_nepal(text):
    return bool(_has(NEPAL, text) or _has(DISTRICTS, text, 0))


def tags_for(text):
    tags = [name for name, p in PLACES.items() if _has(p, text)]
    if _has(FLOOD_EVENT, text) and _has(r"floods?|flooding|disaster|bodies|missing|victims?|glacier", text):
        tags.append("Bhote Koshi flood")
    if _has(POLICY, text):
        tags.append("Policy")
    return tags


def decide(title, snippet="", source="", url=""):
    if snippet.strip().lower() == title.strip().lower():
        snippet = ""
    text = f"{title} {snippet}"
    scores = score(title, snippet)
    category = max(CATEGORIES, key=lambda c: scores[c])
    tags = tags_for(text)
    if _has(OFF_TOPIC, title):
        return Decision("drop", None, tags, "not an environment story")
    if scores[category] == 0:
        if is_nepal(text) and (source in GREEN_SOURCES or _has(GREEN, text)):
            return Decision("review", None, tags, "no clear topic")
        return Decision("drop", None, tags, "no Nepal link and no clear topic")
    if is_nepal(title):
        return Decision("keep", category, tags, "names Nepal in the headline")
    foreign = _has(FOREIGN, title)
    if is_nepal(snippet):
        if foreign or source in GLOBAL_SOURCES:
            return Decision("review", category, tags, "Nepal only mentioned in passing")
        return Decision("keep", category, tags, "names Nepal in the summary")
    if foreign and source not in GLOBAL_SOURCES and _has(LOCAL, title):
        return Decision("review", category, tags, "local story with a foreign link?")
    if foreign or source in GLOBAL_SOURCES:
        return Decision("drop", None, tags, "not about Nepal")
    if source != "Mongabay Nepal" and _has(WORLD, title):
        return Decision("review", category, tags, "world story, no place named")
    # Nepali outlet, no place named: local by default for disasters and weather only.
    if source == "Mongabay Nepal" or category in ("Disasters", "Weather") or _has(LOCAL, title):
        return Decision("keep", category, tags, "local story from a Nepal source")
    return Decision("review", category, tags, "no place named")
