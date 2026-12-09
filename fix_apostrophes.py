"""Remplace l'apostrophe droite par l'apostrophe typographique entre deux lettres (l'école -> l’école), en FR et en EN."""
import json, re
from pathlib import Path
from store import save

path = Path("questions.json")
data = json.loads(path.read_text())
fix = lambda t: re.sub(r"(?<=\w)'(?=\w)", "’", t)
for qs in data.values():
    for q in qs:
        q["question"], q["options"] = fix(q["question"]), [fix(o) for o in q["options"]]
        if "en" in q:
            q["en"]["question"], q["en"]["options"] = fix(q["en"]["question"]), [fix(o) for o in q["en"]["options"]]
save(path, data)
print("apostrophes ok")
