import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import packages
import seo
from digest import news_only, weekly
from photos import PHOTOS, banner

AUTHOR = 'environmentnepal'
SITENAME = 'EnvironmentNEPAL'
SITEURL = "https://environmentnepal.com.np"
THEME = "themes/environmentnepal"

PATH = "content"
STATIC_PATHS = ['images', 'static']


TIMEZONE = 'Asia/Kathmandu'

DEFAULT_LANG = 'en'

SUMMARY_MAX_LENGTH = 50  # Optional: Limits auto-generated summaries to 50 words
DEFAULT_METADATA = {'summary': 'No summary available'}


# Feed generation is usually not desired when developing
FEED_ALL_ATOM = 'feeds/all.atom.xml'
FEED_ALL_RSS = 'feeds/all.rss.xml'
CATEGORY_FEED_RSS = 'feeds/{slug}.rss.xml'
FEED_MAX_ITEMS = 50
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

# Blogroll
LINKS = (
    ("Web Archive", "https://web.archive.org/web/20250000000000*/environmentnepal.com.np"),
    ("Pelican", "https://getpelican.com/"),
)

# Social widget
SOCIAL = (

)

NEWEST_FIRST_ARCHIVES = True


DEFAULT_PAGINATION = 25
PAGINATED_TEMPLATES = {'archives': 25, 'category': 25, 'tag': 25}
DIRECT_TEMPLATES = ['index', 'archives', 'digest', 'collections', '404']
AUTHOR_SAVE_AS = ''

JINJA_FILTERS = {'news_only': news_only, 'weekly': weekly, 'banner': banner, 'headline_only': seo.headline_only}
JINJA_GLOBALS = {'COLLECTIONS': packages.COLLECTIONS, 'COLLECTION': packages.BY_NAME, 'arrange': packages.arrange, 'PHOTO': PHOTOS}
PLUGINS = [packages, seo]
TAG_FEED_RSS = 'feeds/tag-{slug}.rss.xml'
TOPICS = [('Disasters', 'disasters'), ('Weather', 'weather'), ('Climate', 'climate'), ('Wildlife & Parks', 'wildlife-parks'),
          ('Forests & Land', 'forests-land'), ('Water & Energy', 'water-energy'), ('Pollution', 'pollution')]
