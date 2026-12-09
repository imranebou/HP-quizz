import json
from pathlib import Path

def save(path, data):
    """Écrit le JSON dans un fichier temporaire puis le renomme : un arrêt en cours d'écriture ne coupe jamais le fichier."""
    path = Path(path); tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1)); tmp.replace(path)
