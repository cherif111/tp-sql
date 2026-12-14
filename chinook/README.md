# TP SQLAlchemy - Chinook

Ingestion des 7 CSV de la base musicale Chinook dans SQLite avec l'ORM **SQLAlchemy**,
puis une fonction Python par question.

## Fichiers

| Fichier | Rôle |
|---|---|
| `models.py` | Modèles SQLAlchemy (une classe = une table), clés étrangères et relations |
| `load.py` | Chargement des CSV de `data/` dans `chinook.db` |
| `questions.py` | Une fonction par question (`q1` à `q12`) |
| `resultats.txt` | Sortie de `python questions.py` |

## Relations

- 1 artiste -> N albums -> N morceaux
- 1 genre -> N morceaux
- N playlists <-> N morceaux (table d'association `playlist_track`)
- 1 morceau -> N lignes de facture (`invoice_line`)

## Lancer

```bash
pip install sqlalchemy
python load.py
python questions.py
```

## Résultats

| Question | Résultat |
|---|---|
| Q1 - Artistes par ordre alphabétique | 275 artistes |
| Q2 - Artistes commençant par « A » | 26 artistes |
| Q3 - 10 morceaux les plus longs | 1er : Occupation / Precipice (88,12 min) |
| Q4 - Morceaux par genre | 1er : Rock (1 297) |
| Q5 - Durée moyenne d'un morceau | 6,56 min |
| Q6 - Albums de Queen | Greatest Hits I, Greatest Hits II, News Of The World |
| Q7 - 10 artistes avec le plus d'albums | 1er : Iron Maiden (21) |
| Q8 - 5 albums les plus longs | 1er : Lost, Season 3 (1 177,76 min) |
| Q9 - Morceaux d'Iron Maiden | 213 |
| Q10 - Morceaux de « Brazilian Music » | 39 morceaux |
| Q11 - 5 genres qui rapportent le plus | 1er : Rock (826,65) |
| Q12 - 5 artistes qui rapportent le plus | 1er : Iron Maiden (138,60) |
