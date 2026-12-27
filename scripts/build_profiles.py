"""Builds the profile of every film: its most important meanings (synsets) in three parts.

How a profile is made (for each film):

  1. Take three texts:
       theme  the names of its genres, main subjects, places, universe, period  (films.ttl)
       intro  the first paragraph of the Wikipedia article                      (descriptions.ttl)
       plot   the "Plot" section of the Wikipedia article                       (descriptions.ttl)

  2. Turn each text into meanings (synsets):
       intro and plot:  keywords() keeps nouns, verbs and adjectives in base form,
                        synset_of() gives the most frequent meaning of each word
       theme:           a name is cut to the longest parts that WordNet knows as one meaning
                        ("science fiction film" -> science_fiction, not science + fiction),
                        the rest is treated like an ordinary text

  3. Drop the meanings that are in too many films (produce, direct, write, ...): they say nothing about
     a film. The limit is config.MAX_SHARE_OF_FILMS_WITH_SAME_SYNSET. The theme is not filtered: "drama" is a real genre.

  4. Keep only the most important meanings: the ones met most often in the text.
     How many is set in config.SYNSETS_PER_PROFILE_PART.

Saved to storage/profiles.json as {"Q103569": {"name": "Alien", "year": 1979, "kind": "film", "genres": [...], "theme": ["horror.n.01", ...], "intro": [...], "plot": [...]}}.
Run:  python -m scripts.build_profiles          (all films, about 5 minutes)
      python -m scripts.build_profiles 100      (only the first 100, to try it out; overwrites the file!)
"""
import json
import os
import sys
from collections import Counter

from nltk.corpus.reader.wordnet import Synset
from rdflib import Graph, URIRef
from rdflib.namespace import RDFS

import config
from text_analysis import keywords
from wordnet import synset_of

WD = "http://www.wikidata.org/entity/"
WDT = "http://www.wikidata.org/prop/direct/"
EXTRACT = URIRef(config.OUR_NAMESPACE + "extract")
PLOT = URIRef(config.OUR_NAMESPACE + "plot")
PROPERTIES = config.STORY_PROPERTIES


def main() -> None:
    films = Graph().parse(config.FILMS_GRAPH_FILE, format="turtle")
    texts = Graph().parse(config.DESCRIPTIONS_GRAPH_FILE, format="turtle")
    ids = sorted(texts.subjects(EXTRACT, None))
    if len(sys.argv) > 1:
        ids = ids[:int(sys.argv[1])]

    counts = {}
    for number, film in enumerate(ids, start=1):
        counts[film] = {
            "theme": count(theme_synsets(films, film)),
            "intro": count(text_synsets(str(texts.value(film, EXTRACT, default="")))),
            "plot": count(text_synsets(str(texts.value(film, PLOT, default="")))),
        }
        if number % 100 == 0:
            print(f"{number}/{len(ids)} ({number / len(ids):.0%}) {films.value(film, RDFS.label)}")

    common = common_synsets(counts)
    print(f"Dropped {len(common)} meanings that are in more than {config.MAX_SHARE_OF_FILMS_WITH_SAME_SYNSET:.0%} of the films")
    profiles = {}
    for film, parts in counts.items():
        profiles[str(film).replace(WD, "")] = {
            "name": str(films.value(film, RDFS.label)),
            "year": year_of(films, film),
            "kind": kind_of(films, film),
            "genres": names_of(films, film, "genre"),
            "theme": important(parts["theme"], config.SYNSETS_PER_PROFILE_PART["theme"]),
            "intro": important(parts["intro"], config.SYNSETS_PER_PROFILE_PART["intro"], skip=common),
            "plot": important(parts["plot"], config.SYNSETS_PER_PROFILE_PART["plot"], skip=common),
        }

    save(profiles)
    print(f"Saved {len(profiles)} profiles to {config.PROFILES_JSON_FILE}")


def save(profiles: dict) -> None:
    """One block per film, one line per list, so that the file can be read by a person."""
    blocks = []
    for film, profile in profiles.items():
        lines = ",\n".join(f"    {json.dumps(key)}: {json.dumps(value)}" for key, value in profile.items())
        blocks.append(f'  "{film}": {{\n{lines}\n  }}')
    temporary = config.PROFILES_JSON_FILE.with_suffix(".tmp")
    temporary.write_text("{\n" + ",\n".join(blocks) + "\n}\n")
    os.replace(temporary, config.PROFILES_JSON_FILE)


def year_of(films: Graph, film: URIRef) -> int | None:
    """The earliest year of publication."""
    years = [int(str(date)[:4]) for date in films.objects(film, URIRef(WDT + "P577"))]
    return min(years) if years else None


def kind_of(films: Graph, film: URIRef) -> str:
    """film, animated film or television series (an animated film is also a film: the last one wins)."""
    kinds = [name for type_code, name in config.FILM_TYPE_NAMES.items()
             if (film, URIRef(WDT + "P31"), URIRef(WD + type_code.split(":")[1])) in films]
    return kinds[-1]


def names_of(films: Graph, film: URIRef, property_name: str) -> list[str]:
    """The names of the values of the property of the film, e.g. its genres."""
    code = PROPERTIES[property_name].split(":")[1]
    return sorted(str(films.value(value, RDFS.label, default="")) for value in films.objects(film, URIRef(WDT + code)))


def theme_synsets(films: Graph, film: URIRef) -> list[Synset]:
    """The meanings of the genres, the main subjects, the places... of the film."""
    synsets = []
    for name in config.THEME_PROPERTY_NAMES:
        code = PROPERTIES[name].split(":")[1]
        for value in films.objects(film, URIRef(WDT + code)):
            synsets += name_synsets(str(films.value(value, RDFS.label, default="")))
    return synsets


def name_synsets(name: str) -> list[Synset]:
    """'science fiction film' -> [science_fiction]: the longest parts of the name that WordNet knows as one meaning."""
    for ending in config.NAME_ENDINGS_TO_CUT:
        if name.endswith(ending):
            name = name[:-len(ending)]
    words = name.lower().split()
    synsets = []
    start = 0
    while start < len(words):
        for end in range(len(words), start + 1, -1):
            phrase = synset_of("_".join(words[start:end]), "n")
            if phrase:
                synsets.append(phrase)
                start = end
                break
        else:
            synsets += text_synsets(words[start])
            start += 1
    return synsets


def text_synsets(text: str) -> list[Synset]:
    """The meanings of all the useful words of the text; a meaning that is met again is repeated."""
    synsets = [synset_of(word, part_of_speech) for word, part_of_speech in keywords(text)]
    return [synset for synset in synsets if synset]


def count(synsets: list[Synset]) -> Counter:
    """How many times each meaning (by name) is met."""
    return Counter(synset.name() for synset in synsets)


def common_synsets(counts: dict) -> set[str]:
    """The meanings that are in the introduction or the plot of too many films."""
    films_with = Counter()
    for parts in counts.values():
        films_with.update(set(parts["intro"]) | set(parts["plot"]))
    limit = config.MAX_SHARE_OF_FILMS_WITH_SAME_SYNSET * len(counts)
    return {name for name, number in films_with.items() if number > limit}


def important(counter: Counter, size: int, skip: set[str] = frozenset()) -> list[str]:
    """The names of the `size` meanings that are met most often, without the ones to skip."""
    return [name for name, _ in counter.most_common() if name not in skip][:size]


if __name__ == "__main__":
    main()
