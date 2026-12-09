"""books/*.pdf -> RAG (Chroma) -> 100 questions/livre -> questions.json"""
import json, random, re
from pathlib import Path
import chromadb
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pypdf import PdfReader
from langchain_anthropic import ChatAnthropic

load_dotenv()
PER_BOOK, PER_CALL = 100, 5
THEMES = ["personnages", "sorts et magie", "lieux", "créatures", "objets magiques", "cours et professeurs",
          "quidditch", "famille et amis", "ennemis", "événements clés", "potions", "nourriture et traditions"]

class Q(BaseModel):
    question: str
    correct: str = Field(description="La seule bonne réponse")
    wrong: list[str] = Field(min_length=3, max_length=3, description="3 mauvaises réponses plausibles")
    difficulty: int = Field(ge=1, le=5, description="1 = facile, 5 = très difficile")

class Batch(BaseModel):
    questions: list[Q]

PROMPT = """{kind} : {title}. Thème : {theme}.
À partir UNIQUEMENT des extraits ci-dessous, écris {n} questions de quiz en français, avec une seule bonne réponse
et 3 mauvaises réponses plausibles. Varie la difficulté de 1 (facile) à 5 (détail obscur). Pas de questions
qui dépendent de l'extrait ("selon le texte..."). {rules}
Questions déjà posées, à ne pas répéter ni reformuler :
{avoid}
Les 4 options doivent être clairement distinctes
(jamais la même chose en deux langues) et une seule doit être correcte. Utilise toute l'échelle 1 à 5.

{ctx}"""

db = chromadb.PersistentClient("chroma")
llm = ChatAnthropic(model="claude-sonnet-5-5").with_structured_output(Batch, method="json_schema")

def split_books(pdf: Path):
    """Un PDF -> [(titre, texte)]. Si le PDF regroupe plusieurs livres, on coupe sur son sommaire."""
    r = PdfReader(pdf)
    marks = [(o.title, r.get_destination_page_number(o)) for o in r.outline
             if not isinstance(o, list) and o.title.startswith("Harry Potter")]
    if not marks:
        marks = [(pdf.stem, 0)]
    ends = [p for _, p in marks[1:]] + [len(r.pages)]
    return [(t, " ".join(r.pages[i].extract_text() or "" for i in range(a, b)))
            for (t, a), b in zip(marks, ends)]

def ingest(title: str, text: str):
    col = db.get_or_create_collection(re.sub(r"[^a-zA-Z0-9]+", "-", title).strip("-")[:60])
    if col.count():
        return col
    chunks = [text[i:i + 1500] for i in range(0, len(text), 1200)]
    for i in range(0, len(chunks), 500):  # chroma limite la taille des batchs
        part = chunks[i:i + 500]
        col.add(documents=part, ids=[str(i + j) for j in range(len(part))])
    return col

def generate(col, title, kind="Livre", themes=THEMES, rules=""):
    out, seen, tries = [], set(), 0
    while len(out) < PER_BOOK and tries < PER_BOOK:  # tries borne le coût si le LLM dérape
        tries += 1
        theme = random.choice(themes)
        docs = col.query(query_texts=[theme], n_results=30)["documents"][0]
        ctx = "\n---\n".join(random.sample(docs, 5))
        for q in llm.invoke(PROMPT.format(kind=kind, title=title, theme=theme, n=PER_CALL, ctx=ctx, rules=rules, avoid="\n".join("- " + x["question"] for x in out[-60:]) or "(aucune)")).questions:
            options = [q.correct, *q.wrong]
            if q.question in seen or len(set(options)) < 4:
                continue
            seen.add(q.question)
            random.shuffle(options)
            out.append({"question": q.question, "options": options,
                        "answer": options.index(q.correct), "difficulty": q.difficulty})
        print(f"{title}: {len(out)}/{PER_BOOK}")
    return out[:PER_BOOK]

if __name__ == "__main__":
    path = Path("questions.json")
    data = json.loads(path.read_text()) if path.exists() else {}
    for pdf in sorted(Path("books").glob("*.pdf")):
        for title, text in split_books(pdf):
            if title in data:  # déjà généré, on ne repaie pas
                continue
            data[title] = generate(ingest(title, text), title)
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1))
