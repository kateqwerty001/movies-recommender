"""Recommendations for a user.

score = alpha * (fits the description) + beta * (like the liked films) - gamma * (like the disliked films)
The films of a friend count as much as the user trusts the friend. The films the user has rated are not shown.
"""
from collections import Counter

import config
from recommender.recommender import Recommendation, load_films, scores_of, top
from recommender.trust import friends
from text_analysis import keywords
from users import User
from wordnet import synsets_of


def taste_profile(circle: list[tuple[User, float]], relation: str) -> tuple:
    """The meanings met most in the films that the users of the circle like (or dislike), weighted by the trust."""
    films = {film.id: film for film in load_films()}
    counts = Counter()
    for user, weight in circle:
        for id in getattr(user, relation):
            for part in films[id].parts.values():
                for synset in part:
                    counts[synset] += weight
    return tuple(synset for synset, _ in counts.most_common(config.SYNSETS_IN_USER_PROFILE))


def recommend(user: User, users: list[User], description: str, use_friends: bool,
              weights: tuple[float, float, float]) -> list[Recommendation]:
    wanted = tuple(synsets_of(keywords(description)))
    if not wanted:
        return []
    circle = [(user, 1.0)] + (friends(user, users) if use_friends else [])
    request = scores_of(wanted)
    liked = scores_of(taste_profile(circle, "likes"))
    disliked = scores_of(taste_profile(circle, "dislikes"))
    alpha, beta, gamma = weights
    return top(alpha * request + beta * liked - gamma * disliked, config.NUMBER_OF_RECOMMENDATIONS,
               skip=set(user.likes) | set(user.dislikes))
