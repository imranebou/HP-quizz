"""Wikipédia (CC BY-SA) -> RAG -> 100 questions par film -> questions.json (clés "film: ...")"""
import json, urllib.parse, urllib.request
from pathlib import Path
import generate as g

FILMS = {  # titre du quiz (même nom que le livre) -> article Wikipédia
    "Harry Potter and the Sorcerer’s Stone": "Harry Potter and the Philosopher's Stone (film)",
    "Harry Potter and the Chamber of Secrets": "Harry Potter and the Chamber of Secrets (film)",
    "Harry Potter and the Prisoner of Azkaban": "Harry Potter and the Prisoner of Azkaban (film)",
    "Harry Potter and the Goblet of Fire": "Harry Potter and the Goblet of Fire (film)",
    "Harry Potter and the Order of the Phoenix": "Harry Potter and the Order of the Phoenix (film)",
    "Harry Potter and the Half-Blood Prince": "Harry Potter and the Half-Blood Prince (film)",
    "Harry Potter and the Deathly Hallows – Part 1": "Harry Potter and the Deathly Hallows – Part 1",
    "Harry Potter and the Deathly Hallows – Part 2": "Harry Potter and the Deathly Hallows – Part 2",
}
THEMES = ["intrigue et scènes clés", "personnages", "acteurs et distribution", "réalisateur et production",
          "tournage et lieux", "effets spéciaux et musique", "sortie et accueil", "différences avec le livre"]

def wiki(title):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "prop": "extracts", "explaintext": 1, "format": "json", "redirects": 1, "titles": title})
    req = urllib.request.Request(url, headers={"User-Agent": "hp-quiz-fan-project/1.0"})
    return next(iter(json.load(urllib.request.urlopen(req))["query"]["pages"].values()))["extract"]

if __name__ == "__main__":
    path = Path("questions.json")
    data = json.loads(path.read_text())
    for name, article in FILMS.items():
        key = "film: " + name
        if len(data.get(key, [])) >= g.PER_BOOK:  # déjà fait
            continue
        data[key] = g.generate(g.ingest(key, wiki(article)), key, kind="Film", themes=THEMES)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1))
