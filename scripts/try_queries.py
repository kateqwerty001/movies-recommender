"""Prints the recommendations for a few test descriptions.

Run:  python -m scripts.try_queries
      python -m scripts.try_queries "a lonely robot on a deserted earth"
"""
import sys
import time

from recommender import recommend

QUERIES = [
    "space ship alien crew",
    "a spaceship crew is hunted by a monster",
    "scary haunted house with ghosts",
    "talking animals go on an adventure",
    "a detective investigates a murder",
    "a wedding that goes wrong",
    "soldiers fight in the second world war",
    "a robot falls in love",
    "pirates search for treasure at sea",
    "a young wizard goes to a magic school",
    "a fish looks for his lost son",
    "superheroes save the world",
]


def main() -> None:
    for query in sys.argv[1:] or QUERIES:
        start = time.time()
        results = recommend(query)
        print(f"\n{query!r}  ({time.time() - start:.1f}s)")
        for result in results:
            film = result.film
            print(f"  {result.score:.2f}  {film.name} ({film.year}, {film.kind})  {', '.join(film.genres[:3])}")


if __name__ == "__main__":
    main()
