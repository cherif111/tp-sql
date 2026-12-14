"""
TP SQLAlchemy - Chinook
models.py : le modèle des données (une classe = une table) et les relations.
"""
import os
from decimal import Decimal

from sqlalchemy import create_engine, ForeignKey, String, Integer, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
# ForeignKey : clé étrangère (lien vers une autre table).
# relationship : accès Python à la table liée (ex : artiste.albums).

DB_PATH = os.environ.get("CHINOOK_DB", "chinook.db")
engine = create_engine(f"sqlite:///{DB_PATH}")
# Le moteur : l'objet qui parle à la base SQLite chinook.db.


class Base(DeclarativeBase):
    pass
# Toutes les tables héritent de Base.


class Artist(Base):
    __tablename__ = "artists"
    artist_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String(120))

    albums: Mapped[list["Album"]] = relationship(back_populates="artist")
    # 1 artiste -> N albums.


class Album(Base):
    __tablename__ = "albums"
    album_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    artist_id: Mapped[int] = mapped_column(ForeignKey("artists.artist_id"), index=True)
    # Clé étrangère : l'album appartient à un artiste.

    artist: Mapped["Artist"] = relationship(back_populates="albums")
    # N albums -> 1 artiste.
    tracks: Mapped[list["Track"]] = relationship(back_populates="album")
    # 1 album -> N morceaux.


class Genre(Base):
    __tablename__ = "genres"
    genre_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String(120))

    tracks: Mapped[list["Track"]] = relationship(back_populates="genre")
    # 1 genre -> N morceaux.


class Track(Base):
    __tablename__ = "tracks"
    track_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    album_id: Mapped[int | None] = mapped_column(ForeignKey("albums.album_id"), index=True)
    genre_id: Mapped[int | None] = mapped_column(ForeignKey("genres.genre_id"), index=True)
    composer: Mapped[str | None] = mapped_column(String(220))
    milliseconds: Mapped[int] = mapped_column(Integer)          # durée en millisecondes
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    album: Mapped["Album"] = relationship(back_populates="tracks")
    genre: Mapped["Genre"] = relationship(back_populates="tracks")
    # Chaque morceau appartient à 1 album et à 1 genre.


class PlaylistTrack(Base):
    __tablename__ = "playlist_track"
    # Table d'association : relie les playlists et les morceaux (relation N-N).
    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.playlist_id"), primary_key=True)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"), primary_key=True)


class Playlist(Base):
    __tablename__ = "playlists"
    playlist_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String(120))

    tracks: Mapped[list["Track"]] = relationship(secondary="playlist_track")
    # N playlists <-> N morceaux, en passant par la table playlist_track.


class InvoiceLine(Base):
    __tablename__ = "invoice_line"
    # Une ligne de facture : un morceau vendu.
    invoice_line_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[int] = mapped_column(Integer, index=True)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"), index=True)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    quantity: Mapped[int] = mapped_column(Integer)

    track: Mapped["Track"] = relationship()
    # N lignes de facture -> 1 morceau.
