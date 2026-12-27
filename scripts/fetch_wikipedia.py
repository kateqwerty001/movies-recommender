"""Downloads the text of each film's English Wikipedia article to storage/descriptions.ttl.

For every film two texts are saved:
  ex:extract  the first paragraph (what the film is: genre, year, director)
  ex:plot     the "Plot" section (what happens in the film), if the article has one

Run:  python -m scripts.fetch_wikipedia
"""
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from rdflib import Graph, Literal, URIRef

import config

THREADS = 5   # Wikipedia answers HTTP 429 to many parallel requests, so there are few
API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "movies-recommender (university project)"}
ABOUT = URIRef("http://schema.org/about")
NAME = URIRef("http://schema.org/name")
EXTRACT = URIRef(config.OUR_NAMESPACE + "extract")
PLOT = URIRef(config.OUR_NAMESPACE + "plot")
PLOT_SECTION = re.compile(r"==\s*(Plot|Plot summary|Synopsis|Premise|Story|Summary)\s*==\n(.*?)(?=\n==[^=]|\Z)", re.S)


def main() -> None:
    films = Graph().parse(config.FILMS_GRAPH_FILE, format="turtle")
    articles = [(film, str(films.value(page, NAME))) for page, film in films.subject_objects(ABOUT)]

    result = Graph()
    if config.DESCRIPTIONS_GRAPH_FILE.exists():   # continue after a stop: keep what is already saved
        result.parse(config.DESCRIPTIONS_GRAPH_FILE, format="turtle")
    articles = [(film, title) for film, title in articles if (film, EXTRACT, None) not in result]
    print(f"{len(articles)} films to download")

    with ThreadPoolExecutor(THREADS) as pool:
        texts = pool.map(download, [title for _, title in articles])
        for number, ((film, title), (intro, plot)) in enumerate(zip(articles, texts), start=1):
            if intro:
                result.add((film, EXTRACT, Literal(intro, lang="en")))
            if plot:
                result.add((film, PLOT, Literal(plot, lang="en")))
            print(f"{number}/{len(articles)} ({number / len(articles):.0%}) {title}")
            if number % 10 == 0:
                save(result)

    save(result)
    with_plot = len(list(result.subjects(PLOT, None)))
    print(f"Saved to {config.DESCRIPTIONS_GRAPH_FILE}: {with_plot} plots, "
          f"{len(list(result.subjects(EXTRACT, None)))} introductions")


def save(result: Graph) -> None:
    """Write to a temporary file first, so Ctrl+C during writing never leaves an empty file."""
    temporary = config.DESCRIPTIONS_GRAPH_FILE.with_suffix(".tmp")
    result.serialize(temporary, format="turtle")
    os.replace(temporary, config.DESCRIPTIONS_GRAPH_FILE)


def download(title: str) -> tuple[str, str]:
    """Return (first paragraph, plot section) of the article; empty strings if missing."""
    params = {"action": "query", "prop": "extracts", "explaintext": 1, "exsectionformat": "wiki",
              "redirects": 1, "titles": title, "format": "json"}
    for attempt in range(20):
        try:
            response = requests.get(API, params=params, headers=HEADERS, timeout=30)
        except requests.RequestException:
            return "", ""
        if response.status_code == 429:   # too many requests: wait as long as the server asks
            time.sleep(int(response.headers.get("retry-after", 30)) + 1)
            continue
        if response.status_code != 200:
            return "", ""
        page = next(iter(response.json()["query"]["pages"].values()))
        text = page.get("extract", "")
        intro = text.split("\n==", 1)[0].strip()
        plot = PLOT_SECTION.search(text)
        return intro, plot.group(2).strip() if plot else ""
    return "", ""


if __name__ == "__main__":
    main()
