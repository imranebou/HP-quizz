"""questions.json -> verify.json : Claude relit chaque question et signale celles dont la réponse est fausse ou ambiguë (ne modifie rien)."""
import json
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic

load_dotenv()
class V(BaseModel):
    id: int
    verdict: str   # "ok" | "wrong_answer" (la réponse marquée est fausse) | "ambiguous" (plusieurs options défendables ou question floue)
    correct_index: int   # l'option que TU juges correcte
    note: str   # une phrase, vide si ok
class Out(BaseModel):
    items: list[V]

llm = ChatAnthropic(model="claude-sonnet-5-5").with_structured_output(Out, method="json_schema")
PROMPT = """Tu vérifies des questions de quiz Harry Potter ({src}). Pour chaque question, juge à partir de ce que tu sais de {src} :
la réponse marquée est-elle correcte, et les 3 autres sont-elles bien fausses ? Sois strict mais n'invente rien : si tu ne sais pas, réponds "ok".
Réponds "wrong_answer" si la réponse marquée est fausse, "ambiguous" si une autre option est aussi défendable ou si la question est floue.

{items}"""
path, out = Path("questions.json"), Path("verify.json")
data, res = json.loads(path.read_text()), json.loads(out.read_text()) if out.exists() else {}
for title, qs in data.items():
    if title in res: continue
    src = "les films (pas les livres)" if title.startswith("film: ") else "les livres"
    flags = []
    for a in range(0, len(qs), 20):
        items = "\n".join(f"[{a+j}] {q['question']} | " + " | ".join(f"{k}:{o}" for k, o in enumerate(q["options"])) + f" | marquée:{q['answer']}" for j, q in enumerate(qs[a:a+20]))
        flags += [v.model_dump() for v in llm.invoke(PROMPT.format(src=src, items=items)).items if v.verdict != "ok"]
    res[title] = flags; out.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(title, len(flags), "signalées", flush=True)
