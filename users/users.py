"""The demo users: who they are and which films they like and dislike (storage/users.ttl)."""
from dataclasses import dataclass

from rdflib import FOAF, Graph, URIRef

import config


@dataclass(frozen=True)
class User:
    name: str
    likes: tuple[str, ...]         # ids of the films, e.g. "Q103569"
    dislikes: tuple[str, ...]


def load_users() -> list[User]:
    graph = Graph().parse(config.USERS_GRAPH_FILE, format="turtle")

    def films(user: URIRef, relation: str) -> tuple[str, ...]:
        return tuple(sorted(str(film).rsplit("/", 1)[1] for film in graph.objects(user, URIRef(config.OUR_NAMESPACE + relation))))

    return [User(str(graph.value(user, FOAF.name)), films(user, "likes"), films(user, "dislikes"))
            for user in graph.subjects(FOAF.name, None)]
