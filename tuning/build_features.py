"""Asks WordNet once how close the meanings of the queries are to the meanings of the film profiles, and saves the answers.

For every meaning of a query (from the train and validation queries) and every meaning in the profiles it saves:
the Lin similarity (only if it is at least LIN_FLOOR), whether one is a part of the other, whether they are similar adjectives.
random_search.py then applies the parameters to these numbers.

Run:  python -m tuning.build_features        (about a minute, saves tuning/cache/features.pkl)
Run it again only if the profiles or the queries change.
"""
import csv
import json
import pickle

import config
from text_analysis import keywords
from tuning.scoring import FEATURES_FILE, PARTS, TRAIN_FILE, VALIDATION_FILE
from wordnet import synset_by_name, synsets_of
from wordnet.synsets import ADJECTIVES, INFORMATION_CONTENT, parts_and_wholes

LIN_FLOOR = 0.6     # the smallest threshold tau that the search can draw


def close_meanings(synset, profile_synsets) -> list[tuple]:
    """(name, lin, part or whole, similar adjective) for the profile meanings that are close to the synset in any way."""
    parts_or_wholes = parts_and_wholes(synset) if synset.pos() == "n" else set()
    found = []
    for other in profile_synsets:
        lin, similar_adjective = 0.0, False
        if synset.pos() in ADJECTIVES or other.pos() in ADJECTIVES:
            similar_adjective = other in synset.similar_tos() or synset in other.similar_tos()
        elif synset.pos() == other.pos():
            lin = max(0.0, synset.lin_similarity(other, INFORMATION_CONTENT))
        lin = lin if lin >= LIN_FLOOR else 0.0
        if lin or similar_adjective or other in parts_or_wholes or other == synset:
            found.append((other.name(), lin, other in parts_or_wholes, similar_adjective))
    return found


def main() -> None:
    queries = {file.name: [(right_films.split(" | "), [synset.name() for synset in synsets_of(keywords(query))])
                           for query, right_films in csv.reader(open(file))]
               for file in (TRAIN_FILE, VALIDATION_FILE)}
    query_synsets = sorted({name for file in queries.values() for _, names in file for name in names})
    profiles = json.load(open(config.PROFILES_JSON_FILE)).values()
    profile_synsets = [synset_by_name(name) for name in sorted({name for profile in profiles for part in PARTS for name in profile[part]})]

    close = {}
    for number, name in enumerate(query_synsets, start=1):
        close[name] = close_meanings(synset_by_name(name), profile_synsets)
        if number % 200 == 0:
            print(f"{number}/{len(query_synsets)}", flush=True)
    pickle.dump({"close": close, "queries": queries}, open(FEATURES_FILE, "wb"))
    print(f"Saved to {FEATURES_FILE}")


if __name__ == "__main__":
    main()
