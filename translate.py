"""Ajoute q["en"] (question + options, même ordre) à chaque question de questions.json. À lancer APRÈS generate.py."""
import json
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic

load_dotenv()
BATCH = 25

class T(BaseModel):
    question: str
    options: list[str] = Field(min_length=4, max_length=4)
    answer: int = Field(ge=0, le=3, description="Index (0-3) of the correct option in the translated list")

class Out(BaseModel):
    items: list[T]

llm = ChatAnthropic(model="claude-sonnet-5-5").with_structured_output(Out, method="json_schema")
path = Path("questions.json")
data = json.loads(path.read_text())
for book, qs in data.items():
    todo = [q for q in qs if "en" not in q]  # idempotent : on ne retraduit pas
    for i in range(0, len(todo), BATCH):
        part = todo[i:i + BATCH]
        src = json.dumps([{"question": q["question"], "options": q["options"], "answer": q["answer"]} for q in part], ensure_ascii=False)
        res = llm.invoke("Translate these Harry Potter quiz items from French to English, using the official English "
                         "names (Snape, Sorcerer's Stone...). Keep the same order, same number of items and the "
                         f"same option order, and return `answer` (the index of the correct option) unchanged.\n{src}").items
        if len(res) != len(part):
            print("mismatch, batch skipped"); continue
        for q, t in zip(part, res):
            if t.answer != q["answer"]:  # le modèle a réordonné les options : on garde le français
                print("answer mismatch, question skipped"); continue
            q["en"] = {"question": t.question, "options": t.options}
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1))
        print(book, i + len(part), "/", len(todo))
