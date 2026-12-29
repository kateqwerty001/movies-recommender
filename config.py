"""Settings of the whole program in one place."""
from pathlib import Path

# --- Which films to download from Wikidata ---------------------------------

FILM_TYPE_NAMES = {"wd:Q11424": "film", "wd:Q202866": "animated film", "wd:Q5398426": "television series"}
MAX_FILMS_TO_DOWNLOAD = 10_000

# --- Which properties to download ------------------------------------------

STORY_PROPERTIES = {
    "genre": "wdt:P136",
    "main subject": "wdt:P921",
    "narrative location": "wdt:P840",
    "fictional universe": "wdt:P1434",
    "set in period": "wdt:P2408",
    "set in environment": "wdt:P8411",
    "characters": "wdt:P674",
}

PEOPLE_PROPERTIES = {
    "director": "wdt:P57",
    "screenwriter": "wdt:P58",
    "producer": "wdt:P162",
    "composer": "wdt:P86",
}

# Only the CAST_MEMBERS_PER_FILM most popular actors of a film are kept.
CAST_PROPERTIES = {
    "cast member": "wdt:P161",
    "voice actor": "wdt:P725",
}
CAST_MEMBERS_PER_FILM = 5

GENERAL_PROPERTIES = {
    "original language": "wdt:P364",
    "country of origin": "wdt:P495",
    "production company": "wdt:P272",
    "series": "wdt:P179",
    "media franchise": "wdt:P8345",
    "filming location": "wdt:P915",
    "colour": "wdt:P462",
}

# --- Which words to take from a text ---------------------------------------

PART_OF_SPEECH_BY_TAG = {"NN": "n", "VB": "v", "JJ": "a"}
TAGS_OF_PROPER_NAMES = ("NNP",)
IGNORED_WORDS = {"film", "movie", "series", "episode", "season"}

# --- How similar two meanings are --------------------------------------------

INFORMATION_CONTENT_FILE = "ic-brown.dat"
MIN_SIMILARITY_OF_NOUNS_AND_VERBS = 0.956
SIMILARITY_OF_SIMILAR_ADJECTIVES = 0.066
SIMILARITY_OF_PART_AND_WHOLE = 0.066

# --- Film profiles ----------------------------------------------------------

THEME_PROPERTY_NAMES = ["genre", "main subject", "narrative location", "fictional universe", "set in period", "set in environment"]
SYNSETS_PER_PROFILE_PART = {"theme": 30, "intro": 30, "plot": 30}
MAX_SHARE_OF_FILMS_WITH_SAME_SYNSET = 0.05
NAME_ENDINGS_TO_CUT = (" television series", " series", " films", " film")

# --- Recommendations --------------------------------------------------------

NUMBER_OF_RECOMMENDATIONS = 5
PROFILE_PART_WEIGHTS = {"theme": 0.281, "intro": 0.290, "plot": 0.429}

# --- Users ------------------------------------------------------------------

SYNSETS_IN_USER_PROFILE = 150
WEIGHT_OF_QUERY = 0.3
WEIGHT_OF_LIKED_FILMS = 0.5
WEIGHT_OF_DISLIKED_FILMS = 0.2
MIN_TRUST_OF_FRIEND = 0.1
MAX_FRIENDS = 3

# --- Files -----------------------------------------------------------------

STORAGE = Path(__file__).parent / "storage"
FILMS_GRAPH_FILE = STORAGE / "films.ttl"
FILMS_CSV_FILE = STORAGE / "films.csv"

DESCRIPTIONS_GRAPH_FILE = STORAGE / "descriptions.ttl"
OUR_NAMESPACE = "http://example.org/movies/"
PROFILES_JSON_FILE = STORAGE / "profiles.json"
USERS_NAMESPACE = "http://example.org/users/"
USERS_GRAPH_FILE = STORAGE / "users.ttl"
