"""Settings of the whole program in one place."""
from pathlib import Path

# --- Which films to download from Wikidata ---------------------------------

FILM_TYPES = ["wd:Q11424", "wd:Q202866", "wd:Q5398426"]    # film, animated film, television series
MAX_FILMS = 10_000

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

# Actors are downloaded separately: only the TOP_CAST most popular ones per film
# (by the number of site links of the actor).
CAST_PROPERTIES = {
    "cast member": "wdt:P161",
    "voice actor": "wdt:P725",
}
TOP_CAST = 5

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

NOUN, VERB, ADJECTIVE = "n", "v", "a"

KEEP_WORD_TAGS = {"NN": NOUN, "VB": VERB, "JJ": ADJECTIVE}
DROP_WORD_TAGS = ("NNP",)
IGNORED_WORDS = {"film", "movie", "series", "episode", "season"}

# --- How similar two meanings are --------------------------------------------

MIN_SIMILARITY = 0.7
SIMILAR_ADJECTIVE_SIMILARITY = 0.5

# --- Files -----------------------------------------------------------------

STORAGE = Path(__file__).parent / "storage"
FILMS_FILE = STORAGE / "films.ttl"
FILMS_LIST = STORAGE / "films.csv"

DESCRIPTIONS_FILE = STORAGE / "descriptions.ttl"    # Wikipedia introductions (ex:extract)
EX = "http://example.org/movies/"                  # our own properties, e.g. EX + "extract"
