"""Measures how good the recommender is on the test queries in tests/queries.csv.

Each query has the films that should be found (any of them is right). The result:
  top 1 / top 5 / top 20   in how many queries a right film is among the first 1 / 5 / 20 recommendations

Run:  python -m scripts.evaluate
"""
import csv
import time
from pathlib import Path

from recommender import recommend

QUERIES_FILE = Path(__file__).parent.parent / "tests" / "queries.csv"
LEVELS = (1, 5, 20)


def main() -> None:
    queries = [(query, expected.split(" | ")) for query, expected in csv.reader(open(QUERIES_FILE))]
    start = time.time()
    found = {level: 0 for level in LEVELS}
    missed = []
    for number, (query, expected) in enumerate(queries, start=1):
        names = [result.film.name for result in recommend(query, max(LEVELS))]
        position = next((index for index, name in enumerate(names, start=1) if name in expected), None)
        for level in LEVELS:
            found[level] += position is not None and position <= level
        if position is None or position > 5:
            missed.append((query, expected, position, names[:3]))
        print(f"{number}/{len(queries)} {'top ' + str(position) if position else 'not in top 20':<14} {query}", flush=True)

    print("\nMissed (not in the top 5):")
    for query, expected, position, names in missed:
        print(f"  {query!r}\n      wanted {expected} ({'place ' + str(position) if position else 'not in top 20'}), got {names}")
    print(f"\n{len(queries)} queries in {time.time() - start:.0f}s")
    for level in LEVELS:
        print(f"top {level}: {found[level]} of {len(queries)}")


if __name__ == "__main__":
    main()
