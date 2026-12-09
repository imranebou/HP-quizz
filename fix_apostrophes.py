"""Remplace l'apostrophe droite par l'apostrophe typographique entre deux lettres (l'école -> l’école), en FR et en EN."""
import json, re
from pathlib import Path

path = Path("questions.json")
data = json.loads(path.read_text())
fix = lambda t: re.sub(r"(?<=\w)'(?=\w)", "’", t)
for qs in data.values():
    for q in qs:
        q["question"], q["options"] = fix(q["question"]), [fix(o) for o in q["options"]]
        if "en" in q:
            q["en"]["question"], q["en"]["options"] = fix(q["en"]["question"]), [fix(o) for o in q["en"]["options"]]
tmp = path.with_suffix(".tmp"); tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1)); tmp.replace(path)
print("apostrophes ok")
