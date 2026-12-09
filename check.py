"""Contrôle de questions.json avant publication (lancé par le workflow GitHub). Sort en erreur au premier quiz invalide."""
import json, re, sys

data, errors = json.load(open("questions.json")), []
if sum(k.startswith("film: ") for k in data) < 8 or sum(not k.startswith("film: ") for k in data) < 7:
    errors.append("il faut 7 quiz de livres et 8 quiz de films")
for title, qs in data.items():
    if len(qs) < 90:
        errors.append(f"{title}: seulement {len(qs)} questions")
    if len({q["question"] for q in qs}) != len(qs):
        errors.append(f"{title}: questions en double")
    for i, q in enumerate(qs):
        where = f"{title} #{i}"
        if len(q["options"]) != 4 or len(set(q["options"])) != 4 or not all(q["options"]):
            errors.append(f"{where}: il faut 4 options distinctes et non vides")
        if q["answer"] not in range(4) or q["difficulty"] not in range(1, 6) or not q["question"].strip():
            errors.append(f"{where}: réponse, difficulté ou question invalide")
        en = q.get("en")
        if not en or len(en["options"]) != 4 or not en["question"].strip():
            errors.append(f"{where}: traduction anglaise absente ou incomplète")
        if re.search(r"\w'\w", q["question"]):
            errors.append(f"{where}: apostrophe droite")
print("\n".join(errors[:30]) or f"ok : {len(data)} quiz, {sum(map(len, data.values()))} questions")
sys.exit(1 if errors else 0)
