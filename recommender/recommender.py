"""Film profiles and how well a film fits a list of meanings."""
import json
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from nltk.corpus.reader.wordnet import Synset

import config
from wordnet import similarity, synset_by_name


@dataclass
class Film:
    id: str
    name: str
    year: int | None
    kind: str
    genres: list[str]
    parts: dict[str, frozenset[Synset]]


@dataclass
class Recommendation:
    film: Film
    score: float


@lru_cache(maxsize=1)
def load_films() -> list[Film]:
    """Reads the profiles of all the films (once)."""
    synsets = {}
    films = []
    for id, profile in json.load(open(config.PROFILES_JSON_FILE)).items():
        parts = {part: frozenset(synsets.setdefault(name, synset_by_name(name)) for name in profile[part])
                 for part in config.PROFILE_PART_WEIGHTS}
        films.append(Film(id, profile["name"], profile["year"], profile["kind"], profile["genres"], parts))
    return films


@lru_cache(maxsize=1)
def vocabulary() -> frozenset[Synset]:
    """All the meanings that are in the profiles of the films."""
    return frozenset(synset for film in load_films() for part in film.parts.values() for synset in part)


@lru_cache(maxsize=None)
def neighbours(synset: Synset) -> list[tuple[Synset, float]]:
    """The meanings of the profiles similar to this one, the most similar last."""
    found = [(other, similarity(synset, other)) for other in vocabulary()]
    return sorted([pair for pair in found if pair[1] > 0], key=lambda pair: pair[1])


@lru_cache(maxsize=1)
def films_with() -> dict[str, dict[Synset, np.ndarray]]:
    """For every part (theme, intro, plot): every meaning -> the numbers of the films that have it in this part."""
    found = {part: {} for part in config.PROFILE_PART_WEIGHTS}
    for number, film in enumerate(load_films()):
        for part, synsets in film.parts.items():
            for synset in synsets:
                found[part].setdefault(synset, []).append(number)
    return {part: {synset: np.array(numbers) for synset, numbers in synsets.items()} for part, synsets in found.items()}


@lru_cache(maxsize=1)
def non_empty_parts() -> dict[str, np.ndarray]:
    """For every part: for every film, whether the film has this part (a series may have no plot)."""
    return {part: np.array([bool(film.parts[part]) for film in load_films()]) for part in config.PROFILE_PART_WEIGHTS}


@lru_cache(maxsize=128)
def scores_of(wanted: tuple[Synset, ...]) -> np.ndarray:
    """The score of every film (in the order of load_films) for the meanings.

    For a part of a film: the mean over the meanings of the best match in the part.
    The score is the weighted mean of the parts; a part that is empty is left out, so the film is not punished for it.
    """
    films_count = len(load_films())
    if not wanted:
        return np.zeros(films_count)
    covers = {part: np.zeros(films_count) for part in config.PROFILE_PART_WEIGHTS}
    for synset in wanted:
        for part in covers:
            best = np.zeros(films_count)
            for other, value in neighbours(synset):
                if other in films_with()[part]:
                    best[films_with()[part][other]] = value
            covers[part] += best / len(wanted)
    weights = {part: weight * non_empty_parts()[part] for part, weight in config.PROFILE_PART_WEIGHTS.items()}
    return sum(weights[part] * covers[part] for part in covers) / np.maximum(sum(weights.values()), 1e-9)


def top(scores: np.ndarray, count: int, skip: set[str] = frozenset()) -> list[Recommendation]:
    """The `count` films with the biggest score (above 0), without the films of `skip` (ids)."""
    found = [Recommendation(film, value) for film, value in zip(load_films(), scores) if film.id not in skip]
    return [one for one in sorted(found, key=lambda one: -one.score)[:count] if one.score > 0]
