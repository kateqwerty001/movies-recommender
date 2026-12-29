"""Creates storage/users.ttl: the demo users, each with the films they like and dislike.

7 users are fans of one kind of films (20 likes and 20 dislikes each), 2 are new users (2 likes and 2 dislikes each).

Every user is a foaf:Person, a liked film is  user ex:likes film,  a disliked one  user ex:dislikes film.
The films are the same Wikidata entities as in films.ttl. If several films have the same title
(a film and its remake), the most popular one is taken.

Run:  python -m scripts.create_users
"""
import csv
import re

from rdflib import FOAF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

import config

USERS = {
    "Sci-Fi Fan": {
        "likes": ['Alien', 'Interstellar', 'The Martian', 'Blade Runner', 'Aliens', 'The Matrix', 'Gravity',
                  'Arrival', 'Edge of Tomorrow', 'Star Wars: Episode IV – A New Hope', 'Contact', 'Moon',
                  'Ex Machina', 'The Fifth Element', 'Back to the Future',
                  'Close Encounters of the Third Kind', 'Prometheus', 'Event Horizon', 'Inception', 'Dune'],
        "dislikes": ["Bridget Jones's Diary", 'Pretty Woman', 'Sleepless in Seattle', 'Mamma Mia!',
                     'The Notebook', 'Notting Hill', 'Love Actually', 'Dirty Dancing', 'La La Land',
                     'Pride & Prejudice', 'The Proposal', '27 Dresses', 'How to Lose a Guy in 10 Days',
                     'Four Weddings and a Funeral', 'My Big Fat Greek Wedding', 'Maid in Manhattan',
                     'Runaway Bride', 'Sweet Home Alabama', 'Crazy Rich Asians', 'Ghost'],
    },
    "Horror Fan": {
        "likes": ['The Exorcist', 'The Shining', 'The Conjuring', 'Halloween', 'A Nightmare on Elm Street',
                  'Hereditary', 'Insidious', 'The Ring', 'Scream', 'Get Out', 'Psycho',
                  'The Texas Chain Saw Massacre', 'The Evil Dead', 'It', 'Paranormal Activity', 'Jaws',
                  'The Omen', "Rosemary's Baby", 'Poltergeist', 'The Thing'],
        "dislikes": ['Frozen', 'Tangled', 'Finding Nemo', 'Shrek', 'Toy Story', 'Moana', 'Aladdin',
                     'Beauty and the Beast', 'Cinderella', 'Coco', 'The Little Mermaid', 'Zootopia', 'Cars',
                     'Kung Fu Panda', 'Despicable Me', 'Minions', 'Ice Age', 'Madagascar', 'Up',
                     'Inside Out'],
    },
    "Comedy Fan": {
        "likes": ['The Hangover', 'Groundhog Day', 'Home Alone', 'Ghostbusters', 'Superbad',
                  'Anchorman: The Legend of Ron Burgundy', 'Dumb and Dumber', 'Bridesmaids',
                  "Ferris Bueller's Day Off", 'The Naked Gun', 'Airplane!', 'Mrs. Doubtfire',
                  'Wedding Crashers', 'Step Brothers', 'Zoolander', 'Tropic Thunder', 'Old School',
                  'Bruce Almighty', 'Ace Ventura: Pet Detective', 'The Mask'],
        "dislikes": ["Schindler's List", 'The Pianist', 'Hotel Rwanda', 'The Shining', 'Requiem for a Dream',
                     'Platoon', 'Saw', 'Hereditary', 'Apocalypse Now', 'Black Hawk Down', '12 Years a Slave',
                     'Manchester by the Sea', 'Black Swan', 'The Revenant', 'Dunkirk', '1917', 'Das Boot',
                     'Come and See', 'The Road', 'Prisoners'],
    },
    "Crime & Thriller Fan": {
        "likes": ['The Silence of the Lambs', 'Zodiac', 'Gone Girl', 'Memento', 'Shutter Island',
                  'Prisoners', 'Knives Out', 'The Prestige', 'Chinatown', 'Rear Window', 'Fargo',
                  'No Country for Old Men', 'L.A. Confidential', 'The Usual Suspects', 'Heat',
                  'Mystic River', 'The Girl with the Dragon Tattoo', 'Basic Instinct', 'Gone Baby Gone',
                  'Sherlock Holmes'],
        "dislikes": ['Toy Story', 'Cars', 'Kung Fu Panda', 'The Lion King', 'Shrek', 'Frozen', 'Minions',
                     'Despicable Me', 'Madagascar', 'Ice Age', 'The Little Mermaid', 'Aladdin', 'Tangled',
                     'Moana', 'Coco', 'Zootopia', 'Bambi', 'Cinderella', 'Mulan', 'Pocahontas'],
    },
    "Animation Fan": {
        "likes": ['Frozen', 'Tangled', 'Finding Nemo', 'Shrek', 'Moana', 'Aladdin', 'Beauty and the Beast',
                  'The Little Mermaid', 'Coco', 'Zootopia', 'Mulan', 'Cinderella', 'Bambi', 'Pocahontas',
                  'Snow White and the Seven Dwarfs', 'Inside Out', 'Up', 'Toy Story', 'The Lion King',
                  'Ratatouille'],
        "dislikes": ['The Exorcist', 'Saw', 'Jaws', 'A Nightmare on Elm Street', 'The Conjuring',
                     'Insidious', 'Scream', 'The Texas Chain Saw Massacre', 'The Evil Dead', 'Halloween',
                     'The Shining', 'Psycho', 'The Ring', 'Hereditary', 'Get Out', 'Paranormal Activity',
                     'The Omen', 'Carrie', 'Poltergeist', 'The Thing'],
    },
    "Romance Fan": {
        "likes": ['Pretty Woman', 'Sleepless in Seattle', 'Titanic', "Bridget Jones's Diary", 'The Notebook',
                  'Notting Hill', 'Love Actually', 'Dirty Dancing', 'La La Land', 'Pride & Prejudice',
                  'Roman Holiday', 'Gone with the Wind', 'Ghost', "You've Got Mail", 'Moulin Rouge!',
                  'Four Weddings and a Funeral', 'My Big Fat Greek Wedding', '27 Dresses', 'The Proposal',
                  'Casablanca'],
        "dislikes": ['Die Hard', 'Saving Private Ryan', 'Full Metal Jacket', 'Alien', 'The Terminator',
                     'Mad Max: Fury Road', 'Saw', 'The Matrix', 'Platoon', 'Top Gun', 'Predator',
                     'First Blood', 'Apocalypse Now', 'Black Hawk Down', 'Aliens', 'Jaws', 'The Evil Dead',
                     'Terminator 2: Judgment Day', 'Gladiator', 'Braveheart'],
    },
    "Action & War Fan": {
        "likes": ['Saving Private Ryan', 'Die Hard', 'Full Metal Jacket', 'Mad Max: Fury Road', 'Platoon',
                  'Apocalypse Now', 'Black Hawk Down', 'First Blood', 'The Terminator', 'Top Gun',
                  'Predator', 'Rocky', 'Terminator 2: Judgment Day', 'Braveheart', 'Gladiator', 'Heat',
                  'The Dirty Dozen', 'The Great Escape', 'Where Eagles Dare', '300'],
        "dislikes": ['Pretty Woman', 'Sleepless in Seattle', 'Frozen', "Bridget Jones's Diary",
                     'The Notebook', 'Mamma Mia!', 'Tangled', 'Notting Hill', 'La La Land', 'Love Actually',
                     'Gone with the Wind', 'Ghost', "You've Got Mail", 'Moulin Rouge!', 'Roman Holiday',
                     'Four Weddings and a Funeral', 'My Big Fat Greek Wedding', '27 Dresses', 'The Proposal',
                     'Dirty Dancing'],
    },
    "New User: Animation": {
        "likes": ['Frozen', 'Moana'],
        "dislikes": ['The Exorcist', 'Saw'],
    },
    "New User: Horror & Sci-Fi": {
        "likes": ['Alien', 'The Thing'],
        "dislikes": ['Frozen', 'Mamma Mia!'],
    },
}


