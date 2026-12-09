# Quiz Harry Potter

Site statique (GitHub Pages) : 7 quiz de livres et 8 quiz de films, 100 questions chacun, 5 niveaux, FR et EN, 5 maisons.
Le site lit `questions.json` ; tout le reste de ce dépôt sert à produire ce fichier.

## Lancer le site en local

    python3 -m http.server 8080 -d static     # puis copier questions.json dans static/ (fichier ignoré par git)

## Produire les questions (clé API dans `.env` : `ANTHROPIC_API_KEY=...`)

    pip install -r requirements.txt
    python generate.py          # livres : books/*.pdf -> RAG (Chroma) -> 100 questions par livre
    python films.py             # films : résumé + distribution Wikipédia -> 100 questions par film
    python rerank.py            # difficulté recalculée : 20 questions par niveau et par quiz
    python translate.py         # traduction anglaise (après rerank.py)
    python fix_apostrophes.py   # ' -> ’ entre deux lettres
    python verify.py            # Claude signale les réponses fausses ou ambiguës dans verify.json (rien n'est modifié)
    python check.py             # contrôle de format, lancé aussi par le workflow avant publication

Tous les scripts reprennent là où ils se sont arrêtés et écrivent `questions.json` de façon sûre (fichier temporaire puis renommage).

À savoir :
- `verify.json` donne des numéros de question : si vous retirez des questions ensuite, il est périmé. Refaites `verify.py` ou ne le gardez pas.
- Après `verify.py`, retirer des questions fait sortir le quiz de ses 20 par niveau. Le site s'en accommode (il tire parmi ce qui reste).

## Classement hebdomadaire (optionnel)

Il stocke les points dans un Google Sheet. Sans cela, le site marche et le bouton Classement est masqué.
1. Créez un Google Sheet vide, ouvrez Extensions > Apps Script, collez `sheets.gs`.
2. Deploy > New deployment > Web app, Execute as : Me, accès : Anyone. Copiez l'URL `/exec`.
3. Collez-la dans `static/config.js` (`window.HPQ = { url: "..." }`), puis poussez.

Le classement repart de zéro chaque lundi (UTC). Limites : le jeu tourne dans le navigateur, un joueur motivé peut tricher ; le serveur plafonne chaque envoi à 50 points et chaque joueur à 3000 points par semaine.

## Tests

    cd tests && npm install
    npm test                 # joue un quiz complet dans Chrome (site local sur 127.0.0.1:8080)
    node sheets.test.mjs     # logique de sheets.gs avec un faux Sheet
    node audit.mjs           # contraste, cibles tactiles, noms accessibles, poids
    python3 ../check.py      # format de questions.json

## Crédits

Icônes : [game-icons.net](https://game-icons.net) (Lorc, Delapouite, Caro Asercion, Lucas Ms), CC BY 3.0. Textes des films d'après Wikipédia (CC BY-SA 4.0).
Polices hébergées dans `static/fonts/` : Cinzel et Geist (SIL Open Font License), Boska (Fontshare, licence gratuite).
Projet de fan, non affilié à J.K. Rowling, Warner Bros. ni à leurs éditeurs.
