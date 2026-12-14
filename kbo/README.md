# TP SQLAlchemy - KBO (données réelles)

Ingestion des données ouvertes de la Banque-Carrefour des Entreprises (KBO/BCE)
dans une base SQLite avec l'ORM **SQLAlchemy**, puis une fonction Python par question.

## Fichiers

| Fichier | Rôle |
|---|---|
| `models.py` | Modèles SQLAlchemy (une classe = une table) et relations entre les tables |
| `load.py` | Chargement des CSV dans `kbo.db`, par lots de 50 000 lignes |
| `questions.py` | Une fonction par question (`q1` à `q6`) |

## Lancer

```bash
python -m venv .venv
.venv\Scripts\activate
pip install sqlalchemy
python load.py        # crée kbo.db à partir des CSV de data_echantillon/
python questions.py   # affiche les réponses aux 6 questions
```

Les CSV et la base `kbo.db` ne sont pas dans le dépôt (plusieurs Go).
Données : https://kbopub.economie.fgov.be/kbo-open-data/

## Résultats (extrait complet, 34 millions d'activités)

| Question | Résultat |
|---|---|
| Q1 - Siège à Bruxelles, nom officiel en français | 29 635 entreprises |
| Q2 - Actives, plus de 100 ans, sans téléphone | 8 585 entreprises |
| Q3 - Top 10 par nombre d'établissements | 1er : bpost (1 052) |
| Q4 - Entreprises actives par forme juridique | 1re : Société à responsabilité limitée (545 965) |
| Q5 - Restauration à service complet (NACE 2025) | code 56111, 20 144 entreprises |
| Q6 - Index sur `activity.nace_code` | `SCAN` -> `SEARCH USING INDEX`, 3,03 s -> 0,33 s |
