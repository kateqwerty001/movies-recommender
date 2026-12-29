"""Finds the films that fit the description of the user."""
import json
from dataclasses import dataclass
from functools import lru_cache

from nltk.corpus.reader.wordnet import Synset

import config
from text_analysis import keywords
from wordnet import similarity, synset_by_name, synsets_of


@dataclass
class Film:
    name: str
    year: int | None
    kind: str                      # film, animated film or television series
    genres: list[str]
    parts: dict                    # {"theme": {synsets}, "intro": {...}, "plot": {...}}


@dataclass
class Recommendation:
    film: Film
    score: float


@lru_cache(maxsize=1)
def load_films() -> list[Film]:
    """Reads the profiles of all the films (once)."""
    synsets = {}
    films = []
    for profile in json.load(open(config.PROFILES_JSON_FILE)).values():
        parts = {part: frozenset(synsets.setdefault(name, synset_by_name(name)) for name in profile[part])
                 for part in config.PROFILE_PART_WEIGHTS}
        films.append(Film(profile["name"], profile["year"], profile["kind"], profile["genres"], parts))
    return films


@lru_cache(maxsize=1)
def vocabulary() -> frozenset[Synset]:
    """All the meanings that are in the profiles of the films."""
    return frozenset(synset for film in load_films() for part in film.parts.values() for synset in part)


@lru_cache(maxsize=None)
def neighbours(synset: Synset) -> dict[Synset, float]:
    """The meanings of the profiles that count as a match for this one, with their similarity."""
    return {other: found for other in vocabulary() if (found := similarity(synset, other)) > 0}


def covers(wanted: list[Synset], film_part: frozenset[Synset]) -> float:
    """How well the part of the film covers the meanings: the mean of the best match for each of them."""
    total = 0.0
    for synset in wanted:
        near = neighbours(synset)
        total += max((near[other] for other in film_part & near.keys()), default=0.0)
    return total / len(wanted)


def score(wanted: list[Synset], film: Film) -> float:
    """The weighted mean of how well the theme, the introduction and the plot of the film cover the meanings.

    A part that is empty (a film without a plot) is left out, so the film is not punished for it.
    """
    weights = {part: weight for part, weight in config.PROFILE_PART_WEIGHTS.items() if film.parts[part]}
    if not weights:
        return 0.0
    return sum(weight * covers(wanted, film.parts[part]) for part, weight in weights.items()) / sum(weights.values())


def recommend(description: str, count: int = config.NUMBER_OF_RECOMMENDATIONS) -> list[Recommendation]:
    """The films that fit the description best, the best first. Nothing if no word of it is known."""
    wanted = synsets_of(keywords(description))
    if not wanted:
        return []
    scored = sorted((Recommendation(film, score(wanted, film)) for film in load_films()), key=lambda found: -found.score)
    return [found for found in scored[:count] if found.score > 0]
