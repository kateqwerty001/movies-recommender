"""Recommender module: a description and the taste of a user -> the films that fit them."""
from recommender.personal import recommend
from recommender.recommender import Recommendation, load_films
from recommender.trust import friends, trust
