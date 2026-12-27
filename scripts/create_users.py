"""Creates storage/users.ttl: the demo users, each with the films they like and dislike.

Every user is a foaf:Person, a liked film is  user ex:likes film,  a disliked one  user ex:dislikes film.
The films are the same Wikidata entities as in films.ttl. If several films have the same title
(a film and its remake), the most popular one is taken.

Run:  python -m scripts.create_users
"""
import csv

from rdflib import FOAF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

import config

USERS = {
    "Captain Nebula": {
        "likes": ["Alien", "Interstellar", "The Martian", "Blade Runner", "Aliens", "The Matrix", "Gravity", "Arrival",
                  "Edge of Tomorrow", "Star Wars: Episode IV – A New Hope"],
        "dislikes": ["Bridget Jones's Diary", "Pretty Woman", "Sleepless in Seattle", "Mamma Mia!", "The Notebook",
                     "Notting Hill", "Love Actually", "Dirty Dancing", "La La Land", "Pride & Prejudice"],
    },
    "Count Dreadful": {
        "likes": ["The Exorcist", "The Shining", "The Conjuring", "Halloween", "A Nightmare on Elm Street", "Hereditary",
                  "Insidious", "The Ring", "Scream", "Get Out"],
        "dislikes": ["Frozen", "Tangled", "Finding Nemo", "Shrek", "Toy Story", "Moana", "Aladdin",
                     "Beauty and the Beast", "Cinderella", "Coco"],
    },
    "Giggles McFunny": {
        "likes": ["The Hangover", "Groundhog Day", "Home Alone", "Ghostbusters", "Superbad",
                  "Anchorman: The Legend of Ron Burgundy", "Dumb and Dumber", "Bridesmaids", "Ferris Bueller's Day Off",
                  "The Naked Gun"],
        "dislikes": ["Schindler's List", "The Pianist", "Hotel Rwanda", "The Shining", "Requiem for a Dream", "Platoon",
                     "Saw", "Hereditary", "Apocalypse Now", "Black Hawk Down"],
    },
    "Inspector Cliffhanger": {
        "likes": ["The Silence of the Lambs", "Zodiac", "Gone Girl", "Memento", "Shutter Island", "Prisoners",
                  "Knives Out", "The Prestige", "Chinatown", "Rear Window"],
        "dislikes": ["Toy Story", "Cars", "Kung Fu Panda", "The Lion King", "Shrek", "Frozen", "Minions",
                     "Despicable Me", "Madagascar", "Ice Age"],
    },
    "Princess Pixel": {
        "likes": ["Frozen", "Tangled", "Finding Nemo", "Shrek", "Moana", "Aladdin", "Beauty and the Beast",
                  "The Little Mermaid", "Coco", "Zootopia"],
        "dislikes": ["The Exorcist", "Saw", "Jaws", "A Nightmare on Elm Street", "The Conjuring", "Insidious", "Scream",
                     "The Texas Chain Saw Massacre", "The Evil Dead", "Halloween"],
    },
    "Rosie Romance": {
        "likes": ["Pretty Woman", "Sleepless in Seattle", "Titanic", "Bridget Jones's Diary", "The Notebook",
                  "Notting Hill", "Love Actually", "Dirty Dancing", "La La Land", "Pride & Prejudice"],
        "dislikes": ["Die Hard", "Saving Private Ryan", "Full Metal Jacket", "Alien", "The Terminator",
                     "Mad Max: Fury Road", "Saw", "The Matrix", "Platoon", "Top Gun"],
    },
    "Sergeant Salvo": {
        "likes": ["Saving Private Ryan", "Die Hard", "Full Metal Jacket", "Mad Max: Fury Road", "Platoon",
                  "Apocalypse Now", "Black Hawk Down", "First Blood", "The Terminator", "Top Gun"],
        "dislikes": ["Pretty Woman", "Sleepless in Seattle", "Frozen", "Bridget Jones's Diary", "The Notebook",
                     "Mamma Mia!", "Tangled", "Notting Hill", "La La Land", "Love Actually"],
    },
    "Treasure Tilly": {
        "likes": ["Pirates of the Caribbean: The Curse of the Black Pearl", "Raiders of the Lost Ark", "Treasure Island",
                  "The Goonies", "Indiana Jones and the Last Crusade", "National Treasure", "Jumanji", "The Mummy",
                  "Pirates of the Caribbean: Dead Man's Chest", "The Princess Bride"],
        "dislikes": ["The Shining", "Schindler's List", "Zodiac", "The Pianist", "Requiem for a Dream", "Hereditary",
                     "Memento", "Saw", "Gone Girl", "Hotel Rwanda"],
    },
    "Binge Bingley": {
        "likes": ["Breaking Bad", "Game of Thrones", "Friends", "Stranger Things", "The Mandalorian", "Black Mirror",
                  "The Witcher", "Westworld", "House of Cards", "Dark"],
        "dislikes": ["Mad Men", "The Sopranos", "Lost", "The Walking Dead", "The Big Bang Theory", "Grey's Anatomy",
                     "Two and a Half Men", "Supernatural", "Glee", "Riverdale"],
    },
    "Grandpa Reel": {
        "likes": ["Casablanca", "Psycho", "Some Like It Hot", "Citizen Kane", "Vertigo", "Rear Window",
                  "Singin' in the Rain", "The Third Man", "Sunset Boulevard", "12 Angry Men"],
        "dislikes": ["Interstellar", "The Matrix", "Avatar", "Guardians of the Galaxy", "Transformers",
                     "The Fast and the Furious", "Deadpool", "Iron Man", "Black Panther", "Thor"],
    },
}


def main() -> None:
    popular = {}                       # title -> id of the most popular film with this title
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
        user = URIRef(config.USERS_NAMESPACE + name.lower().replace(" ", "_"))
        graph.add((user, RDF.type, FOAF.Person))
        graph.add((user, FOAF.name, Literal(name)))
        for relation, titles in (("likes", opinions["likes"]), ("dislikes", opinions["dislikes"])):
            for title in titles:
                graph.add((user, ns[relation], URIRef("http://www.wikidata.org/entity/" + popular[title]["id"])))
    graph.serialize(config.USERS_GRAPH_FILE, format="turtle")
    print(f"Saved {len(USERS)} users to {config.USERS_GRAPH_FILE}")


if __name__ == "__main__":
    main()
