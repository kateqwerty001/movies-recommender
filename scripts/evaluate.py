"""Measures how good the recommender is on the test queries (by default tuning/data/validation.csv).

Each query has the films that should be found (any of them is right).
The metric is the mean reciprocal rank (MRR) over the first 20 recommendations:
a right film at place 1 gives 1, at place 2 gives 1/2, at place 5 gives 1/5, not in the top 20 gives 0.
It rewards finding the film, and finding it higher.

Run:  python -m scripts.evaluate                          (tuning/data/validation.csv)
      python -m scripts.evaluate tuning/data/train.csv       (another file)
"""
import csv
import sys
import time
from pathlib import Path

from recommender import recommend

QUERIES_FILE = Path(__file__).parent.parent / "tuning" / "data" / "validation.csv"
RANKING_LENGTH = 20


def main() -> None:
    queries_file = sys.argv[1] if len(sys.argv) > 1 else QUERIES_FILE
    queries = [(query, expected.split(" | ")) for query, expected in csv.reader(open(queries_file))]
    start = time.time()
    reciprocal_ranks = []
    for number, (query, expected) in enumerate(queries, start=1):
        names = [result.film.name for result in recommend(query, RANKING_LENGTH)]
        place = next((index for index, name in enumerate(names, start=1) if name in expected), None)
        reciprocal_ranks.append(1 / place if place else 0)
        print(f"{number}/{len(queries)} {'place ' + str(place) if place else 'not in top 20':<14} {query}", flush=True)
    print(f"\n{len(queries)} queries in {time.time() - start:.0f}s")
    print(f"MRR: {sum(reciprocal_ranks) / len(reciprocal_ranks):.3f}")


if __name__ == "__main__":
    main()
