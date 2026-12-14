"""
TP SQLAlchemy - Chinook
questions.py : une fonction par question.

Lancement :  python questions.py
(il faut d'abord avoir lancé : python load.py)
"""
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models import engine, Artist, Album, Genre, Track, Playlist, PlaylistTrack, InvoiceLine

MINUTES = 60000.0
# 1 minute = 60 000 millisecondes. On divise par 60000.0 pour avoir des minutes.


# 1. Liste de tous les artistes, par ordre alphabétique.
def q1(session):
    stmt = select(Artist.name).order_by(Artist.name)
    return session.scalars(stmt).all()
# ORDER BY name : tri alphabétique.


# 2. Artistes dont le nom commence par « A ».
def q2(session):
    stmt = select(Artist.name).where(Artist.name.like("A%")).order_by(Artist.name)
    return session.scalars(stmt).all()
# LIKE 'A%' : commence par A, suivi de n'importe quoi.


# 3. Les 10 morceaux les plus longs, avec leur nom et leur durée en minutes.
def q3(session):
    duree = func.round(Track.milliseconds / MINUTES, 2).label("minutes")
    stmt = select(Track.name, duree).order_by(Track.milliseconds.desc()).limit(10)
    return session.execute(stmt).all()
# On trie par durée décroissante et on garde les 10 premiers.


# 4. Nombre de morceaux par genre, du genre le plus fourni au moins fourni.
def q4(session):
    nb = func.count(Track.track_id).label("nb_morceaux")
    stmt = (
        select(Genre.name, nb)
        .join(Track, Track.genre_id == Genre.genre_id)   # jointure genre -> morceaux
        .group_by(Genre.genre_id, Genre.name)            # un groupe par genre
        .order_by(nb.desc())
    )
    return session.execute(stmt).all()


# 5. Durée moyenne d'un morceau, en minutes.
def q5(session):
    stmt = select(func.round(func.avg(Track.milliseconds) / MINUTES, 2))
    return session.scalar(stmt)
# AVG = moyenne.


# 6. Tous les albums de l'artiste « Queen ».
def q6(session):
    stmt = (
        select(Album.title)
        .join(Artist, Album.artist_id == Artist.artist_id)   # jointure album -> artiste
        .where(Artist.name == "Queen")
        .order_by(Album.title)
    )
    return session.scalars(stmt).all()


# 7. Les 10 artistes qui ont le plus d'albums, avec ce nombre.
def q7(session):
    nb = func.count(Album.album_id).label("nb_albums")
    stmt = (
        select(Artist.name, nb)
        .join(Album, Album.artist_id == Artist.artist_id)
        .group_by(Artist.artist_id, Artist.name)
        .order_by(nb.desc(), Artist.name)
        .limit(10)
    )
    return session.execute(stmt).all()


# 8. Les 5 albums les plus longs (somme des durées des morceaux la plus grande).
def q8(session):
    total = func.sum(Track.milliseconds)
    stmt = (
        select(Album.title, func.round(total / MINUTES, 2).label("minutes"))
        .join(Track, Track.album_id == Album.album_id)   # jointure album -> morceaux
        .group_by(Album.album_id, Album.title)
        .order_by(total.desc())                          # SUM des durées, décroissant
        .limit(5)
    )
    return session.execute(stmt).all()


# 9. Nombre total de morceaux de l'artiste « Iron Maiden », tous albums confondus.
def q9(session):
    stmt = (
        select(func.count(Track.track_id))
        .join(Album, Track.album_id == Album.album_id)   # morceau -> album
        .join(Artist, Album.artist_id == Artist.artist_id)  # album -> artiste
        .where(Artist.name == "Iron Maiden")
    )
    return session.scalar(stmt)


# 10. Liste des morceaux de la playlist « Brazilian Music ».
def q10(session):
    stmt = (
        select(Track.name)
        .join(PlaylistTrack, PlaylistTrack.track_id == Track.track_id)
        .join(Playlist, Playlist.playlist_id == PlaylistTrack.playlist_id)
        # morceau -> table d'association -> playlist (relation N-N)
        .where(Playlist.name == "Brazilian Music")
        .order_by(Track.name)
    )
    return session.scalars(stmt).all()


# 11. Les 5 genres qui rapportent le plus (revenu = prix unitaire x quantité).
def q11(session):
    revenu = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity)
    stmt = (
        select(Genre.name, func.round(revenu, 2).label("revenu"))
        .join(Track, Track.genre_id == Genre.genre_id)              # genre -> morceaux
        .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)  # morceau -> ventes
        .group_by(Genre.genre_id, Genre.name)
        .order_by(revenu.desc())
        .limit(5)
    )
    return session.execute(stmt).all()


# 12. Les 5 artistes qui rapportent le plus.
def q12(session):
    revenu = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity)
    stmt = (
        select(Artist.name, func.round(revenu, 2).label("revenu"))
        .join(Album, Album.artist_id == Artist.artist_id)           # artiste -> albums
        .join(Track, Track.album_id == Album.album_id)              # album -> morceaux
        .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)  # morceau -> ventes
        .group_by(Artist.artist_id, Artist.name)
        .order_by(revenu.desc())
        .limit(5)
    )
    return session.execute(stmt).all()


# -----------------------------------------------------------------------------
# Affichage des résultats
# -----------------------------------------------------------------------------
def main():
    with Session(engine) as s:
        r = q1(s)
        print(f"Q1 - {len(r)} artistes (10 premiers) :", r[:10])
        r = q2(s)
        print(f"\nQ2 - {len(r)} artistes commençant par A :", r)
        print("\nQ3 - 10 morceaux les plus longs :")
        for nom, minutes in q3(s):
            print(f"   {nom} : {minutes} min")
        print("\nQ4 - Morceaux par genre :")
        for nom, nb in q4(s):
            print(f"   {nom} : {nb}")
        print(f"\nQ5 - Durée moyenne d'un morceau : {q5(s)} min")
        print("\nQ6 - Albums de Queen :", q6(s))
        print("\nQ7 - 10 artistes avec le plus d'albums :")
        for nom, nb in q7(s):
            print(f"   {nom} : {nb}")
        print("\nQ8 - 5 albums les plus longs :")
        for titre, minutes in q8(s):
            print(f"   {titre} : {minutes} min")
        print(f"\nQ9 - Morceaux d'Iron Maiden : {q9(s)}")
        r = q10(s)
        print(f"\nQ10 - {len(r)} morceaux de « Brazilian Music » :", r)
        print("\nQ11 - 5 genres qui rapportent le plus :")
        for nom, revenu in q11(s):
            print(f"   {nom} : {revenu}")
        print("\nQ12 - 5 artistes qui rapportent le plus :")
        for nom, revenu in q12(s):
            print(f"   {nom} : {revenu}")


if __name__ == "__main__":
    main()
