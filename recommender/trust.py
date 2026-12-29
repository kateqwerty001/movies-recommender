"""Trust between users from the graph path user -> film -> genre.

A user's genre vector: +1 for each liked film of the genre, -1 for each disliked one.
Trust is the cosine of the two vectors, below 0 counts as 0.
"""
from collections import Counter
from functools import lru_cache
from math import sqrt

import config
from recommender.recommender import load_films
from users import User


@lru_cache(maxsize=None)
def genre_taste(user: User) -> Counter:
    genres = {film.id: film.genres for film in load_films()}
    taste = Counter()
    for sign, ids in ((1, user.likes), (-1, user.dislikes)):
        for id in ids:
            for genre in genres[id]:
                taste[genre] += sign
    return taste


def trust(user: User, other: User) -> float:
    """From 0 (no trust) to 1 (the same taste as the user's own)."""
    first, second = genre_taste(user), genre_taste(other)
    dot = sum(value * second[genre] for genre, value in first.items())
    size = sqrt(sum(value * value for value in first.values())) * sqrt(sum(value * value for value in second.values()))
    return max(0.0, dot / size) if size else 0.0


def friends(user: User, users: list[User]) -> list[tuple[User, float]]:
    """The users this user trusts most."""
    trusted = [(other, trust(user, other)) for other in users if other != user]
    trusted = [pair for pair in trusted if pair[1] >= config.MIN_TRUST_OF_FRIEND]
    return sorted(trusted, key=lambda pair: -pair[1])[:config.MAX_FRIENDS]
