"""Finds the films that fit the description of the user."""
import json
from dataclasses import dataclass
from functools import lru_cache

import config
from text_analysis import keywords
from wordnet import set_similarity, synset_by_name, synsets_of


@dataclass
class Film:
    id: str                        # e.g. Q103569
    name: str
    year: int | None
    kind: str                      # film, animated film or television series
    genres: list[str]
    parts: dict                    # {"theme": [synsets], "intro": [...], "plot": [...]}


@dataclass
class Recommendation:
    film: Film
    score: float                   # from 0 to 1


@lru_cache(maxsize=1)
def load_films() -> list[Film]:
    """Reads the profiles of all the films (once)."""
    synsets = {}
    films = []
    for id, profile in json.load(open(config.PROFILES_JSON_FILE)).items():
        parts = {part: [synsets.setdefault(name, synset_by_name(name)) for name in profile[part]]
                 for part in config.PROFILE_PART_WEIGHTS}
        films.append(Film(id, profile["name"], profile["year"], profile["kind"], profile["genres"], parts))
    return films


def recommend(description: str, count: int = config.NUMBER_OF_RECOMMENDATIONS) -> list[Recommendation]:
    """The `count` films that fit the description best, the best first."""
    query = synsets_of(keywords(description))
    if not query:
        return []
    scored = [Recommendation(film, score(query, film)) for film in load_films()]
    scored.sort(key=lambda recommendation: -recommendation.score)
    return scored[:count]


def score(query: list, film: Film) -> float:
    """The weighted mean of how well the theme, the introduction and the plot of the film fit the query.

    A part that is empty (a film without a plot) is left out, so the film is not punished for it.
    """
    weights = {part: weight for part, weight in config.PROFILE_PART_WEIGHTS.items() if film.parts[part]}
    if not weights:
        return 0.0
    return sum(weight * set_similarity(query, film.parts[part]) for part, weight in weights.items()) / sum(weights.values())
