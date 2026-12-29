# WordNet-Powered Film & Cartoons & Series Recommender

Describe a film in your own words and get the 5 best films, cartoons or series for you.

> *"A scary story about a spaceship crew hunted by a deadly creature."*  →  *Alien (1979)*, *Alien: Covenant*, *Aliens*, ...

Instead of looking for identical words, the program compares the **meaning** of words with
WordNet, so a film about a *starship* matches a description that says *spaceship*.
The film data is an RDF graph from Wikidata. The recommendations can also be **personal**:
what a user likes and dislikes, and the users they trust, change the ranking.

## The pipeline in short

```
Wikidata ──► films.ttl ─┐
Wikipedia ─► descriptions.ttl ─┴─► film profiles (synsets) ─► profiles.json ─┐
                                                                              ├─► recommender ─► GUI
users.ttl (likes, dislikes) ─► taste profiles ─► trust between users ────────┘
description of the user ─► synsets ───────────────────────────────────────────┘
```

## The stages

Every stage is a separate module or script, and every script can be run again.
All settings (sizes, thresholds, weights, file names) are in [config.py](config.py).

### 1. Films from Wikidata

`python -m scripts.fetch_films` → `storage/films.ttl`, `storage/films.csv`

- The **10,000 most popular** direct instances of *film*, *animated film* and *television series*
  (popularity = number of Wikipedia site links): 8,413 films, 473 animated films, 1,114 series.
- Downloaded once with SPARQL `CONSTRUCT` queries ([data/queries/](data/queries/)), 50 films per query,
  with retries. About 408,000 triples. No internet is needed afterwards.
- Properties: genre, main subject, narrative location, fictional universe, set in period and environment,
  characters, director, screenwriter, producer, composer, original language, country, production company,
  series, franchise, filming location, colour, and the **5 most popular cast members** (and voice actors).

### 2. Texts from Wikipedia

`python -m scripts.fetch_wikipedia` → `storage/descriptions.ttl`

Wikidata knows only "1979 film by Ridley Scott", so the text of the English Wikipedia article is added:
the **introduction** (all 10,000 films) and the **Plot** section (9,584 films, 96%).
The download continues where it stopped, and a file is never left half written.

### 3. Text analysis

[text_analysis/keywords.py](text_analysis/keywords.py): text → pairs `(word, part of speech)`.

Sentences and words are split, the part of speech is found with a tagger, and only **nouns, verbs and
adjectives** are kept, in their base form. Names of people and places, stop words and the words that are in
every description (*film, movie, series, ...*) are dropped. What is kept is set in `config.py`.

### 4. WordNet module

[wordnet/synsets.py](wordnet/synsets.py)

- **Word → meaning.** `synset_of(word, part of speech)` is the most frequent meaning (synset) of the word.
- **Similarity of two meanings** (`similarity`, from 0 to 1):
  - the same meaning: 1;
  - nouns and verbs: **Lin similarity** (Brown corpus), counted only if it is at least 0.956;
    a part and its whole (meronyms and holonyms, *wheel* and *car*) get 0.066; the bigger of the two is taken;
  - adjectives: 0.066 if WordNet links them as "similar to", else 0.

### 5. Film profiles

`python -m scripts.build_profiles` → `storage/profiles.json` (about 5 minutes)

The profile of a film is its most important meanings in three parts:

| Part | Made from | Size |
|---|---|---|
| `theme` | genre, main subject, place, universe, period | 30 |
| `intro` | introduction of the Wikipedia article | 30 |
| `plot` | "Plot" section | 30 |

Genre names are taken whole when WordNet knows them (*science fiction*, not *science* + *fiction*).
Meanings that are in more than 5% of the films (*direct, produce, write, ...*) are dropped from `intro` and `plot`.

### 6. Users and trust

`python -m scripts.create_users` → `storage/users.ttl`

- 9 demo users as `foaf:Person` with `ex:likes` and `ex:dislikes` links to the Wikidata films:
  7 fans (*Sci-Fi Fan*, *Horror Fan*, *Comedy Fan*, *Crime & Thriller Fan*, *Animation Fan*, *Romance Fan*,
  *Action & War Fan*) with 20 likes and 20 dislikes, and 2 new users with 2 likes and 2 dislikes
  (*New User: Animation*, *New User: Horror & Sci-Fi*).
- **Trust is computed** from the graph path user → film → genre: every user has a vector of genres
  (+1 for a liked film of the genre, −1 for a disliked one), and the trust is the cosine of two vectors (below 0 is 0).
  Friends are the at most 3 users with trust of at least 0.1.

### 7. Recommender

[recommender/](recommender/)

- **Fit to the description** `S`: for every meaning of the description, the best match in a part of the film;
  the mean over the meanings; then the weighted mean of the parts (`theme` 0.281, `intro` 0.290, `plot` 0.429;
  an empty part is left out).
- **Taste**: the 150 meanings met most often in the liked films of the user and of their friends
  (a friend's films count as much as the trust), and the same for the disliked films.

```
score = α · S(description) + β · S(liked profile) − γ · S(disliked profile)      default α 0.3, β 0.5, γ 0.2
```

The films the user has already rated are not recommended.

### 8. Interface

`streamlit run app.py`

On the left: the description, one slider with two handles for α, β, γ, and "Use the films of trusted friends".
On the right: two users side by side, their friends with the trust, and the 5 best films for each.
At the bottom: the trust between all users. Screenshots are in [screens/](screens/).

### 9. Choice of the parameters

The similarity thresholds and the weights of the parts were chosen by a random search of 2000 configurations
on 300 test descriptions (MRR over the top 20: 0.656 → 0.684). α, β, γ are set by the user with the slider.

## Structure

| Folder / file | Role |
|---|---|
| `data/` | SPARQL queries and the client of Wikidata |
| `text_analysis/` | text → nouns, verbs and adjectives |
| `wordnet/` | words → meanings, similarity of meanings |
| `users/` | the demo users |
| `recommender/` | scoring, taste, trust |
| `scripts/` | download and build scripts |
| `storage/` | `films.ttl`, `descriptions.ttl`, `profiles.json`, `users.ttl` |
| `screens/` | screenshots of the interface |
| `app.py`, `config.py` | interface, all settings |

## Tech stack

Python, [NLTK](https://www.nltk.org/) (WordNet 3.0, Lin similarity), [rdflib](https://rdflib.readthedocs.io/) (RDF, SPARQL),
[Streamlit](https://streamlit.io/) (interface). Data: Wikidata and the English Wikipedia.

## Running

```bash
pip install -r requirements.txt
python -m nltk.downloader punkt_tab averaged_perceptron_tagger_eng stopwords wordnet omw-1.4 wordnet_ic
streamlit run app.py
```

All the files in `storage/` are in the repository, so nothing needs to be downloaded or built before the start.
The first click of "Recommend" takes a few seconds (the taste profiles are built), the next ones are fast.
To build everything again: `fetch_films`, `fetch_wikipedia`, `build_profiles`, `create_users` (in this order).
