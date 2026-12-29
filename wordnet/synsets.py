"""Meanings of words (WordNet synsets) and how similar they are."""
from functools import lru_cache

from nltk.corpus import wordnet, wordnet_ic
from nltk.corpus.reader.wordnet import Synset

import config

INFORMATION_CONTENT = wordnet_ic.ic(config.INFORMATION_CONTENT_FILE)    # how general each meaning is
ADJECTIVES = "as"    # WordNet has two codes for adjectives: a and s (satellite)


def synset_of(word: str, part_of_speech: str) -> Synset | None:
    """The most frequent meaning of the word, or None if WordNet does not know the word."""
    found = wordnet.synsets(word, part_of_speech)
    return found[0] if found else None


def synset_by_name(name: str) -> Synset:
    """The synset with this name, e.g. "ship.n.01"."""
    return wordnet.synset(name)


def synsets_of(words: list[tuple[str, str]]) -> list[Synset]:
    """The meanings of pairs (word, part of speech) as returned by text_analysis.keywords."""
    synsets = (synset_of(word, part_of_speech) for word, part_of_speech in words)
    return list(dict.fromkeys(synset for synset in synsets if synset))


def parts_and_wholes(synset: Synset) -> set[Synset]:
    """The parts of the meaning (wheel of a car) and the wholes it is a part of (car for a wheel)."""
    return set(synset.part_meronyms() + synset.member_meronyms() + synset.substance_meronyms()
               + synset.part_holonyms() + synset.member_holonyms() + synset.substance_holonyms())


@lru_cache(maxsize=None)
def similarity(first: Synset, second: Synset) -> float:
    """From 0 (nothing in common) to 1 (the same meaning)."""
    if first == second:
        return 1.0
    if first.pos() in ADJECTIVES or second.pos() in ADJECTIVES:
        similar = second in first.similar_tos() or first in second.similar_tos()
        return config.SIMILARITY_OF_SIMILAR_ADJECTIVES if similar else 0.0
    if first.pos() != second.pos():
        return 0.0
    lin = max(0.0, first.lin_similarity(second, INFORMATION_CONTENT))
    lin = lin if lin >= config.MIN_SIMILARITY_OF_NOUNS_AND_VERBS else 0.0
    part_or_whole = config.SIMILARITY_OF_PART_AND_WHOLE if second in parts_and_wholes(first) else 0.0
    return max(lin, part_or_whole)
