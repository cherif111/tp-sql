"""
TP SQLAlchemy - Chinook
load.py : ingestion des 7 CSV dans la base SQLite chinook.db.

Lancement :  python load.py
"""
import csv
import os
from decimal import Decimal

from sqlalchemy import insert, Integer, Numeric

from models import (engine, Base, Artist, Album, Genre, Track, Playlist,
                    PlaylistTrack, InvoiceLine, DB_PATH)

DATA_DIR = os.environ.get("CHINOOK_DATA", "data")
# Dossier où se trouvent les CSV.

FICHIERS = [
    ("artists.csv", Artist),
    ("genres.csv", Genre),
    ("albums.csv", Album),
    ("tracks.csv", Track),
    ("playlists.csv", Playlist),
    ("playlist_track.csv", PlaylistTrack),
    ("invoice_line.csv", InvoiceLine),
]
# Ordre important : on charge d'abord les tables "parents" (artistes, genres)
# avant les tables qui pointent vers elles (albums, morceaux...).


def normaliser(nom):
    return nom.replace("_", "").lower()
# "ArtistId" et "artist_id" deviennent tous les deux "artistid".
# Ça permet d'associer automatiquement une colonne du CSV à une colonne du modèle.


def convertir(valeur, colonne):
    if valeur == "":
        return None
    if isinstance(colonne.type, Integer):
        return int(valeur)
    if isinstance(colonne.type, Numeric):
        return Decimal(valeur)
    return valeur
# Le CSV ne contient que du texte : on le transforme dans le bon type.


def charger(conn, nom_fichier, modele):
    colonnes = {normaliser(c.key): c for c in modele.__table__.columns}
    # Les colonnes du modèle, rangées par nom normalisé.

    with open(os.path.join(DATA_DIR, nom_fichier), encoding="utf-8-sig", newline="") as f:
        lecteur = csv.DictReader(f)
        correspondance = {entete: colonnes[normaliser(entete)]
                          for entete in lecteur.fieldnames if normaliser(entete) in colonnes}
        # En-tête du CSV -> colonne du modèle.

        lignes = [
            {col.key: convertir(ligne[entete], col) for entete, col in correspondance.items()}
            for ligne in lecteur
        ]
    conn.execute(insert(modele), lignes)
    # Un seul INSERT pour toutes les lignes du fichier (chargement par lot).
    print(f"  {nom_fichier} : {len(lignes)} lignes")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    # On repart d'une base vide.

    Base.metadata.create_all(engine)
    # Crée les tables à partir des modèles.

    with engine.begin() as conn:
        for nom, modele in FICHIERS:
            charger(conn, nom, modele)
    print(f"Terminé. Base : {DB_PATH}")


if __name__ == "__main__":
    main()
