"""Scores the queries fast, for the search of the parameters.

WordNet is slow, so build_features.py asks it once and saves how close the meanings are.
Here the parameters only choose which of the saved numbers count. The score is the same as in recommender/recommender.py.

The parameters are a dict: tau, sigma, mu (how close two meanings are) and theme, intro, plot (weights of the parts).
"""
import json
import pickle
from pathlib import Path

import numpy as np

import config

FOLDER = Path(__file__).parent
FEATURES_FILE = FOLDER / "cache" / "features.pkl"
TRAIN_FILE = FOLDER / "data" / "train.csv"
VALIDATION_FILE = FOLDER / "data" / "validation.csv"
PARTS = ["theme", "intro", "plot"]
RANKING_LENGTH = 20


class Data:
    def __init__(self) -> None:
        profiles = list(json.load(open(config.PROFILES_JSON_FILE)).values())
        self.film_names = [profile["name"] for profile in profiles]
        self.has_part = {part: np.array([bool(profile[part]) for profile in profiles]) for part in PARTS}
        self.films_with = {part: {} for part in PARTS}            # part -> synset -> numbers of the films that have it
        for number, profile in enumerate(profiles):
            for part in PARTS:
                for synset in profile[part]:
                    self.films_with[part].setdefault(synset, []).append(number)

        saved = pickle.load(open(FEATURES_FILE, "rb"))
        self.close = saved["close"]        # synset of a query -> [(synset of a profile, lin, is part or whole, is similar adjective)]
        self.queries = saved["queries"]    # file name -> [(right films, synsets of the query)]


def similarity(synset: str, other: str, lin: float, part_or_whole: bool, similar_adjective: bool, params: dict) -> float:
    if other == synset:
        return 1.0
    return max(params["sigma"] * similar_adjective,
               params["mu"] * part_or_whole,
               lin if lin >= params["tau"] else 0.0)


def coverage(synsets: list[str], part: str, params: dict, data: Data) -> np.ndarray:
    """For every film: the mean over the synsets of the query of the best match in the part of the film."""
    total = np.zeros(len(data.film_names))
    for synset in synsets:
        matches = sorted((similarity(synset, *close, params), close[0]) for close in data.close[synset])
        best = np.zeros(len(data.film_names))
        for value, other in matches:             # the biggest value is written last
            if value > 0 and other in data.films_with[part]:
                best[data.films_with[part][other]] = value
        total += best
    return total / len(synsets)


def scores(synsets: list[str], params: dict, data: Data) -> np.ndarray:
    """The weighted mean of the coverages of the parts; an empty part of a film is left out."""
    weights = {part: params[part] * data.has_part[part] for part in PARTS}
    total = sum(coverage(synsets, part, params, data) * weights[part] for part in PARTS)
    return total / np.maximum(sum(weights.values()), 1e-9)


def mrr(queries_file: Path, params: dict, data: Data) -> float:
    reciprocal_ranks = []
    for right_films, synsets in data.queries[queries_file.name]:
        film_scores = scores(synsets, params, data) if synsets else np.zeros(len(data.film_names))
        best = np.argsort(-film_scores, kind="stable")[:RANKING_LENGTH]
        names = [data.film_names[number] for number in best if film_scores[number] > 0]
        place = next((place for place, name in enumerate(names, start=1) if name in right_films), None)
        reciprocal_ranks.append(1 / place if place else 0)
    return sum(reciprocal_ranks) / len(reciprocal_ranks)


def default_params() -> dict:
    return {"tau": config.MIN_SIMILARITY_OF_NOUNS_AND_VERBS, "sigma": config.SIMILARITY_OF_SIMILAR_ADJECTIVES,
            "mu": config.SIMILARITY_OF_PART_AND_WHOLE, **config.PROFILE_PART_WEIGHTS}
