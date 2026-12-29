"""Turns an English text into the useful words: nouns, verbs and adjectives in their base form."""
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

import config

STOP_WORDS = set(stopwords.words("english")) | config.IGNORED_WORDS
lemmatizer = WordNetLemmatizer()


def keywords(text: str) -> list[tuple[str, str]]:
    """Return the pairs (word in base form, part of speech: n, v or a), e.g. [("crew", "n"), ("run", "v")]."""
    result = []
    for sentence in nltk.sent_tokenize(text):
        for word, tag in nltk.pos_tag(nltk.word_tokenize(sentence)):
            part = config.PART_OF_SPEECH_BY_TAG.get(tag[:2])
            word = word.lower()
            if part and not tag.startswith(config.TAGS_OF_PROPER_NAMES) and word.isalpha() and word not in STOP_WORDS:
                base = lemmatizer.lemmatize(word, part)
                if base not in STOP_WORDS:
                    result.append((base, part))
    return result