def main() -> None:
    popular = {}                       # title -> the most popular film with this title
    with open(config.FILMS_CSV_FILE, encoding="utf-8") as file:
        for row in csv.DictReader(file):
            title = row["title"]
            if title not in popular or int(row["sitelinks"]) > int(popular[title]["sitelinks"]):
                popular[title] = row

    missing = [title for user in USERS.values() for titles in user.values() for title in titles if title not in popular]
    if missing:
        raise SystemExit(f"Not in films.csv: {missing}")

    ns = Namespace(config.OUR_NAMESPACE)
    graph = Graph()
    graph.bind("foaf", FOAF)
    graph.bind("ex", ns)
    for name, opinions in USERS.items():
        user = URIRef(config.USERS_NAMESPACE + re.sub(r"\W+", "_", name.lower()).strip("_"))
        graph.add((user, RDF.type, FOAF.Person))
        graph.add((user, FOAF.name, Literal(name)))
        for relation in ("likes", "dislikes"):
            for title in opinions[relation]:
                graph.add((user, ns[relation], URIRef("http://www.wikidata.org/entity/" + popular[title]["id"])))
    graph.serialize(config.USERS_GRAPH_FILE, format="turtle")
    print(f"Saved {len(USERS)} users to {config.USERS_GRAPH_FILE}")


if __name__ == "__main__":
    main()
