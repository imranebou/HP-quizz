"""Wikipédia (CC BY-SA) -> RAG -> 100 questions par film -> questions.json (clés "film: ...")"""
import json, re, time, urllib.error, urllib.parse, urllib.request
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
# uniquement ce qui se passe DANS le film : histoire, personnages, lieux et objets du monde magique
THEMES = ["scènes clés et rebondissements", "personnages et leurs relations", "lieux de l'histoire", "sorts et magie", "créatures",
          "objets magiques", "cours et professeurs", "répliques et situations marquantes", "méchants et dangers", "quidditch et épreuves"]
RULES = ("Règles strictes pour ce quiz de FILM : les questions portent UNIQUEMENT sur ce qui se passe à l'intérieur du film (histoire, scènes, "
         "répliques marquantes, personnages, lieux, sorts, créatures et objets du monde magique). JAMAIS de question sur les acteurs, le réalisateur, "
         "la production, le tournage, les lieux de tournage réels, la musique, les effets spéciaux, la sortie, le box-office, l'accueil critique ni les "
         "différences avec le livre. Tu peux t'appuyer sur ta connaissance du film en plus des extraits, mais seulement pour ce dont tu es certain.")

def sections(text, names=("Plot", "Cast")):  # le reste de l'article parle du tournage, de la sortie, etc.
    out = []
    for n in names:
        m = re.search(r"^== %s ==\n(.*?)(?=^== |\Z)" % n, text, re.M | re.S)
        if m: out.append(m.group(1))
    return "\n".join(out)

def wiki(title):  # un article n'est téléchargé qu'une fois (cache dans films/), avec attente si Wikipédia limite le débit
    cache = Path("films") / (re.sub(r"\W+", "-", title) + ".txt")
    if cache.exists():
        return cache.read_text()
    for wait in (0, 30, 90, 180):
        time.sleep(wait)
        try:
            text = _fetch(title)
            cache.parent.mkdir(exist_ok=True); cache.write_text(text)
            return text
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
    raise RuntimeError("Wikipédia limite toujours le débit, réessayez plus tard")

def _fetch(title):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "prop": "extracts", "explaintext": 1, "format": "json", "redirects": 1, "titles": title})
    req = urllib.request.Request(url, headers={"User-Agent": "hp-quiz-fan-project/1.0"})
    return next(iter(json.load(urllib.request.urlopen(req))["query"]["pages"].values()))["extract"]

if __name__ == "__main__":
    path = Path("questions.json")
    data = json.loads(path.read_text())
    for c in g.db.list_collections():  # anciennes collections : elles contiennent tout l'article
        if c.name.startswith("film-"): g.db.delete_collection(c.name)
    for name, article in FILMS.items():
        key = "film: " + name
        if len(data.get(key, [])) >= g.PER_BOOK:  # déjà fait
            continue
        data[key] = g.generate(g.ingest(key, sections(wiki(article))), key, kind="Film", themes=THEMES, rules=RULES)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1))
