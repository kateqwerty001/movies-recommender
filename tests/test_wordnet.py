from wordnet import set_similarity, similarity, synset_of, synsets_of


def test_synsets():
    assert synset_of("ship", "n").name() == "ship.n.01"
    assert synset_of("ripley", "n") is None
    assert synset_of("vessel", "n") == synset_of("vessel", "n")


def test_similarity_of_nouns_and_verbs():
    ship, boat, banana = (synset_of(word, "n") for word in ("ship", "boat", "banana"))
    assert similarity(ship, ship) == 1.0
    assert similarity(ship, boat) > 0.7
    assert similarity(ship, banana) == 0.0
    assert similarity(synset_of("escape", "v"), synset_of("flee", "v")) > 0.7
    assert similarity(synset_of("run", "v"), synset_of("ship", "n")) == 0.0


def test_similarity_of_adjectives():
    scary, alarming, happy = (synset_of(word, "a") for word in ("scary", "alarming", "happy"))
    assert similarity(scary, scary) == 1.0
    assert similarity(scary, alarming) == 0.5
    assert similarity(scary, happy) == 0.0


def test_set_similarity():
    query = synsets_of([("ship", "n"), ("crew", "n")])
    assert set_similarity(query, synsets_of([("boat", "n"), ("crew", "n"), ("sea", "n")])) > 0.9
    assert set_similarity(query, synsets_of([("banana", "n")])) == 0.0
    assert set_similarity([], query) == 0.0
    assert set_similarity(query, []) == 0.0
