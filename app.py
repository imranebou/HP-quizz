import json, random
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()
QS = Path("questions.json")

def load():  # relu à chaque appel : les nouveaux tomes apparaissent sans redémarrer
    return json.loads(QS.read_text())

class Check(BaseModel):
    book: str
    id: int
    choice: int

@app.get("/api/books")
def books():
    return list(load())

@app.get("/api/quiz")
def quiz(book: str, difficulty: int = 0, n: int = 10, lang: str = "fr"):
    data = load()[book]
    pool = [(i, q) for i, q in enumerate(data) if difficulty == 0 or q["difficulty"] == difficulty]
    # la bonne réponse reste côté serveur, elle est révélée par /api/check
    # sans traduction "en" (translate.py pas encore passé), on retombe sur le français
    out = []
    for i, q in random.sample(pool, min(n, len(pool))):
        t = q.get("en") if lang == "en" and q.get("en") else q
        out.append({"id": i, "difficulty": q["difficulty"], "question": t["question"], "options": t["options"]})
    return out

@app.post("/api/check")
def check(c: Check):
    return {"answer": load()[c.book][c.id]["answer"]}

@app.get("/questions.json")  # le front lit ce fichier directement (même code que sur GitHub Pages)
def questions():
    return load()

app.mount("/", StaticFiles(directory="static", html=True))
