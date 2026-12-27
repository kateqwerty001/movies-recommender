"""Downloads the films from Wikidata and saves them to storage/films.ttl.

Run once:  python -m scripts.fetch_films
"""
import csv
from collections import Counter

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDFS

import config
from data import wikidata_client as wikidata

FILMS_PER_QUERY = 50
SAVE_EVERY = 10
TYPES = " ".join(config.FILM_TYPES_TO_DOWNLOAD)


def main() -> None:
    rows = popular_films()
    films = ["wd:" + row["film"].rsplit("/", 1)[-1] for row in rows]
    print(f"{len(films)} films found")
    save_list(rows)

    graph = Graph()
    for number, start in enumerate(range(0, len(films), FILMS_PER_QUERY), start=1):
        graph += download(films[start:start + FILMS_PER_QUERY])
        done = min(start + FILMS_PER_QUERY, len(films))
        print(f"{done}/{len(films)} films ({done / len(films):.0%}), {len(graph)} triples")
        if number % SAVE_EVERY == 0:
            graph.serialize(config.FILMS_GRAPH_FILE, format="turtle")

    graph.serialize(config.FILMS_GRAPH_FILE, format="turtle")
    print(f"Saved to {config.FILMS_GRAPH_FILE}")


def popular_films() -> list[dict]:
    """Return the most popular films: rows with film, sitelinks and label."""
    rows = wikidata.select(wikidata.load_query(
        "popular_films", types=TYPES, limit=config.MAX_FILMS_TO_DOWNLOAD))
    labels = {}
    for start in range(0, len(rows), 500):
        names = " ".join("wd:" + row["film"].rsplit("/", 1)[-1] for row in rows[start:start + 500])
        for answer in wikidata.select(wikidata.load_query("film_labels", films=names)):
            if "label" in answer:
                labels[answer["film"]] = answer["label"]
    return [{**row, "label": labels.get(row["film"], "")} for row in rows]


def save_list(rows: list[dict]) -> None:
    """Save the names of the selected films to storage/films.csv."""
    config.STORAGE.mkdir(exist_ok=True)
    with open(config.FILMS_CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "title", "sitelinks"])
        for row in rows:
            writer.writerow([row["film"].rsplit("/", 1)[-1], row["label"], row["sitelinks"]])
    print(f"Film list saved to {config.FILMS_CSV_FILE}")


def download(films: list[str]) -> Graph:
    """Download all the information about a few films."""
    names = " ".join(films)
    graph = wikidata.construct(wikidata.load_query("film_details", films=names, types=TYPES))
    for group in (config.STORY_PROPERTIES, config.PEOPLE_PROPERTIES, config.GENERAL_PROPERTIES):
        graph += wikidata.construct(wikidata.load_query(
            "film_properties", films=names, properties=" ".join(group.values())))
    return graph + top_cast(names)


def top_cast(names: str) -> Graph:
    """Keep only the CAST_MEMBERS_PER_FILM most popular actors of each film."""
    rows = wikidata.select(wikidata.load_query(
        "film_cast", films=names, properties=" ".join(config.CAST_PROPERTIES.values())))
    graph, taken = Graph(), Counter()
    for row in rows:
        key = (row["film"], row["property"])
        if taken[key] < config.CAST_MEMBERS_PER_FILM:
            taken[key] += 1
            actor = URIRef(row["actor"])
            graph.add((URIRef(row["film"]), URIRef(row["property"]), actor))
            graph.add((actor, RDFS.label, Literal(row["label"])))
    return graph


if __name__ == "__main__":
    main()
