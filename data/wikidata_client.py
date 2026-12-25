"""Sends SPARQL queries to the public Wikidata endpoint."""
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from rdflib import Graph
from urllib3.util.retry import Retry

ENDPOINT = "https://query.wikidata.org/sparql"
QUERIES = Path(__file__).parent / "queries"

# Wikimedia asks every program to say what it is.
USER_AGENT = "movies-recommender (university project)"
ATTEMPTS = 5

# One session for all queries: it reuses the connection and retries when the
# server is busy (429, 5xx) or does not answer, waiting 5, 10, 20... seconds.
_session = requests.Session()
_session.headers["User-Agent"] = USER_AGENT
_session.mount("https://", HTTPAdapter(max_retries=Retry(
    total=ATTEMPTS, backoff_factor=5, status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=None,   # POST is not retried by default
)))


def load_query(name: str, **values) -> str:
    """Read queries/<name>.rq and fill in the {{placeholders}}."""
    query = (QUERIES / f"{name}.rq").read_text(encoding="utf-8")
    for key, value in values.items():
        query = query.replace("{{" + key + "}}", str(value))
    return query


def select(query: str) -> list[dict]:
    """Run a SELECT query. Every row becomes a dictionary {variable: value}."""
    answer = _send(query, "application/sparql-results+json").json()
    return [
        {name: cell["value"] for name, cell in row.items()}
        for row in answer["results"]["bindings"]
    ]


def construct(query: str) -> Graph:
    """Run a CONSTRUCT query and return the triples as an RDF graph."""
    return Graph().parse(data=_send(query, "text/turtle").content, format="turtle")


def _send(query: str, accept: str) -> requests.Response:
    """Send the query. If the server is busy, requests waits and tries again."""
    response = _session.post(
        ENDPOINT, data={"query": query}, headers={"Accept": accept}, timeout=90
    )
    response.raise_for_status()
    return response
