# WordNet-Powered Film & Cartoons & Series Recommender

Describe a film in your own words and get 3 to 10 recommendations.

> *"A scary story about a spaceship crew hunted by a deadly creature."*  →  *Alien (1979)*, ...

Instead of looking for identical words, the program compares the **meaning** of words
using WordNet, so a film about a *starship* can match a description that says *spaceship*.
Film data comes from Wikidata (RDF, SPARQL). Recommendations are also **personal**: likes,
dislikes and trust between users change the ranking, so two users can get different results
for the same description.

## How it works

1. **Data.** About 10,000 of the most popular films (direct instances of `wd:Q11424`, ranked by
   number of site links) are downloaded once from Wikidata with SPARQL `CONSTRUCT` queries and
   stored locally as `films.ttl`. No internet connection is needed at run time.
2. **Film profiles.** The text fields of each film (genre, main subject, narrative location;
   from the beta version also the Wikipedia introduction) are tokenised, lemmatised and linked
   to WordNet synsets. The set of synsets is the film's *profile*, precomputed and saved to JSON.
3. **Matching.** The description gets the same treatment. For every synset of the description,
   the best-matching synset of a film is found, and the scores are averaged.
4. **Personalisation.** Users live in a second RDF graph, `users.ttl`, which uses the same
   Wikidata URIs as `films.ttl`. Liked and disliked films are turned into positive and negative
   profiles (Rocchio-style), and trust between users (as in FilmTrust) moves films liked by
   trusted people up.

```
score(u, m) = α·sim(Q, F) + β·sim(P⁺, F) − γ·sim(P⁻, F) + δ·T(u, m)
              description   liked profile   disliked profile   trust
```

Starting weights: α = 0.7, β = 0.3, γ = 0.1, δ = 0.1. The description always matters most.
Empty parts are left out, so a new user gets a ranking based on the description alone.
Films the user has already rated are not recommended.

## Versions *(planned)*

| Version | What it adds |
|---|---|
| **Alpha** | Local RDF store of ~10,000 films, film profiles from Wikidata properties, each word linked to its most frequent synset |
| **Beta** | Wikipedia introductions, user graph with likes and dislikes, ranking with user profiles |
| **Final** | Improved matching, different weights for different properties, trust between users |

## Implementation plan

Steps are listed in the order in which they will be implemented.

- [ ] 1. **Project structure.** Independent modules (see below).
- [ ] 2. **Mock-up GUI.** Streamlit window with a text field, a button and an empty results area.
- [ ] 3. **SPARQL queries.** `CONSTRUCT` queries for direct instances of film with at least N site links.
- [ ] 4. **Local RDF store.** All triples in `films.ttl`, read with local `SELECT` queries.
- [ ] 5. **Text analysis.** Tokenisation, stop-word removal, lemmatisation, keeping nouns, adjectives and verbs.
- [ ] 6. **WordNet module.** Word → synset, similarity of two synsets and of two sets of synsets.
- [ ] 7. **Film profiles.** Synset sets for every film, computed once and saved to JSON.
- [ ] 8. **Recommender.** Process the description, compare it with every film profile, return the top N.
- [ ] 9. **Connect the GUI.** Show the relevant information for each recommended film. *(alpha)*
- [ ] 10. **User graph.** `users.ttl` with demo users, user selection and like / dislike buttons.
- [ ] 11. **User profiles.** Liked and disliked profiles built by SPARQL and added to the score. *(beta, with 12)*
- [ ] 12. **Wikipedia extracts.** Add introductions to the film profiles.
- [ ] 13. **Trust between users.** `foaf:knows` and trust values, a GUI field, trust score in the ranking. *(final)*
- [ ] 14. **Improved matching and evaluation.** Compare: description only, with user profiles, with profiles and trust.

## Input and output

- **Input:** free English text describing the wanted film. From beta on, also a selected user.
  Words not found in WordNet are ignored.
- **Output:** a ranked list with title, year, genres and score. Beta adds the matched words
  (*spaceship → starship*) and the reason (*"because you liked Alien"*). Final adds the trusted
  people who influenced the score.

## Planned structure

Independent modules, so that e.g. a new data source only needs a new data module.

| Module | Role |
|---|---|
| `data` | SPARQL queries to Wikidata, local RDF store |
| `text` | tokenisation, stop words, lemmatisation, part-of-speech filter |
| `wordnet` | words → synsets, synset and set similarity |
| `users` | user graph (`users.ttl`) and user profiles |
| `recommender` | scoring and ranking |
| `gui` | Streamlit interface |

## Tech stack

Python, [NLTK](https://www.nltk.org/) (WordNet 3.0, similarity measures),
[Streamlit](https://streamlit.io/) (GUI), RDF/Turtle and SPARQL for the data.

## Running

```bash
pip install -r requirements.txt
python -m nltk.downloader punkt_tab averaged_perceptron_tagger_eng stopwords wordnet omw-1.4 wordnet_ic
streamlit run app.py
```

The files in `storage/` (the films, their descriptions and the profiles) are in the repository.
To check the quality on the 100 test queries: `python -m scripts.evaluate`.
