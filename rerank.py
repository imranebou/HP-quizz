"""Recalibre la difficulté : Claude note chaque question de 1 à 100 avec une grille fixe,
puis chaque quiz est coupé en 5 tranches égales (20 questions par niveau). À lancer avant translate.py."""
import json, random
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic

load_dotenv()
BATCH = 50

class S(BaseModel):
    i: int
    score: int = Field(ge=1, le=100)

class Out(BaseModel):
    scores: list[S]

RUBRIC = """Tu notes la difficulté de questions de quiz Harry Potter, de 1 à 100, pour un public mixte.
Échelle :
1-10 : tout le monde le sait, même sans avoir lu ni vu (ex : comment s'appelle le meilleur ami de Harry ? dans quelle école va-t-il ?)
11-30 : très facile, quiconque a vu un film ou lu le livre une fois s'en souvient
31-55 : moyen, il faut avoir bien suivi l'histoire
56-80 : difficile, détail précis ou personnage secondaire
81-100 : très difficile, détail obscur que seuls les grands fans connaissent
Note la question elle-même (pas la longueur) en gardant la même échelle pour tout le lot. Renvoie un score par `i`.
"""
llm = ChatAnthropic(model="claude-sonnet-5-5").with_structured_output(Out, method="json_schema")
path = Path("questions.json")
data = json.loads(path.read_text())

for quiz, qs in data.items():
    todo = [i for i, q in enumerate(qs) if "score" not in q]  # idempotent
    random.shuffle(todo)  # mélange pour que chaque lot ait un mélange de niveaux
    for b in range(0, len(todo), BATCH):
        part = todo[b:b + BATCH]
        items = json.dumps([{"i": i, "question": qs[i]["question"], "options": qs[i]["options"],
                             "answer": qs[i]["answer"]} for i in part], ensure_ascii=False)
        got = {s.i: s.score for s in llm.invoke(RUBRIC + items).scores}
        for i in part:  # question non notée : on garde l'ancien niveau, converti sur 100
            qs[i]["score"] = got.get(i, qs[i]["difficulty"] * 20 - 10)
    order = sorted(range(len(qs)), key=lambda i: (qs[i]["score"], qs[i]["difficulty"]))
    for rank, i in enumerate(order):
        qs[i]["difficulty"] = 1 + rank * 5 // len(qs)
    tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1)); tmp.replace(path)
    print(quiz, "ok")
