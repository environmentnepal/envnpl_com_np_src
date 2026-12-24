"""Home page banner photos. Only CC BY-SA photos from Wikimedia Commons, always shown with a credit.

The banner follows the digest's lead topic; topics with several photos rotate week by week.
To choose one yourself, add "Banner: <name>" to the lead story's file, for example "Banner: imja".
Licences and photographers were checked on each photo's Commons page on 24 December 2026.
"""
COMMONS = "https://commons.wikimedia.org/wiki/File:"


def _photo(name, file, place, alt, by, version, position="50% 50%", change="resized"):
    return dict(name=name, src=f"theme/img/{name}.jpg", page=COMMONS + file, place=place, alt=alt, by=by, position=position, change=change,
                licence=f"CC BY-SA {version}", licence_url=f"https://creativecommons.org/licenses/by-sa/{version}/")


PHOTOS = {p["name"]: p for p in [
    _photo("phoksundo", "Phoksundo,_Dolpo,_Nepal.JPG", "Phoksundo Lake, Dolpo", "Phoksundo Lake ringed by dark slopes and a snow-dusted peak", "Wimbex", "3.0", "50% 38%"),
    _photo("kali-gandaki", "GandakiPineForest.JPG", "Gandaki River between Kalopani and Tukuche", "A wide grey river between pine-covered slopes, with snow peaks behind", "Arne Hückelheim", "3.0", "50% 60%"),
    _photo("marpha", "Kali_Gandaki_River_near_Marpha,_Mustang,_Nepal.jpg", "Kali Gandaki River near Marpha, Mustang", "A broad stony riverbed below dry mountains", "Saddam19", "4.0", "50% 60%", "cropped"),
    _photo("imja", "Imja_Lake_and_Glacier.jpg", "Imja Lake and Imja Glacier, Khumbu", "Ice floating on a grey glacial lake below cloud-covered peaks", "Daniel Alton Byers", "3.0", "50% 45%"),
    _photo("imja-wide", "An_overview_of_Imja_Tsho_showing_lake_outlet_channel,_ponds,_ablation_valley.jpg", "Imja Lake, Khumbu", "A glacial lake among bare moraines and snow peaks", "Sharad Joshi", "3.0", "50% 40%"),
    _photo("rain", "When_it_rains_in_Kathmandu.jpg", "Rain over Kathmandu", "A curtain of rain falling on a city among blue hills", "Yugesh Pandey", "4.0"),
    _photo("kiln", "Air_pollution3.jpg", "Brick kiln in Mahalaxmi, Lalitpur", "Black smoke from a brick kiln chimney crossing an orange sun", "Janak Bhatta", "4.0", "72% 60%", "cropped"),
    _photo("pitta", "Indian_pitta_at_Parsa_National_Park.jpg", "Indian pitta, Parsa National Park", "A buff and green bird singing on a branch", "Mildeep", "4.0", "76% 50%", "cropped"),
    _photo("bardiya", "Bardiya_National_Park.jpg", "Bardiya National Park", "A forest road at first light", "Sanoj-photography", "3.0", "50% 60%", "cropped"),
    _photo("rara", "Rara_Lake.jpg", "Rara Lake", "A lakeside camp below snow-topped ridges", "Ajay Rana Bhat", "3.0", "50% 40%"),
    _photo("chitwan", "Chitwan_National_Park.jpg", "Chitwan National Park", "Sunset over wetland grass", "Binaya marahatha", "4.0"),
]}

BY_TOPIC = {
    "Disasters": ["kali-gandaki", "marpha"],
    "Climate": ["imja", "imja-wide"],
    "Weather": ["rain"],
    "Wildlife & Parks": ["pitta", "chitwan"],
    "Forests & Land": ["bardiya"],
    "Water & Energy": ["rara", "phoksundo"],
    "Pollution": ["kiln"],
}


def banner(week):
    """The photo for a digest week (or the default when there is none)."""
    if not week:
        return PHOTOS["phoksundo"]
    chosen = str(getattr(week["lead"], "banner", "")).strip()
    if chosen in PHOTOS:
        return PHOTOS[chosen]
    names = BY_TOPIC.get(str(week["lead"].category), ["phoksundo"])
    return PHOTOS[names[week["start"].toordinal() // 7 % len(names)]]
